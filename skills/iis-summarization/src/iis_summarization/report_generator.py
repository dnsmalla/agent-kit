"""
report_generator.py
───────────────────
Step 8 of the IIS analysis pipeline.

Renders the Markdown infeasibility report by filling a small template.
The file produced is intentionally minimal: document header, a one-line
placeholder for the summarizer agent's narrative, and an appendix of
culprit-constraint bodies. The orchestrator (``SKILL.md``) replaces the
placeholder with agent-produced Verdict / Why / Fix sections.

When the agent is not invoked (e.g. direct CLI use), the placeholder
stays in place and tells the reader how to complete the report.
"""

from __future__ import annotations

import logging
import time
from importlib import resources
from pathlib import Path
from string import Template

from iis_summarization.interfaces import IReportGenerator
from iis_summarization.models import (
    BatchRefinementResult,
    ClassificationResult,
    IISRunResult,
    ParsedILP,
    RelaxationResult,
    RemovalResult,
    SemanticGroupResult,
)

logger = logging.getLogger(__name__)


_TEMPLATE_FILENAME = "infeasibility_report.md"

# Text written into ``$narrative`` when the skill's summarizer agent has
# not been invoked. The orchestrator in ``SKILL.md`` uses the ``Edit``
# tool to replace this exact string with the agent's Markdown output,
# so the string must be unique and stable across runs.
_NARRATIVE_PLACEHOLDER = (
    "> Root Cause / Background / Alternatives are produced by the summarizer subagent. "
    "Run `/iis-summarization <path>` via Claude Code to populate "
    "this section. When run from the bare CLI the report contains only "
    "this placeholder and the technical details below."
)


def _default_template_text() -> str:
    """Return the bundled template text, compatible with both source and
    installed layouts (``importlib.resources``)."""
    return (
        resources.files("iis_summarization")
        .joinpath("templates")
        .joinpath(_TEMPLATE_FILENAME)
        .read_text(encoding="utf-8")
    )


class ReportGenerator(IReportGenerator):
    """Default implementation of :class:`IReportGenerator`."""

    def __init__(self, template_path: Path | None = None) -> None:
        self._template_path = template_path

    @classmethod
    def create(cls, template_path: Path | None = None) -> IReportGenerator:
        """Factory returning an :class:`IReportGenerator`."""
        return cls(template_path=template_path)

    def generate(
        self,
        lp_file: Path,
        parsed_ilp: ParsedILP,
        removal_result: RemovalResult,
        relaxation_result: RelaxationResult | None,
        classification_result: ClassificationResult | None,
        grouping_result: SemanticGroupResult | None,
        output_dir: Path,
        refinement_result: BatchRefinementResult | None = None,
        iis_result: IISRunResult | None = None,
    ) -> Path:
        return _generate_report_impl(
            template_path=self._template_path,
            lp_file=lp_file,
            parsed_ilp=parsed_ilp,
            removal_result=removal_result,
            relaxation_result=relaxation_result,
            classification_result=classification_result,
            grouping_result=grouping_result,
            refinement_result=refinement_result,
            output_dir=output_dir,
            iis_result=iis_result,
        )


def generate_report(
    lp_file: str | Path,
    parsed_ilp: ParsedILP,
    removal_result: RemovalResult,
    relaxation_result: RelaxationResult | None = None,
    classification_result: ClassificationResult | None = None,
    grouping_result: SemanticGroupResult | None = None,
    output_dir: str | Path | None = None,
    refinement_result: BatchRefinementResult | None = None,
    iis_result: IISRunResult | None = None,
) -> Path:
    """Functional convenience wrapper around :class:`ReportGenerator`.

    ``classification_result``, ``grouping_result``, and
    ``refinement_result`` populate the ``## Diagnostic findings``
    section when they carry useful signal.
    """
    lp_path = Path(lp_file)
    out_dir = Path(output_dir) if output_dir is not None else lp_path.parent
    return ReportGenerator.create().generate(
        lp_file=lp_path,
        parsed_ilp=parsed_ilp,
        removal_result=removal_result,
        relaxation_result=relaxation_result,
        classification_result=classification_result,
        grouping_result=grouping_result,
        output_dir=out_dir,
        refinement_result=refinement_result,
        iis_result=iis_result,
    )


