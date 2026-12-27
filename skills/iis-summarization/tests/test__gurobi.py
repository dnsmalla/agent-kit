"""
test__gurobi.py
───────────────
Behaviour tests for iis_summarization._gurobi.import_gurobi.

gurobipy is the external solver boundary, so it is replaced with an
in-memory stand-in module. No Gurobi install or license is needed.
"""

from __future__ import annotations

import sys
import types

import pytest
from iis_summarization._gurobi import import_gurobi
from iis_summarization.errors import GurobiUnavailableError, IISSummarizationError


def _fake_gurobipy() -> types.ModuleType:
    module = types.ModuleType("gurobipy")
    module.GRB = types.SimpleNamespace(OPTIMAL=2, INFEASIBLE=3)  # type: ignore[attr-defined]
    return module


class TestImportGurobi:
    def test_returns_gurobipy_module_and_grb_constants(self, monkeypatch: pytest.MonkeyPatch) -> None:
        fake = _fake_gurobipy()
        monkeypatch.setitem(sys.modules, "gurobipy", fake)

        gp, grb = import_gurobi()

        assert gp is fake
        assert grb is fake.GRB
        assert grb.INFEASIBLE == 3

    def test_raises_unavailable_error_when_gurobipy_cannot_be_imported(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # A None entry in sys.modules makes `import gurobipy` raise ImportError.
        monkeypatch.setitem(sys.modules, "gurobipy", None)

        with pytest.raises(GurobiUnavailableError) as excinfo:
            import_gurobi()

        assert "gurobipy is not available" in str(excinfo.value)
        assert isinstance(excinfo.value.__cause__, ImportError)

    def test_unavailable_error_is_caught_by_package_base_class(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setitem(sys.modules, "gurobipy", None)

        with pytest.raises(IISSummarizationError):
            import_gurobi()
