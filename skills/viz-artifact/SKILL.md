---
name: viz-artifact
description: Use when delivering an analysis result as a shareable visualization — "make a dashboard/report/map for the customer", "visualize this result", "turn this CSV/run output into something the team can open" — and the deliverable should be a self-contained HTML file rather than an app or notebook
---

# Visualization artifact (single-file, offline-first)

Deliver analysis results as **one self-contained HTML file**: data inline,
opens from `file://`, no backend, no build step. The file is an immutable,
git-archivable snapshot that still works when the API, notebook kernel, or
dashboard server is long gone.

## The contract

Every artifact must have:

1. **Inline data** — embed the dataset as a `const APP_DATA = {...}` script
   block. No `fetch()`, no external JSON. (Large data is fine — multi-MB
   files are expected; immutability beats slimness here.)
2. **Answer-first structure** — the conclusion is the title / key-message
   card; supporting detail sits behind interaction (hover, expand, tabs).
3. **Provenance block** — render the metadata that makes the artifact
   auditable: scenario/run id, git branch @ commit, solver + gap (for
   optimization runs), row/order counts, generation date.
4. **Honest-data labeling** — if any number is dummy/mock, a visible
   disclaimer block says exactly what is real and what is not.
5. **Design tokens** — CSS custom properties for color/spacing/type
   (default to the host project's theme tokens; for Japanese-audience
   dashboards use the DADS palette and a `Noto Sans JP` stack with
   `lang="ja"`). Dark mode via `prefers-color-scheme` + localStorage toggle.
6. **Design rules** — apply the `web-design` skill's rules (fade-don't-color
   highlighting, inline SVG icons, legend↔render consistency, no clipped text).

## Archetypes → libraries (all CDN, no bundler)

| Need | Archetype | Library |
|---|---|---|
| KPI summary with parameter sliders/filters | parametric dashboard | React 18 + Babel standalone |
| Charts (trend, distribution, treemap, frontier) | chart page | Plotly |
| Facilities, routes, candidate sites | geo map | Leaflet |
| Scenario side-by-side, matrices | comparison table | vanilla JS + CSS grid |
| Long-form "why" answer with embedded figures | narrative report | vanilla + Plotly |
| Data trustworthiness proof | **checker page** | vanilla |
| Investigation/project status | portal (task graph) | vanilla, hash routing |

The **checker page** archetype deserves emphasis: a page listing the data's
invariants (sum ≡ Σ parts, decompositions reconcile), each with its tolerance,
source file, and pass/fail — run evidence included. Data earns presentation by
passing its checker.

## Workflow

1. **Verify the conclusion first** — REQUIRED: run `verify-conclusion` before
   building anything. Never beautify an unverified claim.
2. Pick the archetype from the table; copy the structure of an existing
   artifact of the same archetype if one exists in the project (consistency
   beats novelty).
3. Embed data + provenance; build; apply tokens and design rules.
4. Check rendered output (screenshot or browser) — especially legend
   consistency and text overflow — before delivering.
5. If the artifact belongs to an ongoing investigation, store it in the
   investigation's folder (`investigations/NN_topic/figures/`) and keep the
   hypothesis trail in `TRACE.md` — including rejected hypotheses, so client
   re-asks get the same answer with the same evidence months later.

## Common mistakes

- Fetching data at runtime — the artifact dies when the source moves.
- Conclusion buried under controls — the viewer should get the answer in the
  first screenful with zero interaction.
- Emoji as icons, legend colors that drift from the rendering, clipped
  Japanese labels — all covered by the web-design rules; check them.
- Shipping a mockup without the dummy-data disclaimer.
