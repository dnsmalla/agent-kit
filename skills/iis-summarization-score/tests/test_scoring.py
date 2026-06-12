"""
test_scoring.py
───────────────
Tests for iis_summarization.scoring. The three structural bases
(centrality, family dominance, type weight) and the ranking are pure
text operations — no Gurobi required. The numeric basis is exercised
with a synthetic RelaxationResult.
"""

from __future__ import annotations

from iis_summarization.models import (
    ConstraintRelaxation,
    RelaxationResult,
)
from iis_summarization.scoring import (
    Scorer,
    _sense_and_rhs,
    _type_weight,
    score_constraints,
)


def _bodies() -> dict[str, str]:
    return {
        "c_e_FOO_fix_start(0)_": "FOO_x(0) = 1",
        "c_e_FOO_pin_zero(0_1)_": "- FOO_x(0) + FOO_y(0_1) = 0",
        "c_u_FOO_cap(0_1)_": "FOO_y(0_1) - 25.6 FOO_z(0_1) <= 9.8",
        "c_u_FOO_cap(0_2)_": "FOO_y(0_2) - 25.6 FOO_z(0_2) <= 9.8",
        "c_u_FOO_cap(0_3)_": "FOO_y(0_3) - 25.6 FOO_z(0_3) <= 9.8",
    }


class TestSenseAndRhs:
    def test_leq(self) -> None:
        assert _sense_and_rhs("a + b <= 9.8") == ("<=", 9.8)

    def test_geq_negative(self) -> None:
        assert _sense_and_rhs("a - b >= -9.884") == (">=", -9.884)

    def test_equality_zero(self) -> None:
        assert _sense_and_rhs("- a + b = 0") == ("=", 0.0)

    def test_equality_nonzero(self) -> None:
        assert _sense_and_rhs("x = 1") == ("=", 1.0)

    def test_non_numeric_rhs(self) -> None:
        sense, rhs = _sense_and_rhs("x = inf")
        assert sense == "="
        assert rhs is None


class TestTypeWeight:
    def test_inequality_lowest(self) -> None:
        assert _type_weight("c_u_FOO_cap(0_1)_", "y - z <= 9.8") == 0.4

    def test_equality_zero_is_pin(self) -> None:
        assert _type_weight("c_e_FOO_couple(0)_", "- a + b = 0") == 1.0

    def test_named_pin_equality(self) -> None:
        # RHS is non-zero but the name marks a fixed-start pin.
        assert _type_weight("c_e_FOO_fix_start(0)_", "x = 1") == 1.0

    def test_plain_equality(self) -> None:
        assert _type_weight("c_e_FOO_balance(0)_", "a + b = 5") == 0.8


class TestStructuralScoring:
    def test_ranks_and_is_deterministic(self) -> None:
        bodies = _bodies()
        names = list(bodies)
        r1 = score_constraints(names, bodies)
        r2 = score_constraints(names, bodies)
        assert r1.success
        assert not r1.used_numeric
        # Deterministic: same input → identical ranking and totals.
        assert [s.name for s in r1.ranked] == [s.name for s in r2.ranked]
        assert [round(s.total, 6) for s in r1.ranked] == [round(s.total, 6) for s in r2.ranked]

    def test_family_dominance_normalised(self) -> None:
        bodies = _bodies()
        scored = {s.name: s for s in score_constraints(list(bodies), bodies).ranked}
        # cap(*) is the largest family (3 rows) → dominance 1.0.
        assert scored["c_u_FOO_cap(0_1)_"].family_dominance == 1.0
        # fix_start is a singleton family (1 row) → 1/3.
        assert abs(scored["c_e_FOO_fix_start(0)_"].family_dominance - 1 / 3) < 1e-9

    def test_centrality_zero_for_isolated(self) -> None:
        # Two constraints sharing no variables → centrality 0 for both.
        bodies = {"c1": "a <= 1", "c2": "b <= 1"}
        scored = {s.name: s for s in score_constraints(list(bodies), bodies).ranked}
        assert scored["c1"].centrality == 0.0
        assert scored["c2"].centrality == 0.0

    def test_single_constraint_is_high_confidence(self) -> None:
        r = score_constraints(["only"], {"only": "a = 0"})
        assert r.confidence == "high"
        assert r.ranked[0].centrality == 1.0

    def test_empty_is_unsuccessful(self) -> None:
        r = score_constraints([], {})
        assert not r.success

    def test_dedups_names(self) -> None:
        bodies = {"c1": "a + b = 0", "c2": "a <= 1"}
        r = score_constraints(["c1", "c1", "c2"], bodies)
        assert len(r.ranked) == 2


class TestNumericBasis:
    def test_numeric_activates_and_smaller_delta_scores_higher(self) -> None:
        bodies = {
            "c_u_FOO_cap(0_1)_": "y - z <= 9.8",
            "c_u_FOO_cap(0_2)_": "y - z <= 9.8",
        }
        relax = RelaxationResult(
            success=True,
            constraint_relaxations=[
                ConstraintRelaxation(
                    constraint_name="c_u_FOO_cap(0_1)_",
                    current_rhs=9.8,
                    sense="<=",
                    violation=0.5,
                    direction="increase",
                ),
                ConstraintRelaxation(
                    constraint_name="c_u_FOO_cap(0_2)_",
                    current_rhs=9.8,
                    sense="<=",
                    violation=5.0,
                    direction="increase",
                ),
            ],
        )
        r = score_constraints(list(bodies), bodies, relaxation_result=relax)
        assert r.used_numeric
        by_name = {s.name: s for s in r.ranked}
        small = by_name["c_u_FOO_cap(0_1)_"]
        large = by_name["c_u_FOO_cap(0_2)_"]
        assert small.numeric_delta == 0.5
        assert large.numeric_delta == 5.0
        # Smaller Δ ⇒ higher numeric score ⇒ ranks first (all else equal).
        assert small.numeric_score is not None and large.numeric_score is not None
        assert small.numeric_score > large.numeric_score
        assert r.ranked[0].name == "c_u_FOO_cap(0_1)_"

    def test_unsuccessful_relaxation_does_not_activate_numeric(self) -> None:
        bodies = {"c1": "a + b = 0", "c2": "a <= 1"}
        relax = RelaxationResult(success=False, error_message="skipped")
        r = score_constraints(list(bodies), bodies, relaxation_result=relax)
        assert not r.used_numeric
        assert all(s.numeric_score is None for s in r.ranked)


class TestFactory:
    def test_create_returns_scorer(self) -> None:
        scorer = Scorer.create()
        r = scorer.score(["c1"], {"c1": "a = 0"})
        assert r.success
