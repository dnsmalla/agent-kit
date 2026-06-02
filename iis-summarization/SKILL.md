---
name: iis-summarization
description: >
  Diagnose an infeasible Gurobi `.lp` model and produce a plain-language
  report naming which constraints conflict and what input-data changes
  restore feasibility. A Python engine computes the minimal IIS; a
  bundled subagent reads it and writes the Verdict / Why / Fix prose.
when_to_use: >
  Trigger when a user says "model is infeasible", "IIS analysis", "why
  won't my LP solve", or supplies an `.lp` / `.ilp` file and asks which
  constraints conflict and how to fix the input data.
---

# IIS Summarization Skill

Two-stage diagnostic. Python runs Gurobi's `computeIIS` and emits the
reduced IIS. A bundled subagent prompt turns that IIS into a concrete
plain-language Verdict / Why / Fix. The orchestrator splices the agent
output into the template and returns the final report path.

See `README.md` for the broader design, `FLOWCHART.md` for the data
flow, and `agents/summarizer.md` for the summarizer's system prompt.

---

## Orchestration

When invoked with an argument that is either a `.lp` file or a `.ilp`
file, execute these three steps in order.

### Step 1 — Python engine (fast path)

If the argument is a `.ilp`, pass it as `--ilp` and use the paired
`.lp` (same stem) as the positional argument. Run:

```bash
iis-analyze <path/to/model.lp> \
  [--ilp <path/to/model.ilp>] \
  --output-dir <output_dir> \
  --agent-mode
```

`--agent-mode` is the fast path: it runs Steps 1, 2, and 4 only
(compute IIS → parse → Chinneck deletion filter with an early-exit
target/budget). It skips the slower Steps 3 / 3.5 / 5 / 6 / 7, and it
produces a **reduced** `.ilp` sized for the summarizer.

Two knobs control the reduction:

- `--reduce-target 100` — stop Chinneck as soon as the IIS has ≤ N
  constraints (default 100).
- `--reduce-budget 600` — wall-clock cap in seconds; if Chinneck
  can't hit the target in time, the pipeline falls back to a
  **text-level family-collapse** (one representative per
  constraint-name template) so the emitted `.ilp` is always ≤ target
  lines, even when the model's true minimal IIS is larger.

After it returns, the output directory contains:

- `<model>_iis.ilp` — the raw IIS from Gurobi (may be huge).
- `<model>_iis_reduced.ilp` — the reduced `.ilp` for the summarizer;
  this is the file to pass to the agent when it exists.
- `<model>_infeasibility_report.md` — the template report with the
  narrative placeholder still in place.

### Step 2 — Multi-agent summarization

Use 3 parallel summarizer agents, each analyzing the IIS from a
different angle, then a judge agent picks the best.

#### 2a. Build the shared context block

`Read` the prompt at `<skill-root>/agents/summarizer.md` — the skill
root is the folder containing this `SKILL.md`. Take everything after
the `---` separator as `BASE_PROMPT`.

Build the `INVOCATION_BLOCK` that all 3 agents will receive:

```
---

## This invocation

Reduced IIS file (read this): <absolute path to *_iis_reduced.ilp if
it exists, else *_iis.ilp>
Original LP file (optional, for context): <absolute path to *.lp>
feasRelax output: none (--agent-mode skipped Step 7)
```

Then append these sections from the report **if they contain data**
(skip any section that is empty or says "Skipped"):

```
Classifier labels (DATA = infeasible in isolation, STRUCTURE =
conflicts only in combination):
<copy the Diagnosis (Step 5) table from the report, or
 "not available" if Step 5 was skipped>

Default-LB=0 warnings:
<copy the Warning: Default Lower Bound block from the report, or
 "none" if no default-LB variables were flagged>

Root cause hint:
<copy the Root cause (Step 3.5) line from the report, or
 "not isolated" if Step 3.5 did not find one>
```

**Always prefer `<model>_iis_reduced.ilp`** if present in the
output directory. The full `_iis.ilp` may be tens of megabytes on
large models; the reduced one is capped at `--reduce-target` lines.

#### 2b. Spawn 3 summarizer agents in parallel

Launch all 3 as `Agent(subagent_type="general-purpose")` in a
single message (so they run in parallel). Each gets `BASE_PROMPT`
+ `INVOCATION_BLOCK` + a unique lens directive appended at the end:

**Agent A — Arithmetic lens:**
```
Your analysis lens: ARITHMETIC. Focus on the numbers. For every
constraint in the IIS, compute the LHS range from variable bounds
and compare to the RHS. Identify the constraint where the gap
between achievable range and required value is largest — that is
the most constrained point. Use exact coefficients from the .ilp.
Produce only the Root Cause / Background / Alternatives sections.
```

**Agent B — Structure lens:**
```
Your analysis lens: STRUCTURE. Focus on the constraint dependency
graph. Identify which constraints share variables and trace the
chain of implications. Find the single upstream constraint that,
if relaxed, would free the most downstream constraints. Equality
constraints that pin variables to fixed values are the prime
suspects. Produce only the Root Cause / Background / Alternatives
sections.
```

**Agent C — Bound lens:**
```
Your analysis lens: BOUNDS. Focus on variable bounds. Check
whether any variable's lower or upper bound participates in the
infeasibility — especially Gurobi's default LB=0. Check if any
variable is forced to a value outside its feasible range by the
constraint combination. If a bound change would resolve the
conflict, that is the root cause. Produce only the Root Cause /
Background / Alternatives sections.
```

