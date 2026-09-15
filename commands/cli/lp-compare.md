---
name: lp-compare
description: >
  Compare two LP files and report differences in objectives and constraints,
  via the lp-compare skill.
argument-hint: "<a.lp> <b.lp>"
disable-model-invocation: true
---

# /lp-compare

Invoke the **`lp-compare`** skill with the Skill tool, then follow it.

`$ARGUMENTS`: the two `.lp` files to compare. If either is missing, ask for
it rather than guessing which two files in the project are meant.
