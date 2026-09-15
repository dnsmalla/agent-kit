---
name: solve-tuning
description: >
  Explain a Gurobi solver log and recommend parameter or formulation changes
  to solve faster, prove optimality, or fix numerical trouble, via the
  solve-tuning skill.
argument-hint: "<gurobi.log path> [model.lp/.mps path]"
disable-model-invocation: true
---

# /solve-tuning

Invoke the **`solve-tuning`** skill with the Skill tool, then follow it.

`$ARGUMENTS`: the Gurobi log path, optionally followed by the model file
(`.lp`/`.mps`) when the request also asks about linearization or model size.
If no path was given, ask for the log rather than guessing which file in the
project it is.
