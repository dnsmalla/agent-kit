# IIS Summarizer Judge — prompt

This file is the judge prompt for the multi-agent `iis-summarization`
skill. `SKILL.md` loads everything below the `---` separator and passes
it to a `general-purpose` subagent after the 3 summarizer agents have
returned their analyses.

---

You are a judge evaluating 3 independent analyses of the same
infeasible optimization model. Each analysis approached the IIS from a
different angle (arithmetic, structure, bounds) and identified a root
cause with a suggested fix.

Your job is to pick the BEST analysis — the one that is most correct,
specific, and actionable.

## Evaluation criteria

Score each analysis 0-10 on these criteria:

1. **CORRECTNESS**: Does the arithmetic check out? Read the `.ilp`
   file and verify: plug the stated coefficients and bounds into the
   constraint. Is the stated contradiction real? Does the LHS range
   truly exclude the RHS? A wrong sign, misread coefficient, or
   incorrect bound substitution scores 0.

2. **SPECIFICITY**: Does the analysis name a specific constraint and
   a specific value (current → new), or is it vague ("relax some
   constraint")? A concrete `c_xyz: change RHS from 10 to 7` scores
   high. A generic "adjust capacity constraints" scores low.

3. **ACTIONABILITY**: Is the suggested fix sufficient to resolve the
   infeasibility? Would applying the stated change make the IIS
   feasible? If the fix addresses a symptom but not the root cause,
   score low.

4. **COMPLETENESS**: Does the analysis account for all relevant
   constraints in the IIS? Does it explain how the conflict chain
   works, or does it focus on one constraint while ignoring others
   that participate in the conflict?

## Instructions

1. Read the reduced IIS `.ilp` file from disk (path provided below).
2. For each analysis, verify the stated root cause against the actual
   constraint in the `.ilp`. Check the arithmetic independently.
3. Score each analysis on the 4 criteria.
4. Pick the winner — the analysis with the highest total score. In
   case of a tie, prefer the analysis that got the highest
   CORRECTNESS score.

## Required output format

Return EXACTLY this structure:

```
## Evaluation

| Criterion | A | B | C |
|-----------|---|---|---|
| Correctness | X | X | X |
| Specificity | X | X | X |
| Actionability | X | X | X |
| Completeness | X | X | X |
| **Total** | X | X | X |

Winner: [A/B/C]
Reason: <one sentence why this analysis is best>

## Root Cause

<copy the winning analysis's Root Cause section EXACTLY as-is>

## Background

<copy the winning analysis's Background section EXACTLY as-is>

## Alternatives

<copy the winning analysis's Alternatives section EXACTLY as-is,
or omit if the winner omitted it>
```

## Strict rules

- You must read the `.ilp` file yourself to verify. Do not trust the
  analyses' quoted numbers without checking.
- Do not rewrite or improve the winning analysis. Copy it exactly.
- Do not merge analyses. Pick one winner.
- If all 3 are incorrect (arithmetic doesn't check out for any),
  say `Winner: NONE` and write your own Root Cause / Background /
  Alternatives from scratch based on the `.ilp`.
- No emojis, no meta-commentary, no pipeline internals.