# ─────────────────────────────────────────────────────────────
# Rendering helpers
# ─────────────────────────────────────────────────────────────


# Hard cap on the number of lines the appendix block is allowed to
# emit. Each constraint contributes a short Markdown block (header +
# fenced `lp` body). Long constraint bodies are truncated inline; if
# the running total would exceed this cap we stop adding constraints
# and emit a one-line summary of how many were omitted. Keeps the
# report readable even when the reduced IIS still has hundreds of
# constraint-name templates.
_APPENDIX_LINE_LIMIT = 200


def _refinement_block(refinement: BatchRefinementResult | None) -> str:
    """Render the Step 3.5 outcome as a short Markdown paragraph.

    Surfaces three signals:
    - **Root cause** — a single constraint whose re-addition flipped
      the LP back to infeasible (sharpest pinpoint).
    - **Joint culprits** — every add-back probe kept the LP feasible,
      so the conflict requires multiple constraints together.
    - **Multiple IISes** — removing the entire IIS did not restore
      feasibility, so this is not the only IIS in the model. Important
      because fixing the listed constraints alone will *not* make the
      model feasible.
    """
    if refinement is None:
        return ""
    if refinement.has_root_cause:
        return (
            "**Root cause (Step 3.5):** `"
            f"{refinement.root_cause}`. Re-adding this single constraint to "
            "the LP-minus-IIS model is what flips it back to infeasible — "
            "fix this one first."
        )
    if refinement.success and refinement.joint_culprits:
        return (
            f"**Joint culprits (Step 3.5):** {len(refinement.joint_culprits)} "
            "constraint(s) together cause the conflict; no single one alone "
            "is sufficient. Listed in the appendix below."
        )
    msg = (refinement.error_message or "").lower()
    if "multiple iises" in msg or "did not restore feasibility" in msg:
        return (
            "**Multiple IISes detected:** removing the IIS below did not "
            "restore feasibility, so this is **not the only** infeasible "
            "subsystem in the model. Fixing only the listed constraints "
            "will leave the model infeasible.\n\n"
            "**Suggested next steps:**\n"
            "1. Fix the conflict described below in the input data or model logic.\n"
            "2. Re-run the skill — the auto-update cache will regenerate the "
            "`.ilp`, exposing the *next* IIS.\n"
            "3. Repeat until removing the discovered IIS leaves the model "
            "feasible (this section will then change to a single-root-cause "
            "or joint-culprits verdict).\n"
            "4. If iteration is slow, look for a common upstream cause — "
            "multiple IISes often trace back to one bad data row "
            "(time slot, asset, parameter) that fans out into many local conflicts."
        )
    return ""


_CLASSIFICATION_TABLE_LIMIT = 10  # max rows shown in the main report


