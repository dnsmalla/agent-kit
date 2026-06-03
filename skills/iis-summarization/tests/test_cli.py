"""
test_cli.py
───────────
Smoke tests for iis_summarization.cli.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import requires_gurobi

from iis_summarization.cli import main

SKILL_ROOT = Path(__file__).parent.parent
FIXTURES = SKILL_ROOT / "tests" / "fixtures"


def test_cli_help_exits_cleanly() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])
    assert exc_info.value.code == 0


def test_cli_help_documents_agent_mode() -> None:
    import argparse

    from iis_summarization.cli import _build_parser

    parser = _build_parser()
    # Parse --agent-mode to confirm argparse accepts it.
    args = parser.parse_args([str(FIXTURES / "tiny_infeasible.lp"), "--agent-mode"])
    assert args.agent_mode is True
    assert isinstance(parser, argparse.ArgumentParser)


def test_cli_missing_file_returns_nonzero(tmp_path: Path) -> None:
    missing = tmp_path / "nope.lp"
    rc = main([str(missing), "--output-dir", str(tmp_path)])
    assert rc != 0


@requires_gurobi
class TestCLIRun:
    def test_cli_runs_end_to_end(self, tmp_path: Path) -> None:
        rc = main(
            [
                str(FIXTURES / "tiny_infeasible.lp"),
                "--output-dir",
                str(tmp_path),
                "--skip-minimize",
                "--skip-classify",
                "--skip-grouping",
                "--iis-timeout",
                "30",
                "--feasibility-timeout",
                "10",
                "--max-iter",
                "3",
            ]
        )
        assert rc == 0
        reports = list(tmp_path.glob("*_infeasibility_report.md"))
        assert len(reports) == 1
