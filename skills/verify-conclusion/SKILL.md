---
name: verify-conclusion
description: Use when an analytical conclusion is about to be presented, visualized, or sent to a stakeholder — "the result shows X", "CO2/cost went up/down", "scenario A beats B" — especially before building charts/reports on top of it, or when the user asks "is this conclusion right?"
---

# Verify conclusion (反証 — refute before you render)

Attack a conclusion **before** investing in its presentation. Visualizing a
wrong conclusion beautifully is the worst failure mode: the polish makes it
more convincing. Assume the claim is wrong and try to break it; it earns
presentation only if the attacks fail.

## When to use

- An analysis produced a headline claim ("switching saves 10.5B yen/year",
  "CO2 drops 5.6%") and the next step is a chart, report, or customer answer.
- Comparing scenarios/runs where a sign error or preset mix-up would flip the
  recommendation.
- The user asks to double-check a result, or a number "feels" surprising.

Not for code changes (use code-review) or for "did I finish the task"
(use verification-before-completion). This skill judges *claims about data*.

## The four attack angles

Dispatch **four parallel subagents**, one per angle, each prompted to REFUTE
the claim (not to confirm it). Give each the claim, the data sources, and how
the analysis was produced.

| # | Angle | The attack |
|---|---|---|
| 1 | **Logical leap** | Does the conclusion actually follow? Are there unstated assumptions between evidence and claim? |
| 2 | **Data mismatch** | Do the cited numbers exist in the source data — same units, filters, time window, scenario/preset? Recompute the key figure independently. |
| 3 | **Excess degrees of freedom** | Could a different (equally defensible) parameter, baseline, or aggregation choice flip the result? Try one. |
| 4 | **Measurement trap** | Does the metric itself mislead — denominator choice, baseline period, survivorship, mix shift, double counting? |

Each agent returns: `refuted | weakened | survives`, with the specific
evidence (file/cell/query) for its verdict.

## Judging

- Any **refuted** with reproducible evidence → the conclusion is wrong or
  underdetermined. Fix the analysis first; do not soften the wording and ship.
- **Weakened** → the claim ships only with its caveat stated next to it.
- All four **survive** → proceed to visualize; record the survived attacks
  (they become the "why you can trust this" notes in the artifact).

Report honestly: if the conclusion flipped, lead with that — a flipped sign
found here is the skill working, not a failure.

## Output shape

```
Claim: <one sentence, with the number>
Verdicts: logic=survives, data=REFUTED, dof=survives, metric=weakened
Evidence: <the one decisive finding per non-surviving angle>
Disposition: fix-analysis | ship-with-caveat | ship
```

## Common mistakes

- Prompting agents to "check" instead of "refute" — confirmation comes back.
- Running the angles serially in one context — they anchor on each other;
  independence is the point.
- Treating a flipped conclusion as embarrassing and re-running until it
  agrees — the first refutation with evidence stands until the analysis is fixed.
