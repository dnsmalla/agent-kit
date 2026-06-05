---
name: "source-command-plan"
description: "Canonical plan pipeline — brainstorm → manager_orchestrator runs writing-plans with planner/architect specialists. /write-plan is its alias. Use --skip-brainstorm if a spec already exists."
---

# source-command-plan

Use this skill when the user asks to run the migrated source command `plan`.

## Command Template

# /plan — Canonical plan pipeline

This is the **single canonical entry-point** for producing an implementation plan on this repo.
[/write-plan](.Codex/commands/write-plan.md) is a thin alias that delegates here.

The pipeline is: **our system orchestrates, vendored superpowers supply the *how*.**

---

## Argument handling

| Invocation | Behavior |
|---|---|
| `/plan <goal>` | Default: brainstorm → manager-led plan → save plan doc |
| `/plan --skip-brainstorm <goal>` | Skip brainstorm (spec already exists or pasted by user); go straight to plan |
| `/plan --resume <plan-path>` | Continue refining an existing plan |

If `<goal>` is missing, ask the user one focused question for the goal — do not guess.

---

## Pipeline (execute in order)

### Step 0 — Tier-A check (auto-system *what* before plan *how*)

Run [/tier-a](.Codex/commands/tier-a.md) — it loads `.auto_system/memory/facts.md`, and if the goal touches scaffold / parity / multi-platform / blueprint / `sc.sh` / `AGENT_GUIDE` paths, also `AGENT_GUIDE.md`, `.cursor/rules/agent-routing.mdc`, and the matching skill `SKILL.md`. Per [orchestration_policy.md §0](.system-controller/submodules/.env_setting/modules/Codex/rules/orchestration_policy.md), this is mandatory before scaffold/parity work.

State which active stacks and cascade phase apply, then proceed.

### Step 1 — Brainstorm (unless `--skip-brainstorm`)

Invoke the **`superpowers:brainstorming`** skill via the Skill tool. This is mandatory before creative work — explores user intent, requirements, and design before implementation.

Output: a brainstorm brief (problem framing, user intent, constraints, candidate approaches).

### Step 2 — Manager-led plan production

Dispatch **`Agent manager_orchestrator`** ([.Codex/agents/manager_orchestrator.md](.Codex/agents/manager_orchestrator.md)) with the goal and brainstorm brief.

The brief to the manager **must** include:

- The goal (and brainstorm brief if Step 1 ran)
- An explicit instruction: *"Load `superpowers:writing-plans` skill via the Skill tool. Follow that discipline while delegating to specialists. Return a final plan structured per the skill's output contract."*
- Tier-A conclusions from Step 0 if any (active stacks, cascade phase, parity implications)
- Specialist routing per the manager's delegation map:
  - **`planner`** → scope, requirements, acceptance criteria
  - **`architect`** → design, tradeoffs, module boundaries
  - **`security_analyst`** → only if goal touches auth / secrets / inputs / file or network access
  - Run independent specialists in parallel per [superpowers:dispatching-parallel-agents](.system-controller/submodules/.env_setting/agents/skills_vendor/superpowers/skills/dispatching-parallel-agents/SKILL.md)

The calling agent does **not** invoke `superpowers:writing-plans` itself — the manager does, inside its own subagent context. This avoids double-execution.

### Step 3 — Verify plan quality

When the manager returns the plan, verify before saving. The plan must satisfy:

- [ ] Problem statement and goal are crisp
- [ ] Acceptance criteria are **measurable** (not "works well")
- [ ] Steps are ordered and **independently verifiable**
- [ ] Each risky step has a rollback or escape hatch
- [ ] Test/verification commands are written down (per [superpowers:verification-before-completion](.system-controller/submodules/.env_setting/agents/skills_vendor/superpowers/skills/verification-before-completion/SKILL.md))
- [ ] Tier-A conclusions are cited if they applied

If any box is unchecked, send the plan back to the manager with the failed checks — do not save an incomplete plan.

### Step 4 — Save the plan

Save under `docs/superpowers/specs/<YYYY-MM-DD>-<slug>.md` (project convention).

Print the path to the user.

### Step 5 — Hand-off

Tell the user the canonical next step: [/execute-plan](.Codex/commands/execute-plan.md) (which wraps `superpowers:executing-plans`).

---

## What this command guarantees

- **Single canonical pipeline.** `/plan` and its alias `/write-plan` produce identical output. Change this file → both update.
- **Project chain owns routing.** `manager_orchestrator` (frontmatter-equipped, dispatchable) delegates to `planner` / `architect` (+ `security_analyst` if needed) per [orchestration_policy.md §3](.system-controller/submodules/.env_setting/modules/Codex/rules/orchestration_policy.md).
- **Superpowers supply discipline.** `brainstorming`, `writing-plans`, `dispatching-parallel-agents`, and `verification-before-completion` set the *how* — loaded inside the manager's context, not the calling agent's.
- **Tier-A first.** No plan touching scaffold/parity is written without reading the auto-system blueprint.

---

## Anti-patterns (do not do)

- ❌ Skipping brainstorm because the goal "looks simple" — `superpowers:brainstorming` is mandatory unless `--skip-brainstorm`
- ❌ Loading `superpowers:writing-plans` in the calling agent **and** dispatching the manager — pick one (we picked manager-led; calling agent loads only `brainstorming`)
- ❌ Writing the plan inline in chat instead of saving to `docs/superpowers/specs/`
- ❌ Saving a plan with "TBD" acceptance criteria
- ❌ Skipping Tier-A on scaffold/parity/multi-platform goals — see [orchestration_policy.md §0](.system-controller/submodules/.env_setting/modules/Codex/rules/orchestration_policy.md)

---

## Related

- Alias: [/write-plan](.Codex/commands/write-plan.md)
- Standalone brainstorm (no plan output): [/brainstorm](.Codex/commands/brainstorm.md) → wraps `superpowers:brainstorming`
- Project subagent: [.Codex/agents/manager_orchestrator.md](.Codex/agents/manager_orchestrator.md)
- Project subagent: [.Codex/agents/planner.md](.Codex/agents/planner.md)
- Project subagent: [.Codex/agents/architect.md](.Codex/agents/architect.md)
- Skill: `superpowers:brainstorming`
- Skill: `superpowers:writing-plans`
- Skill: `superpowers:dispatching-parallel-agents`
- Tier-A loader: [/tier-a](.Codex/commands/tier-a.md)
- Next step after planning: [/execute-plan](.Codex/commands/execute-plan.md)
