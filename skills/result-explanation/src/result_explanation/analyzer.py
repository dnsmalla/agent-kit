"""Pipeline orchestrator.

1. Load the .lp/.mps model (no solve).
2. Acquire the reported solution: .sol file > exact Excel match > fuzzy Excel
   match > (fallback or --resolve) solve with Gurobi.
3. Algebraic binding analysis + consistency check.
4. Objective breakdown by variable family.
5. Provenance: trace binding RHS / active bounds to input Excel cells.
6. Emit facts.json (compact, for the summarizer subagent) + Markdown report.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from . import (
    binding,
    excel_overview,
    lp_extract,
    model_loader,
    objective,
    provenance,
    report_generator,
    sensitivity,
    solution_reader,
)
from . import (
    facts as facts_mod,
)

log = logging.getLogger(__name__)


@dataclass
class AnalysisOptions:
    input_excels: list[Path] = field(default_factory=list)
    output_excels: list[Path] = field(default_factory=list)
    sol_file: Path | None = None
    focus: list[str] = field(default_factory=list)
    resolve: bool = False
    top_k: int = 12
    time_limit: float = 300.0
    output_dir: Path | None = None
    min_coverage_pct: float = 30.0
    language: str = "en"
    """Resolved report language (``"en"`` / ``"ja"``). Set once on the CLI
    (explicit ``--lang`` ▸ OS locale ▸ English) and threaded into
    ``meta['language']`` so the report and the summarizer agree."""


def run_analysis(lp_file: str | Path, options: AnalysisOptions) -> Path:
    lp_path = Path(lp_file)
    model = model_loader.load_model(lp_path)
    meta = model_loader.model_summary(model)
    # Exclude Gurobi's range auxiliary variables — named EXACTLY "Rg<ConstrName>"
    # on equality constraints. They never appear in a .sol / output Excel, so
    # counting them understates coverage. Match exact names (not a "Rg" prefix,
    # which would wrongly drop user variables like "Rgn").
    range_aux = {"Rg" + c.ConstrName for c in model.getConstrs() if c.Sense == "="}
    var_names = {v.VarName for v in model.getVars() if v.VarName not in range_aux}

    values: dict[str, float] = {}
    reported_objective: float | None = None
    source_parts: list[str] = []

    if options.sol_file:
        values, reported_objective = solution_reader.parse_sol_file(options.sol_file)
        values = {k: v for k, v in values.items() if k in var_names}
        source_parts.append(f".sol file ({len(values)} vars)")

    if options.output_excels:
        exact, conflicts = solution_reader.extract_exact(options.output_excels, var_names)
        if conflicts:
            log.warning("conflicting values in output Excel for: %s", conflicts[:5])
        for name, val in exact.items():
            values.setdefault(name, val)
        if exact:
            source_parts.append(f"output Excel exact match ({len(exact)} vars)")
        if len(values) < len(var_names):
            fuzzy = solution_reader.extract_fuzzy(options.output_excels, var_names - set(values))
            for name, val in fuzzy.items():
                values.setdefault(name, val)
            if fuzzy:
                source_parts.append(f"output Excel fuzzy match ({len(fuzzy)} vars)")
        if reported_objective is None:
            reported_objective = solution_reader.find_reported_objective(options.output_excels)

    coverage = 100.0 * len(values) / max(1, len(var_names))
    solve_info: dict = {}
    duals: dict[str, float] = {}
    reduced_costs: dict[str, float] = {}
    rhs_ranges: dict[str, tuple[float, float]] = {}
    obj_ranges: dict[str, tuple[float, float]] = {}
    optimality_gap: float | None = None
    # Whether the duals/reduced costs describe the SOLUTION BEING EXPLAINED.
    # They always describe Gurobi's optimum; that only coincides with the
    # reported solution when the reported solution is itself (near-)optimal.
    duals_describe_reported: bool | None = None

    need_solve = options.resolve or coverage < options.min_coverage_pct
    if need_solve:
        reason = (
            "--resolve"
            if options.resolve
            else (
                f"coverage {coverage:.0f}% below {options.min_coverage_pct:.0f}% — "
                "no usable solution in provided files"
            )
        )
        log.info("solving model (%s)", reason)
        solve_info = sensitivity.solve_and_extract(model, options.time_limit)
        duals = solve_info.get("duals", {})
        reduced_costs = solve_info.get("reduced_costs", {})
        rhs_ranges = solve_info.get("rhs_ranges", {})
        obj_ranges = solve_info.get("obj_ranges", {})
        solved_obj = solve_info.get("objective")
        if solve_info.get("values"):
            if values:
                # Keep reported values as THE solution being explained, but
                # measure how far they are from Gurobi's optimum. The shadow
                # prices come from that optimum, so they only apply to the
                # reported solution when the gap is ~0.
                if reported_objective is not None and solved_obj is not None:
                    gap = reported_objective - solved_obj
                    optimality_gap = gap
                    tol = 1e-6 * max(1.0, abs(solved_obj))
                    duals_describe_reported = abs(gap) <= tol
            else:
                # No reported solution — we are explaining Gurobi's own optimum,
                # so the duals describe it exactly.
                values = solve_info["values"]
                reported_objective = solved_obj
                duals_describe_reported = True
            source_parts.append(f"Gurobi re-solve [{solve_info.get('status')}] ({reason})")
        coverage = 100.0 * len(values) / max(1, len(var_names))

    if not values:
        raise RuntimeError(
            "No solution values could be read from the provided files and the "
            "solve fallback produced none. Provide a .sol file, an output "
            "Excel containing variable names, or check the model."
        )

    constr_analysis = binding.analyze_constraints(model, values)
    var_status = binding.variable_status(model, values)
    obj_breakdown = objective.breakdown(model, values)
    contributors = objective.top_contributors(model, values, top=options.top_k * 2)

    value_index = provenance.build_value_index(options.input_excels) if options.input_excels else {}

    computed_obj = obj_breakdown["computed_objective"]
    objective_mismatch = reported_objective is not None and abs(
        reported_objective - computed_obj
    ) > 1e-6 * max(1.0, abs(computed_obj))

    confidence = _analysis_confidence(
        coverage, constr_analysis, meta["n_linear_constrs"], " + ".join(source_parts)
    )
    meta.update({
        "lp_file": str(lp_path),
        "input_excels": [str(p) for p in options.input_excels],
        "output_excels": [str(p) for p in options.output_excels],
        "solution_source": " + ".join(source_parts) or "none",
        "n_values": len(values),
        "coverage_pct": coverage,
        "analysis_confidence": confidence,
        "duals_available": bool(duals),
        "duals_describe_reported": duals_describe_reported,
        "index_ranges": lp_extract.index_ranges(model),
        "language": options.language,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "input_workbooks": excel_overview.workbook_overview(options.input_excels),
        "output_workbooks": excel_overview.workbook_overview(options.output_excels),
    })
    # The raw gap's sign is sense-dependent; expose a direction-labelled view so
    # the narrator never has to guess whether the reported solution is better/worse.
    gap_direction: str | None = None
    gap_magnitude: float | None = None
    if optimality_gap is not None:
        gap_magnitude = abs(optimality_gap)
        if gap_magnitude <= 1e-9 * max(1.0, abs(computed_obj)):
            gap_direction = "optimal"
        else:
            # minimize: reported > optimum ⇒ worse; maximize: reported < optimum ⇒ worse.
            worse = optimality_gap > 0 if meta["obj_sense"] == "minimize" else optimality_gap < 0
            gap_direction = "reported_worse_than_optimum" if worse else "reported_better_than_resolve"
    consistency = {
        "reported_objective": reported_objective,
        "computed_objective": computed_obj,
        "objective_mismatch": objective_mismatch,
        "optimality_gap_vs_resolve": optimality_gap,
        "optimality_gap_magnitude": gap_magnitude,
        "optimality_gap_direction": gap_direction,
        "reported_is_optimal": duals_describe_reported if optimality_gap is not None else None,
    }

    drivers = facts_mod.select_drivers(contributors, var_status, options.focus, options.top_k)
    facts = facts_mod.build_facts(
        meta=meta,
        consistency=consistency,
        objective=obj_breakdown,
        drivers=drivers,
        var_status=var_status,
        constr_analysis=constr_analysis,
        duals=duals,
        reduced_costs=reduced_costs,
        rhs_ranges=rhs_ranges,
        obj_ranges=obj_ranges,
        value_index=value_index,
        obj_sense=meta["obj_sense"],
        constr_expr_fn=lambda name: lp_extract.constraint_expression(model, name),
        var_decl_fn=lambda name: lp_extract.variable_declaration(model, name),
    )

    output_dir = options.output_dir or _default_output_dir(lp_path)
    report_path, facts_path = report_generator.write_outputs(
        facts, lp_path, output_dir, options.language
    )
    log.info("report: %s", report_path)
    log.info("facts:  %s", facts_path)
    return report_path


def _analysis_confidence(
    coverage_pct: float, constr_analysis: dict, n_constrs: int, solution_source: str
) -> dict:
    """Rate how much to trust the explanation, so the narrator can caveat.

    Lower confidence when few variable values were read (so binding analysis is
    partial), when many constraints can't be evaluated (a variable they touch is
    missing), or when values came from heuristic fuzzy Excel matching."""
    reasons: list[str] = []
    n_unknown = constr_analysis["n_unknown"]
    unknown_frac = n_unknown / n_constrs if n_constrs else 0.0

    if coverage_pct < 60.0:
        reasons.append(f"only {coverage_pct:.0f}% of variables had a reported value")
    if unknown_frac > 0.5:
        reasons.append(
            f"{n_unknown} of {n_constrs} constraints could not be evaluated "
            "(a variable they reference has no value)"
        )
    if "fuzzy" in solution_source:
        reasons.append("some values came from heuristic fuzzy Excel matching")

    if coverage_pct < 60.0 or unknown_frac > 0.5:
        level = "low"
    elif coverage_pct < 95.0 or n_unknown > 0 or "fuzzy" in solution_source:
        level = "medium"
    else:
        level = "high"
    return {"level": level, "reasons": reasons}


def _default_output_dir(lp_path: Path) -> Path:
    """出力は実行の ``debug/`` 直下に置く。

    モデルは通常 ``.../debug/<step>/<step>_model.lp`` にあるため、祖先の
    ``debug`` を探して ``<debug>/result_explanation`` を返す。``debug`` が
    無ければ従来どおりモデル隣の ``result_explanation`` にフォールバックする。
    """
    for parent in lp_path.parents:
        if parent.name == "debug":
            return parent / "result_explanation"
    return lp_path.parent / "result_explanation"
