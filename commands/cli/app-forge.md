---
name: app-forge
description: >
  Generate a whole app from an idea through the app-forge pipeline — web
  research, persona council, spec, plan, build, verify, report — with two
  approval gates. Resumes a run when given an app directory.
argument-hint: "<app idea | path to an app dir with .forge/>"
---

# /app-forge

Invoke the **`app-forge`** skill with the Skill tool, then follow it. Do not
design or scaffold the app by hand — every stage, gate, and budget lives in
the skill.

## Routing the argument

| `$ARGUMENTS` looks like | Do this |
|---|---|
| nothing | Ask one question: what the app is for and who uses it. |
| a path containing `.forge/state.json` | **Resume** that run — follow the skill's *Resume* section. |
| anything else | **New run** — treat it as the idea and start at stage 0 (Intake). |

## Never

- Skip Gate 1 (spec) or Gate 2 (plan), even when asked to "just build it".
- Write outside the confirmed target directory, or into the current
  repository when it already holds code.
- Report the app done without the verify table's real command output.
