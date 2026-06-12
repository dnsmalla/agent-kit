"""
large_model_filter.py
─────────────────────
Large-model fast filter pipeline (Step 4 alternative for |IIS| > threshold).

Replaces Chinneck's O(N) deletion filter with a 5-phase pipeline that
reduces ~10,000 solver calls to ~50 regardless of IIS size.

Phases
──────
    1. Rule-based pre-filter (0 Gurobi calls)
       Checks each IIS constraint's activity range against its RHS.
       Constraints that are infeasible in isolation are "definitely
       essential" — they must appear in any IIS.  Remaining constraints
       become candidates for Phases 2–4.

    2. Farkas filter (0 extra calls — uses the existing infeasible solve)
       Drops constraints whose Farkas dual multiplier is zero.
       Typically eliminates 60–80 % of remaining candidates.

    3. Elastic filter — FeasRelax (1 LP solve)
       Solves a relaxation that minimises constraint violations (L1
       norm).  Only constraints with positive artificial-variable values
       (ArtP_<name> or ArtN_<name>) are kept.  Reduces remaining
       candidates to typically 5–50.

    4. QuickXplain (O(k·log(n/k)) calls, k = |IIS|, n = candidates)
       Divide-and-conquer minimal IIS isolation on the small candidate
       set produced by Phase 3.

    5. Verification
       Calls verify_subset_infeasible() to confirm the result is truly
       infeasible.  Falls back to Chinneck on Phase-3 candidates if the
       QuickXplain result is feasible (rare degenerate case).

Fallback behaviour
──────────────────
    • Phase 3 returns 0 candidates → fall back to Chinneck on full IIS.
    • Phase 4 result is feasible  → fall back to Chinneck on Phase-3 candidates.
    • Any GurobiError              → return DeletionFilterResult(success=False).
    • FarkasDual unavailable      → skip Phase 2, proceed to Phase 3.
"""

from __future__ import annotations

import contextlib
import logging
import math
import time
from pathlib import Path

from iis_summarization._gurobi import import_gurobi
from iis_summarization.errors import GurobiUnavailableError
from iis_summarization.farkas_filter import extract_farkas_candidates
from iis_summarization.ilp_reducer import verify_subset_infeasible
from iis_summarization.interfaces import ILargeModelFilter
from iis_summarization.models import DeletionFilterResult
from iis_summarization.quickxplain import QuickXplain

logger = logging.getLogger(__name__)

_EPS = 1e-9


class LargeModelFilter(ILargeModelFilter):
    """Default implementation of :class:`ILargeModelFilter`."""

    @classmethod
    def create(cls) -> ILargeModelFilter:
        """Factory returning the default :class:`LargeModelFilter`."""
        return cls()

    def minimize(
        self,
        lp_file: Path,
        iis_constraint_names: list[str],
        feasibility_timeout: int,
        budget_seconds: float | None = None,
    ) -> DeletionFilterResult:
        return _run_large_model_filter(
            lp_file=lp_file,
            iis_constraint_names=iis_constraint_names,
            feasibility_timeout=feasibility_timeout,
            budget_seconds=budget_seconds,
        )


