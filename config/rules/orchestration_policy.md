# Orchestration policy (all AI tools)

**Canonical:** Same substance as **`rules/orchestration_policy.mdc`** in environment-settings (Cursor). This `.md` copy omits YAML frontmatter for Claude Code rule loading.

**Audience:** **Claude Code** and any agent on a System Controller–managed repo, together with **`CLAUDE.md`** and **`.claude/`** rules.

**Relationship to the master entry:** Operationalizes the **Canonical prompt path** in **`CLAUDE.md`** / **`ai/MASTER.md`**. Do not bypass: entry → classify → normal vs orchestrated.

## Ecosystem layers (use together)

| Layer | Role |
| ----- | ---- |
| **Master entry** | `CLAUDE.md` + `ai/MASTER.md` — context, standards, Claude subagent table. |
| **Environment-settings** | `.claude/rules/`, `.claude/skills/`, shared `.agents/skills/`. |
| **This policy** | **Classify**, **stage** work, **route** to subagents/skills, **verify**. |
| **Auto-system** | **`AGENT_GUIDE.md`** (repo root), **agent-routing** (Cursor: **`.cursor/rules/agent-routing.mdc`**), optional **`.auto_system/system.yaml`** — blueprint and scaffolding skills. |

## 0. Order of operations — auto-system (*what*) before orchestration (*how*)

**§0 pre — Agent memory (read first, always):** Before Tier A, read `.auto_system/memory/facts.md` (authoritative snapshot), then `skill-affinity.md` + `preferences.md` on the first turn, `activity.md` for recent events, and `decisions.md` only when a design choice is questioned. Absence of the directory = informational skip, do not block. Writes go through `./master.sh memory …` — never hand-edit. Full protocol in the **`use-memory`** skill.

**Tier A — Auto-system:** For scaffold, parity, multi-platform, blueprint, **sync**, **mirror**, **System Controller**, **`sc.sh`**, **`AGENT_GUIDE`**, read **`AGENT_GUIDE.md`**, **`docs/*system-controller*.md`**, **`.cursor/rules/agent-routing.mdc`**, and the matching **`SKILL.md`** (host **`.agents/skills/`** or submodule **`.system-controller/submodules/.auto_system_engine/agents/skills/<name>/SKILL.md`**) **before** a large plan or implementation. **Tier A answers what is binding.**

**Tier B — Orchestration:** **After** Tier A when it applies: **§1 classify** → **§2 plan** (must reflect Tier A) → implement → verify → docs.

**Anti-pattern:** Implementing scaffold/parity work without Tier A. Full detail: canonical **`rules/orchestration_policy.mdc` §0**.

**System-related prompts:** For System Controller, submodules, rules/skills layout, `sc.sh`, blueprint, parity, scaffold—follow **`rules/orchestration_policy.mdc`** subsection *System-related prompts — mandatory pipeline*: Tier A decision brief → classify (usually orchestrated) → plan with specialist assignments → the main session **delegates** to `planner` / `architect` / `implementer` / `qa_tester` / `docs_writer` / `security_analyst` / `code_review` per task.

## 1. Classify (the main session, on each user message)

| Dimension | Ask |
| --------- | --- |
| **Clarity** | Requirements fixed, or gaps / assumptions? |
| **Scope** | Single hunk vs multi-package or cross-cutting? |
| **Risk** | Auth, secrets, data loss, prod config, security boundaries? |
| **Ambiguity** | Several valid designs or missing acceptance criteria? |

**Route:** **Normal** — small / obvious (still scope → change → verify lightly). **Orchestrated** — large / risky / ambiguous → full stages + **subagents** + skills.

### 1a. Autonomy tiers (when to ask vs when to execute)

Repeated plan/approve cycles on well-known work are friction, not safety. Classify
each task into one of three tiers and act accordingly:

| Tier | What | Behavior |
| ---- | ---- | -------- |
| **Pre-approved pipeline** | The system's own loop: `generate:*` → `theme sync` → `compliance`/`security` verify, `sc.sh sync`, guide/MASTER refresh, compliance fixes that don't change app behavior, chain pointer bumps after user-approved work | **Execute directly, report after.** No plan-mode round-trip. The verify gates are the safety net. |
| **Standard work** | Features, bugfixes, refactors inside an agreed scope | Plan **inline** (a short stated plan in the reply), implement, verify. Use AskUserQuestion only for genuinely pivotal forks (data loss, public API, irreversible). |
| **Novel / destructive scope** | New architecture, deletes/rewrites of working code, security boundaries, anything outward-facing (publish, deploy, force-push), self-modification of permissions | Full plan-mode approval before touching anything. |

Two rules of thumb: (1) if the action is reverted by `git checkout` and verified by
an automated gate, it does not need pre-approval; (2) never escalate *down* — when
classification is uncertain, treat it as the higher tier and do the **best complete
plan you can on the first pass** rather than drip-feeding questions.

## 2. Default stages

