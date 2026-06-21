"""LP constraint/variable extractor: render ONLY the needed constraints as
human-readable text, capped, so the summarizer can quote the actual math
without ever reading the .lp file (mirrors iis-summarization's reduced .ilp)."""

from __future__ import annotations

import re
from typing import TypedDict

import gurobipy as gp

MAX_TERMS = 8

# 変数名末尾の添字タプル `(0_47)` / `(1, 2)` を取り出す
_INDEX_RE = re.compile(r"\(([^)]*)\)\s*$")
_INT_RE = re.compile(r"-?\d+")


class IndexPosition(TypedDict):
    """添字タプルの 1 位置（左から position 番目）で観測した整数の範囲。"""

    position: int
    min: int
    max: int


class IndexRanges(TypedDict, total=False):
    """``index_ranges`` の返り値。添字を持つ変数が無ければ全キー欠落（空 dict）。"""

    positions: list[IndexPosition]
    global_min_index: int
    has_negative_index: bool


def _fmt_coeff(c: float) -> str:
    if c == int(c):
        c = int(c)
    return f"{c:g}"


def constraint_expression(model: gp.Model, name: str, max_terms: int = MAX_TERMS) -> str:
    """'machine_hours: make_A + 0.5 make_B <= 80' (long rows elided)."""
    constr = model.getConstrByName(name)
    if constr is None:
        return name
    row = model.getRow(constr)
    parts: list[str] = []
    n = row.size()
    for i in range(min(n, max_terms)):
        coeff = row.getCoeff(i)
        var = row.getVar(i).VarName
        sign = "- " if coeff < 0 else ("+ " if parts else "")
        mag = abs(coeff)
        term = var if mag == 1 else f"{_fmt_coeff(mag)} {var}"
        parts.append(f"{sign}{term}")
    if n > max_terms:
        parts.append(f"+ … ({n - max_terms} more terms)")
    sense = {"<": "<=", ">": ">=", "=": "="}[constr.Sense]
    rhs = _fmt_coeff(constr.RHS)
    return f"{' '.join(parts)} {sense} {rhs}"


def index_ranges(model: gp.Model) -> IndexRanges:
    """変数名末尾の添字タプルを走査し、添字位置ごとに観測した整数の [min, max] を返す。

    本プロジェクトのモデルは ``v_p_hp(0_47)`` のようにコマ（時間ステップ）等の
    添字を変数名に持つ。ある添字（コマやフラグ）の起点が 0 なのか負なのかを事実
    として示すことで、t-1 や「前コマ」の境界挙動を語るときに、存在しない「コマ -1」
    変数を勝手に仮定してしまうのを防ぐ。``global_min_index`` が実際の起点であり、
    `-1` 始まりか否かはこの値を見て判断する（`has_negative_index` は単なる早見）。

    添字タプルは ``_`` / ``,`` で分割する。これは添字部が整数のみという前提に依る。
    `(hp_0_47)` のように添字部に文字を含む変数があると位置番号がずれ得るが、整数
    以外は ``_INT_RE`` で除外されるため誤検出ではなく位置のずれに留まる。

    Returns:
        ``IndexRanges`` — ``positions`` / ``global_min_index`` /
        ``has_negative_index`` を持つ dict。添字を持つ変数が無ければ空 dict。
    """
    pos_min: dict[int, int] = {}
    pos_max: dict[int, int] = {}
    for var in model.getVars():
        match = _INDEX_RE.search(var.VarName)
        if match is None:
            continue
        for pos, part in enumerate(re.split(r"[_,]", match.group(1))):
            part = part.strip()
            if not _INT_RE.fullmatch(part):
                continue
            val = int(part)
            if pos not in pos_min or val < pos_min[pos]:
                pos_min[pos] = val
            if pos not in pos_max or val > pos_max[pos]:
                pos_max[pos] = val
    if not pos_min:
        return {}
    positions: list[IndexPosition] = [
        {"position": pos, "min": pos_min[pos], "max": pos_max[pos]} for pos in sorted(pos_min)
    ]
    global_min = min(pos_min.values())
    return {
        "positions": positions,
        "global_min_index": global_min,
        "has_negative_index": global_min < 0,
    }


def variable_declaration(model: gp.Model, name: str) -> str:
    """'0 <= make_A <= 50 (continuous, obj coeff 3)'."""
    var = model.getVarByName(name)
    if var is None:
        return name
    lb = "-inf" if var.LB <= -gp.GRB.INFINITY else _fmt_coeff(var.LB)
    ub = "+inf" if var.UB >= gp.GRB.INFINITY else _fmt_coeff(var.UB)
    vtype = {"C": "continuous", "B": "binary", "I": "integer"}.get(var.VType, var.VType)
    return f"{lb} <= {name} <= {ub} ({vtype}, obj coeff {_fmt_coeff(var.Obj)})"
