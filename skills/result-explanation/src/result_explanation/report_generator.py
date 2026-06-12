"""Render the Markdown report. The narrative placeholder line is replaced by
the summarizer subagent's output when the skill is run via Claude Code."""

from __future__ import annotations

import json
from pathlib import Path

PLACEHOLDER = (
    "> Verdict / Why / What-Would-Change-It are produced by the summarizer "
    "subagent. Run `/result-explanation <path>` via Claude Code to populate "
    "this section. When run from the bare CLI the report contains only this "
    "placeholder and the technical details below."
)


def _fmt(x) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:,.4g}"
    return str(x)


def _cells(source: dict) -> str:
    if not source or not source.get("found"):
        return "not found in inputs"
    parts = [
        f"{c['file']} › {c['sheet']}!{c['cell']}"
        + (f" ({c['row_label']} / {c['col_header']})"
           if c.get("row_label") or c.get("col_header") else "")
        for c in source["cells"]
    ]
    suffix = " (ambiguous — value appears in many cells)" if source.get("ambiguous") else ""
    return "; ".join(parts) + suffix


def render(facts: dict, lp_path: Path) -> str:
    meta = facts["meta"]
    cons = facts["consistency"]
    obj = facts["objective_breakdown"]
    summ = facts["binding_summary"]

    lines: list[str] = []
    lines.append(f"# Result Explanation Report — `{lp_path}`")
    lines.append("")
    lines.append("## Explanation")
    lines.append("")
    lines.append(PLACEHOLDER)
    lines.append("")

    lines.append("## Run summary")
    lines.append("")
    lines.append("| | |")
    lines.append("|---|---|")
    lines.append(f"| Model | {meta['n_vars']} vars, {meta['n_linear_constrs']} linear constraints"
                 f"{' (MIP)' if meta['is_mip'] else ''} |")
    lines.append(f"| Objective sense | {meta['obj_sense']} |")
    lines.append(f"| Solution source | {meta['solution_source']} |")
    lines.append(f"| Variable coverage | {meta['n_values']}/{meta['n_vars']}"
                 f" ({meta['coverage_pct']:.1f}%) |")
    lines.append(f"| Computed objective | {_fmt(obj['computed_objective'])} |")
    if cons.get("reported_objective") is not None:
        lines.append(f"| Reported objective (from output files) | {_fmt(cons['reported_objective'])} |")
    lines.append("")

    lines.append("## Consistency check")
    lines.append("")
    if cons.get("objective_mismatch"):
        lines.append(f"⚠️ **Objective mismatch**: reported {_fmt(cons['reported_objective'])} "
                     f"vs computed {_fmt(obj['computed_objective'])}.")
    if facts["violated_constraints"]:
        lines.append(f"⚠️ **{summ['n_violated']} constraint(s) VIOLATED by the reported "
                     "solution** — the output files do not satisfy the model:")
        lines.append("")
        lines.append("| Constraint | Sense | RHS | Activity | Violation |")
        lines.append("|---|---|---|---|---|")
        for v in facts["violated_constraints"]:
            lines.append(f"| `{v['name']}` | {v['sense']} | {_fmt(v['rhs'])} | "
                         f"{_fmt(v['activity'])} | {_fmt(-v['slack'])} |")
    elif summ["n_violated"] == 0 and not cons.get("objective_mismatch"):
        lines.append("✅ The reported solution satisfies every evaluable constraint"
                     + (" and matches the reported objective." if cons.get("reported_objective") is not None else "."))
    lines.append("")

    lines.append("## Objective breakdown (by variable family)")
    lines.append("")
    lines.append("| Family | Contribution | # vars | Largest contributor |")
    lines.append("|---|---|---|---|")
    for fam in obj["families"]:
        lines.append(f"| `{fam['family']}` | {_fmt(fam['total'])} | {fam['n_vars']} | "
                     f"`{fam['example_var']}` = {_fmt(fam['example_value'])} |")
    if obj["n_families_total"] > len(obj["families"]):
        lines.append(f"| *…{obj['n_families_total'] - len(obj['families'])} more families* | | | |")
    lines.append("")

    lines.append("## What pins each key variable")
    lines.append("")
    for d in facts["drivers"]:
        lines.append(f"### `{d['variable']}` = {_fmt(d['value'])}")
        lines.append("")
        at = d["at"].replace("_", " ")
        lines.append(f"- Status: **{at}** (lb={_fmt(d['lb'])}, ub={_fmt(d['ub'])}), "
                     f"objective contribution {_fmt(d['contribution'])}")
        if "bound_source" in d:
            lines.append(f"- Bound traced to input: {_cells(d['bound_source'])}")
        if "reduced_cost" in d:
            lines.append(f"- Reduced cost: {_fmt(d['reduced_cost'])}")
        if d["binding_constraints"]:
            lines.append("- Binding constraints holding it:")
            for c in d["binding_constraints"]:
                extra = f", shadow price {_fmt(c['shadow_price'])}" if "shadow_price" in c else ""
                body = c.get("expression") or f"{c['sense']} {_fmt(c['rhs'])}"
                lines.append(f"  - `{c['constraint']}`: `{body}`{extra} — "
                             f"RHS from: {_cells(c['rhs_source'])}")
        elif d["at"] == "interior":
            lines.append("- No binding constraint involves it directly — its value "
                         "balances objective pressure against the constraints above.")
        lines.append("")

    lines.append("## Binding-constraint overview")
    lines.append("")
    lines.append(f"{summ['n_binding']} binding / {summ['n_slack']} slack / "
                 f"{summ['n_violated']} violated / {summ['n_not_evaluable']} not evaluable "
                 "(missing variable values).")
    if facts["other_binding_constraints"]:
        lines.append("")
        lines.append("Other notable binding constraints:")
        lines.append("")
        for c in facts["other_binding_constraints"]:
            extra = f", shadow price {_fmt(c['shadow_price'])}" if "shadow_price" in c else ""
            lines.append(f"- `{c['constraint']}` ({c['sense']} {_fmt(c['rhs'])}{extra}) — "
                         f"RHS from: {_cells(c['rhs_source'])}")
    lines.append("")
    return "\n".join(lines)


def write_outputs(facts: dict, lp_path: Path, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = lp_path.stem
    facts_path = output_dir / f"{stem}_facts.json"
    report_path = output_dir / f"{stem}_result_explanation.md"
    facts_path.write_text(json.dumps(facts, indent=1, default=str))
    report_path.write_text(render(facts, lp_path))
    return report_path, facts_path
