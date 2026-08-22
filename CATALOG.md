# Skill catalog

> Auto-generated from `registry.yaml` + each `SKILL.md` by `scripts/gen-catalog.sh`. Do not hand-edit.

**47 skills.** `tools` = which consumers get it via `install.sh`; `[]` stacks = always eligible.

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
| `result-explanation` | — | all | - |
| `solve-tuning` | — | all | - |
| `type-hints` | claude, cursor, codex, agents, gemini | python | Use when adding type hints to Python function signatures or fixing mypy/type-check errors, per GRID standards |

## process

| skill | tools | stacks | description |
|---|---|---|---|
| `assist-plan` | claude, cursor, codex, agents, gemini | all | Use when the user wants to build a plan collaboratively over several turns — asking clarifying questions in rounds, checking in section by s… |
| `brainstorming` | claude, cursor, codex, agents, gemini | all | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores u… |
| `dispatching-parallel-agents` | claude, cursor, codex, agents, gemini | all | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| `executing-plans` | claude, cursor, codex, agents, gemini | all | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| `finishing-a-development-branch` | claude, cursor, codex, agents, gemini | all | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development wor… |
| `plan-director` | claude, cursor, codex, agents, gemini | all | Use when plans have piled up unlinked in the plans directory, when a collected plan needs consolidating into the master plan, or when a proj… |
| `plan-structure-index` | claude, cursor, codex, agents, gemini | all | Use when plans need a current structure index — before consolidating plans, after files or folders changed, or when the plans directory has … |
| `receiving-code-review` | claude, cursor, codex, agents, gemini | all | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable -… |
| `requesting-code-review` | claude, cursor, codex, agents, gemini | all | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| `subagent-driven-development` | claude, cursor, codex, agents, gemini | all | Use when executing implementation plans with independent tasks in the current session |
| `systematic-debugging` | claude, cursor, codex, agents, gemini | all | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `test-driven-development` | claude, cursor, codex, agents, gemini | all | Use when implementing any feature or bugfix, before writing implementation code |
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

