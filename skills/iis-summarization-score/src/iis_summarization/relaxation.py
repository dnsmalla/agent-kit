"""
relaxation.py
─────────────
Step 7 of the IIS analysis pipeline.

Quantifies how much each IIS constraint's right-hand side — and each
IIS-participating variable bound — needs to be relaxed to restore
feasibility, using Gurobi's ``feasRelax``.

  * IIS answers   "which constraints (and bounds) are in conflict?"
  * relaxation   answers "by exactly how much do I need to loosen them?"

Design choices
──────────────
* ``relaxobjtype=0`` — minimise the L1 sum of violations. Direct and
  interpretable.
* ``minrelax=False`` — skip the phase-2 re-optimisation over the
  original objective. Phase-2 is what causes ``feasRelax`` to return
  ``UNBOUNDED`` on models whose objective has an unbounded ray even
  after violations are paid; we only want the minimum violation
  amounts, not a new optimum.
* ``rhspen[i] = 1.0`` only for IIS constraints; ``0.0`` (= must not be
  relaxed) for all others. This keeps the relaxation tightly scoped.
* ``lbpen[i] = ubpen[i] = 1.0`` only for variables whose bounds are
  in the IIS (as captured in ``parsed.bounds``). When ``feasRelax``
  returns ``ArtL_<var>`` or ``ArtU_<var>``, that tells us the exact
  amount to loosen that variable's lower or upper bound.
* If the first pass returns UNBOUNDED or finds zero violations, we
  retry with every bound relaxable (``vrelax=True`` uniform) so that
  variables contributing to an unbounded ray become visible. The
  ``unbounded_detected`` flag is set accordingly.
"""

from __future__ import annotations

import contextlib
import logging
from pathlib import Path

from iis_summarization._gurobi import import_gurobi
from iis_summarization._utils import sense_symbol
from iis_summarization.errors import GurobiUnavailableError
from iis_summarization.interfaces import IRelaxer
from iis_summarization.models import (
    ConstraintRelaxation,
    RelaxationResult,
    VariableBoundRelaxation,
)

logger = logging.getLogger(__name__)


class Relaxer(IRelaxer):
    """Default implementation of :class:`IRelaxer`."""

    @classmethod
    def create(cls) -> IRelaxer:
        """Factory returning an :class:`IRelaxer`."""
        return cls()

    def compute(
        self,
        lp_file: Path,
        constraint_names: list[str] | None,
        timeout: int,
        bound_variable_names: list[str] | None = None,
    ) -> RelaxationResult:
        return _compute_relaxations_impl(lp_file, constraint_names, timeout, bound_variable_names)


def compute_relaxations(
    lp_file: str | Path,
    constraint_names: list[str] | None = None,
    timeout: int = 60,
    bound_variable_names: list[str] | None = None,
) -> RelaxationResult:
    """Functional convenience wrapper around :class:`Relaxer`."""
    return Relaxer.create().compute(
        lp_file=Path(lp_file),
        constraint_names=list(constraint_names) if constraint_names else None,
        timeout=timeout,
        bound_variable_names=(list(bound_variable_names) if bound_variable_names else None),
    )


def _compute_relaxations_impl(
    lp_file: Path,
    constraint_names: list[str] | None,
    timeout: int,
    bound_variable_names: list[str] | None,
) -> RelaxationResult:
    """Run feasRelax with targeted penalties; retry broadly on UNBOUNDED."""
    result = RelaxationResult(success=False)

    try:
        gp, GRB = import_gurobi()
    except GurobiUnavailableError as exc:
        result.error_message = str(exc)
        return result

    try:
        first = _run_feas_relax(
            lp_file,
            constraint_names=constraint_names,
            bound_variable_names=bound_variable_names,
            relax_all_bounds=False,
            timeout=timeout,
            gp=gp,
            GRB=GRB,
        )

        first_returned_unbounded = first.unbounded_detected
        first_empty = (
            first.success
            and not first.constraint_relaxations
            and not first.variable_bound_relaxations
        )

        if first_returned_unbounded or first_empty:
            # When the targeted IIS relaxation produces no violations, the
            # real blocker is something outside the IIS — either a non-IIS
            # constraint or a variable bound we didn't include. Retry with
            # EVERY constraint and EVERY bound relaxable so the actual
            # offenders become visible. (The L1 objective still only
            # penalises what actually needs to move, so only truly
            # violated items show up in the output.)
            logger.info(
                "Targeted feasRelax produced no useful violations — "
                "retrying with every constraint and every bound "
                "relaxable to surface the real blocker.",
            )
            retry = _run_feas_relax(
                lp_file,
                constraint_names=None,  # relax every constraint
                bound_variable_names=None,
                relax_all_bounds=True,  # relax every bound
                timeout=timeout,
                gp=gp,
                GRB=GRB,
            )
            # Only flag as unbounded if the first pass literally returned
            # UNBOUNDED; the zero-violations path often means the blocker
            # lies outside the IIS, not that the model is unbounded.
            if first_returned_unbounded:
                retry.unbounded_detected = True
            return retry

        return first
    except (FileNotFoundError, OSError) as exc:
        logger.exception("I/O error during feasRelax")
        result.error_message = f"I/O error: {exc}"
        return result


