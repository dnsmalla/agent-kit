---
name: result-explanation
description: >
  Explain why a finished optimization run produced its result — binding
  constraints, which inputs pin each output, objective breakdown — via the
  result-explanation skill.
argument-hint: "<model.lp/.mps or .sol> <input/output Excel files>"
disable-model-invocation: true
---

# /result-explanation

Invoke the **`result-explanation`** skill with the Skill tool, then follow
it.

`$ARGUMENTS`: the solved model (`.lp`/`.mps` or `.sol`) plus the input/output
Excel files (or equivalent) the question is about. If a path is missing, ask
for it rather than guessing which run in the project is meant.