1. **Plan** — Scope, success criteria, risks; label assumptions. If Tier A ran, cite cascade/parity/blueprint conclusions.
2. **Implement** — Smallest diff; repo conventions; GRID + project rules.
3. **Verify** — Run tests/linters when possible; else say what you would run.
4. **Document** — Only when the task requires it.

**Exit bar:** No “done” without verification or explicit justification.

## 3. Task-type routing

| Intent | Emphasis |
| ------ | -------- |
| Feature / bugfix | Specify → fix → test |
| UI / frontend / styling | **`web-design`** for craft decisions; **`design-pass`** to elevate a screen (use the `frontend-design` plugin skill when available). HARD RULE: study the app's existing visual language first (its good screens, theme schemes incl. dark mode), and **never ship unseen styles** — UI diffs require visual verification (browser/simulator or user screenshot) before deploy. |
| Review | `code_review` subagent or review skill |
| Debug | Reproduce → isolate → fix → verify |
| Refactor | Preserve behavior + tests |
| Performance | Measure first |
| Security | `security_analyst` when appropriate |
| Multi-phase | The main session dispatches planner / architect / implementer / qa_tester / docs_writer (§4) |
| System Controller / auto-system / sync / scaffold / compliance | **`AGENT_GUIDE.md`** + **agent-routing** + scaffolding skill; then shell audit if paths fail |

Use **`.agents/skills/`** and **`.claude/skills/`** for focused workflows; read `SKILL.md` when applicable.

## 4. Claude Code–specific execution

- **The main session is the only orchestrator.** It classifies, asks the user, writes the plan, dispatches, checks each result and reports. Never hand that job to a subagent: a subagent cannot ask the user, sees nothing of the conversation, and returns only its final message. Specialists do not start other agents.
- **Specialists** for multi-step work, by phase (§4a): `planner`, `architect`, `implementer`, `qa_tester`, `docs_writer`, `security_analyst`, `code_review` (Python), `code-reviewer` (other languages), `gurobi_specialist`.
- **Parallel only for reading.** Planner, architect and reviewers may run together. Run one `implementer` at a time, because they edit the same files.
- **A brief holds everything the specialist needs:** the goal, the files to read, the decisions so far, its limits, and what to return.
- **Read the verdict first.** A specialist's last line is `Verdict: …`. `ready`, `approve`, `done` and `pass` let you go on. `needs-decision`: ask the user its questions. `changes`, `fail` and `blocked`: act on the report. No verdict line means that it did not finish (turn limit, error): resume it or send the task again, and never read it as a yes.
- **Check before you accept.** Read the cited line or the test output yourself. A specialist's "done" is a claim, not evidence.
- **Skills** for smaller tasks; align with **CLAUDE.md** tool-orchestration table.

## 4a. Superpowers skills (vendored, cross-tool)

Vendored under `agents/skills_vendor/superpowers/` and surfaced into the same directories each tool already reads (Cursor `.cursor/skills`, Claude `.claude/skills`, Codex `.codex/skills`, open-standard `.agents/skills`). Skill names use upstream's hyphen format (`brainstorming`, `test-driven-development`, …) and do **not** conflict with the project's first-party agents/skills.

Composition with the project's own agents:

| Phase | Project agent | Superpowers skill that supports it |
|---|---|---|
| Plan | `planner` / `architect` | `brainstorming` (creative work), `writing-plans` (multi-step specs) |
| Implement | `implementer` | `test-driven-development`, `subagent-driven-development`, `dispatching-parallel-agents`, `using-git-worktrees` |
| Verify | `qa_tester` | `verification-before-completion`, `systematic-debugging` |
| Review | `code_review` | `requesting-code-review`, `receiving-code-review` (and the `code-reviewer` agent for non-Python diffs) |
| Ship | `docs_writer` | `finishing-a-development-branch` |

The two layers are **complementary**, not competing: the main session decides scope and routing; superpowers skills supply the *how* (TDD discipline, debugging procedure, branch-finishing checklist). When a superpowers skill applies, invoke it first (it's a process skill — see §1 priority).

Refresh vendored content with `./scripts/sync_superpowers.sh`. Hooks are not project-installed (the file is JSONC); install the marketplace plugin once for global hook auto-load, or paste `agents/skills_vendor/superpowers/hooks/hooks.json` into a project's `.claude/settings.json`.

## 5. Quality bar

Correctness, traceable references to code, honest gaps, no false verification claims.

## 6. Anti-patterns

Skipping **Tier A** on scaffold/parity/multi-platform tasks; skipping classify on non-trivial tasks; scope creep; behavior changes without checking consumers; skipping checks when runnable.

## 7. Sync

When **`rules/orchestration_policy.mdc`** changes upstream, update this file to match. Hosts refresh via **`bash .system-controller/bin/setup-host-repo.sh`** / env-settings install.

---

**Summary:** **Tier A auto-system (*what*)** when applicable → **Classify** → **plan / implement / verify / docs** → **subagents + skills**.