def _run_large_model_filter(
    lp_file: Path,
    iis_constraint_names: list[str],
    feasibility_timeout: int,
    budget_seconds: float | None,
) -> DeletionFilterResult:
    start = time.perf_counter()
    result = DeletionFilterResult(success=False, large_model_pipeline_used=True)
    result.candidate_sizes["initial"] = len(iis_constraint_names)

    try:
        gp, GRB = import_gurobi()
    except GurobiUnavailableError as exc:
        result.error_message = str(exc)
        return result

    model = None
    try:
        model = gp.read(str(lp_file))
        model.setParam("OutputFlag", 0)
        model.setParam("TimeLimit", feasibility_timeout)

        # Build variable bounds map (used by Phase 1 rule-based filter).
        var_bounds: dict[str, tuple[float, float]] = {
            v.VarName: (v.LB, v.UB) for v in model.getVars()
        }

        # ── Phase 1: Rule-based pre-filter ─────────────────────────────
        definitely_essential, candidates = _phase1_rule_based(
            iis_constraint_names, model, var_bounds
        )
        result.phases_run.append("rule_based")
        result.candidate_sizes["after_rule_based"] = len(candidates)
        logger.info(
            "Phase 1 (rule-based): %d definitely-essential, %d candidates remain.",
            len(definitely_essential),
            len(candidates),
        )

        # Short-circuit: all constraints are trivially DATA-infeasible.
        if not candidates:
            result.minimal_iis = definitely_essential
            result.dropped_as_redundant = [
                n for n in iis_constraint_names if n not in set(definitely_essential)
            ]
            result.elapsed_seconds = time.perf_counter() - start
            result.success = True
            return result

        # ── Phase 2: Farkas filter ──────────────────────────────────────
        model.optimize()
        if model.status == GRB.INFEASIBLE:
            candidates = extract_farkas_candidates(model, candidates)
        result.phases_run.append("farkas")
        result.candidate_sizes["after_farkas"] = len(candidates)
        logger.info("Phase 2 (Farkas): %d candidates remain.", len(candidates))

        # Check budget.
        if budget_seconds is not None and (time.perf_counter() - start) > budget_seconds:
            logger.warning("Budget exhausted after Phase 2.")
            return _fallback_chinneck(
                lp_file, iis_constraint_names, feasibility_timeout, result, start, gp, GRB
            )

        # ── Phase 3: Elastic filter (FeasRelax) ────────────────────────
        elastic_candidates = _phase3_elastic(
            candidates, model, feasibility_timeout, gp, GRB
        )
        result.phases_run.append("elastic")
        result.candidate_sizes["after_elastic"] = len(elastic_candidates)
        logger.info("Phase 3 (elastic): %d candidates remain.", len(elastic_candidates))

        if not elastic_candidates:
            logger.warning(
                "Phase 3 returned 0 candidates — falling back to Chinneck "
                "on original %d IIS names.",
                len(iis_constraint_names),
            )
            return _fallback_chinneck(
                lp_file, iis_constraint_names, feasibility_timeout, result, start, gp, GRB
            )

        # Check budget.
        if budget_seconds is not None and (time.perf_counter() - start) > budget_seconds:
            logger.warning("Budget exhausted after Phase 3.")
            return _fallback_chinneck(
                lp_file, elastic_candidates, feasibility_timeout, result, start, gp, GRB
            )

        # ── Phase 4: QuickXplain ────────────────────────────────────────
        qx_result = QuickXplain.find_iis(
            lp_file=lp_file,
            candidates=elastic_candidates,
            timeout=feasibility_timeout,
            gp=gp,
            GRB=GRB,
        )
        result.phases_run.append("quickxplain")
        logger.info("Phase 4 (QuickXplain): IIS size = %d.", len(qx_result))

        # ── Phase 5: Verify ─────────────────────────────────────────────
        final_iis = definitely_essential + qx_result
        verified = verify_subset_infeasible(lp_file, final_iis, timeout=feasibility_timeout)
        result.phases_run.append("verify")

        if not verified:
            # The elastic phase can under-select: one FeasRelax pass only sees
            # the constraints violated in a single optimal relaxation, so a
            # conflict pair (e.g. >= vs <=) may surface only one side. The
            # elastic set is therefore NOT a sound superset — fall back on the
            # post-Farkas candidates, which are.
            fallback_names = definitely_essential + candidates
            logger.warning(
                "Phase 5 verification failed — QuickXplain result is feasible. "
                "Falling back to Chinneck on post-Farkas candidates (%d names).",
                len(fallback_names),
            )
            return _fallback_chinneck(
                lp_file, fallback_names, feasibility_timeout, result, start, gp, GRB
            )

        # Success.
        final_set = set(final_iis)
        result.minimal_iis = final_iis
        result.dropped_as_redundant = [n for n in iis_constraint_names if n not in final_set]
        result.candidate_sizes["final"] = len(final_iis)
        result.elapsed_seconds = time.perf_counter() - start
        result.success = True
        logger.info(
            "LargeModelFilter: reduced %d → %d constraints in %.1fs "
            "(phases: %s).",
            len(iis_constraint_names),
            len(final_iis),
            result.elapsed_seconds,
            ", ".join(result.phases_run),
        )
        return result

    except gp.GurobiError as exc:
        logger.exception("Gurobi error in LargeModelFilter")
        result.error_message = f"Gurobi error: {exc}"
        result.elapsed_seconds = time.perf_counter() - start
        return result
    finally:
        if model is not None:
            with contextlib.suppress(Exception):
                model.dispose()


