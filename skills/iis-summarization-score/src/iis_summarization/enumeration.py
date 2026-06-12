"""
enumeration.py
──────────────
Iteratively enumerate multiple IISes in a model.

Algorithm
─────────
Standard "remove + recompute" multi-IIS enumeration:

    1. Load the .lp once.
    2. Solve. If feasible → stop (model now has none left).
    3. computeIIS, record the IIS's constraint names, write
       ``<stem>_iis_NN.ilp`` for that iteration.
    4. Remove those constraints from the working model.
    5. Goto 2.

The found list is bounded by ``max_iises`` and a wall-clock
``budget_seconds``. Each iteration's ``computeIIS`` honours
``iis_timeout``.

The output is NOT a guarantee of "all IISes in the original model"
(there may be others that share constraints with already-found ones).
It does prove the model has at least N distinct IISes and exhibits one
representative of each.
"""

from __future__ import annotations

import contextlib
import logging
import time
from collections import Counter, OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

from iis_summarization._gurobi import import_gurobi
from iis_summarization.errors import GurobiUnavailableError
from iis_summarization.ilp_reducer import family_key

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EnumerationOptions:
    """Caps for the enumeration loop."""

    max_iises: int = 10
    budget_seconds: float = 3600.0
    iis_timeout: int = 300
    feasibility_timeout: int = 60


@dataclass
class FoundIIS:
    """One IIS found by enumeration."""

    index: int
    constraint_names: list[str] = field(default_factory=list)
    families: Counter[str] = field(default_factory=Counter)
    ilp_file: Path | None = None
    elapsed_seconds: float = 0.0

    @property
    def size(self) -> int:
        return len(self.constraint_names)


@dataclass
class EnumerationResult:
    success: bool
    iises: list[FoundIIS] = field(default_factory=list)
    terminated_reason: str = ""
    elapsed_seconds: float = 0.0
    error_message: str = ""

    @property
    def iis_count(self) -> int:
        return len(self.iises)


def enumerate_iises(
    lp_file: str | Path,
    output_dir: str | Path,
    options: EnumerationOptions | None = None,
) -> EnumerationResult:
    """Run the enumeration loop and write per-IIS .ilp files + a summary."""
    opts = options or EnumerationOptions()
    lp_path = Path(lp_file)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    result = EnumerationResult(success=False)

    try:
        gp, GRB = import_gurobi()
    except GurobiUnavailableError as exc:
        result.error_message = str(exc)
        result.terminated_reason = "gurobi_unavailable"
        return result

    overall_start = time.perf_counter()
    model = None
    try:
        model = gp.read(str(lp_path))
        model.setParam("OutputFlag", 0)
        model.setParam("DualReductions", 0)  # force INFEASIBLE vs UNBOUNDED to disambiguate.

        for iteration in range(1, opts.max_iises + 1):
            elapsed = time.perf_counter() - overall_start
            if elapsed >= opts.budget_seconds:
                logger.warning(
                    "Enumeration: %ss budget exhausted after %d IIS(es).",
                    opts.budget_seconds,
                    iteration - 1,
                )
                result.terminated_reason = "budget"
                break

            iter_start = time.perf_counter()
            model.setParam("TimeLimit", opts.feasibility_timeout)
            model.optimize()

            if model.status in (GRB.OPTIMAL, GRB.SUBOPTIMAL):
                logger.info(
                    "Enumeration: model is feasible after removing %d IIS(es). Done.",
                    iteration - 1,
                )
                result.terminated_reason = "feasible"
                break
            if model.status == GRB.UNBOUNDED:
                logger.warning(
                    "Enumeration: model became UNBOUNDED after removing %d IIS(es). "
                    "Stopping — remaining infeasibilities can't be enumerated this way.",
                    iteration - 1,
                )
                result.terminated_reason = "unbounded"
                break
            if model.status == GRB.TIME_LIMIT:
                logger.warning(
                    "Enumeration: feasibility solve hit the %ss limit at iteration %d. Stopping.",
                    opts.feasibility_timeout,
                    iteration,
                )
                result.terminated_reason = "timeout"
                break
            if model.status != GRB.INFEASIBLE:
                logger.warning(
                    "Enumeration: unexpected status %d at iteration %d. Stopping.",
                    model.status,
                    iteration,
                )
                result.terminated_reason = f"status_{model.status}"
                break

            model.setParam("TimeLimit", opts.iis_timeout)
            model.computeIIS()
            if model.status == GRB.TIME_LIMIT:
                logger.warning(
                    "Enumeration: computeIIS hit the %ss limit at iteration %d. Stopping.",
                    opts.iis_timeout,
                    iteration,
                )
                result.terminated_reason = "iis_timeout"
                break

            iis_names = [c.ConstrName for c in model.getConstrs() if c.IISConstr]
            families: Counter[str] = Counter(family_key(n) for n in iis_names)
            ilp_path = out_dir / f"{lp_path.stem}_iis_{iteration:02d}.ilp"
            model.write(str(ilp_path))

            found = FoundIIS(
                index=iteration,
                constraint_names=iis_names,
                families=families,
                ilp_file=ilp_path,
                elapsed_seconds=time.perf_counter() - iter_start,
            )
            result.iises.append(found)
            logger.info(
                "Enumeration: IIS #%d found (%d constraints, %d families) in %.1fs -> %s",
                iteration,
                found.size,
                len(families),
                found.elapsed_seconds,
                ilp_path.name,
            )

            # Remove the IIS constraints from the working model so the
            # next iteration finds a *different* IIS.
            iis_set = set(iis_names)
            for c in list(model.getConstrs()):
                if c.ConstrName in iis_set:
                    model.remove(c)
            model.update()

        else:
            # Hit the max_iises cap without becoming feasible.
            logger.info(
                "Enumeration: reached --max-iises=%d cap. Model may still be infeasible.",
                opts.max_iises,
            )
            result.terminated_reason = "max_iises"

        result.success = True
        result.elapsed_seconds = time.perf_counter() - overall_start
        return result

    except gp.GurobiError as exc:
        logger.exception("Gurobi error during IIS enumeration")
        result.error_message = f"Gurobi error: {exc}"
        result.terminated_reason = "error"
        result.elapsed_seconds = time.perf_counter() - overall_start
        return result
    except (FileNotFoundError, OSError) as exc:
        logger.exception("I/O error during IIS enumeration")
        result.error_message = f"I/O error: {exc}"
        result.terminated_reason = "error"
        result.elapsed_seconds = time.perf_counter() - overall_start
        return result
    finally:
        if model is not None:
            with contextlib.suppress(AttributeError, gp.GurobiError):
                model.dispose()


