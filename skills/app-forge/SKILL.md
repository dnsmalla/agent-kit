---
name: app-forge
description: >
  Use when the user wants a whole new app generated from an idea — runs a
  MiroFish-style staged pipeline (intake → web research → persona council →
  spec → plan → build → verify → report) with two approval gates, resumable
  from .forge/state.json in the app's directory.
---

# App Forge

Take one app idea to a **built, verified app**. The pipeline borrows
[MiroFish](https://github.com/666ghj/MiroFish)'s shape — seed → knowledge
graph → persona agents → simulation → report → deep interaction — and points
it at software instead of forecasting:

| MiroFish | App Forge stage | Artifact |
|---|---|---|
| seed input | 0 Intake | `.forge/seed.md` |
| graph building | 1 Research | `.forge/research.md` |
| persona generation + simulation | 2 Council | `.forge/council.md` |
| report | 3 Spec — **Gate 1** | `.forge/spec.md` |
| — | 4 Plan — **Gate 2** | `.forge/plan.md` |
| simulation run | 5 Build | the app's code + git history |
| — | 6 Verify | `.forge/verify.md` |
| ReportAgent + deep interaction | 7 Report | `.forge/report.md` |

State lives in `.forge/state.json`. Every stage writes exactly one artifact,
so a run can stop anywhere and resume, and the user can read every step.

**Announce at start:** "I'm using app-forge — stage N: <name>."

**One turn runs until a gate.** Stages 0 (when no questions are needed) through 3
run back to back; their one-line updates are progress lines inside that turn,
and the Gate 1 message repeats everything the user must see — including any
*Assumed* intake answers. Stages 5–7 likewise run in one turn after Gate 2.

## Loading a stage skill

Stages hand off to other skills. Load each **at the moment its stage starts**,
not up front — they're large, and only one is needed at a time.

- **LLM-IDE chat:** call the `load-skill` tool with the id, e.g. `skills/app-research`.
- **Claude Code / other CLIs:** use the Skill tool with the skill's name, e.g. `app-research`.
- **Neither lists it:** read the file directly — `skills/<name>/SKILL.md` in the
  skills kit (in llm-ide: `.skills/skills/<name>/SKILL.md`), or
  `.claude/skills/<name>/SKILL.md` where the kit is installed.

| Stage | Skill id |
|---|---|
| 1 Research | `skills/app-research` |
| 2 Council | `skills/app-council` (it loads `skills/app-stack-menu` itself) |
| 3 Spec — toolchain probe | `skills/app-stack-menu` |
| 4 Plan | `skills/writing-plans` |
| 5 Build | `skills/subagent-driven-development`, or `skills/executing-plans` when subagents are unavailable; both use `skills/test-driven-development` |
| 6 Verify | `skills/verification-before-completion`; on failure `skills/systematic-debugging` |

If a skill can't be loaded, say which, and follow this file's summary of that
stage instead of improvising.

## Where the app goes

The app is built in a **target directory** confirmed at intake:

- a directory with **no app code yet** — a brand-new folder, or a fresh
  LLM-IDE **New Project** (its scaffolding — `.claude/`, `system/`,
  `project.md` — is fine and is left alone); never the current repository
  when it already holds code, and never a parent of it;
- ideal in LLM-IDE: create the folder with **New Project**, then run
  `/app-forge` inside it;
- write **only** inside that directory. `git init` there. Never push, never
  install global packages, never edit files outside it.

If the host can't write to the directory (LLM-IDE writes only inside the
open workspace roots), don't work around it: write nothing, tell the user to
open that folder as the project, and stop. The resume step picks up from there.

## state.json

```json
{ "stage": 3, "status": "awaiting-approval", "reason": null,
  "rounds": 1, "stack": "fastapi", "appDir": "/Users/me/apps/invoicer",
  "research": "verified", "updatedAt": "2026-09-25T10:00:00Z" }
```

`status` is one of `in-progress`, `done`, `failed`, `awaiting-approval`.
Write it at the **start** of a stage (`in-progress`) and at its end. On
failure set `failed` with a one-line `reason`. `updatedAt` is the real current
time (`date -u +%Y-%m-%dT%H:%M:%SZ`) — never a made-up value.

