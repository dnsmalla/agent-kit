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

# Two tolerances, deliberately different (Gurobi's FeasibilityTol is 1e-6 ABSOLUTE
# on the constraint violation):
#   BIND  — tight, for the binding/slack boundary (matches solver feasibility);
#   VIOL  — loose & rounding-aware, so a value rounded to 2-4 decimals in an
#           output Excel is NOT flagged as "violating" the exact model. Flagging
#           a valid result as violated is the worst error this tool can make.
_BIND_ABS, _BIND_REL = 1e-6, 1e-6
_VIOL_ABS, _VIOL_REL = 1e-4, 1e-3
# Gurobi range constraints add an auxiliary variable named "Rg<constr>".
_RANGE_PREFIX = "Rg"


def _bind_tol(rhs: float) -> float:
    return max(_BIND_ABS, _BIND_REL * abs(rhs))


def _viol_tol(rhs: float) -> float:
    return max(_VIOL_ABS, _VIOL_REL * abs(rhs))


def _bound_tol(bound: float) -> float:
    # Rounding-aware: absorbs 2-4 decimal rounding in reported values.
    return max(_VIOL_ABS, 1e-4 * abs(bound))


def analyze_constraints(
    model: gp.Model, values: dict[str, float]
) -> dict:
    """Classify every evaluable constraint as binding / slack / violated.

    Ranged constraints (lo <= expr <= hi) are evaluated against BOTH edges: the
    solver stores them as ``expr + Rg = hi`` with the range variable Rg in
    [0, hi-lo], so the real activity must lie in [lo, hi]. The Rg auxiliary
    never has a reported value, so it is excluded from evaluability."""
    binding: list[dict] = []
    violated: list[dict] = []
    n_slack = 0
    n_unknown = 0
    for constr in model.getConstrs():
        row = model.getRow(constr)
        activity = 0.0
        names: list[str] = []
        evaluable = True
        range_ub: float | None = None
        # A range constraint is stored as an EQUALITY with one auxiliary variable
        # named EXACTLY "Rg<ConstrName>". Match that exact identity — never a bare
        # "Rg" prefix, which would mis-classify a user variable like "Rgn".
        aux_name = _RANGE_PREFIX + constr.ConstrName if constr.Sense == "=" else None
        for i in range(row.size()):
            var = row.getVar(i)
            name = var.VarName
            if aux_name is not None and name == aux_name:
                # Auxiliary range variable: records the band width, not a value.
                range_ub = var.UB if var.UB < gp.GRB.INFINITY else None
                continue
            x = values.get(name)
            if x is None:
                evaluable = False
                break
            activity += row.getCoeff(i) * x
            names.append(name)
        if not evaluable:
            n_unknown += 1
            continue
        rhs = constr.RHS
        sense = constr.Sense
        n_real_vars = len(names)

        if range_ub is not None:
            # Ranged: hi = RHS, lo = hi - width. Slack = distance into the band;
            # negative magnitude = how far outside [lo, hi].
            hi = rhs
            lo = rhs - range_ub
            if activity > hi:
                slack = hi - activity
            elif activity < lo:
                slack = activity - lo
            else:
                slack = min(hi - activity, activity - lo)
            disp_sense, disp_rhs = "in[lo,hi]", hi
            tol_ref = max(abs(hi), abs(lo))
        else:
            if sense == "<":
                slack = rhs - activity
            elif sense == ">":
                slack = activity - rhs
            else:  # '='
                slack = -abs(activity - rhs)
            disp_sense = {"<": "<=", ">": ">=", "=": "="}[sense]
            disp_rhs = rhs
            tol_ref = rhs

        entry = {
            "name": constr.ConstrName,
            "sense": disp_sense,
            "rhs": disp_rhs,
            "activity": activity,
            "slack": slack,
            "n_vars": n_real_vars,
            "vars": names[:8],
        }
        if slack < -_viol_tol(tol_ref):
            violated.append(entry)
        elif slack <= _bind_tol(tol_ref):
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
        # Rounding-aware "at bound": an Excel value of 499.97 against ub=500
        # must still read as "at its upper bound" (a tight 1e-6 tol would not).
        at_lb = var.LB > -gp.GRB.INFINITY and abs(x - var.LB) <= _bound_tol(var.LB)
        at_ub = var.UB < gp.GRB.INFINITY and abs(x - var.UB) <= _bound_tol(var.UB)
        status[var.VarName] = {
            "value": x,
            "lb": None if var.LB <= -gp.GRB.INFINITY else var.LB,
            "ub": None if var.UB >= gp.GRB.INFINITY else var.UB,
            "at": "lower_bound" if at_lb else ("upper_bound" if at_ub else "interior"),
            "obj_coeff": var.Obj,
            # 'C' continuous / 'B' binary / 'I' integer / 'S' semi-cont / 'N' semi-int.
            # Reduced cost is only meaningful for continuous variables (Gurobi's
            # own warning: RC of an integer/binary var in the fixed model is not).
            "vtype": var.VType,
        }
    return status


def binding_constraints_by_var(binding: list[dict]) -> dict[str, list[str]]:
    """Index: variable name -> names of binding constraints it appears in."""
    index: dict[str, list[str]] = {}
    for entry in binding:
        for name in entry["vars"]:
            index.setdefault(name, []).append(entry["name"])
    return index
