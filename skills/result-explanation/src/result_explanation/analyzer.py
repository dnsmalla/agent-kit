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
from pathlib import Path

from . import (
    binding,
    excel_overview,
    facts as facts_mod,
    lp_extract,
    model_loader,
    objective,
    provenance,
    report_generator,
    sensitivity,
    solution_reader,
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


def run_analysis(lp_file: str | Path, options: AnalysisOptions) -> Path:
    lp_path = Path(lp_file)
    model = model_loader.load_model(lp_path)
    meta = model_loader.model_summary(model)
    var_names = {v.VarName for v in model.getVars()}

    values: dict[str, float] = {}
    reported_objective: float | None = None
    source_parts: list[str] = []

    if options.sol_file:
        values, reported_objective = solution_reader.parse_sol_file(options.sol_file)
        values = {k: v for k, v in values.items() if k in var_names}
        source_parts.append(f".sol file ({len(values)} vars)")

    if options.output_excels:
        exact, conflicts = solution_reader.extract_exact(
            options.output_excels, var_names
        )
        if conflicts:
            log.warning("conflicting values in output Excel for: %s", conflicts[:5])
        for name, val in exact.items():
            values.setdefault(name, val)
        if exact:
            source_parts.append(f"output Excel exact match ({len(exact)} vars)")
        if len(values) < len(var_names):
            fuzzy = solution_reader.extract_fuzzy(
                options.output_excels, var_names - set(values)
            )
            for name, val in fuzzy.items():
                values.setdefault(name, val)
            if fuzzy:
                source_parts.append(f"output Excel fuzzy match ({len(fuzzy)} vars)")
        if reported_objective is None:
            reported_objective = solution_reader.find_reported_objective(
                options.output_excels
            )

    coverage = 100.0 * len(values) / max(1, len(var_names))
    solve_info: dict = {}
    duals: dict[str, float] = {}
    reduced_costs: dict[str, float] = {}
    optimality_gap: float | None = None

    need_solve = options.resolve or coverage < options.min_coverage_pct
    if need_solve:
        reason = "--resolve" if options.resolve else (
            f"coverage {coverage:.0f}% below {options.min_coverage_pct:.0f}% — "
            "no usable solution in provided files"
        )
        log.info("solving model (%s)", reason)
        solve_info = sensitivity.solve_and_extract(model, options.time_limit)
        duals = solve_info.get("duals", {})
        reduced_costs = solve_info.get("reduced_costs", {})
        if solve_info.get("values"):
            if values:
                # Keep reported values as THE solution being explained, but
                # measure how far they are from Gurobi's optimum.
                if reported_objective is not None and solve_info.get("objective") is not None:
                    optimality_gap = reported_objective - solve_info["objective"]
            else:
                values = solve_info["values"]
                reported_objective = solve_info.get("objective")
            source_parts.append(
                f"Gurobi re-solve [{solve_info.get('status')}] ({reason})"
            )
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

    value_index = (
        provenance.build_value_index(options.input_excels)
        if options.input_excels
        else {}
    )

    computed_obj = obj_breakdown["computed_objective"]
    objective_mismatch = (
        reported_objective is not None
        and abs(reported_objective - computed_obj)
        > 1e-6 * max(1.0, abs(computed_obj))
    )

    meta.update({
        "lp_file": str(lp_path),
        "input_excels": [str(p) for p in options.input_excels],
        "output_excels": [str(p) for p in options.output_excels],
        "solution_source": " + ".join(source_parts) or "none",
        "n_values": len(values),
        "coverage_pct": coverage,
        "duals_available": bool(duals),
        "input_workbooks": excel_overview.workbook_overview(options.input_excels),
        "output_workbooks": excel_overview.workbook_overview(options.output_excels),
    })
    consistency = {
        "reported_objective": reported_objective,
        "computed_objective": computed_obj,
        "objective_mismatch": objective_mismatch,
        "optimality_gap_vs_resolve": optimality_gap,
    }

    drivers = facts_mod.select_drivers(
        contributors, var_status, options.focus, options.top_k
    )
    facts = facts_mod.build_facts(
        meta=meta,
        consistency=consistency,
        objective=obj_breakdown,
        drivers=drivers,
        var_status=var_status,
        constr_analysis=constr_analysis,
        duals=duals,
        reduced_costs=reduced_costs,
        value_index=value_index,
        constr_expr_fn=lambda name: lp_extract.constraint_expression(model, name),
        var_decl_fn=lambda name: lp_extract.variable_declaration(model, name),
    )

    output_dir = options.output_dir or lp_path.parent / "result_explanation"
    report_path, facts_path = report_generator.write_outputs(
        facts, lp_path, output_dir
    )
    log.info("report: %s", report_path)
    log.info("facts:  %s", facts_path)
    return report_path
