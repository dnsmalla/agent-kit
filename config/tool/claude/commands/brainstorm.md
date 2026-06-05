---
description: "Standalone brainstorm — wraps superpowers:brainstorming skill. Use to explore an idea without writing a plan. For brainstorm + plan in one shot, use /plan."
---

# /brainstorm — Standalone idea exploration

Thin wrapper around the **`superpowers:brainstorming`** skill. Use when you want to explore user intent, requirements, and design without writing a full plan.

If you also want a saved plan as output, use [/plan](.claude/commands/plan.md) instead — it runs brainstorm as Step 1, then produces and saves a plan.

---

## What to do

1. Invoke the **`superpowers:brainstorming`** skill via the Skill tool.
2. Pass `$ARGUMENTS` as the topic / goal / question to explore.
3. Follow the skill's procedure exactly. Do not write code or save artifacts unless the user asks.

That's it. The skill owns the discipline.

---

## Why this is a thin wrapper, not a deprecated stub

Previous version of this file was an upstream-vendored "deprecated, use the skill instead" stub. That works but adds friction (the user has to know the skill name). A thin wrapper is honest and ergonomic: typing `/brainstorm <topic>` invokes the skill directly with the right argument.

This is the same pattern as [/execute-plan](.claude/commands/execute-plan.md) — thin wrappers around their respective skills.

---

## Related

- For brainstorm + plan in one pipeline: [/plan](.claude/commands/plan.md)
- Skill: `superpowers:brainstorming`
- Pre-implementation discipline (after brainstorm + plan): `superpowers:test-driven-development`
