"""End-to-end regression test: synthetic 2-product plan, full pipeline."""

import json
from pathlib import Path

import pytest

gp = pytest.importorskip("gurobipy")
from openpyxl import Workbook

from result_explanation.analyzer import AnalysisOptions, run_analysis


@pytest.fixture()
def fixture_dir(tmp_path: Path) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Capacity"
    ws.append(["Resource", "Hours available"])
    ws.append(["machine", 80])
    ws2 = wb.create_sheet("Demand")
    ws2.append(["Product", "Max demand", "Profit per unit", "Hours per unit"])
    ws2.append(["A", 50, 3, 1.0])
    ws2.append(["B", 60, 2, 0.5])
    wb.save(tmp_path / "input.xlsx")

    env = gp.Env(empty=True)
    env.setParam("OutputFlag", 0)
    env.start()
    m = gp.Model("plan", env=env)
    x_a = m.addVar(name="make_A", lb=0)
    x_b = m.addVar(name="make_B", lb=0)
    m.addConstr(1.0 * x_a + 0.5 * x_b <= 80, name="machine_hours")
    m.addConstr(x_a <= 50, name="demand_A")
    m.addConstr(x_b <= 60, name="demand_B")
    m.setObjective(3 * x_a + 2 * x_b, gp.GRB.MAXIMIZE)
    m.write(str(tmp_path / "model.lp"))
    m.optimize()

    wb = Workbook()
    ws = wb.active
    ws.append(["Variable", "Value"])
    ws.append(["make_A", x_a.X])
    ws.append(["make_B", x_b.X])
    ws.append(["Total profit", m.ObjVal])
    wb.save(tmp_path / "output.xlsx")
    return tmp_path


def _run(fixture_dir: Path, **kwargs) -> dict:
    options = AnalysisOptions(
        input_excels=[fixture_dir / "input.xlsx"],
        output_excels=[fixture_dir / kwargs.pop("output_name", "output.xlsx")],
        output_dir=fixture_dir / "out",
        **kwargs,
    )
    report = run_analysis(fixture_dir / "model.lp", options)
    facts = json.loads((fixture_dir / "out" / "model_facts.json").read_text())
    return {"report": report, "facts": facts}


def test_consistent_run_explained(fixture_dir: Path):
    result = _run(fixture_dir, resolve=True, focus=["make_A"])
    facts = result["facts"]
    assert facts["meta"]["coverage_pct"] == 100.0
    assert facts["binding_summary"]["n_binding"] == 3
    assert facts["binding_summary"]["n_violated"] == 0
    assert not facts["consistency"]["objective_mismatch"]
    assert facts["consistency"]["optimality_gap_vs_resolve"] == pytest.approx(0.0)
    # demand_A RHS traced to the input workbook
    make_a = next(d for d in facts["drivers"] if d["variable"] == "make_A")
    demand_a = next(
        c for c in make_a["binding_constraints"] if c["constraint"] == "demand_A"
    )
    assert demand_a["rhs_source"]["found"]
    assert demand_a["rhs_source"]["cells"][0]["sheet"] == "Demand"
    assert demand_a["shadow_price"] == pytest.approx(3.0)
    # report contains the splice placeholder
    text = result["report"].read_text()
    assert "produced by the summarizer subagent" in text


def test_violated_output_flagged(fixture_dir: Path):
    wb = Workbook()
    ws = wb.active
    ws.append(["Variable", "Value"])
    ws.append(["make_A", 70.0])  # violates demand_A and machine_hours
    ws.append(["make_B", 60.0])
    wb.save(fixture_dir / "output_bad.xlsx")
    facts = _run(fixture_dir, output_name="output_bad.xlsx")["facts"]
    violated = {v["name"] for v in facts["violated_constraints"]}
    assert violated == {"machine_hours", "demand_A"}


def test_sol_file_preferred(fixture_dir: Path):
    (fixture_dir / "model.sol").write_text(
        "# Objective value = 270\nmake_A 50\nmake_B 60\n"
    )
    facts = _run(fixture_dir, sol_file=fixture_dir / "model.sol")["facts"]
    assert facts["meta"]["coverage_pct"] == 100.0
    assert facts["consistency"]["reported_objective"] == pytest.approx(270.0)
    assert facts["binding_summary"]["n_violated"] == 0
