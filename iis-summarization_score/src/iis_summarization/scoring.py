"""
scoring.py
──────────
Root-cause suspect scoring for the IIS.

A long IIS (hundreds of constraints, often all classified STRUCTURE)
buries the constraint actually worth fixing. This module scores every
IIS constraint on several independent bases and ranks them, so the
report can lead with a short, ordered shortlist instead of a flat dump:

* **structural centrality** — how connected the constraint is in the
  conflict graph (shares variables with many other IIS constraints).
* **family dominance** — how many sibling rows share the constraint's
  name-template, relative to the largest family in the IIS.
* **type / pin weight** — equality ``= 0`` pins and fixed-start
  constraints block whole paths; loose inequalities are weighted lower.
* **numeric violation** — when feasRelax data is available, the size of
  the RHS/bound change needed; a small, precise Δ is the most
  actionable fix.

The first three bases are pure text/structural operations (no solver),
so scoring stays fast even on a large IIS. The numeric basis is used
only when a successful :class:`RelaxationResult` is supplied.
"""

from __future__ import annotations

import logging
from collections import Counter

from iis_summarization.ilp_reducer import family_key, variables_in_body
from iis_summarization.interfaces import IScorer
from iis_summarization.models import ConstraintScore, RelaxationResult, ScoringResult

logger = logging.getLogger(__name__)

# Default basis weights. The numeric basis is the only solver-proven,
# actionable signal — a small feasRelax Δ literally identifies the
# cheapest constraint to loosen — so it carries the most weight when it
# is available. When no relaxation data exists the numeric weight is
# dropped and the remaining three renormalise (preserving their relative
# balance), so the structural fast path still ranks meaningfully.
_DEFAULT_WEIGHTS: dict[str, float] = {
    "centrality": 0.25,
    "family": 0.20,
    "type": 0.20,
    "numeric": 0.35,
}

# Substrings in a constraint name that mark a user-controlled pin/flag
# (forced equalities that block downstream paths). Matched case-insensitively.
_PIN_KEYWORDS: tuple[str, ...] = (
    "fix",
    "zero",
    "pin",
    "start",
    "prohibit",
    "forced",
    "can_",
    "ind_",
    "flag",
)


class Scorer(IScorer):
    """Default implementation of :class:`IScorer`."""

    @classmethod
    def create(cls) -> IScorer:
        """Factory returning an :class:`IScorer`."""
        return cls()

    def score(
        self,
        iis_constraint_names: list[str],
        constraint_bodies: dict[str, str],
        relaxation_result: RelaxationResult | None = None,
        weights: dict[str, float] | None = None,
    ) -> ScoringResult:
        return _score_impl(
            iis_constraint_names,
            constraint_bodies,
            relaxation_result,
            weights or _DEFAULT_WEIGHTS,
        )


def _sense_and_rhs(body: str) -> tuple[str, float | None]:
    """Return ``(sense, rhs)`` parsed from a constraint *body*.

    ``sense`` is one of ``"<="``, ``">="``, ``"="`` (inequalities are
    detected before the bare ``=``). ``rhs`` is the numeric right-hand
    side, or ``None`` when it is not a plain number.
    """
    for op in ("<=", ">="):
        if op in body:
            return op, _to_float(body.rsplit(op, 1)[1])
    if "=" in body:
        return "=", _to_float(body.rsplit("=", 1)[1])
    return "", None


def _to_float(text: str) -> float | None:
    stripped = text.strip()
    if not stripped:
        return None
    cleaned = stripped.replace(" ", "")
    # Manual numeric check so the module stays free of try/except.
    body = cleaned[1:] if cleaned[:1] in "+-" else cleaned
    if body.count(".") <= 1 and body.replace(".", "").isdigit():
        return float(cleaned)
    return None


def _type_weight(name: str, body: str) -> float:
    """Weight a constraint by how rigidly it pins the solution.

    Equality ``= 0`` pins and named pin/flag equalities score 1.0,
    other equalities 0.8, and inequalities 0.4.
    """
    sense, rhs = _sense_and_rhs(body)
    if sense in ("<=", ">="):
        return 0.4
    if sense == "=":
        if rhs is not None and abs(rhs) < 1e-9:
            return 1.0
        lname = name.lower()
        if any(kw in lname for kw in _PIN_KEYWORDS):
            return 1.0
        return 0.8
    return 0.4


