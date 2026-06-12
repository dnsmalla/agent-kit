# Findings: "Claude Code × 可視化" presentation (2026-06-12)

Source: `~/Downloads/presentation/` — an 11-slide Japanese deck ("可視化づくりを
『仕組み』にする" — *make visualization-building a mechanism*) plus 28 embedded
single-file HTML visualizations from a real 4-month logistics/CO2 optimization
engagement (29 skills, 205 memory files, 7 hooks, 91 visualizations, 58 days of
self-measurement). This doc captures only the **special or new** ideas worth
absorbing into our system, and what we adopted from each.

## 1. Pre-visualization refutation (反証) — the biggest finding

Before any chart is made, the *conclusion* is attacked by four parallel agents,
each assigned one named failure mode:

1. **Logical leap** — does the claim actually follow from the analysis?
2. **Data mismatch** — do the cited numbers exist in the source data, same units/filters?
3. **Excess degrees of freedom** — could other parameter choices flip the result?
4. **Measurement trap** — does the metric itself mislead (denominator, baseline, survivorship)?

A conclusion survives only if the refutations are themselves unconvincing. In
their case study this **flipped a CO2 conclusion from +1.95% to −5.6%** (wrong
preset caught) before a single chart existed — and surfaced a co-benefit
(−10.5B yen/year) that became the headline. Visualizing a wrong conclusion
beautifully is the worst failure mode; this prevents it structurally.

**Adopted:** new `verify-conclusion` skill (review family).

## 2. Rejected-hypothesis archiving (workbench TRACE.md)

Each investigation lives in a numbered folder (`investigations/19_…/`) with
`README.md` (origin → sources → conclusion), **`TRACE.md` — the hypothesis
trail including every *rejected* hypothesis and why**, plus `notes/`,
`figures/`, `data/`. The null results are kept deliberately: when a client
re-asks months later, the same conclusion is reproduced with the same
due-diligence trail, and dead ends are never re-explored.

**Adopted:** documented as the investigation convention inside the new
`viz-artifact` skill's workflow notes (a full workbench skill can follow if we
start running investigations through it).

## 3. Single-file, offline-first visualization artifacts

All 28 embeds share one engineering contract:

- **One self-contained HTML file** — data inline as a `const APP_DATA = {...}`
  block, no fetch/back-end; opens from `file://`; immutable snapshot that's
  git-archivable and survives API/tooling churn.
- **Provenance metadata block** rendered in the artifact: scenario id, git
  branch @ commit, solver + gap, row counts. The artifact carries its own
  audit trail.
- **DADS design tokens** (Japan Digital Agency dashboard guidelines) as CSS
  custom properties; Noto Sans JP stack; `lang="ja"`; dark mode via
  `prefers-color-scheme` + localStorage.
- **Answer-first structure** — conclusion in the title/key-message card,
  detail behind interaction.
- **Mockups labeled as mockups** — a visible disclaimer block ("coordinates
  real, numbers dummy") whenever data is not real.
- Libraries by archetype: React+Babel for parametric dashboards, Plotly for
  charts, Leaflet for geo, vanilla for matrices/portals — all CDN, no bundler.

**Adopted:** new `viz-artifact` skill (design family) codifying this contract.

## 4. Codified design rules (作法) — review feedback becomes automation

Four concrete rules, each born from a real review comment, now enforced
automatically in their pipeline:

1. **Highlight by fading the rest**, not by adding color to the selection.
2. **Icons are inline SVG with `currentColor`**, never emoji (theming + cross-platform consistency).
3. **The legend must use the exact symbol/color the rendering uses.**
4. **Text overflow is a build-time failure** — actual text width measured
   (PIL.ImageFont) against its box; overflow fails the build instead of
   shipping clipped labels.

The meta-pattern matters more than the rules: *every human review comment is
converted into a rule a machine checks*, so quality scales without a reviewer
in the loop.

**Adopted:** rules added to our `web-design` skill; the meta-pattern noted there.

## 5. Verification-as-HTML (inv_checker pattern)

A "dashboard" that is actually a test report: 8 data invariants (sum ≡ Σ parts,
decompositions reconcile, tolerances stated per check), each citing its source
CSV and the MR that motivated it, with run evidence ("8/8 pass on 2 dirs").
Data earns the right to be presented by passing its checker. CI-in-HTML.

**Adopted:** captured as an artifact archetype in `viz-artifact`.

## 6. Token cost decomposed like a real cost (their Layer 5)

They split spend into four sources — fixed per-session input (43k tok), history
re-transmission (33 sessions >200k), tool-output re-input, output tokens
(~1k/turn) — each paired with a tactic (compress index, task-unit `/clear`,
delegate exploration to small models, effort tuning), **with a pre-agreed
quality-regression rollback order**. We already did the fixed-input compression
on this repo (5.2k → 4.1k description tokens); the pre-specified rollback
sequence guarded by quality KPIs is the part we hadn't articulated.

**Noted** here; no mechanism change yet.

## 7. Other mechanisms worth knowing (not adopted now)

- **Self-measurement KPIs**: completion rate / friction density / recurrence
  rate, auto-classified 2×/week, 28-day rolling window, regression alerts.
- **Stop-hook write-back**: a background pass extracts learnings from the
  transcript into memory files after each session ("memory grows while you
  sleep") — our claude-hook already does a variant of this.
- **Daily codebase quiz** with understanding-freshness decay on code change.
- **Portal as task graph**: the project portal is a numbered-step status
  tracker (done/in-progress/todo) with embedded artifacts, not a file index.

## Adoption summary

| Finding | Action in this repo |
|---|---|
| Pre-viz refutation (4 attack angles) | **New skill** `skills/verify-conclusion/` |
| Single-file artifact contract + archetypes + provenance + checker pattern | **New skill** `skills/viz-artifact/` |
| 4 design rules + review-comment→rule meta-pattern | **Updated** `skills/web-design/` |
| Workbench TRACE.md convention | Documented in `viz-artifact`; candidate future skill |
| Token-source decomposition w/ rollback order | This doc, §6 |
