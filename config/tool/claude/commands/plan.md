---
description: "Canonical plan pipeline — this session brainstorms, asks planner/architect where the goal needs them, and writes the plan with writing-plans. /write-plan is its alias. Use --skip-brainstorm if a spec already exists."
---

# /plan — Canonical plan pipeline

This is the **single canonical entry-point** for producing an implementation plan on this repo.
[/write-plan](.claude/commands/write-plan.md) is a thin alias that delegates here.

The pipeline is: **this session orchestrates, vendored superpowers supply the *how*.**

---

## Argument handling

| Invocation | Behavior |
|---|---|
| `/plan <goal>` | Default: brainstorm → plan → save plan doc |
| `/plan --skip-brainstorm <goal>` | Skip brainstorm (spec already exists or pasted by user); go straight to plan |
| `/plan --resume <plan-path>` | Continue refining an existing plan |

If `<goal>` is missing, ask the user one focused question for the goal — do not guess.

---

## Pipeline (execute in order)

### Step 0 — Tier-A check (auto-system *what* before plan *how*)

Run [/tier-a](.claude/commands/tier-a.md) — it loads `.auto_system/memory/facts.md`, and if the goal touches scaffold / parity / multi-platform / blueprint / `sc.sh` / `AGENT_GUIDE` paths, also `AGENT_GUIDE.md`, `.cursor/rules/agent-routing.mdc`, and the matching skill `SKILL.md`. Per [orchestration_policy.md §0](.system-controller/submodules/.skills/config/rules/orchestration_policy.md), this is mandatory before scaffold/parity work.

State which active stacks and cascade phase apply, then proceed.

### Step 1 — Brainstorm (unless `--skip-brainstorm`)

Invoke the **`superpowers:brainstorming`** skill via the Skill tool. This is mandatory before creative work — explores user intent, requirements, and design before implementation.

Output: a brainstorm brief (problem framing, user intent, constraints, candidate approaches).

### Step 2 — Write the plan in this session

1. **Ask specialists only where the goal needs them.** A small or clear goal needs none. Dispatch the ones you need in one message, per [superpowers:dispatching-parallel-agents](.system-controller/submodules/.skills/skills/dispatching-parallel-agents/SKILL.md):
   - **`Agent planner`** → unclear scope or requirements
   - **`Agent architect`** → structural change, new subsystem, several valid designs
   - **`Agent security_analyst`** → goal touches auth / secrets / inputs / file or network access

   A specialist sees nothing of this conversation. Give each one the goal, the brainstorm brief, the Tier-A conclusions, the files to read, and what to return.
2. **Settle what they raise.** `Verdict: needs-decision` means that there are questions for the user: ask each one. An answer without a verdict line is not finished; resume that specialist. Where two specialists disagree, decide, and write the reason in the plan.
3. **Write the plan yourself** with the **`superpowers:writing-plans`** skill. Specialists advise; they never write the plan.

### Step 3 — Verify plan quality

Verify before saving. The plan must satisfy:

- [ ] Problem statement and goal are crisp
- [ ] Acceptance criteria are **measurable** (not "works well")
- [ ] Steps are ordered and **independently verifiable**
- [ ] Each risky step has a rollback or escape hatch
- [ ] Test/verification commands are written down (per [superpowers:verification-before-completion](.system-controller/submodules/.skills/skills/verification-before-completion/SKILL.md))
- [ ] Tier-A conclusions are cited if they applied

If any box is unchecked, fix the plan first — do not save an incomplete plan.

### Step 4 — Save the plan

Save under `docs/superpowers/specs/<YYYY-MM-DD>-<slug>.md` (project convention).

Print the path to the user.

### Step 5 — Hand-off

Tell the user the canonical next step: [/execute-plan](.claude/commands/execute-plan.md) (which wraps `superpowers:executing-plans`).

---

## What this command guarantees

- **Single canonical pipeline.** `/plan` and its alias `/write-plan` produce identical output. Change this file → both update.
- **One orchestrator: this session.** It asks the user, dispatches `planner` / `architect` / `security_analyst`, and writes the plan, per [orchestration_policy.md §4](.system-controller/submodules/.skills/config/rules/orchestration_policy.md).
- **Superpowers supply discipline.** `brainstorming`, `writing-plans`, `dispatching-parallel-agents`, and `verification-before-completion` set the *how*, loaded in this session.
- **Tier-A first.** No plan touching scaffold/parity is written without reading the auto-system blueprint.

---

## Anti-patterns (do not do)

- ❌ Skipping brainstorm because the goal "looks simple" — `superpowers:brainstorming` is mandatory unless `--skip-brainstorm`
- ❌ Handing the whole planning job to one subagent — it cannot ask the user, and you see only its final message
- ❌ Writing the plan inline in chat instead of saving to `docs/superpowers/specs/`
- ❌ Saving a plan with "TBD" acceptance criteria
- ❌ Skipping Tier-A on scaffold/parity/multi-platform goals — see [orchestration_policy.md §0](.system-controller/submodules/.skills/config/rules/orchestration_policy.md)

---

## Related

- Alias: [/write-plan](.claude/commands/write-plan.md)
- Standalone brainstorm (no plan output): [/brainstorm](.claude/commands/brainstorm.md) → wraps `superpowers:brainstorming`
- Project subagent: [.claude/agents/planner.md](.claude/agents/planner.md)
- Project subagent: [.claude/agents/architect.md](.claude/agents/architect.md)
- Project subagent: [.claude/agents/security_analyst.md](.claude/agents/security_analyst.md)
- Skill: `superpowers:brainstorming`
- Skill: `superpowers:writing-plans`
- Skill: `superpowers:dispatching-parallel-agents`
- Tier-A loader: [/tier-a](.claude/commands/tier-a.md)
- Next step after planning: [/execute-plan](.claude/commands/execute-plan.md)