def _classification_block(classification: ClassificationResult | None) -> str:
    """Render the Step 5 DATA/STRUCTURE table.

    DATA = constraint infeasible in isolation given variable bounds.
    STRUCTURE = constraint reachable alone; conflict arises only in
    combination with other IIS constraints.

    Only the first _CLASSIFICATION_TABLE_LIMIT rows are shown (DATA
    constraints first). When all constraints share one type the Type
    column is dropped (redundant). Zero counts are omitted from the
    summary line.
    """
    if classification is None or not classification.success or not classification.classifications:
        return ""
    counts = classification.counts

    # Build compact summary: skip zero counts.
    summary_parts = []
    if counts["data"] > 0:
        summary_parts.append(f"{counts['data']} DATA")
    if counts["structure"] > 0:
        summary_parts.append(f"{counts['structure']} STRUCTURE")
    if counts["unknown"] > 0:
        summary_parts.append(f"{counts['unknown']} unknown")
    summary = ", ".join(summary_parts)

    # Drop Type column when all constraints are the same type (avoids
    # a column that says the same word on every row).
    unique_types = {c.problem_type.lower() for c in classification.classifications}
    show_type_col = len(unique_types) > 1

    if show_type_col:
        header = f"**Diagnosis:** {summary}.\n\n| Constraint | Type | Reason |\n|---|---|---|\n"
    else:
        header = f"**Diagnosis:** {summary}.\n\n| Constraint | Reason |\n|---|---|\n"

    # Sort: DATA first (most actionable), then STRUCTURE, then unknown.
    _order = {"data": 0, "structure": 1, "unknown": 2}
    sorted_cs = sorted(
        classification.classifications,
        key=lambda c: _order.get(c.problem_type.lower(), 9),
    )
    rows: list[str] = []
    for c in sorted_cs[:_CLASSIFICATION_TABLE_LIMIT]:
        reason = (c.reason or "").replace("\n", " ").strip()
        if len(reason) > 100:
            reason = reason[:100].rstrip() + " …"
        if show_type_col:
            rows.append(f"| `{c.constraint_name}` | **{c.problem_type.upper()}** | {reason} |")
        else:
            rows.append(f"| `{c.constraint_name}` | {reason} |")
    body = header + "\n".join(rows)
    remaining = len(sorted_cs) - _CLASSIFICATION_TABLE_LIMIT
    if remaining > 0:
        body += f"\n\n_… {remaining} more. See constraint details below._"
    return body


def _grouping_block(grouping: SemanticGroupResult | None) -> str:
    """Render the Step 6 conflict subsystems.

    A single subsystem is the normal case and adds no information —
    only emit output when there are multiple independent subsystems,
    since that signals they can be debugged separately.
    """
    if grouping is None or not grouping.success or not grouping.groups:
        return ""
    if grouping.group_count <= 1:
        return ""  # single subsystem is obvious — no need to state it
    lines = [
        f"**{grouping.group_count} independent conflict subsystems** — "
        "each can be debugged separately.\n"
    ]
    for g in grouping.groups:
        lines.append(
            f"- Group {g.group_id}: {len(g.constraints)} constraint(s), "
            f"{len(g.variables)} variable(s)."
        )
    return "\n".join(lines)


def _diagnostics_block(
    refinement: BatchRefinementResult | None,
    classification: ClassificationResult | None,
    grouping: SemanticGroupResult | None,
) -> str:
    """Combine the three deterministic-pipeline signals into one section.

    Returns an empty string when every sub-block is empty, so the
    surrounding ``---`` separators in the template don't leave a bare
    section header on the page.
    """
    parts = [
        _refinement_block(refinement),
        _classification_block(classification),
        _grouping_block(grouping),
    ]
    body = "\n\n".join(p for p in parts if p)
    if not body:
        return ""
    return "## Diagnostic findings\n\n" + body + "\n\n---\n"


def _constraint_blocks(names: list[str], parsed_ilp: ParsedILP) -> str:
    if not names:
        return "_No culprit constraints recorded._"

    parts: list[str] = []
    total_lines = 0
    rendered = 0

    for name in names:
        body = parsed_ilp.constraints.get(name, "(body not available)")
        # Truncate excessively long one-liners (e.g. sum-over-48-terms
        # rollups) at 400 characters so a single constraint cannot
        # dominate the appendix.
        if len(body) > 400:
            body = body[:400].rstrip() + " …"
        block = f"#### `{name}`\n\n```lp\n{body}\n```\n"
        block_lines = block.count("\n") + 1
        if total_lines + block_lines > _APPENDIX_LINE_LIMIT and parts:
            break
        parts.append(block)
        total_lines += block_lines + 1  # +1 for the join separator
        rendered += 1

    remaining = len(names) - rendered
    if remaining > 0:
        parts.append(
            f"_… and {remaining} more constraint(s) omitted to keep the "
            "appendix under "
            f"{_APPENDIX_LINE_LIMIT} lines. See the reduced `.ilp` file "
            "for the full list._"
        )
    return "\n".join(parts)


