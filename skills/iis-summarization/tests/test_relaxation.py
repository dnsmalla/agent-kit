"""
test_relaxation.py
──────────────────
End-to-end tests for iis_summarization.relaxation. Requires Gurobi.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import requires_gurobi

from iis_summarization.relaxation import Relaxer, compute_relaxations

SKILL_ROOT = Path(__file__).parent.parent
FIXTURES = SKILL_ROOT / "tests" / "fixtures"


@requires_gurobi
class TestComputeRelaxations:
    def test_tiny_requires_five_unit_relaxation(self) -> None:
        # tiny_infeasible.lp: x+y >= 10 AND x+y <= 5 → need Δ of 5 on either side.
        result = compute_relaxations(
            lp_file=FIXTURES / "tiny_infeasible.lp",
            constraint_names=["demand_min", "capacity_max"],
            timeout=15,
        )
        assert result.success is True
        # Minimum total L1 violation is exactly 5.
        assert result.total_violation == pytest.approx(5.0, abs=1e-4)
        assert len(result.constraint_relaxations) >= 1

    def test_relaxation_contains_suggested_new_rhs(self) -> None:
        result = compute_relaxations(
            lp_file=FIXTURES / "tiny_infeasible.lp",
            constraint_names=["demand_min", "capacity_max"],
            timeout=15,
        )
        assert result.success is True
        for r in result.constraint_relaxations:
            assert isinstance(r.suggested_new_rhs, float)
            assert r.violation > 0.0

    def test_factory_interface(self) -> None:
        relaxer = Relaxer.create()
        result = relaxer.compute(
            lp_file=FIXTURES / "tiny_infeasible.lp",
            constraint_names=None,
            timeout=15,
        )
        assert result.success is True
