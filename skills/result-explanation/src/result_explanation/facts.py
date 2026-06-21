"""Assemble the compact facts.json — the ONLY artifact the summarizer
subagent reads. Everything here is size-capped: the goal is a few KB of
high-signal facts, never a dump of the model."""

from __future__ import annotations

import fnmatch

from . import provenance


def select_drivers(
    contributors: list[dict],
    var_status: dict[str, dict],
    focus_patterns: list[str],
    top_k: int,
) -> list[str]:
    """Focus-matched variables first, then top objective contributors."""
    ordered: list[str] = []
    if focus_patterns:
        for name in var_status:
            if any(
                fnmatch.fnmatch(name, pat) or pat in name
                for pat in focus_patterns
            ):
                ordered.append(name)
    for row in contributors:
        if row["name"] not in ordered:
            ordered.append(row["name"])
    return ordered[:top_k]


def build_facts(
    *,
    meta: dict,
    consistency: dict,
    objective: dict,
    drivers: list[str],
    var_status: dict[str, dict],
    constr_analysis: dict,
    duals: dict[str, float],
    reduced_costs: dict[str, float],
    value_index: dict,
    obj_sense: str = "minimize",
    rhs_ranges: dict[str, tuple[float, float]] | None = None,
    obj_ranges: dict[str, tuple[float, float]] | None = None,
    constr_expr_fn=None,
    var_decl_fn=None,
    max_binding_per_var: int = 5,
    max_other_binding: int = 15,
) -> dict:
    rhs_ranges = rhs_ranges or {}
    obj_ranges = obj_ranges or {}
    binding_by_name = {e["name"]: e for e in constr_analysis["binding"]}
    var_to_binding: dict[str, list[str]] = {}
    for entry in constr_analysis["binding"]:
        for var_name in entry["vars"]:
            var_to_binding.setdefault(var_name, []).append(entry["name"])

    def constr_fact(name: str) -> dict:
        entry = binding_by_name[name]
        fact = {
            "constraint": name,
            "sense": entry["sense"],
            "rhs": entry["rhs"],
            "n_vars": entry["n_vars"],
            "other_vars": entry["vars"][:5],
            "rhs_source": provenance.trace(entry["rhs"], value_index),
        }
        if constr_expr_fn is not None:
            fact["expression"] = constr_expr_fn(name)
        if name in duals and duals[name]:
            pi = duals[name]
            fact["shadow_price"] = pi
            # Gurobi's Pi is d(objective)/d(RHS) in the model's own sense.
            # Raising the RHS improves the objective when that derivative points
            # the optimization's way: negative for minimize, positive for
            # maximize. Precomputed so the narrator never guesses the sign.
            fact["raising_rhs_improves_objective"] = (
                pi < 0 if obj_sense == "minimize" else pi > 0
            )
            # The shadow price is only the valid derivative while the RHS stays
            # within this range; outside it the basis changes and Pi no longer
            # holds. Lets the narrator bound "raise this limit" levers.
            if name in rhs_ranges:
                lo, hi = rhs_ranges[name]
                fact["rhs_valid_range"] = [lo, hi]
        return fact

    driver_facts = []
    used_constrs: set[str] = set()
    for name in drivers:
        status = var_status.get(name)
        if status is None:
            continue
        constrs = var_to_binding.get(name, [])[:max_binding_per_var]
        used_constrs.update(constrs)
        fact = {
            "variable": name,
            "value": status["value"],
            "at": status["at"],
            "lb": status["lb"],
            "ub": status["ub"],
            "obj_coeff": status["obj_coeff"],
            "contribution": status["obj_coeff"] * status["value"],
            "binding_constraints": [constr_fact(c) for c in constrs],
        }
        if var_decl_fn is not None:
            fact["declaration"] = var_decl_fn(name)
        # Objective-coefficient sensitivity range [SAObjLow, SAObjUp]: how far
        # this variable's objective coefficient could move before the optimal
        # basis changes (only for continuous vars; meaningless for int/binary).
        if name in obj_ranges and status.get("vtype", "C") == "C":
            lo, hi = obj_ranges[name]
            fact["obj_coeff_range"] = [lo, hi]
        if status["at"] != "interior":
            bound = status["lb"] if status["at"] == "lower_bound" else status["ub"]
            if bound is not None:
                fact["bound_source"] = provenance.trace(bound, value_index)
        # Reduced cost is only meaningful for CONTINUOUS variables. Gurobi
        # explicitly warns that the RC of an integer/binary variable in the
        # fixed model is meaningless, so we never surface it for those.
        if (
            name in reduced_costs
            and reduced_costs[name]
            and status.get("vtype", "C") == "C"
        ):
            fact["reduced_cost"] = reduced_costs[name]
        driver_facts.append(fact)

    # Other binding constraints not already attached to a driver, ranked by
    # |shadow price| when available.
    others = [
        e for e in constr_analysis["binding"] if e["name"] not in used_constrs
    ]
    others.sort(key=lambda e: -abs(duals.get(e["name"], 0.0)))
    other_binding = [constr_fact(e["name"]) for e in others[:max_other_binding]]

    return {
        "meta": meta,
        "consistency": consistency,
        "objective_breakdown": objective,
        "drivers": driver_facts,
        "other_binding_constraints": other_binding,
        "binding_summary": {
            "n_binding": len(constr_analysis["binding"]),
            "n_slack": constr_analysis["n_slack"],
            "n_violated": len(constr_analysis["violated"]),
            "n_not_evaluable": constr_analysis["n_unknown"],
        },
        "violated_constraints": constr_analysis["violated"][:10],
    }