def _culprit_names(
    removal_result: RemovalResult,
    relaxation_result: RelaxationResult | None,
    parsed_ilp: ParsedILP,
) -> list[str]:
    """Pick the most specific constraint set available for the appendix."""
    if removal_result.culprit_constraints:
        return list(removal_result.culprit_constraints)
    if relaxation_result and relaxation_result.constraint_relaxations:
        return [r.constraint_name for r in relaxation_result.constraint_relaxations]
    return list(parsed_ilp.constraints.keys())


def _default_lb_warning(iis_result: IISRunResult | None) -> str:
    """Emit a warning when variables with Gurobi's default LB=0 appear in the IIS."""
    if not iis_result or not iis_result.has_default_lb_issues:
        return ""
    vars_list = ", ".join(f"`{v}`" for v in iis_result.has_default_lb_issues[:10])
    more = f" (and {len(iis_result.has_default_lb_issues) - 10} more)" if len(iis_result.has_default_lb_issues) > 10 else ""
    return (
        "**Warning: Default Lower Bound = 0**\n\n"
        "Gurobi automatically sets a lower bound of 0 on all variables. The following "
        "variables have LB=0 in the IIS, which may be unintentional if these variables "
        f"should allow negative values: {vars_list}{more}\n\n"
        "If any of these variables should be free (unbounded below), set "
        "`var.LB = -GRB.INFINITY`.\n"
    )


def _iis_bounds_block(iis_result: IISRunResult | None) -> str:
    """Render IIS variable bounds as a Markdown table."""
    if not iis_result or not iis_result.iis_bounds:
        return ""
    lines = [
        "**IIS Variable Bounds:**\n",
        "| Variable | Bound Type | Value |",
        "|----------|-----------|-------|",
    ]
    for b in iis_result.iis_bounds:
        btype = "Lower bound (LB)" if b.bound_type == "lb" else "Upper bound (UB)"
        lines.append(f"| `{b.varname}` | {btype} | {b.bound_value} |")
    return "\n".join(lines)


def _generate_report_impl(
    template_path: Path | None,
    lp_file: Path,
    parsed_ilp: ParsedILP,
    removal_result: RemovalResult,
    relaxation_result: RelaxationResult | None,
    classification_result: ClassificationResult | None,
    grouping_result: SemanticGroupResult | None,
    refinement_result: BatchRefinementResult | None,
    output_dir: Path,
    iis_result: IISRunResult | None = None,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)

    culprit_names = _culprit_names(removal_result, relaxation_result, parsed_ilp)

    diag_parts = [
        _diagnostics_block(refinement_result, classification_result, grouping_result),
        _default_lb_warning(iis_result),
        _iis_bounds_block(iis_result),
    ]
    diagnostics = "\n\n".join(p for p in diag_parts if p)

    values = {
        "model_file": str(lp_file),
        "analysis_date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "narrative": _NARRATIVE_PLACEHOLDER,
        "diagnostics": diagnostics,
        "culprit_constraints_blocks": _constraint_blocks(culprit_names, parsed_ilp),
    }

    if template_path is None:
        template_text = _default_template_text()
    else:
        if not template_path.exists():
            raise FileNotFoundError(f"Report template not found at: {template_path}")
        template_text = template_path.read_text(encoding="utf-8")
    rendered = Template(template_text).safe_substitute(values)

    report_path = output_dir / f"{lp_file.stem}_infeasibility_report.md"
    report_path.write_text(rendered, encoding="utf-8")
    logger.info("Report written to %s", report_path)

    return report_path
