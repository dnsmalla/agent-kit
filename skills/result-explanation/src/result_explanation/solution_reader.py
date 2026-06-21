"""Acquire the reported solution from existing files (.sol or output Excel).

Priority order (the engine never solves unless asked or nothing is readable):
1. Gurobi ``.sol`` file — exact variable names and values.
2. Output Excel, exact long-format — any row containing a cell whose string
   exactly equals an LP variable name; the value is taken from a column whose
   header looks like a value column (``value`` / ``値`` / ``結果`` / …), else
   the last numeric cell in the row (indices usually sit to the left of the
   value, so "last" beats "first").
3. Output Excel, fuzzy pivoted-format — variable names are tokenized
   (``prod[p1,t3]`` -> {prod, p1, t3}) and matched against each numeric
   cell's context (sheet name + column header + row label tokens). Tokenization
   is Unicode-aware so Japanese sheet/column names are not silently dropped.
"""

from __future__ import annotations

import contextlib
import logging
import re
from collections import Counter, defaultdict
from pathlib import Path

from .safe_io import open_workbook, read_text_safe

log = logging.getLogger(__name__)

# ASCII 英数の連なり、または非 ASCII（日本語など）の連なりを 1 トークンとする。
# 旧実装は ``[^0-9a-z]+`` で分割していたため CJK 文字がすべて区切り扱いとなり、
# 日本語の見出し・シート名がトークン 0 個に潰れていた（曖昧一致が常に失敗）。
_TOKEN_RE = re.compile(r"[0-9a-z]+|[^\x00-\x7f]+")

# 値列とみなす見出しキーワード。ASCII は「単語一致」で判定する（部分一致だと
# "x" が "Max demand" に、"val" が "interval" に誤マッチするため）。CJK は語境界
# が無いので部分一致で判定する。
_ASCII_VALUE_KEYWORDS: frozenset[str] = frozenset(
    # "x" deliberately excluded — too generic as a column header; the
    # last-numeric fallback in _pick_value already covers an unlabeled value.
    {"value", "val", "result", "solution", "level", "output", "amount", "qty", "quantity"}
)
_CJK_VALUE_KEYWORDS: tuple[str, ...] = ("値", "結果", "解", "数量", "出力", "発電", "実績")
_ASCII_WORD_RE = re.compile(r"[0-9a-z]+")


def tokenize(text: str) -> frozenset[str]:
    return frozenset(_TOKEN_RE.findall(str(text).lower()))


def parse_sol_file(path: str | Path) -> tuple[dict[str, float], float | None]:
    """Parse a Gurobi .sol file -> (values, objective or None)."""
    values: dict[str, float] = {}
    objective: float | None = None
    text = read_text_safe(path)
    if text is None:
        return values, objective
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = re.search(r"Objective value\s*=\s*([-+0-9.eE]+)", line)
            if m:
                with contextlib.suppress(ValueError):
                    objective = float(m.group(1))
            continue
        parts = line.split()
        if len(parts) >= 2:
            try:
                values[parts[0]] = float(parts[1])
            except ValueError:
                continue
    return values, objective


def _is_number(c: object) -> bool:
    return isinstance(c, int | float) and not isinstance(c, bool)


def _iter_numeric(row: tuple) -> list[float]:
    return [float(c) for c in row if _is_number(c)]


def _value_column_indices(header_row: tuple) -> list[int]:
    """Column indices whose header text matches a value-column keyword."""
    cols: list[int] = []
    for i, c in enumerate(header_row):
        if not isinstance(c, str):
            continue
        low = c.strip().lower()
        ascii_words = set(_ASCII_WORD_RE.findall(low))
        if ascii_words & _ASCII_VALUE_KEYWORDS or any(k in low for k in _CJK_VALUE_KEYWORDS):
            cols.append(i)
    return cols


def _pick_value(row: tuple, value_cols: list[int], name_col: int) -> float | None:
    """Choose the cell holding the variable's value.

    Prefer a header-identified value column; otherwise take the *last* numeric
    cell that is not the variable-name column (long-format rows tend to list
    index columns first and the value last)."""
    for i in value_cols:
        if i < len(row) and _is_number(row[i]):
            return float(row[i])
    nums = [float(c) for j, c in enumerate(row) if j != name_col and _is_number(c)]
    return nums[-1] if nums else None


