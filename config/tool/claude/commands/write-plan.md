---
description: "Alias of /plan — same canonical pipeline. Kept for backward compatibility."
---

# /write-plan — Alias

This command is an **alias of [/plan](.claude/commands/plan.md)**.

The canonical plan pipeline (project `manager_orchestrator` chain + vendored superpowers `brainstorming` and `writing-plans` skills) lives in `plan.md`. This file exists only so older muscle memory and references to `/write-plan` keep working.

## What to do

1. Read [.claude/commands/plan.md](.claude/commands/plan.md).
2. Treat `$ARGUMENTS` as a goal/spec and execute the canonical pipeline with **`--skip-brainstorm`** prepended — i.e., run `/plan --skip-brainstorm $ARGUMENTS`.

This matches upstream `/write-plan` semantics: plan-only, no brainstorm. If the user wanted brainstorm too, they should use [/plan](.claude/commands/plan.md) directly.

This is **not** a pure alias — there's a documented semantic mismatch (the `--skip-brainstorm` flag). If you want a pure alias of `/plan`, use [/plan](.claude/commands/plan.md). The mismatch is intentional and matches the upstream meaning of "write-plan."

## Why this is a stub

Naming sprawl (`/write-plan`, `/brainstorm`, `Plan` agent, `planner`, `architect`, `manager_orchestrator`, `writing-plans`, `brainstorming`) was creating multiple drift-prone pipelines. The fix is **one canonical command per concept**; aliases delegate. Change `/plan` once, every alias updates.

## Related

- Canonical: [/plan](.claude/commands/plan.md)
- Standalone brainstorm (no plan): use `superpowers:brainstorming` skill or the deprecated `/brainstorm` stub
- Plan execution: `/execute-plan` → `superpowers:executing-plans`