def _phase1_rule_based(
    iis_names: list[str],
    model: object,
    var_bounds: dict[str, tuple[float, float]],
) -> tuple[list[str], list[str]]:
    """Split IIS names into definitely-essential and remaining candidates.

    A constraint is "definitely essential" if its LHS activity range
    cannot satisfy its RHS using variable bounds alone (DATA infeasibility).
    These must appear in any IIS, so we commit to them immediately.

    Returns (definitely_essential, candidates).
    """
    definitely_essential: list[str] = []
    candidates: list[str] = []
    iis_set = set(iis_names)

    try:
        for c in model.getConstrs():
            if c.ConstrName not in iis_set:
                continue

            sense = c.Sense   # "<", ">", "="
            rhs = c.RHS
            row = model.getRow(c)

            lhs_min = 0.0
            lhs_max = 0.0
            nan_detected = False
            for i in range(row.size()):
                var = row.getVar(i)
                coef = row.getCoeff(i)
                if abs(coef) < 1e-12:
                    continue
                lb, ub = var_bounds.get(var.VarName, (-1e100, 1e100))
                if coef >= 0:
                    lhs_min += coef * lb
                    lhs_max += coef * ub
                else:
                    lhs_min += coef * ub
                    lhs_max += coef * lb
                if math.isnan(lhs_min) or math.isnan(lhs_max):
                    nan_detected = True
                    break

            if nan_detected:
                # Free variables with mixed-sign coefficients — indeterminate.
                candidates.append(c.ConstrName)
                continue

            is_data_infeasible = False
            if sense == "<" and lhs_min > rhs + _EPS:
                is_data_infeasible = True
            elif sense == ">" and lhs_max < rhs - _EPS:
                is_data_infeasible = True
            elif sense == "=" and not (lhs_min - _EPS <= rhs <= lhs_max + _EPS):
                is_data_infeasible = True

            if is_data_infeasible:
                definitely_essential.append(c.ConstrName)
            else:
                candidates.append(c.ConstrName)

    except Exception as exc:
        logger.warning("Phase 1 rule-based filter failed (%s); using all names.", exc)
        return [], list(iis_names)

    return definitely_essential, candidates


def _phase3_elastic(
    candidates: list[str],
    model: object,
    timeout: int,
    gp: object,
    GRB: object,
) -> list[str]:
    """Run FeasRelax on *candidates* and return those with positive slack.

    Uses a fresh model copy so the original model object is not mutated.
    Returns an empty list if the elastic solve fails or finds no violations.
    """
    elastic_model = None
    try:
        elastic_model = model.copy()
        elastic_model.setParam("OutputFlag", 0)
        elastic_model.setParam("TimeLimit", timeout)

        candidate_set = set(candidates)
        all_constrs = elastic_model.getConstrs()
        all_vars = elastic_model.getVars()

        rhspen = [
            1.0 if c.ConstrName in candidate_set else 0.0
            for c in all_constrs
        ]
        lbpen = [0.0] * len(all_vars)
        ubpen = [0.0] * len(all_vars)

        # Zero out objective so phase-2 of feasRelax is trivially bounded.
        for v in all_vars:
            v.Obj = 0.0
        elastic_model.update()

        elastic_model.feasRelax(
            relaxobjtype=0,
            minrelax=True,
            vars=all_vars,
            lbpen=lbpen,
            ubpen=ubpen,
            constrs=all_constrs,
            rhspen=rhspen,
        )
        elastic_model.optimize()

        if elastic_model.status not in (
            GRB.OPTIMAL,
            GRB.SUBOPTIMAL,
        ):
            logger.warning(
                "Phase 3 elastic solve status = %d; returning empty candidate list.",
                elastic_model.status,
            )
            return []

        art_vars = {
            v.VarName: v.X
            for v in elastic_model.getVars()
            if v.VarName.startswith(("ArtP_", "ArtN_"))
        }

        kept = []
        for name in candidates:
            pos = art_vars.get(f"ArtP_{name}", 0.0)
            neg = art_vars.get(f"ArtN_{name}", 0.0)
            if pos + neg > _EPS:
                kept.append(name)

        return kept

    except Exception as exc:
        logger.warning("Phase 3 elastic filter failed (%s); returning all candidates.", exc)
        return candidates
    finally:
        if elastic_model is not None:
            with contextlib.suppress(Exception):
                elastic_model.dispose()


def _fallback_chinneck(
    lp_file: Path,
    names: list[str],
    feasibility_timeout: int,
    partial_result: DeletionFilterResult,
    start: float,
    gp: object,
    GRB: object,
) -> DeletionFilterResult:
    """Fall back to the standard Chinneck deletion filter on *names*."""
    from iis_summarization.deletion_filter import DeletionFilter

    logger.info(
        "Falling back to Chinneck deletion filter on %d candidates.", len(names)
    )
    partial_result.phases_run.append("fallback_chinneck")
    chinneck = DeletionFilter.create().minimize(
        lp_file=lp_file,
        iis_constraint_names=names,
        feasibility_timeout=feasibility_timeout,
    )
    chinneck.large_model_pipeline_used = True
    chinneck.phases_run = partial_result.phases_run
    chinneck.candidate_sizes = partial_result.candidate_sizes
    chinneck.candidate_sizes["fallback_chinneck_input"] = len(names)
    return chinneck
