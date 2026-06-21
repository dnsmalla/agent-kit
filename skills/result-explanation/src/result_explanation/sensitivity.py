"""Optional re-solve to obtain duals (shadow prices) and reduced costs.

Only runs when the user passes --resolve, or when no readable solution exists
in the provided files. For MIPs, duals come from the fixed model (integers
fixed at their solution values) — the standard Gurobi recipe.
"""

from __future__ import annotations

import logging

import gurobipy as gp

log = logging.getLogger(__name__)


def solve_and_extract(model: gp.Model, time_limit: float = 300.0) -> dict:
    m = model.copy()
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = time_limit
    m.optimize()
    if m.Status not in (gp.GRB.OPTIMAL, gp.GRB.TIME_LIMIT) or m.SolCount == 0:
        return {"status": _status_name(m.Status), "values": {}, "duals": {},
                "reduced_costs": {}, "objective": None}

    values = {v.VarName: v.X for v in m.getVars()}
    objective = m.ObjVal

    dual_source: gp.Model | None = m
    if m.IsMIP:
        try:
            dual_source = m.fixed()
            dual_source.Params.OutputFlag = 0
            dual_source.optimize()
        except gp.GurobiError as exc:
            log.warning("fixed-model solve failed (%s); no duals", exc)
            dual_source = None

    duals: dict[str, float] = {}
    reduced_costs: dict[str, float] = {}
    rhs_ranges: dict[str, tuple[float, float]] = {}
    obj_ranges: dict[str, tuple[float, float]] = {}
    if dual_source is not None and dual_source.Status == gp.GRB.OPTIMAL:
        try:
            duals = {c.ConstrName: c.Pi for c in dual_source.getConstrs()}
            reduced_costs = {v.VarName: v.RC for v in dual_source.getVars()}
        except (gp.GurobiError, AttributeError) as exc:
            log.warning("dual extraction failed: %s", exc)
        # RHS / objective sensitivity ranges. The shadow price is only the
        # valid derivative while the RHS stays within [SARHSLow, SARHSUp]; the
        # optimal basis is unchanged while an objective coeff stays within
        # [SAObjLow, SAObjUp]. Available only for the continuous (fixed) model.
        rhs_ranges = _safe_ranges(
            dual_source, "constrs", "SARHSLow", "SARHSUp"
        )
        obj_ranges = _safe_ranges(dual_source, "vars", "SAObjLow", "SAObjUp")

    return {
        "status": _status_name(m.Status),
        "values": values,
        "objective": objective,
        "duals": duals,
        "reduced_costs": reduced_costs,
        "rhs_ranges": rhs_ranges,
        "obj_ranges": obj_ranges,
    }


def _safe_ranges(
    model: gp.Model, kind: str, low_attr: str, up_attr: str
) -> dict[str, tuple[float, float]]:
    """Extract a [low, up] sensitivity range per constraint/variable.

    Returns an empty dict (never raises) if the attributes are unavailable —
    e.g. the model was not solved with a simplex basis. ``kind`` is
    ``"constrs"`` or ``"vars"``."""
    out: dict[str, tuple[float, float]] = {}
    name_attr = "ConstrName" if kind == "constrs" else "VarName"
    try:
        items = model.getConstrs() if kind == "constrs" else model.getVars()
        for it in items:
            name = getattr(it, name_attr)
            out[name] = (getattr(it, low_attr), getattr(it, up_attr))
    except (gp.GurobiError, AttributeError) as exc:
        log.info("%s/%s ranges unavailable: %s", low_attr, up_attr, exc)
        return {}
    return out


def _status_name(status: int) -> str:
    names = {
        gp.GRB.OPTIMAL: "OPTIMAL",
        gp.GRB.INFEASIBLE: "INFEASIBLE",
        gp.GRB.UNBOUNDED: "UNBOUNDED",
        gp.GRB.TIME_LIMIT: "TIME_LIMIT",
        gp.GRB.INF_OR_UNBD: "INF_OR_UNBD",
    }
    return names.get(status, f"STATUS_{status}")