def write_enumeration_summary(
    result: EnumerationResult,
    lp_file: Path,
    output_dir: Path,
) -> Path:
    """Render a Markdown summary of an enumeration result."""
    out_path = output_dir / f"{lp_file.stem}_iis_enumeration.md"

    lines: list[str] = [
        "# IIS Enumeration Report",
        "",
        f"> **Model:** `{lp_file}`",
        f"> **IISes found:** {result.iis_count}",
        f"> **Terminated:** {result.terminated_reason}",
        f"> **Elapsed:** {result.elapsed_seconds:.1f} s",
        "",
        "---",
        "",
    ]

    if result.iis_count == 0:
        if result.terminated_reason == "feasible":
            lines.append(
                "Model is feasible — no IIS exists. (If you expected an "
                "infeasibility, double-check you're pointing at the right `.lp`.)"
            )
        elif result.error_message:
            lines.append(f"Enumeration failed: {result.error_message}")
        else:
            lines.append("No IIS was produced before the enumeration stopped.")
        lines.append("")
        out_path.write_text("\n".join(lines), encoding="utf-8")
        return out_path

    lines.append("## Per-IIS detail")
    lines.append("")
    lines.append("| # | Size | Families | Elapsed | File |")
    lines.append("|---|---|---|---|---|")
    for f in result.iises:
        family_summary = ", ".join(
            f"`{name}`×{count}" for name, count in f.families.most_common(3)
        )
        if len(f.families) > 3:
            family_summary += f", +{len(f.families) - 3} more"
        file_label = f.ilp_file.name if f.ilp_file else "—"
        lines.append(
            f"| {f.index} | {f.size} | {family_summary} | {f.elapsed_seconds:.1f}s | "
            f"`{file_label}` |"
        )
    lines.append("")

    # Cross-IIS template aggregation — surfaces the "same template, many
    # slots" pattern that is the most common reason for multiple IISes.
    template_to_indices: OrderedDict[str, list[int]] = OrderedDict()
    for f in result.iises:
        for template in f.families:
            template_to_indices.setdefault(template, []).append(f.index)

    if template_to_indices:
        lines.append("## Cross-IIS template summary")
        lines.append("")
        lines.append(
            "How often each constraint-name template appeared across the "
            "enumerated IISes. Templates that repeat in many IISes are "
            "almost certainly the same modelling rule misfiring at multiple "
            "indices — fix the rule once, all instances disappear."
        )
        lines.append("")
        lines.append("| Template | IISes containing it | Indices |")
        lines.append("|---|---|---|")
        sorted_templates = sorted(
            template_to_indices.items(), key=lambda kv: -len(kv[1])
        )
        for template, indices in sorted_templates:
            indices_repr = ", ".join(str(i) for i in indices[:20])
            if len(indices) > 20:
                indices_repr += f", +{len(indices) - 20} more"
            lines.append(f"| `{template}` | {len(indices)} | {indices_repr} |")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("Each IIS's full constraint list is in the matching `.ilp` file.")
    lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