Each agent returns a string starting with `## Root Cause`.

#### 2c. Judge agent — pick the best

Spawn one more `Agent(subagent_type="general-purpose")` with this
prompt:

```
You are a judge evaluating 3 independent analyses of the same
infeasible optimization model. Each analysis identified a root
cause and suggested a fix. Your job is to pick the BEST one.

Read the reduced IIS file: <same path as above>

Then evaluate each analysis on these criteria (score 0-10 each):
1. CORRECTNESS: Does the arithmetic check out? Plug the numbers
   in — is the stated contradiction real?
2. SPECIFICITY: Does it name a specific constraint and value, or
   is it vague?
3. ACTIONABILITY: Is the suggested fix concrete and sufficient to
   resolve the infeasibility?
4. COMPLETENESS: Does it account for all constraints in the IIS,
   or does it ignore some?

--- Analysis A (Arithmetic lens) ---
<paste Agent A output>

--- Analysis B (Structure lens) ---
<paste Agent B output>

--- Analysis C (Bound lens) ---
<paste Agent C output>

---

Return EXACTLY this format:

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

<copy the winning analysis's Root Cause section EXACTLY>

## Background

<copy the winning analysis's Background section EXACTLY>

## Alternatives

<copy the winning analysis's Alternatives section EXACTLY,
or omit if the winner omitted it>
```

The judge agent returns a string containing `## Evaluation` followed
by the winning `## Root Cause` / `## Background` / `## Alternatives`.

#### 2d. Extract the final output

From the judge's response, take everything starting from the SECOND
`## Root Cause` (the copied winner). This is the final narrative.
If the judge output does not contain a clear winner, fall back to
Agent A's output (arithmetic lens is the most reliable default).

### Step 3 — Splice the agent output

The Python-written report contains a single-line narrative placeholder:

```
> Root Cause / Background / Alternatives are produced by the summarizer subagent. Run `/iis-summarization <path>` via Claude Code to populate this section. When run from the bare CLI the report contains only this placeholder and the technical details below.
```

Use the `Edit` tool to replace that **exact line** with the final
narrative from Step 2d. The match string is stable across runs because
the Python template always writes the same placeholder.

Reply to the user with **only the report path** — no summary, no
excerpt of the Root Cause / Background / Alternatives, no follow-up
suggestions. Format:
`Report written to <path>`. The file is the deliverable; chat must
stay short.

---

## Gurobi Best Practices (from official docs)

The skill now incorporates these Gurobi-recommended practices:

- **IIS attribute querying:** After `computeIIS()`, Step 1 queries
  `IISConstr`, `IISLB`, and `IISUB` attributes to capture which
  variable bounds participate in the IIS — not just constraints.
- **Default LB=0 detection:** Gurobi defaults all variable lower bounds
  to 0. The pipeline flags any variables with LB=0 in the IIS, since
  this is a common source of unintentional infeasibility when a variable
  should allow negative values.
- **Pre-screening with IIS Force attributes:** For targeted analysis,
  set `IISConstrForce`, `IISLBForce`, `IISUBForce`, `IISSOSForce`,
  `IISQConstrForce`, `IISGenConstrForce` before calling `computeIIS()`
  to restrict which elements are eligible for inclusion in the IIS.
  Values: 1 = force into IIS, 0 = eligible, -1 = exclude.
- **MIP recommendation:** For large MIP models where IIS is expensive,
  `feasRelaxS(relaxobjtype=2, ...)` minimizes the number of violations
  as a faster alternative. Run the full pipeline (without `--agent-mode`)
  and Step 7 provides these numeric relaxation amounts.

---

## Do not

- Rewrite the agent's output. It is already in final form.
- Run `iis-analyze` without `--agent-mode` unless the user explicitly
  asks for numeric relaxation amounts — the other steps are slow and
  the agent does not use their output.
- Point the subagent at the original `.lp`. It's typically huge (tens
  of MB). Only the reduced `.ilp` is needed.
- Mention free-variable fixes. A variable declared `free` in the
  `.ilp` Bounds section is not the root cause — the agent's prompt
  already enforces this; don't re-introduce it in your own text.

---

## Direct CLI use (bypasses this skill)

`iis-analyze <lp>` without `--agent-mode` runs the full deterministic
pipeline (iterative reduction, Chinneck, feasRelax, etc.) and produces
a report with the narrative placeholder still in place — the
placeholder tells the CLI user how to produce a full report via the
skill.

### Fast pipeline flags (for large models)

```bash
# Auto-activate when |IIS| > 200 (default threshold)
iis-analyze model.lp

# Force fast pipeline on any model size (recommended for 10k+ constraint models)
iis-analyze model.lp --fast-mode

# Custom auto-routing threshold
iis-analyze model.lp --large-model-threshold 50

# Combined with agent-mode
iis-analyze model.lp --agent-mode --fast-mode
```

The `--fast-mode` pipeline runs: rule-based pre-filter (0 solves) →
Farkas dual filter (0 extra solves) → elastic filter/FeasRelax (1 solve)
→ QuickXplain divide-and-conquer (O(k·log n) solves) → verification.
Reduces ~10,000 solver calls to ~50 for any model size.
