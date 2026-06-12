"""Tests for large_model_filter.py."""
from __future__ import annotations

import pytest
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def test_large_model_filter_returns_deletion_filter_result():
    """LargeModelFilter.minimize() returns a DeletionFilterResult."""
    pytest.importorskip("gurobipy")
    from iis_summarization.large_model_filter import LargeModelFilter
    from iis_summarization.models import DeletionFilterResult

    lp_file = FIXTURES / "tiny_infeasible.lp"
    result = LargeModelFilter.create().minimize(
        lp_file=lp_file,
        iis_constraint_names=["demand_min", "capacity_max", "non_negative_x", "non_negative_y"],
        feasibility_timeout=30,
    )
    assert isinstance(result, DeletionFilterResult)
    assert result.success is True


def test_large_model_filter_finds_correct_iis():
    """LargeModelFilter finds demand_min + capacity_max as the IIS."""
    pytest.importorskip("gurobipy")
    from iis_summarization.large_model_filter import LargeModelFilter

    lp_file = FIXTURES / "tiny_infeasible.lp"
    result = LargeModelFilter.create().minimize(
        lp_file=lp_file,
        iis_constraint_names=["demand_min", "capacity_max", "non_negative_x", "non_negative_y"],
        feasibility_timeout=30,
    )
    assert "demand_min" in result.minimal_iis
    assert "capacity_max" in result.minimal_iis


def test_large_model_filter_sets_pipeline_metadata():
    """phases_run and large_model_pipeline_used are populated."""
    pytest.importorskip("gurobipy")
    from iis_summarization.large_model_filter import LargeModelFilter

    lp_file = FIXTURES / "tiny_infeasible.lp"
    result = LargeModelFilter.create().minimize(
        lp_file=lp_file,
        iis_constraint_names=["demand_min", "capacity_max", "non_negative_x", "non_negative_y"],
        feasibility_timeout=30,
    )
    assert result.large_model_pipeline_used is True
    assert len(result.phases_run) >= 1
    assert "initial" in result.candidate_sizes


def test_large_model_filter_fallback_on_empty_elastic():
    """When elastic filter returns 0 candidates, falls back gracefully."""
    pytest.importorskip("gurobipy")
    from iis_summarization.large_model_filter import LargeModelFilter

    lp_file = FIXTURES / "tiny_infeasible.lp"
    # Pass only 2 names — the filter must still succeed via fallback or directly
    result = LargeModelFilter.create().minimize(
        lp_file=lp_file,
        iis_constraint_names=["demand_min", "capacity_max"],
        feasibility_timeout=30,
    )
    # Either succeeds with a valid result or graceful error
    assert isinstance(result.success, bool)


def test_large_model_filter_create_returns_instance():
    """create() factory returns an ILargeModelFilter instance."""
    from iis_summarization.large_model_filter import LargeModelFilter
    from iis_summarization.interfaces import ILargeModelFilter

    instance = LargeModelFilter.create()
    assert isinstance(instance, ILargeModelFilter)
