---
description: "Execute a saved plan — wraps superpowers:executing-plans skill. Pass the plan path as argument."
---

# /execute-plan — Run a saved plan

Thin wrapper around the **`superpowers:executing-plans`** skill. Use after [/plan](.claude/commands/plan.md) has saved a plan to `docs/superpowers/specs/`, when you want to execute it in a session with review checkpoints.

---

## Argument handling

| Invocation | Behavior |
|---|---|
| `/execute-plan <path>` | Execute the plan at `<path>` |
| `/execute-plan` (no arg) | Look for the most recent plan under `docs/superpowers/specs/`. If none, ask the user for a path. |

---

## What to do

1. Resolve the plan path from `$ARGUMENTS` (or find latest under `docs/superpowers/specs/`).
2. Read the plan to confirm it exists and is well-formed (has acceptance criteria, ordered steps).
3. Invoke the **`superpowers:executing-plans`** skill via the Skill tool, passing the plan path.
4. Follow the skill's procedure exactly — review checkpoints, TDD discipline, verification gates.

For independent tasks within the plan, dispatch in parallel per [superpowers:dispatching-parallel-agents](.system-controller/submodules/.env_setting/agents/skills_vendor/superpowers/skills/dispatching-parallel-agents/SKILL.md). For implementer work, route through [`Agent implementer`](.claude/agents/implementer.md) (now frontmatter-equipped, dispatchable).

---

## Why this is a thin wrapper, not a deprecated stub

Previous version was an upstream-vendored "deprecated, use the skill instead" stub. A thin wrapper is more useful: `/execute-plan <path>` is shorter than "please invoke the superpowers:executing-plans skill with this path." The skill still owns the discipline.

---

## Related

- Plan production: [/plan](.claude/commands/plan.md)
- Skill: `superpowers:executing-plans`
- Skill: `superpowers:test-driven-development` (the executing-plans skill enforces TDD where applicable)
- Skill: `superpowers:verification-before-completion`
- Project subagent: [.claude/agents/implementer.md](.claude/agents/implementer.md)
- Project subagent: [.claude/agents/qa_tester.md](.claude/agents/qa_tester.md)
