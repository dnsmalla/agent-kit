---
name: iis-summarization
description: >
  Diagnose an infeasible Gurobi model and report which constraints conflict
  and what input changes restore feasibility, via the iis-summarization
  skill.
argument-hint: "<model.lp/.mps/.ilp path>"
disable-model-invocation: true
---

# /iis-summarization

Invoke the **`iis-summarization`** skill with the Skill tool, then follow it.

`$ARGUMENTS`: the infeasible model file (`.lp`/`.mps`/`.ilp`). If it names no
path, ask which model is infeasible rather than guessing.
