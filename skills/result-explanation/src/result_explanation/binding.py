"""Algebraic binding analysis: plug the reported solution into the LP.

No solve needed — for every linear constraint whose variables are all known,
compute activity and slack. Binding constraints (zero slack) are what "pins"
the solution; violated constraints mean the output files do NOT satisfy the
model (a consistency finding in its own right).
"""

from __future__ import annotations

import logging

import gurobipy as gp

log = logging.getLogger(__name__)

REL_TOL = 1e-6


def _tol(rhs: float) -> float:
    return REL_TOL * max(1.0, abs(rhs))


def analyze_constraints(
    model: gp.Model, values: dict[str, float]
) -> dict:
    """Classify every evaluable constraint as binding / slack / violated."""
    binding: list[dict] = []
    violated: list[dict] = []
    n_slack = 0
    n_unknown = 0
    for constr in model.getConstrs():
        row = model.getRow(constr)
        activity = 0.0
        names: list[str] = []
        evaluable = True
        for i in range(row.size()):
            var = row.getVar(i)
            x = values.get(var.VarName)
            if x is None:
                evaluable = False
                break
            activity += row.getCoeff(i) * x
            names.append(var.VarName)
        if not evaluable:
            n_unknown += 1
            continue
        rhs = constr.RHS
        sense = constr.Sense
        if sense == "<":
            slack = rhs - activity
        elif sense == ">":
            slack = activity - rhs
        else:  # '='
            slack = -abs(activity - rhs)
        entry = {
            "name": constr.ConstrName,
            "sense": {"<": "<=", ">": ">=", "=": "="}[sense],
            "rhs": rhs,
            "activity": activity,
            "slack": slack,
            "n_vars": row.size(),
            "vars": names[:8],
        }
        if slack < -_tol(rhs):
            violated.append(entry)
        elif slack <= _tol(rhs):
            binding.append(entry)
        else:
            n_slack += 1
    return {
        "binding": binding,
        "violated": violated,
        "n_slack": n_slack,
        "n_unknown": n_unknown,
    }


def variable_status(model: gp.Model, values: dict[str, float]) -> dict[str, dict]:
    """For each known variable: is it stuck at a bound?"""
    status: dict[str, dict] = {}
    for var in model.getVars():
        x = values.get(var.VarName)
        if x is None:
            continue
        at_lb = var.LB > -gp.GRB.INFINITY and abs(x - var.LB) <= _tol(var.LB)
        at_ub = var.UB < gp.GRB.INFINITY and abs(x - var.UB) <= _tol(var.UB)
        status[var.VarName] = {
            "value": x,
            "lb": None if var.LB <= -gp.GRB.INFINITY else var.LB,
            "ub": None if var.UB >= gp.GRB.INFINITY else var.UB,
            "at": "lower_bound" if at_lb else ("upper_bound" if at_ub else "interior"),
            "obj_coeff": var.Obj,
        }
    return status


def binding_constraints_by_var(binding: list[dict]) -> dict[str, list[str]]:
    """Index: variable name -> names of binding constraints it appears in."""
    index: dict[str, list[str]] = {}
    for entry in binding:
        for name in entry["vars"]:
            index.setdefault(name, []).append(entry["name"])
    return index
