# Skill catalog

> Auto-generated from `registry.yaml` + each `SKILL.md` by `scripts/gen-catalog.sh`. Do not hand-edit.

**61 skills.** `tools` = which consumers get it via `install.sh`; `[]` stacks = always eligible.

## command

| skill | tools | stacks | description |
|---|---|---|---|
| `faults-review` | claude, cursor, codex, agents, gemini | all | Turn the local fault knowledge base into auto-system/skill upgrades. Use periodically, or when the user says "learn from our bugs", "improve… |
| `source-command-plan` | claude, cursor, codex, agents, gemini | all | Canonical plan pipeline — brainstorm → manager_orchestrator runs writing-plans with planner/architect specialists. /write-plan is its alias.… |
| `source-command-promote` | claude, cursor, codex, agents, gemini | all | Harvest a project-local skill, agent, or slash command into the central .skills kit so other projects pull it in via submodule sync |
| `source-command-review` | claude, cursor, codex, agents, gemini | all | Canonical review pipeline — project orchestration + vendored superpowers. No-arg = branch diff vs main; with PR# = GitHub PR mode. |
| `source-command-review-system` | claude, cursor, codex, agents, gemini | all | Review the System Controller stack architecture for chain alignment, capability gaps, test coverage, and improvement opportunities — produce… |
| `source-command-tier-a` | claude, cursor, codex, agents, gemini | all | Load auto-system Tier-A context (AGENT_GUIDE.md, blueprint, agent-routing rule) before scaffold/parity/multi-platform work |
| `source-command-upgrade-system` | claude, cursor, codex, agents, gemini | all | Apply numbered limitations from a system-review systematically — plan, test, implement, verify, commit per limitation, then propagate the ch… |
| `system-review` | claude, cursor, codex, agents, gemini | all | Review the System Controller stack (.skills kit + auto-system + system-controller) for architecture drift, capability gaps, test coverage, c… |
| `system-upgrade` | claude, cursor, codex, agents, gemini | all | Apply numbered limitations from a system-review systematically — plan, write tests where applicable, implement, verify, commit, propagate th… |

## design

| skill | tools | stacks | description |
|---|---|---|---|
| `color-selection` | claude, cursor, codex, agents, gemini | all | Choose a professional, WCAG-accessible color palette and write it into system.yaml theme schemes, then safely regenerate cross-platform desi… |
| `design-pass` | claude, cursor, codex, agents, gemini | all | Elevate a generated/structural screen to a distinctive, production-grade UI via the auto-system design-pass loop — brief, redesign with fron… |
| `viz-artifact` | claude, cursor, codex, agents, gemini | all | Use when delivering an analysis result as a shareable visualization — "make a dashboard/report/map for the customer", "visualize this result… |
| `web-design` | claude, cursor, codex, agents, gemini | all | Professional web design playbook — layout, spacing rhythm, type hierarchy, component and state patterns, responsive and accessible UI. Use w… |

## domain

