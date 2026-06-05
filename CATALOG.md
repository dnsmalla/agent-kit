# Skill catalog

> Auto-generated from `registry.yaml` + each `SKILL.md` by `scripts/gen-catalog.sh`. Do not hand-edit.

**74 skills.** `tools` = which consumers get it via `install.sh`; `[]` stacks = always eligible.

## command

| skill | tools | stacks | description |
|---|---|---|---|
| `source-command-plan` | claude, cursor, codex, agents, gemini | all | Canonical plan pipeline — brainstorm → manager_orchestrator runs writing-plans with planner/architect specialists. /write-plan is its alias.… |
| `source-command-promote` | claude, cursor, codex, agents, gemini | all | Harvest a project-local skill, agent, or slash command into env_setting so other projects pull it in via submodule sync |
| `source-command-review` | claude, cursor, codex, agents, gemini | all | Canonical review pipeline — project orchestration + vendored superpowers. No-arg = branch diff vs main; with PR# = GitHub PR mode. |
| `source-command-review-system` | claude, cursor, codex, agents, gemini | all | Review the System Controller stack architecture for chain alignment, capability gaps, test coverage, and improvement opportunities — produce… |
| `source-command-tier-a` | claude, cursor, codex, agents, gemini | all | Load auto-system Tier-A context (AGENT_GUIDE.md, blueprint, agent-routing rule) before scaffold/parity/multi-platform work |
| `source-command-upgrade-system` | claude, cursor, codex, agents, gemini | all | Apply numbered limitations from a system-review systematically — plan, test, implement, verify, commit per limitation, then propagate the ch… |
| `system-review` | claude, cursor, codex, agents, gemini | all | Review the System Controller stack (env_setting + system-controller + auto-system + .doc) for architecture drift, capability gaps, test cove… |
| `system-upgrade` | claude, cursor, codex, agents, gemini | all | Apply numbered limitations from a system-review systematically — plan, write tests where applicable, implement, verify, commit, propagate th… |

## domain

| skill | tools | stacks | description |
|---|---|---|---|
| `docstrings` | claude, cursor, codex, agents, gemini | python | Write Google-style docstrings for Python functions per GRID standards |
| `error_handling` | claude, cursor, codex, agents, gemini | python | Implement specific exception handling with logging per GRID standards |
| `excel-diff-extractor` | — | all | Compare two Excel (.xlsx/.xls/.xlsm) or CSV (.csv/.tsv) inputs — either a single file pair or two directories of files — cell-by-cell and ex… |
| `excel_io` | claude, cursor, codex, agents, gemini | python | Read/write Excel files with Japanese (UTF-8) support via pandas + openpyxl |
| `grid-pptx` | — | all | Generate polished GRID-branded PowerPoint presentations using the bundled GRID template. Handles two workflows - (1) creating new decks from… |
| `gurobi_params` | claude, cursor, codex, agents, gemini | python | Set Gurobi solver parameters for MIP optimization (TimeLimit, MIPGap, threads, IIS, etc.) |
| `iis-summarization` | — | all | Diagnose an infeasible Gurobi `.lp` model and produce a plain-language report naming which constraints conflict and what input-data changes … |
| `iis-summarization-score` | — | all | Diagnose an infeasible Gurobi `.lp` model and produce a plain-language report naming which constraints conflict and what input-data changes … |
| `lp-compare` | — | all | Compare two LP (Linear Programming) files to find differences in objectives and constraints. Use this skill whenever the user wants to compa… |
| `math-olympiad` | — | all | "Solve competition math problems (IMO, Putnam, USAMO, AIME) with adversarial verification that catches the errors self-verification misses. … |
| `optimization-advisor` | — | all | Advisor for mathematical optimization modeling, solution methods, and solver selection. Provides systematic advice based on expert knowledge… |
| `python-standards` | claude, cursor, codex, agents, gemini | all | Apply GRID Python coding standards. Use when writing or reviewing Python code—type hints, Google-style docstrings, pathlib, logging, line le… |
| `type_hints` | claude, cursor, codex, agents, gemini | python | Add type hints to Python function signatures per GRID standards |

## engineering

