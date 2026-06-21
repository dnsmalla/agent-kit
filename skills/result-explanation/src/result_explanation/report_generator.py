"""Render the Markdown report. The narrative placeholder between the summary
markers is replaced by the summarizer subagent's output when the skill is run
via Claude Code; the deterministic technical sections live in a collapsible
``<details>`` block. All Python-written text is localized via ``i18n``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import i18n

PLACEHOLDER = (
    "> Verdict / Why / What-Would-Change-It are produced by the summarizer "
    "subagent. Run `/result-explanation <path>` via Claude Code to populate "
    "this section. When run from the bare CLI the report contains only this "
    "placeholder and the technical details below."
)

# サマリ領域を囲む言語非依存のアンカー。抽出・スプライス・引き継ぎはこの
# マーカー間を対象とするため、見出しの多言語化や下の <details> 再構成の影響を
# 受けない。
SUMMARY_START = "<!-- result-explanation:summary:start -->"
SUMMARY_END = "<!-- result-explanation:summary:end -->"


def _fmt(x) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:,.4g}"
    return str(x)


def _cells(source: dict[str, Any], language: str) -> str:
    if not source or not source.get("found"):
        return i18n.tr(language, "cells_not_found")
    parts = [
        f"{c['file']} › {c['sheet']}!{c['cell']}"
        + (
            f" ({c['row_label']} / {c['col_header']})"
            if c.get("row_label") or c.get("col_header")
            else ""
        )
        for c in source["cells"]
    ]
    suffix = i18n.tr(language, "cells_ambiguous") if source.get("ambiguous") else ""
    return "; ".join(parts) + suffix


def _sense_label(language: str, sense: str) -> str:
    key = {"minimize": "sense_minimize", "maximize": "sense_maximize"}.get(sense)
    return i18n.tr(language, key) if key else sense


def _at_label(language: str, at: str) -> str:
    key = f"at_{at}"
    return i18n.tr(language, key) if i18n.has(key) else at.replace("_", " ")


def _technical_sections(facts: dict[str, Any], language: str) -> list[str]:
    """折りたたみ <details> に入れる技術セクション（実行サマリ〜拘束制約概要）。"""
    meta = facts["meta"]
    cons = facts["consistency"]
    obj = facts["objective_breakdown"]
    summ = facts["binding_summary"]
    lines: list[str] = []

    lines.append(f"## {i18n.tr(language, 'run_summary_header')}")
    lines.append("")
    lines.append("| | |")
    lines.append("|---|---|")
    mip = i18n.tr(language, "mip_suffix") if meta["is_mip"] else ""
    model_value = i18n.tr(
        language,
        "rs_model_value",
        n_vars=meta["n_vars"],
        n_constrs=meta["n_linear_constrs"],
        mip=mip,
    )
    lines.append(f"| {i18n.tr(language, 'rs_model')} | {model_value} |")
    lines.append(
        f"| {i18n.tr(language, 'rs_obj_sense')} | {_sense_label(language, meta['obj_sense'])} |"
    )
    lines.append(f"| {i18n.tr(language, 'rs_solution_source')} | {meta['solution_source']} |")
    lines.append(
        f"| {i18n.tr(language, 'rs_var_coverage')} | "
        f"{meta['n_values']}/{meta['n_vars']} ({meta['coverage_pct']:.1f}%) |"
    )
    conf = meta.get("analysis_confidence")
    if conf:
        label = i18n.tr(language, f"confidence_{conf['level']}")
        reasons = f" — {'; '.join(conf['reasons'])}" if conf.get("reasons") else ""
        lines.append(f"| {i18n.tr(language, 'rs_confidence')} | {label}{reasons} |")
    lines.append(f"| {i18n.tr(language, 'rs_computed_obj')} | {_fmt(obj['computed_objective'])} |")
    if cons.get("reported_objective") is not None:
        lines.append(
            f"| {i18n.tr(language, 'rs_reported_obj')} | {_fmt(cons['reported_objective'])} |"
        )
    lines.append("")

    lines.append(f"## {i18n.tr(language, 'consistency_header')}")
    lines.append("")
    if cons.get("objective_mismatch"):
        lines.append(
            i18n.tr(
                language,
                "obj_mismatch",
                r=_fmt(cons["reported_objective"]),
                c=_fmt(obj["computed_objective"]),
            )
        )
    if facts["violated_constraints"]:
        lines.append(i18n.tr(language, "violated_intro", n=summ["n_violated"]))
        lines.append("")
        lines.append(i18n.tr(language, "violated_table_header"))
        lines.append("|---|---|---|---|---|")
        for v in facts["violated_constraints"]:
            lines.append(
                f"| `{v['name']}` | {v['sense']} | {_fmt(v['rhs'])} | "
                f"{_fmt(v['activity'])} | {_fmt(-v['slack'])} |"
            )
    elif summ["n_violated"] == 0 and not cons.get("objective_mismatch"):
        key = (
            "satisfied_with_obj"
            if cons.get("reported_objective") is not None
            else "satisfied_no_obj"
        )
        lines.append(i18n.tr(language, key))
    lines.append("")

    lines.append(f"## {i18n.tr(language, 'objective_breakdown_header')}")
    lines.append("")
    lines.append(i18n.tr(language, "obj_table_header"))
    lines.append("|---|---|---|---|")
    for fam in obj["families"]:
        lines.append(
            f"| `{fam['family']}` | {_fmt(fam['total'])} | {fam['n_vars']} | "
            f"`{fam['example_var']}` = {_fmt(fam['example_value'])} |"
        )
    if obj["n_families_total"] > len(obj["families"]):
        lines.append(
            i18n.tr(language, "obj_more_families", n=obj["n_families_total"] - len(obj["families"]))
        )
    lines.append("")

    lines.append(f"## {i18n.tr(language, 'drivers_header')}")
    lines.append("")
    for d in facts["drivers"]:
        lines.append(f"### `{d['variable']}` = {_fmt(d['value'])}")
        lines.append("")
        lines.append(
            i18n.tr(
                language,
                "driver_status",
                at=_at_label(language, d["at"]),
                lb=_fmt(d["lb"]),
                ub=_fmt(d["ub"]),
                contrib=_fmt(d["contribution"]),
            )
        )
        if "bound_source" in d:
            lines.append(
                i18n.tr(language, "driver_bound_traced", cells=_cells(d["bound_source"], language))
            )
        if "reduced_cost" in d:
            lines.append(i18n.tr(language, "driver_reduced_cost", rc=_fmt(d["reduced_cost"])))
        if "obj_coeff_range" in d:
            lo, hi = d["obj_coeff_range"]
            lines.append(i18n.tr(
                language, "driver_obj_range",
                coeff=_fmt(d["obj_coeff"]), lo=_fmt(lo), hi=_fmt(hi),
            ))
        if d["binding_constraints"]:
            lines.append(i18n.tr(language, "driver_binding_intro"))
            for c in d["binding_constraints"]:
                extra = (
                    i18n.tr(language, "driver_shadow", sp=_fmt(c["shadow_price"]))
                    if "shadow_price" in c
                    else ""
                )
                if "rhs_valid_range" in c:
                    lo, hi = c["rhs_valid_range"]
                    extra += i18n.tr(language, "rhs_valid_range", lo=_fmt(lo), hi=_fmt(hi))
                body = c.get("expression") or f"{c['sense']} {_fmt(c['rhs'])}"
                rhs_from = i18n.tr(language, "rhs_from", cells=_cells(c["rhs_source"], language))
                lines.append(f"  - `{c['constraint']}`: `{body}`{extra} — {rhs_from}")
        elif d["at"] == "interior":
            lines.append(i18n.tr(language, "driver_interior_note"))
        lines.append("")

    lines.append(f"## {i18n.tr(language, 'binding_overview_header')}")
    lines.append("")
    lines.append(
        i18n.tr(
            language,
            "binding_overview_line",
            nb=summ["n_binding"],
            ns=summ["n_slack"],
            nv=summ["n_violated"],
            nu=summ["n_not_evaluable"],
        )
    )
    if facts["other_binding_constraints"]:
        lines.append("")
        lines.append(i18n.tr(language, "other_binding_intro"))
        lines.append("")
        for c in facts["other_binding_constraints"]:
            extra = (
                i18n.tr(language, "driver_shadow", sp=_fmt(c["shadow_price"]))
                if "shadow_price" in c
                else ""
            )
            rhs_from = i18n.tr(language, "rhs_from", cells=_cells(c["rhs_source"], language))
            lines.append(
                f"- `{c['constraint']}` ({c['sense']} {_fmt(c['rhs'])}{extra}) — {rhs_from}"
            )
    return lines


def render(facts: dict[str, Any], lp_path: Path, language: str | None = None) -> str:
    """レポートを描画する。言語は引数 > ``meta['language']`` > 英語の順で解決。"""
    meta = facts["meta"]
    lang = language or meta.get("language") or i18n.DEFAULT_LANGUAGE

    lines: list[str] = []
    lines.append(f"# {i18n.tr(lang, 'report_title')} — `{lp_path}`")
    lines.append("")
    if meta.get("generated_at"):
        lines.append(f"*{i18n.tr(lang, 'generated_label')}: {meta['generated_at']}*")
        lines.append("")
    lines.append("---")
    lines.append("")

    # 説明（サマリ）— マーカーで囲み、可視部の外でも安定して抽出/差し替え可能。
    lines.append(f"## {i18n.tr(lang, 'explanation_header')}")
    lines.append("")
    lines.append(SUMMARY_START)
    lines.append(PLACEHOLDER)
    lines.append(SUMMARY_END)
    lines.append("")
    lines.append("---")
    lines.append("")

    # 技術詳細（制約の説明を含む）は折りたたみセクションに格納。
    lines.append("<details>")
    lines.append(f"<summary><strong>{i18n.tr(lang, 'tech_details_summary')}</strong></summary>")
    lines.append("")
    lines.extend(_technical_sections(facts, lang))
    lines.append("")
    lines.append("</details>")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"*{i18n.tr(lang, 'report_footer')}*")
    lines.append("")
    return "\n".join(lines)


def extract_explanation(report_text: str) -> str | None:
    """既存レポートのサマリ領域（マーカー間）の本文を返す。

    本文がプレースホルダのまま（＝サマリ未スプライス）なら ``None``。引き継ぎ
    注記（``regen_note``／全対応言語）の行は除去して返すため、複数回再実行しても
    注記が重複しない。マーカーで区切るため、見出しの多言語化や <details> 構成の
    影響を受けない。
    """
    lines = report_text.splitlines()
    start = end = None
    for i, line in enumerate(lines):
        if line.strip() == SUMMARY_START:
            start = i + 1
        elif line.strip() == SUMMARY_END:
            end = i
            break
    if start is None or end is None or end < start:
        return None
    notes = i18n.all_translations("regen_note")
    body = "\n".join(ln for ln in lines[start:end] if ln.strip() not in notes).strip()
    if not body or body == PLACEHOLDER:
        return None
    return body


def write_outputs(
    facts: dict[str, Any], lp_path: Path, output_dir: Path, language: str | None = None
) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = lp_path.stem
    facts_path = output_dir / f"{stem}_facts.json"
    report_path = output_dir / f"{stem}_result_explanation.md"
    report_text = render(facts, lp_path, language)
    # 再実行時、既にスプライス済みのサマリがあれば引き継ぐ（技術セクションのみ
    # 作り直す）。バイナリの再実行や検証実行でサマリが消えるのを防ぐ。
    if report_path.exists():
        preserved = extract_explanation(report_path.read_text())
        if preserved is not None:
            lang = language or facts["meta"].get("language") or i18n.DEFAULT_LANGUAGE
            note = i18n.tr(lang, "regen_note")
            report_text = report_text.replace(PLACEHOLDER, f"{preserved}\n\n{note}", 1)
    facts_path.write_text(json.dumps(facts, indent=1, default=str))
    report_path.write_text(report_text)
    return report_path, facts_path