| skill | tools | stacks | description |
|---|---|---|---|
| `docstrings` | claude, cursor, codex, agents, gemini | python | Use when writing or reviewing Python functions that lack docstrings, or when asked to add or fix docstrings — Google style (Args/Returns/Rai… |
| `error-handling` | claude, cursor, codex, agents, gemini | python | Use when adding or reviewing Python error handling — choosing specific exception types, logging failures, avoiding bare except — per GRID st… |
| `excel-diff-extractor` | — | all | - |
| `excel-io` | claude, cursor, codex, agents, gemini | python | Use when reading or writing Excel files from Python (pandas + openpyxl), especially with Japanese text or encodings (UTF-8, CP932) or multi-… |
| `grid-pptx` | — | all | - |
| `gurobi-params` | claude, cursor, codex, agents, gemini | python | Use when configuring or tuning Gurobi solver parameters — TimeLimit, MIPGap, Threads, IIS computation — e.g. the solver is slow, hits its ti… |
| `iis-summarization` | — | all | - |
| `lp-compare` | — | all | - |
| `math-olympiad` | — | all | - |
| `optimization-advisor` | — | all | - |
| `python-standards` | claude, cursor, codex, agents, gemini | all | Apply GRID Python coding standards. Use when writing or reviewing Python code—type hints, Google-style docstrings, pathlib, logging, line le… |
| `result-explanation` | — | all | - |
| `solve-tuning` | — | all | - |
| `type-hints` | claude, cursor, codex, agents, gemini | python | Use when adding type hints to Python function signatures or fixing mypy/type-check errors, per GRID standards |

## process

| skill | tools | stacks | description |
|---|---|---|---|
| `brainstorming` | claude, cursor, codex, agents, gemini | all | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores u… |
| `dispatching-parallel-agents` | claude, cursor, codex, agents, gemini | all | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| `executing-plans` | claude, cursor, codex, agents, gemini | all | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| `finishing-a-development-branch` | claude, cursor, codex, agents, gemini | all | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development wor… |
| `multi-agent-orchestration` | claude, cursor, codex, agents, gemini | all | Orchestrate tasks using a manager + specialist agents with a plan → design → implement → verify → document pipeline. |
| `receiving-code-review` | claude, cursor, codex, agents, gemini | all | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable -… |
| `requesting-code-review` | claude, cursor, codex, agents, gemini | all | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| `subagent-driven-development` | claude, cursor, codex, agents, gemini | all | Use when executing implementation plans with independent tasks in the current session |
| `systematic-debugging` | claude, cursor, codex, agents, gemini | all | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `test-driven-development` | claude, cursor, codex, agents, gemini | all | Use when implementing any feature or bugfix, before writing implementation code |
| `token-efficient-workflow` | claude, cursor, codex, agents, gemini | all | Minimize token usage while maintaining quality when working on a large codebase. Use when making multi-file changes, investigating unfamilia… |
| `using-git-worktrees` | claude, cursor, codex, agents, gemini | all | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated wo… |
| `using-superpowers` | claude, cursor, codex, agents, gemini | all | Use when starting any conversation - establishes how to find and use skills, requiring Skill tool invocation before ANY response including c… |
| `verification-before-completion` | claude, cursor, codex, agents, gemini | all | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and … |
| `writing-plans` | claude, cursor, codex, agents, gemini | all | Use when you have a spec or requirements for a multi-step task, before touching code |
| `writing-skills` | claude, cursor, codex, agents, gemini | all | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

## review

| skill | tools | stacks | description |
|---|---|---|---|
| `code-review` | — | all | Token-efficient code review using memory-cached project context. Reviews current diff or a PR for bugs, security, and convention compliance. |
| `reviewer` | — | all | Multi-agent PR code review. Launches 5 parallel agents to independently review changes for bugs, CLAUDE.md compliance, and historical contex… |
| `verify-conclusion` | claude, cursor, codex, agents, gemini | all | Use when an analytical conclusion is about to be presented, visualized, or sent to a stakeholder — "the result shows X", "CO2/cost went up/d… |

## scaffold

| skill | tools | stacks | description |
|---|---|---|---|
| `add-code` | agents | all | Use when adding new features, implementing new code, creating new components, pages, API endpoints, or functionality. Choose this for featur… |
| `add-feature` | agents | all | Add a complete feature end-to-end across DB, API, UI, and tests. Use when the user says "add posts", "users should be able to X", "build a f… |
| `configure-app-settings` | agents | all | - |
| `configure-auth` | agents | all | - |
| `configure-backend` | agents | all | - |
| `configure-database` | agents | all | - |
| `deploy-prod` | agents | all | Ship a generated auto-system app to production. Use when the user says "deploy", "push to prod", "Dockerize this", "set up CI/CD", "run migr… |
| `documentation` | agents | all | Use when writing or updating documentation—README, API docs, guides, inline comments, docstrings, or markdown. Choose this for any documenta… |
| `mirror-web-to-native` | agents | all | Use when porting a web feature to iOS and Android, or ensuring feature parity across platforms. Choose this for mirroring, cascade, or multi… |
| `model-api-contract` | agents | all | Maintain `services/core-api/docs/openapi.yaml` — the single HTTP contract read by the client, the compliance check, and (eventually) API-gat… |
| `new-app-bootstrap` | agents | all | Build a production-shaped auto-system project from a prompt. Use when the user says "build a new app", "scaffold a project", "start from scr… |
| `performance-budget` | agents | all | Set and enforce production performance budgets — LCP/CLS/INP for web, cold-start and memory for native, API p50/p95/p99, DB query timing, bu… |
| `structure-setup` | agents | all | Use when creating project structure, scaffolding, configuration, folder setup, adding new platforms or modules, or organizing files. Choose … |
| `upgrade-system` | agents | all | - |
| `use-memory` | agents | all | Read and write the agent memory store at `.auto_system/memory/` (flat markdown + a typed graph). Use at session start (ALWAYS read facts + s… |

