---
name: optimization-advisor
description: >
  Expert advice on formulation, solver selection, parameter tuning,
  decomposition, and anti-pattern detection for a mathematical optimization
  problem, via the optimization-advisor skill.
argument-hint: "<problem description, or model file path>"
disable-model-invocation: true
---

# /optimization-advisor

Invoke the **`optimization-advisor`** skill with the Skill tool, then follow
it.

`$ARGUMENTS`: the problem to advise on — a plain description ("routing
problem with time windows and 500 vehicles"), or a path to an existing
model file (`.lp`/`.mps`/`.py`) to review. If neither was given, ask what
the model is meant to decide before advising.
