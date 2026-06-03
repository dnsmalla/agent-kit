"""
iis_runner.py
─────────────
Step 1 of the IIS analysis pipeline.

Loads a .lp model, confirms it is infeasible, runs ``computeIIS()``,
and writes the resulting .ilp file to disk.
"""

from __future__ import annotations

import contextlib
import logging
import time
from pathlib import Path

from iis_summarization._gurobi import import_gurobi
from iis_summarization.errors import GurobiUnavailableError
from iis_summarization.interfaces import IIISRunner
from iis_summarization.models import IISRunResult

logger = logging.getLogger(__name__)


class IISRunner(IIISRunner):
    """Default implementation of :class:`IIISRunner` backed by gurobipy."""

    @classmethod
    def create(cls) -> IIISRunner:
        """Factory returning an :class:`IIISRunner`."""
        return cls()

    def run(
        self,
        lp_file: Path,
        timeout_seconds: int,
        output_dir: Path | None,
    ) -> IISRunResult:
        return _run_iis_impl(lp_file, timeout_seconds, output_dir)


def run_iis(
    lp_file: str | Path,
    timeout_seconds: int = 300,
    output_dir: str | Path | None = None,
) -> IISRunResult:
    """
    Functional convenience wrapper around :class:`IISRunner`.

    Parameters
    ----------
    lp_file
        Path to the original .lp model.
    timeout_seconds
        Wall-clock limit passed to Gurobi for the IIS computation.
    output_dir
        Directory to write the .ilp file (defaults to the LP's parent).

    Returns
    -------
    IISRunResult
    """
    lp_path = Path(lp_file)
    out_dir = Path(output_dir) if output_dir is not None else None
    return IISRunner.create().run(lp_path, timeout_seconds, out_dir)


def _run_iis_impl(
    lp_file: Path,
    timeout_seconds: int,
    output_dir: Path | None,
) -> IISRunResult:
    out_dir = output_dir if output_dir is not None else lp_file.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    result = IISRunResult(success=False)

    try:
        gp, GRB = import_gurobi()
    except GurobiUnavailableError as exc:
        result.error_message = str(exc)
        return result

    try:
        model = gp.read(str(lp_file))
        model.setParam("OutputFlag", 0)
        model.setParam("TimeLimit", timeout_seconds)

        # Confirm the model is actually infeasible before running computeIIS.
        model.optimize()
        result.model_status = model.status

        # Gurobi returns INF_OR_UNBD when presolve cannot distinguish
        # infeasibility from unboundedness. Per the Gurobi docs this is
        # resolved by disabling dual reductions and re-solving — we must
        # end up with either INFEASIBLE or UNBOUNDED to proceed.
        if model.status == GRB.INF_OR_UNBD:
            logger.info(
                "Initial solve returned INF_OR_UNBD — re-solving with "
                "DualReductions=0 to disambiguate."
            )
            model.reset()
            model.setParam("DualReductions", 0)
            model.optimize()
            result.model_status = model.status

        if model.status == GRB.OPTIMAL:
            result.error_message = "Model is FEASIBLE (status OPTIMAL). Nothing to diagnose."
            return result

        if model.status == GRB.UNBOUNDED:
            result.error_message = (
                "Model is UNBOUNDED, not infeasible. The objective can "
                "drift to ±∞ along a ray of free variables. Add finite "
                "bounds to the variables that participate in the "
                "objective or in equality chains that reach it, then "
                "re-run this skill. See Gurobi's Model.UnbdRay attribute "
                "for the exact ray direction."
            )
            return result

        if model.status == GRB.TIME_LIMIT:
            result.timed_out = True
            result.error_message = (
                f"Feasibility solve hit the {timeout_seconds}s time limit "
                "before proving infeasibility."
            )
            return result

        if model.status != GRB.INFEASIBLE:
            result.error_message = (
                f"Model status is {model.status}, not INFEASIBLE. "
                "Ensure the model is strictly infeasible (check unboundedness)."
            )
            return result

        # Pre-screen: check for trivial bound conflicts (lb > ub).
        bound_conflicts = []
        for v in model.getVars():
            if v.LB > v.UB + 1e-8:
                bound_conflicts.append(
                    f"{v.VarName}: LB={v.LB} > UB={v.UB}"
                )
        if bound_conflicts:
            logger.info(
                "Pre-screen: found %d variable(s) with LB > UB: %s",
                len(bound_conflicts),
                "; ".join(bound_conflicts[:5]),
            )
            result.bound_conflicts = bound_conflicts

        start = time.perf_counter()
        num_constrs = model.NumConstrs
        if num_constrs > 5000:
            # For large models, try IISMethod=0 (filtering, often faster)
            model.setParam("IISMethod", 0)
            logger.info(
                "Large model (%d constraints): using IISMethod=0 (filtering).",
                num_constrs,
            )
        model.computeIIS()
        elapsed = time.perf_counter() - start
        result.elapsed_seconds = elapsed

        # Gurobi sets status == TIME_LIMIT if computeIIS itself timed out.
        if model.status == GRB.TIME_LIMIT:
            result.timed_out = True
            result.error_message = f"computeIIS() hit the {timeout_seconds}s time limit."
            return result

        # Capture IIS bound participation for root-cause analysis.
        iis_lb_vars = [v.VarName for v in model.getVars() if v.IISLB]
        iis_ub_vars = [v.VarName for v in model.getVars() if v.IISUB]
        if iis_lb_vars or iis_ub_vars:
            logger.info(
                "IIS includes %d lower-bound(s) and %d upper-bound(s).",
                len(iis_lb_vars),
                len(iis_ub_vars),
            )
            result.iis_lb_vars = iis_lb_vars
            result.iis_ub_vars = iis_ub_vars

        ilp_path = out_dir / f"{lp_file.stem}_iis.ilp"
        model.write(str(ilp_path))

        result.success = True
        result.ilp_file = ilp_path
        return result

    except gp.GurobiError as exc:
        logger.exception("Gurobi error during IIS computation")
        result.error_message = f"Gurobi error: {exc}"
    except (FileNotFoundError, OSError) as exc:
        logger.exception("I/O error during IIS computation")
        result.error_message = f"I/O error: {exc}"
    finally:
        # Best-effort cleanup of the model object if it was created.
        with contextlib.suppress(NameError, AttributeError, gp.GurobiError):
            model.dispose()  # type: ignore[possibly-undefined]

    return result
