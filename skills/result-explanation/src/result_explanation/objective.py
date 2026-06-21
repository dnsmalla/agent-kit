"""Objective breakdown: which variable families drive the objective value."""

from __future__ import annotations

import re

import gurobipy as gp

_INDEX_SPLIT_RE = re.compile(r"[\[\(]")
_DIGIT_RE = re.compile(r"\d+")


def family_of(name: str) -> str:
    """Collapse a variable name to its family template:
    prod[p1,t3] -> prod ; ship_w2_d14 -> ship_w#_d#"""
    base = _INDEX_SPLIT_RE.split(name)[0]
    return _DIGIT_RE.sub("#", base)


def breakdown(model: gp.Model, values: dict[str, float], top: int = 15) -> dict:
    families: dict[str, dict] = {}
    computed = model.ObjCon
    n_missing = 0
    for var in model.getVars():
        if var.Obj == 0.0:
            continue
        x = values.get(var.VarName)
        if x is None:
            n_missing += 1
            continue
        contrib = var.Obj * x
        computed += contrib
        fam = families.setdefault(
            family_of(var.VarName),
            {"family": family_of(var.VarName), "total": 0.0, "n_vars": 0,
             "example_var": var.VarName, "example_value": x},
        )
        fam["total"] += contrib
        fam["n_vars"] += 1
        if abs(contrib) > abs(fam.get("_max", 0.0)):
            fam["_max"] = contrib
            fam["example_var"] = var.VarName
            fam["example_value"] = x
    ranked = sorted(families.values(), key=lambda f: -abs(f["total"]))
    for fam in ranked:
        fam.pop("_max", None)
    return {
        "computed_objective": computed,
        "n_obj_vars_missing_value": n_missing,
        "families": ranked[:top],
        "n_families_total": len(ranked),
    }


def top_contributors(
    model: gp.Model, values: dict[str, float], top: int = 20
) -> list[dict]:
    """Individual variables ranked by |objective contribution|."""
    rows: list[dict] = []
    for var in model.getVars():
        x = values.get(var.VarName)
        if x is None or var.Obj == 0.0:
            continue
        rows.append(
            {"name": var.VarName, "value": x, "obj_coeff": var.Obj,
             "contribution": var.Obj * x}
        )
    rows.sort(key=lambda r: -abs(float(r["contribution"])))
    return rows[:top]
