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

    dual_source = m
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
    if dual_source is not None and dual_source.Status == gp.GRB.OPTIMAL:
        try:
            duals = {c.ConstrName: c.Pi for c in dual_source.getConstrs()}
            reduced_costs = {v.VarName: v.RC for v in dual_source.getVars()}
        except (gp.GurobiError, AttributeError) as exc:
            log.warning("dual extraction failed: %s", exc)

    return {
        "status": _status_name(m.Status),
        "values": values,
        "objective": objective,
        "duals": duals,
        "reduced_costs": reduced_costs,
    }


def _status_name(status: int) -> str:
    names = {
        gp.GRB.OPTIMAL: "OPTIMAL",
        gp.GRB.INFEASIBLE: "INFEASIBLE",
        gp.GRB.UNBOUNDED: "UNBOUNDED",
        gp.GRB.TIME_LIMIT: "TIME_LIMIT",
        gp.GRB.INF_OR_UNBD: "INF_OR_UNBD",
    }
    return names.get(status, f"STATUS_{status}")
