"""Command-line entry point: ``python -m result_explanation`` / ``result-explain``."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import gurobipy as gp

from .analyzer import AnalysisOptions, run_analysis
from .i18n import resolve_language


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="result-explain",
        description="Explain WHY an optimization run produced its result.",
    )
    p.add_argument("lp_file", help="Path to the solved .lp / .mps model")
    p.add_argument(
        "--input-excel",
        nargs="+",
        default=[],
        metavar="XLSX",
        help="Input data workbook(s) — used to trace RHS/bounds back to cells",
    )
    p.add_argument(
        "--output-excel",
        nargs="+",
        default=[],
        metavar="XLSX",
        help="Result workbook(s) — the reported solution is read from these",
    )
    p.add_argument(
        "--sol",
        metavar="SOL",
        default=None,
        help="Gurobi .sol file (preferred solution source if available)",
    )
    p.add_argument(
        "--focus",
        nargs="+",
        default=[],
        metavar="NAME",
        help="Variable names/patterns the user asked about (substring or glob)",
    )
    p.add_argument(
        "--resolve",
        action="store_true",
        help="Also solve with Gurobi: adds shadow prices, reduced costs, "
        "and an optimality check of the reported solution",
    )
    p.add_argument(
        "--top-k", type=int, default=12, help="Max driver variables explained in depth (default 12)"
    )
    p.add_argument(
        "--time-limit",
        type=float,
        default=300.0,
        help="Gurobi TimeLimit when solving (default 300s)",
    )
    p.add_argument(
        "--output-dir",
        "-o",
        default=None,
        help="Report directory (default: the run's <debug>/result_explanation/)",
    )
    p.add_argument(
        "--lang",
        default="auto",
        help="Report language: auto (default — detect OS locale), en, or ja",
    )
    p.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )
    options = AnalysisOptions(
        input_excels=[Path(p) for p in args.input_excel],
        output_excels=[Path(p) for p in args.output_excel],
        sol_file=Path(args.sol) if args.sol else None,
        focus=args.focus,
        resolve=args.resolve,
        top_k=args.top_k,
        time_limit=args.time_limit,
        output_dir=Path(args.output_dir) if args.output_dir else None,
        language=resolve_language(args.lang),
    )
    try:
        report_path = run_analysis(args.lp_file, options)
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except gp.GurobiError as exc:
        print(
            f"error: Gurobi could not process the model ({exc}). "
            "Check the license and that the .lp/.mps file is valid.",
            file=sys.stderr,
        )
        return 2
    print(report_path)
    return 0
