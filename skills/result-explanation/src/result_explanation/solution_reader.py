"""Acquire the reported solution from existing files (.sol or output Excel).

Priority order (the engine never solves unless asked or nothing is readable):
1. Gurobi ``.sol`` file — exact variable names and values.
2. Output Excel, exact long-format — any row containing a cell whose string
   exactly equals an LP variable name; the first numeric cell in that row is
   taken as its value.
3. Output Excel, fuzzy pivoted-format — variable names are tokenized
   (``prod[p1,t3]`` -> {prod, p1, t3}) and matched against each numeric
   cell's context (sheet name + column header + row label tokens).
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from openpyxl import load_workbook

log = logging.getLogger(__name__)

_TOKEN_RE = re.compile(r"[^0-9a-z]+")


def tokenize(text: str) -> frozenset[str]:
    return frozenset(t for t in _TOKEN_RE.split(str(text).lower()) if t)


def parse_sol_file(path: str | Path) -> tuple[dict[str, float], float | None]:
    """Parse a Gurobi .sol file -> (values, objective or None)."""
    values: dict[str, float] = {}
    objective: float | None = None
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = re.search(r"Objective value\s*=\s*([-+0-9.eE]+)", line)
            if m:
                objective = float(m.group(1))
            continue
        parts = line.split()
        if len(parts) >= 2:
            try:
                values[parts[0]] = float(parts[1])
            except ValueError:
                continue
    return values, objective


def _iter_numeric(row: tuple) -> list[float]:
    return [
        float(c)
        for c in row
        if isinstance(c, (int, float)) and not isinstance(c, bool)
    ]


def extract_exact(
    excel_paths: list[Path], var_names: set[str]
) -> tuple[dict[str, float], list[str]]:
    """Long-format extraction: a row mentions exactly one variable name and
    at least one number."""
    found: dict[str, float] = {}
    conflicts: list[str] = []
    for path in excel_paths:
        wb = load_workbook(path, read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    hits = [
                        c.strip()
                        for c in row
                        if isinstance(c, str) and c.strip() in var_names
                    ]
                    if len(hits) != 1:
                        continue
                    nums = _iter_numeric(row)
                    if not nums:
                        continue
                    name = hits[0]
                    if name in found and abs(found[name] - nums[0]) > 1e-9:
                        conflicts.append(name)
                    found[name] = nums[0]
        finally:
            wb.close()
    return found, sorted(set(conflicts))


def extract_fuzzy(
    excel_paths: list[Path],
    var_names: set[str],
    max_cells: int = 200_000,
) -> dict[str, float]:
    """Pivoted-format extraction: a numeric cell is matched to a variable when
    the variable's name tokens are all present in the cell's context
    (sheet name, column header, row label). Ambiguous matches are dropped."""
    var_tokens = {name: tokenize(name) for name in var_names}
    # candidate[name] -> set of distinct values seen
    candidates: dict[str, set[float]] = {}
    cells_seen = 0
    for path in excel_paths:
        wb = load_workbook(path, read_only=True, data_only=True)
        try:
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
                        if not isinstance(c, (int, float)) or isinstance(c, bool):
                            continue
                        cells_seen += 1
                        if cells_seen > max_cells:
                            log.warning(
                                "fuzzy extraction stopped at %d cells", max_cells
                            )
                            return _resolve_candidates(candidates)
                        context = (
                            sheet_tokens
                            | headers.get(i, frozenset())
                            | row_label_tokens
                        )
                        if not context:
                            continue
                        for name, toks in var_tokens.items():
                            if toks and toks <= context:
                                candidates.setdefault(name, set()).add(float(c))
        finally:
            wb.close()
    return _resolve_candidates(candidates)


def _resolve_candidates(candidates: dict[str, set[float]]) -> dict[str, float]:
    resolved = {
        name: next(iter(vals))
        for name, vals in candidates.items()
        if len(vals) == 1
    }
    dropped = len(candidates) - len(resolved)
    if dropped:
        log.info("fuzzy extraction dropped %d ambiguous matches", dropped)
    return resolved


def find_reported_objective(excel_paths: list[Path]) -> float | None:
    """Best-effort: look for a row whose label mentions 'objective' / 'total
    cost' / 'total profit' and grab the first numeric cell."""
    keywords = ("objective", "obj value", "total cost", "total profit")
    for path in excel_paths:
        wb = load_workbook(path, read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    labels = [c.lower() for c in row if isinstance(c, str)]
                    if not any(k in lab for lab in labels for k in keywords):
                        continue
                    nums = _iter_numeric(row)
                    if nums:
                        return nums[0]
        finally:
            wb.close()
    return None