## Resume

On every invocation, first look for `.forge/state.json` in the target (or
current) directory:

- **Absent** → new run, stage 0.
- `awaiting-approval` → show the gate's summary again and ask for the decision.
- `failed` → say which stage failed and why; offer **retry that stage** or
  **stop**. Don't re-run earlier stages unless the user asks.
- `in-progress` → the last run was interrupted; restart that stage from its
  inputs (its artifact may be partial — overwrite it).
- `done` at stage 7 → offer the persona follow-up (below) or a new run elsewhere.

Never re-run a finished stage on your own. Earlier artifacts are the inputs
of later ones; editing one means re-running everything after it, and the user
should choose that.

## Stage 0 — Intake → `.forge/seed.md`

Ask **at most 3 questions**, one message, each with a recommended answer the
user can accept with "ok":

1. Who is it for and what's the one job it does? *(recommend from the idea)*
2. Must-haves and hard constraints — platform, offline, data, budget? *(recommend a minimal set)*
3. Target directory, and council rounds (1 default, max 2)? *(recommend a new sibling folder named after the app, 1 round)*

Skip any question the idea already answers. If the user says to skip the
questions ("just build it"), adopt your recommended answers, list them under
*Assumed* in `seed.md` and in your reply, and continue — Gate 1 is where they
correct them. Then write:

```markdown
# Seed — <app name>
Idea: <one paragraph, the user's words>
Users & job: ...
Must-haves: ...
Constraints: ...
Preferred stack: <user's, or "none">
Target directory: <absolute path>
Council rounds: 1
Assumed: <recommended answers adopted without asking, or "none">
```

Create `.forge/` in the target, write `seed.md` and `state.json`.

## Stage 1 — Research → `.forge/research.md`

Load `skills/app-research` and follow it. Record `"research": "verified"` or
`"unverified"` in state. Don't summarise the graph to the user yet — one line:
entity counts and whether it's verified.

## Stage 2 — Council → `.forge/council.md`

Load `skills/app-council` and follow it with the seed's round count. Reply
with one line: stack chosen, number of resolved conflicts, number of open
questions.

## Stage 3 — Spec → `.forge/spec.md` — Gate 1

Load `skills/app-stack-menu` and run the chosen stack's **toolchain probe**.
Write the spec from `council.md`'s Decisions — not from your own ideas:

```markdown
# Spec — <app name>
> Research: verified | UNVERIFIED — model knowledge only
## Goal            (one paragraph; the G gap it closes)
## Users           (segments + the simulated users' key needs)
## Scope           Must / Should / Won't (v1)
## Stack           <menu key> — why; off-menu justification if any
## Toolchain       <probe command + output>; OK | MISSING: <what>
## Architecture    components, one line each
## Data model
## Screens / commands / endpoints
## Acceptance criteria   (Given/When/Then per must-have)
## Security & privacy    threats → mitigations / exclusions
## Test strategy         unit · integration · launch check (menu commands)
## Open questions        each with the council's recommended answer
```

**Gate 1:** set `awaiting-approval`, then end your turn with:

> **Gate 1 — spec ready** (`.forge/spec.md`). Stack: <key>. <N> must-have features
> (constraints such as offline or no-account are listed separately).
> Assumed: <intake answers adopted without asking, or omit>.
> Toolchain: OK | MISSING <x>. Open questions: <list with recommendations>.
> Reply **approve**, or tell me what to change.

Answers to the open questions → move each into the matching spec section and
mark it `Decided: <answer> (Gate 1)` under *Open questions*. Changes → edit
`spec.md` (and `council.md` Decisions if a decision changed), ask again. A missing toolchain must be resolved (install, or pick another
stack) before approval counts.

## Stage 4 — Plan → `.forge/plan.md` — Gate 2