| skill | tools | stacks | description |
|---|---|---|---|
| `api-design-versioning` | claude, cursor, codex, agents, gemini | all | Design stable APIs and versioning strategies with backward compatibility. Use when adding or changing public interfaces. |
| `architecture-decisions` | claude, cursor, codex, agents, gemini | all | Produce concise architecture decisions and tradeoff analysis. Use when designing new subsystems or major changes. |
| `ci-cd-pipelines` | claude, cursor, codex, agents, gemini | all | Build or improve CI/CD pipelines with reliable checks and deployments. Use when changing build, test, or release automation. |
| `color-selection` | claude, cursor, codex, agents, gemini | all | Choose a professional, WCAG-accessible color palette and write it into system.yaml theme schemes, then safely regenerate cross-platform desi… |
| `data-etl` | claude, cursor, codex, agents, gemini | all | Data pipeline and ETL design. Use when building ingestion, transformation, or batch workflows. |
| `db-migrations` | claude, cursor, codex, agents, gemini | all | Plan and execute safe database schema migrations. Use when changing tables, indexes, or data models. |
| `debugging-triage` | claude, cursor, codex, agents, gemini | all | Diagnose and fix bugs by reproducing, isolating, and verifying. Use when investigating errors or unexpected behavior. |
| `dependency-upgrades` | claude, cursor, codex, agents, gemini | all | Safe dependency upgrade workflow with risk assessment. Use when updating libraries or runtimes. |
| `devops-infra` | claude, cursor, codex, agents, gemini | all | Infrastructure and deployment guidance. Use when setting up services, networking, or infrastructure-as-code. |
| `docs-concise` | claude, cursor, codex, agents, gemini | all | Write concise, professional documentation and release notes. Use when updating README, guides, or usage docs. |
| `environment-audit` | claude, cursor, codex, agents, gemini | all | Check the local environment, available tools, and constraints before deciding a workflow. |
| `frontend-ux` | claude, cursor, codex, agents, gemini | all | UI/UX design guidance and frontend implementation patterns. Use when designing or refining user interfaces. |
| `incident-response` | claude, cursor, codex, agents, gemini | all | Incident triage, mitigation, and postmortem guidance. Use during outages or urgent production issues. |
| `observability-logging` | claude, cursor, codex, agents, gemini | all | Logging, metrics, and tracing guidance. Use when improving visibility, alerts, or dashboards. |
| `performance-opt` | claude, cursor, codex, agents, gemini | all | Performance analysis and optimization with measurement-first workflow. Use when addressing slowness or resource issues. |
| `refactor-safe` | claude, cursor, codex, agents, gemini | all | Safe refactoring with behavior preservation. Use when reorganizing code without changing functionality. |
| `release-management` | claude, cursor, codex, agents, gemini | all | Release planning, changelogs, and rollout strategies. Use when preparing or coordinating releases. |
| `security-review` | claude, cursor, codex, agents, gemini | all | Security risk review and mitigation guidance. Use when changes touch auth, secrets, inputs, or file/network access. |
| `testing-playbook` | claude, cursor, codex, agents, gemini | all | Create or update tests and a verification plan. Use when adding features, fixing bugs, or improving coverage. |
| `web-design` | claude, cursor, codex, agents, gemini | all | Professional web design playbook — layout, spacing rhythm, type hierarchy, component and state patterns, responsive and accessible UI. Use w… |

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
| `using-git-worktrees` | claude, cursor, codex, agents, gemini | all | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated wo… |
| `using-superpowers` | claude, cursor, codex, agents, gemini | all | Use when starting any conversation - establishes how to find and use skills, requiring Skill tool invocation before ANY response including c… |
| `verification-before-completion` | claude, cursor, codex, agents, gemini | all | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and … |
| `writing-plans` | claude, cursor, codex, agents, gemini | all | Use when you have a spec or requirements for a multi-step task, before touching code |
| `writing-skills` | claude, cursor, codex, agents, gemini | all | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

## review

| skill | tools | stacks | description |
|---|---|---|---|
| `code-review` | — | all | Token-efficient code review using memory-cached project context. Reviews current diff or a PR for bugs, security, and convention compliance. |
| `code-review-pro` | claude, cursor, codex, agents, gemini | all | Professional code review for bugs, regressions, risks, and missing tests. Use when asked to review code, PRs, or changes. |
| `reviewer` | — | all | Multi-agent PR code review. Launches 5 parallel agents to independently review changes for bugs, CLAUDE.md compliance, and historical contex… |

## scaffold

| skill | tools | stacks | description |
|---|---|---|---|
| `add-code` | agents | all | Use when adding new features, implementing new code, creating new components, pages, API endpoints, or functionality. Choose this for featur… |
| `add-feature` | agents | all | Add a complete feature end-to-end across DB, API, UI, and tests. Use when the user says "add posts", "users should be able to X", "build a f… |
| `configure-app-settings` | agents | all | Change design tokens (colors, spacing, typography, radius, z-index, motion, elevation) or user-facing Settings sections/toggles in auto-syst… |
| `configure-auth` | agents | all | Change password policy, session TTLs, MFA, OAuth providers, email verification, API prefix, or roles in auto-system projects. Use when the u… |
| `configure-backend` | agents | all | Change server port, API prefix, CORS origins, rate limits, log level/redaction, metrics/tracing, or scrypt cost in auto-system projects. Use… |
| `configure-database` | agents | all | Add or modify database tables (entities), switch engine between postgres/mysql/sqlite, enable Postgres extensions like pgvector/pgcrypto/pg_… |
| `deploy-prod` | agents | all | Ship a generated auto-system app to production. Use when the user says "deploy", "push to prod", "Dockerize this", "set up CI/CD", "run migr… |
| `documentation` | agents | all | Use when writing or updating documentation—README, API docs, guides, inline comments, docstrings, or markdown. Choose this for any documenta… |
| `mirror-web-to-native` | agents | all | Use when porting a web feature to iOS and Android, or ensuring feature parity across platforms. Choose this for mirroring, cascade, or multi… |
| `model-api-contract` | agents | all | Maintain `services/core-api/docs/openapi.yaml` — the single HTTP contract read by the client, the compliance check, and (eventually) API-gat… |
| `new-app-bootstrap` | agents | all | Build a production-shaped auto-system project from a prompt. Use when the user says "build a new app", "scaffold a project", "start from scr… |
| `performance-budget` | agents | all | Set and enforce production performance budgets — LCP/CLS/INP for web, cold-start and memory for native, API p50/p95/p99, DB query timing, bu… |
| `structure-setup` | agents | all | Use when creating project structure, scaffolding, configuration, folder setup, adding new platforms or modules, or organizing files. Choose … |
| `upgrade-system` | agents | all | Upgrade a host project to a newer auto-system (or system-controller) version. Orchestrates the `master.sh upgrade` engine AND the relevant c… |
| `use-memory` | agents | all | Read and write the agent memory store at `.auto_system/memory/` (flat markdown + a typed graph). Use at session start (ALWAYS read facts + s… |