def extract_exact(
    excel_paths: list[Path], var_names: set[str]
) -> tuple[dict[str, float], list[str]]:
    """Long-format extraction: a row mentions exactly one variable name and
    at least one number. The value column is chosen by header keyword when
    present, else the last numeric cell in the row."""
    found: dict[str, float] = {}
    conflicts: list[str] = []
    for path in excel_paths:
        with open_workbook(path) as wb:
            if wb is None:
                continue
            for ws in wb.worksheets:
                value_cols: list[int] = []
                first_row = True
                for row in ws.iter_rows(values_only=True):
                    if first_row:
                        value_cols = _value_column_indices(row)
                        first_row = False
                        # header rows have no var-name hit, so fall through
                    hits = [
                        (i, c.strip())
                        for i, c in enumerate(row)
                        if isinstance(c, str) and c.strip() in var_names
                    ]
                    if len(hits) != 1:
                        continue
                    name_col, name = hits[0]
                    val = _pick_value(row, value_cols, name_col)
                    if val is None:
                        continue
                    if name in found and abs(found[name] - val) > 1e-9:
                        conflicts.append(name)
                    found[name] = val
    return found, sorted(set(conflicts))


def extract_fuzzy(
    excel_paths: list[Path],
    var_names: set[str],
    max_cells: int = 200_000,
) -> dict[str, float]:
    """Pivoted-format extraction: a numeric cell is matched to a variable when
    the variable's name tokens are all present in the cell's context
    (sheet name, column header, row label).

    Two safeguards stop silent wrong-value assignment:
    * **Token collisions are contested, not guessed.** Tokenization is a set, so
      ``v_p_hp(0_47)`` and ``v_p_hp(47_0)`` share tokens. If two or more distinct
      variables match the *same* cell, none can be disambiguated, so all are
      dropped.
    * A variable resolving to more than one distinct value across cells is dropped.

    Performance: an inverted index keyed on each variable's *rarest* token means a
    cell only checks variables sharing that token, not every variable (the old
    code was O(cells x variables))."""
    var_tokens = {name: tokenize(name) for name in var_names}
    var_tokens = {n: t for n, t in var_tokens.items() if t}
    if not var_tokens:
        return {}

    freq: Counter[str] = Counter()
    for toks in var_tokens.values():
        freq.update(toks)
    anchor_index: dict[str, list[str]] = defaultdict(list)
    for name, toks in var_tokens.items():
        anchor = min(toks, key=lambda t: freq[t])
        anchor_index[anchor].append(name)

    candidates: dict[str, set[float]] = {}
    contested: set[str] = set()
    cells_seen = 0
    for path in excel_paths:
        with open_workbook(path) as wb:
            if wb is None:
                continue
            for ws in wb.worksheets:
                sheet_tokens = tokenize(ws.title)
                headers: dict[int, frozenset[str]] = {}
                first_row = True
                for row in ws.iter_rows(values_only=True):
                    if first_row:
                        headers = {
                            i: tokenize(c)
                            for i, c in enumerate(row)
                            if isinstance(c, str)
                        }
                        first_row = False
                        continue
                    row_label_tokens: frozenset[str] = frozenset()
                    for c in row:
                        if isinstance(c, str):
                            row_label_tokens = tokenize(c)
                            break
                    for i, c in enumerate(row):
                        if not _is_number(c):
                            continue
                        cells_seen += 1
                        if cells_seen > max_cells:
                            log.warning("fuzzy extraction stopped at %d cells", max_cells)
                            return _resolve_candidates(candidates, contested)
                        context = (
                            sheet_tokens | headers.get(i, frozenset()) | row_label_tokens
                        )
                        if not context:
                            continue
                        matches = {
                            name
                            for t in context
                            for name in anchor_index.get(t, ())
                            if var_tokens[name] <= context
                        }
                        if not matches:
                            continue
                        if len(matches) > 1:
                            contested.update(matches)  # cell can't disambiguate
                        else:
                            (name,) = tuple(matches)
                            candidates.setdefault(name, set()).add(float(c))
    return _resolve_candidates(candidates, contested)


def _resolve_candidates(
    candidates: dict[str, set[float]], contested: set[str]
) -> dict[str, float]:
    resolved = {
        name: next(iter(vals))
        for name, vals in candidates.items()
        if len(vals) == 1 and name not in contested
    }
    dropped = len(set(candidates) | contested) - len(resolved)
    if dropped:
        log.info("fuzzy extraction dropped %d ambiguous/contested matches", dropped)
    return resolved


def find_reported_objective(excel_paths: list[Path]) -> float | None:
    """Best-effort: look for a row whose label mentions 'objective' / 'total
    cost' / 'total profit' (or Japanese equivalents) and grab the first numeric
    cell."""
    keywords = (
        "objective", "obj value", "total cost", "total profit",
        "目的関数", "目的関数値", "総費用", "総コスト", "総利益",
    )
    for path in excel_paths:
        with open_workbook(path) as wb:
            if wb is None:
                continue
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    labels = [c.lower() for c in row if isinstance(c, str)]
                    if not any(k in lab for lab in labels for k in keywords):
                        continue
                    nums = _iter_numeric(row)
                    if nums:
                        # The value sits to the right of the label (and any
                        # year/index columns), so take the last numeric, not the
                        # first — `総費用 | 2024 | 1500000` must return 1500000.
                        return nums[-1]
    return None