def _centrality(names: list[str], constraint_bodies: dict[str, str]) -> dict[str, float]:
    """Fraction of *other* IIS constraints that share a variable with each one."""
    n = len(names)
    var_sets: dict[str, set[str]] = {
        name: variables_in_body(constraint_bodies.get(name, "")) for name in names
    }
    if n <= 1:
        return {name: 1.0 for name in names}
    out: dict[str, float] = {}
    for name in names:
        vars_a = var_sets[name]
        if not vars_a:
            out[name] = 0.0
            continue
        degree = sum(1 for other in names if other != name and (vars_a & var_sets[other]))
        out[name] = degree / (n - 1)
    return out


def _family_dominance(names: list[str]) -> dict[str, float]:
    counts = Counter(family_key(name) for name in names)
    max_count = max(counts.values()) if counts else 1
    return {name: counts[family_key(name)] / max_count for name in names}


def _violation_map(relaxation_result: RelaxationResult | None) -> dict[str, float] | None:
    """Return constraint name → feasRelax Δ, or None when unavailable."""
    if (
        relaxation_result is None
        or not relaxation_result.success
        or not relaxation_result.constraint_relaxations
    ):
        return None
    return {r.constraint_name: abs(r.violation) for r in relaxation_result.constraint_relaxations}


def _confidence(ranked: list[ConstraintScore]) -> tuple[str, str]:
    """Derive a confidence label + plain-language reason from the ranking."""
    if not ranked:
        return "", ""
    top = ranked[0]
    if len(ranked) == 1:
        return "high", "only one suspect in the IIS."
    second = ranked[1]
    separation = (top.total - second.total) / top.total if top.total > 0 else 0.0
    delta_str = f"Δ={top.numeric_delta:.4g}" if top.numeric_delta is not None else "no Δ"
    if separation >= 0.25 and top.total >= 6.0:
        return (
            "high",
            f"`{top.name}` dominates ({top.total:.1f} vs {second.total:.1f}); {delta_str}.",
        )
    if separation < 0.10 or top.total < 4.0:
        return (
            "low",
            f"top two suspects score {top.total:.1f} vs {second.total:.1f} — "
            "conflict is distributed; all shortlist entries are worth checking.",
        )
    return (
        "medium",
        f"`{top.name}` leads ({top.total:.1f} vs {second.total:.1f}); {delta_str}.",
    )


def _score_impl(
    iis_constraint_names: list[str],
    constraint_bodies: dict[str, str],
    relaxation_result: RelaxationResult | None,
    weights: dict[str, float],
) -> ScoringResult:
    names = list(dict.fromkeys(iis_constraint_names))  # dedup, keep order
    if not names:
        return ScoringResult(success=False, error_message="No IIS constraints to score.")

    centrality = _centrality(names, constraint_bodies)
    family_dom = _family_dominance(names)
    viol_map = _violation_map(relaxation_result)
    used_numeric = viol_map is not None

    scores: list[ConstraintScore] = []
    for name in names:
        body = constraint_bodies.get(name, "")
        cen = centrality[name]
        fam = family_dom[name]
        typ = _type_weight(name, body)

        numeric_delta: float | None = None
        numeric_score: float | None = None
        if used_numeric:
            assert viol_map is not None
            delta = viol_map.get(name)
            if delta is not None:
                numeric_delta = delta
                numeric_score = 1.0 / (1.0 + delta)
            else:
                numeric_score = 0.0  # not part of the minimal fix set

        basis_values: dict[str, float] = {
            "centrality": cen,
            "family": fam,
            "type": typ,
        }
        if numeric_score is not None:
            basis_values["numeric"] = numeric_score

        weight_sum = sum(weights.get(b, 0.0) for b in basis_values)
        weighted = sum(weights.get(b, 0.0) * v for b, v in basis_values.items())
        total = 10.0 * weighted / weight_sum if weight_sum > 0 else 0.0

        scores.append(
            ConstraintScore(
                name=name,
                family=family_key(name),
                centrality=cen,
                family_dominance=fam,
                type_weight=typ,
                numeric_delta=numeric_delta,
                numeric_score=numeric_score,
                total=total,
            )
        )

    # Sort by total desc; tie-break by centrality then name for stable output.
    scores.sort(key=lambda s: (-s.total, -s.centrality, s.name))
    confidence, confidence_reason = _confidence(scores)
    return ScoringResult(
        success=True,
        ranked=scores,
        used_numeric=used_numeric,
        confidence=confidence,
        confidence_reason=confidence_reason,
    )


def score_constraints(
    iis_constraint_names: list[str],
    constraint_bodies: dict[str, str],
    relaxation_result: RelaxationResult | None = None,
    weights: dict[str, float] | None = None,
) -> ScoringResult:
    """Functional convenience wrapper around :class:`Scorer`."""
    return Scorer.create().score(
        iis_constraint_names=iis_constraint_names,
        constraint_bodies=constraint_bodies,
        relaxation_result=relaxation_result,
        weights=weights,
    )