Load `skills/writing-plans` and write the implementation plan from `spec.md`,
saved to `.forge/plan.md` (this overrides writing-plans' default path). Task 1
is always scaffold + first passing test with the menu's **Scaffold/Install/Test**
commands; the last task is the launch check. When the `save-plan` tool is
present (LLM-IDE), also save the plan with it so it shows in the app's plans.

**Gate 2:** set `awaiting-approval`, end your turn with:

> **Gate 2 — plan ready** (`.forge/plan.md`): <N> tasks. Building writes files
> only in `<appDir>` and commits once per task. Reply **approve** to build.

Skip writing-plans' execution-choice question — the gate replaces it.

## Stage 5 — Build

Only after Gate 2 is approved. Building needs write access: if the current
mode can't edit files (a plan or read-only chat mode), stop and ask the user
to switch to a mode that can, then continue from stage 5.

- `git init` in the app dir if it isn't a repo yet; the first commit holds `.forge/`
  (plus any New Project scaffolding already there).
- Subagents available → load `skills/subagent-driven-development`; otherwise
  `skills/executing-plans`. Follow it over `.forge/plan.md`, with two
  overrides: **no worktree** (the app dir is already isolated) and **no
  finishing-a-development-branch** step (stages 6–7 replace it).
- TDD per task (`skills/test-driven-development`); **one commit per plan task**,
  inside the app dir only.
- Deviations from the spec are allowed only when forced; log each one for the
  report (what, why).

## Stage 6 — Verify → `.forge/verify.md`

Load `skills/verification-before-completion`. Run the stack's **Install, Test,
Build, and Launch check** exactly as `app-stack-menu` defines them (follow
its launch-check procedure: background, poll ≤ 30 s, always stop the server).

For each failing check: diagnose with `skills/systematic-debugging`, fix,
re-run — **at most 3 fix attempts per failing check**. After the third,
stop: set `failed`, and write the real output to `verify.md`.

```markdown
# Verify — <app name>
| Check | Command | Result |
|---|---|---|
| Install | `…` | PASS |
| Test | `…` | PASS — 14 passed |
| Build | `…` | PASS |
| Launch | `…` + curl | PASS — 200 {"ok":true} |
## Output
<trimmed real output of each command>
## Not automated
<e.g. GUI launch for swiftui, device run for expo>
```

Every PASS needs its command output right there. No output, no PASS.
Commit `verify.md` (and, after stage 7, `report.md` and the final
`state.json`) in the app dir, so the run's record travels with the code.

## Stage 7 — Report → `.forge/report.md`

```markdown
# Report — <app name>
## What was built     (features vs spec Must/Should)
## Run it             (exact commands)
## Verification       (table from verify.md)
## Deviations from spec   (what, why)
## Open items         (Won't list, unresolved questions, not-automated checks)
## Where things are   (key files, .forge/ artifacts)
```

Reply with the summary, the run commands, and the path. Then offer:
"You can **ask the architect, PM, skeptic, or any simulated user** about this app."

## Persona follow-up (deep interaction)

After stage 7, "ask the architect why SQLite", "what would Mika think of the
export button" — answer **in that persona's voice**, from its role card in
`app-council`, grounded only in `council.md`, `spec.md`, `report.md`, and the
code. Cite what you rely on. If the answer isn't in those, the persona says
so rather than inventing a past decision. A change request that comes out of
it is a new change: say so, and offer to plan it.

## Red flags

| Thought | Reality |
|---|---|
| "The user said just build it — skip the gates" | Skip the intake questions (assume the recommendations), never the gates. Run to Gate 1 and stop there. |
| "Research is slow; I know this domain" | The council needs citable ids. No search tool → UNVERIFIED banner, not no research. |
| "Everyone agrees, the council is done" | Unanimity means it failed — re-run the Skeptic. |
| "I'll pick a better stack than the menu" | Off-menu needs a written reason and its own six commands. |
| "Tests pass, so it works" | Launch check too. And paste the output. |
| "One more fix attempt" | Three per check, then report the failure honestly. |
| "I'll put it in the current repo, it's easier" | Only a directory with no app code yet. Never the current repository when it holds code. |
| "This persona would probably have said…" | Only what `council.md` records. |
