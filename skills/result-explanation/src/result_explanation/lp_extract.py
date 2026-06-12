"""LP constraint/variable extractor: render ONLY the needed constraints as
human-readable text, capped, so the summarizer can quote the actual math
without ever reading the .lp file (mirrors iis-summarization's reduced .ilp)."""

from __future__ import annotations

import gurobipy as gp

MAX_TERMS = 8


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


def variable_declaration(model: gp.Model, name: str) -> str:
    """'0 <= make_A <= 50 (continuous, obj coeff 3)'."""
    var = model.getVarByName(name)
    if var is None:
        return name
    lb = "-inf" if var.LB <= -gp.GRB.INFINITY else _fmt_coeff(var.LB)
    ub = "+inf" if var.UB >= gp.GRB.INFINITY else _fmt_coeff(var.UB)
    vtype = {"C": "continuous", "B": "binary", "I": "integer"}.get(var.VType, var.VType)
    return f"{lb} <= {name} <= {ub} ({vtype}, obj coeff {_fmt_coeff(var.Obj)})"
