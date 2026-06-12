---
name: result-explanation
description: >
  Explain WHY a finished optimization run produced the result it did. Given
  the solved `.lp` / `.mps` model plus the run's input Excel files and output
  Excel (or `.sol`) files, a Python engine finds the binding constraints that
  pin each key output value, traces the limiting numbers back to specific
  input Excel cells, breaks down the objective, and verifies the output
  actually satisfies the model; a bundled subagent then writes a plain-language
  Verdict / Why / What-Would-Change-It. Use this whenever a user asks "why is
  the output like this", "why did the optimizer choose X", "why is production
  only N", "explain this result", "is this output correct given the inputs",
  or supplies an optimization run's lp + input/output files asking what drove
  the numbers — even if they never say "binding constraint" or "dual". Not for
  infeasible models (use iis-summarization for those).
---

# Result Explanation Skill

Two-stage diagnostic, same shape as `iis-summarization`. Python does ALL the
analysis and emits a compact `facts.json`; a summarizer subagent turns those
facts into prose; the orchestrator splices the prose into the report. The LLM
never reads the LP or the Excel files — that is what keeps token usage low.

See `README.md` for design, `agents/summarizer.md` for the subagent prompt.

---

## Orchestration

When invoked with an `.lp` / `.mps` model plus input/output files, execute
these three steps in order. `<skill-root>` is the folder containing this
SKILL.md.

### Step 1 — Python engine

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<skill-root>/src \
python -m result_explanation <path/to/model.lp> \
  --input-excel <in1.xlsx> [<in2.xlsx> ...] \
  --output-excel <out.xlsx> [...] \
  [--sol <model.sol>] \
  [--focus <var-or-pattern> ...] \
  [--resolve]
```

- Pass every input workbook the user mentions via `--input-excel` and every
  result workbook via `--output-excel`. If a Gurobi `.sol` exists, pass it via
  `--sol` — it is the most reliable solution source.
- If the user's question names specific outputs ("why is production for
  plant 2 so low?"), pass the matching variable names or substrings via
  `--focus` so they are explained in depth (e.g. `--focus prod plant2`).
  Substring and glob matching are both supported.
- Add `--resolve` when the user asks "is this optimal?", "what should I
  change?", or wants quantified levers — it re-solves with Gurobi and adds
  shadow prices, reduced costs, and an optimality gap. Otherwise omit it; the
  default path reads existing files only and needs no solver license time.
- The engine auto-falls back to a solve if it cannot read enough variable
  values from the provided files (coverage < 30%) — that is expected, not an
  error.
- Do not pass `--output-dir` unless the user asks: everything lands in
  `result_explanation/` next to the model file.

After it returns, the output directory contains:

- `<model>_facts.json` — compact facts for the summarizer (a few KB).
- `<model>_result_explanation.md` — the report with the narrative
  placeholder still in place.

### Step 2 — Summarizer subagent

1. `Read` the prompt at `<skill-root>/agents/summarizer.md`. Take everything
   after the `---` separator as the prompt body.
2. Spawn `Agent(subagent_type="general-purpose", prompt=<body>)` where
   `<body>` is the prompt from (1) followed by:

   ```
   ---

   ## This invocation

   Facts file (read this, and ONLY this): <absolute path to *_facts.json>
   User's question, verbatim: <the user's original question>
   ```

   Pass ONLY the facts file path. Never point the subagent at the `.lp` or
   the Excel files — they can be tens of MB and the facts file already
   contains every number the prose needs.

The subagent returns a string starting with `## Verdict` containing exactly
three sections: `## Verdict`, `## Why`, `## What Would Change It`.

### Step 3 — Splice the agent output

The report contains this single-line placeholder:

```
> Verdict / Why / What-Would-Change-It are produced by the summarizer subagent. Run `/result-explanation <path>` via Claude Code to populate this section. When run from the bare CLI the report contains only this placeholder and the technical details below.
```

Use the `Edit` tool to replace that **exact line** with the agent's output.
The match string is stable — the Python template always writes the same
placeholder.

Reply to the user with **only the report path** — no summary, no excerpt, no
follow-up suggestions. Format: `Report written to <path>`. The file is the
deliverable; chat must stay short.

---

## Consistency findings outrank explanation

If the engine reports violated constraints or an objective mismatch
(`consistency.objective_mismatch`), the run's output does not actually match
the model. The summarizer prompt already makes the Verdict lead with that —
do not soften it or reorder it. Explaining an inconsistent result as if it
were valid is the one way this skill can actively mislead.

## Do not

- Rewrite the agent's output. It is already in final form.
- Read the `.lp` or Excel files yourself to "add color" — the facts file is
  the contract, and reading the big files burns the tokens this design saves.
- Run with `--resolve` by default. It costs a full solve; the algebraic path
  answers "why is the result this" without it.
- Use this skill on an INFEASIBLE model — route that to `iis-summarization`.

---

## Direct CLI use (bypasses this skill)

`python -m result_explanation <lp> --input-excel ... --output-excel ...` runs
the full deterministic pipeline and produces the report with the placeholder
still in place. Useful flags: `--focus`, `--resolve`, `--top-k N`,
`--time-limit SEC`, `--log-level DEBUG`.

Notes for operators:
- MIPs: shadow prices come from the fixed model (integers fixed at their
  solution values) — the standard Gurobi recipe; interpret them as marginal
  values *given the integer decisions*.
- Quadratic / SOS / general constraints are counted in the run summary but
  not analyzed for binding-ness in v1; the report says so.
- Provenance matches input cells by value (0, 1, -1 skipped as too common);
  a value appearing in many cells is flagged ambiguous rather than guessed.