def _run_feas_relax(
    lp_file: Path,
    constraint_names: list[str] | None,
    bound_variable_names: list[str] | None,
    relax_all_bounds: bool,
    timeout: int,
    gp: object,
    GRB: object,
) -> RelaxationResult:
    """Run a single feasRelax pass with explicit per-constraint / per-bound penalties."""
    result = RelaxationResult(success=False)

    model = None
    try:
        model = gp.read(str(lp_file))  # type: ignore[attr-defined]
        model.setParam("OutputFlag", 0)
        model.setParam("TimeLimit", timeout)

        constraints = model.getConstrs()
        variables = model.getVars()
        constraint_target = set(constraint_names) if constraint_names is not None else None
        bound_target: set[str] | None
        if relax_all_bounds:
            bound_target = None  # means "relax every bound"
        elif bound_variable_names is not None:
            bound_target = set(bound_variable_names)
        else:
            bound_target = set()  # means "relax no bound"

        rhspen = [
            1.0 if (constraint_target is None or c.ConstrName in constraint_target) else 0.0
            for c in constraints
        ]
        if bound_target is None:
            lbpen = [1.0] * len(variables)
        else:
            lbpen = [1.0 if v.VarName in bound_target else 0.0 for v in variables]
        ubpen = list(lbpen)

        # Zero out the original objective so that phase-2 of feasRelax
        # (which re-optimises over the original objective under
        # ``minrelax=True``) is trivially bounded. We keep
        # ``minrelax=True`` because it is the only mode that preserves
        # MIP integrality: ``minrelax=False`` linearises the model
        # behind the scenes, which hides integer-infeasibility and makes
        # feasRelax return zero violations on integer-infeasible MIPs.
        for v in variables:
            v.Obj = 0.0
        model.update()

        model.feasRelax(
            relaxobjtype=0,
            minrelax=True,
            vars=variables,
            lbpen=lbpen,
            ubpen=ubpen,
            constrs=constraints,
            rhspen=rhspen,
        )
        model.optimize()

        if model.status == GRB.UNBOUNDED:  # type: ignore[attr-defined]
            result.error_message = "Relaxation solve returned UNBOUNDED."
            result.unbounded_detected = True
            return result

        if model.status not in (GRB.OPTIMAL, GRB.SUBOPTIMAL):  # type: ignore[attr-defined]
            result.error_message = f"Relaxation solve ended with status {model.status}."
            return result

        art_vars = {
            v.VarName: v.X
            for v in model.getVars()
            if v.VarName.startswith(("ArtP_", "ArtN_", "ArtL_", "ArtU_"))
        }

        for c in constraints:
            if constraint_target is not None and c.ConstrName not in constraint_target:
                continue
            pos = art_vars.get(f"ArtP_{c.ConstrName}", 0.0)
            neg = art_vars.get(f"ArtN_{c.ConstrName}", 0.0)
            violation = pos + neg
            if violation <= 1e-9:
                continue
            result.constraint_relaxations.append(
                ConstraintRelaxation(
                    constraint_name=c.ConstrName,
                    current_rhs=c.RHS,
                    sense=sense_symbol(c.Sense),
                    violation=violation,
                    direction=_direction_from_sense(c.Sense, pos, neg),
                )
            )

        for v in variables:
            if bound_target is not None and v.VarName not in bound_target:
                continue
            lb_v = art_vars.get(f"ArtL_{v.VarName}", 0.0)
            ub_v = art_vars.get(f"ArtU_{v.VarName}", 0.0)
            if lb_v > 1e-9 or ub_v > 1e-9:
                result.variable_bound_relaxations.append(
                    VariableBoundRelaxation(
                        variable_name=v.VarName,
                        current_lb=v.LB,
                        current_ub=v.UB,
                        lb_violation=lb_v,
                        ub_violation=ub_v,
                    )
                )

        result.total_violation = sum(r.violation for r in result.constraint_relaxations) + sum(
            br.lb_violation + br.ub_violation for br in result.variable_bound_relaxations
        )
        result.success = True
        return result

    except gp.GurobiError as exc:  # type: ignore[attr-defined]
        logger.exception("Gurobi error during feasRelax")
        result.error_message = f"Gurobi error: {exc}"
        return result
    finally:
        if model is not None:
            with contextlib.suppress(AttributeError, gp.GurobiError):  # type: ignore[attr-defined]
                model.dispose()


def _direction_from_sense(sense_char: str, pos: float, neg: float) -> str:
    """Translate sense + artificial variables into a human-readable direction."""
    if sense_char == "<":
        return "increase RHS (or reduce LHS contribution)"
    if sense_char == ">":
        return "decrease RHS (or increase LHS contribution)"
    # equality
    if pos > neg:
        return "increase RHS"
    return "decrease RHS"
