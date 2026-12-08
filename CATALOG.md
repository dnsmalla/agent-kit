# Skill catalog

> Auto-generated from `registry.yaml` + each `SKILL.md` by `scripts/gen-catalog.sh`. Do not hand-edit.

**54 skills.** `tools` = which consumers get it via `install.sh`; `[]` stacks = always eligible.

## domain

| skill | tools | stacks | description |
|---|---|---|---|
| `docstrings` | claude, cursor, codex, agents, gemini | python | Use when writing or reviewing Python functions that lack docstrings, or when asked to add or fix docstrings — Google style (Args/Returns/Rai… |
| `error-handling` | claude, cursor, codex, agents, gemini | python | Use when adding or reviewing Python error handling — choosing specific exception types, logging failures, avoiding bare except — per GRID st… |
| `excel-diff-extractor` | — | all | Compare two Excel (.xlsx/.xls/.xlsm) or CSV (.csv/.tsv) files or folders, cell-by-cell, and report differences as a bilingual (Japanese + En… |
| `excel-io` | claude, cursor, codex, agents, gemini | python | Use when reading or writing Excel files from Python (pandas + openpyxl), especially with Japanese text or encodings (UTF-8, CP932) or multi-… |
| `grid-pptx` | — | all | Create GRID-branded PowerPoint presentations: (1) new decks from scratch, (2) converting existing .pptx to GRID format. Trigger on: user ask… |
| `gurobi-params` | claude, cursor, codex, agents, gemini | python | Use when configuring or tuning Gurobi solver parameters — TimeLimit, MIPGap, Threads, IIS computation — e.g. the solver is slow, hits its ti… |
| `html-slides` | claude, cursor, codex, agents, gemini | all | Use when asked to build, change, or extend a slide deck, presentation, talk, pitch, or design review as a web page — "make slides", "スライドを作っ… |
| `iis-summarization` | — | all | Diagnose an infeasible Gurobi .lp / .mps / .ilp model and produce a plain-language report (English or Japanese) naming constraints that conf… |
| `lp-compare` | — | all | Compare two LP (Linear Programming) files to find differences in objectives and constraints. Trigger on: "compare these LP files", "diff the… |
| `math-olympiad` | — | all | Solve competition math problems (IMO, Putnam, USAMO, AIME) with adversarial verification. Activates when asked to 'solve this IMO problem', … |
| `meeting-intelligence` | claude, cursor, codex, agents, gemini | all | Use when a transcript, caption stream, or rough meeting notes must become decisions, action items, risks, or follow-up questions, especially… |
| `optimization-advisor` | — | all | Expert advisor for mathematical optimization — formulation, solver selection, parameter tuning, decomposition, and anti-pattern detection. C… |
| `result-explanation` | — | all | Explain WHY a finished optimization run produced its result. Given the solved .lp / .mps model plus input/output Excel files (or .sol), find… |
| `solve-tuning` | — | all | Explain a Gurobi solver log in plain language and recommend parameter or formulation changes to make a model solve faster, prove optimality,… |
| `type-hints` | claude, cursor, codex, agents, gemini | python | Use when adding type hints to Python function signatures or fixing mypy/type-check errors, per GRID standards |

## process

| skill | tools | stacks | description |
|---|---|---|---|
| `agent-runtime-operations` | claude, cursor, codex, agents, gemini | all | Use when operating or debugging an LLM-IDE agent turn, choosing a chat permission mode, diagnosing a stuck, BUSY, or 409 turn, an approval t… |
| `app-council` | claude, cursor, codex, agents, gemini | all | Use when an app idea has research and needs a feature set and design decided — runs a persona council (PM, Architect, UX, Security, QA, Skep… |
| `app-forge` | claude, cursor, codex, agents, gemini | all | Use when the user wants a whole new app generated from an idea — runs a MiroFish-style staged pipeline (intake → web research → persona coun… |
| `app-research` | claude, cursor, codex, agents, gemini | all | Use when an app idea needs grounding before design — researches users, competitors, libraries, stack fit, and risks on the web within a fixe… |
| `app-stack-menu` | claude, cursor, codex, agents, gemini | all | Use when choosing, scaffolding, testing, or launch-checking the tech stack for a newly generated app — the curated menu app-forge's Architec… |
| `assist-plan` | claude, cursor, codex, agents, gemini | all | Use when the user wants to build a plan collaboratively over several turns — rounds of clarifying questions with recommended answers, then a… |
| `brainstorming` | claude, cursor, codex, agents, gemini | all | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores u… |
| `dispatching-parallel-agents` | claude, cursor, codex, agents, gemini | all | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| `doc-structure-index` | claude, cursor, codex, agents, gemini | all | Use when a generated documentation tree needs a current index — before writing docs, after the code layout changed, or when the doc director… |
| `doc-writer` | claude, cursor, codex, agents, gemini | all | Use when the generated documentation pages listed in a doc index are missing or have drifted from the code. Writes or updates each page — pu… |
| `executing-plans` | claude, cursor, codex, agents, gemini | all | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| `factory-intake` | claude, cursor, codex, agents, gemini | all | Use when a Factory Loop run reaches its Intake stage and the work item in .factory/TASK.md must be checked against the code and any llm-doc/… |
| `factory-review` | claude, cursor, codex, agents, gemini | all | Use when a Factory Loop run reaches its Review stage and the run's diff must be reviewed against .factory/TASK.md and .factory/PLAN.md befor… |
| `finishing-a-development-branch` | claude, cursor, codex, agents, gemini | all | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development wor… |
| `grilling` | claude, cursor, codex, agents, gemini | all | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trig… |
| `loop-authoring` | claude, cursor, codex, agents, gemini | all | Use when adding or changing a Loop stage, template, gate, verify step, or budget in LLM-IDE, or when a Loop run keeps failing, stalls, never… |
| `plan-director` | claude, cursor, codex, agents, gemini | all | Use when plans have piled up unlinked in the plans directory, when a collected plan needs consolidating into the master plan, or when a proj… |
| `plan-structure-index` | claude, cursor, codex, agents, gemini | all | Use when plans need a current structure index — before consolidating plans, after files or folders changed, or when the plans directory has … |
| `receiving-code-review` | claude, cursor, codex, agents, gemini | all | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable -… |
| `refactor-apply` | claude, cursor, codex, agents, gemini | all | Use when a refactor plan exists and the next batch should be applied — picks the first todo batch, applies it behaviour-preservingly, and ma… |
| `refactor-conform` | claude, cursor, codex, agents, gemini | all | Use after a refactor batch has been applied, as a second look that fixes any RULES.md violation the batch introduced — behaviour-preservingl… |
| `refactor-planner` | claude, cursor, codex, agents, gemini | all | Use when a codebase needs a professional, AI-friendly restructuring plan — oversized files, duplicated logic, inconsistent naming, unclear m… |
| `requesting-code-review` | claude, cursor, codex, agents, gemini | all | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| `skill-curation` | claude, cursor, codex, agents, gemini | all | Use when adding, changing, removing, or troubleshooting a skill, command, agent, runtime skill, agent tool, or global in the dnsmalla/agent-… |
| `step-review` | claude, cursor, codex, agents, gemini | all | Use when a Loop run has just finished a code-writing step and that step's own diff must be reviewed before the next step runs — writes one r… |
| `subagent-driven-development` | claude, cursor, codex, agents, gemini | all | Use when executing implementation plans with independent tasks in the current session |
| `systematic-debugging` | claude, cursor, codex, agents, gemini | all | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `test-driven-development` | claude, cursor, codex, agents, gemini | all | Use when implementing any feature or bugfix, before writing implementation code |
| `test-gap-writer` | claude, cursor, codex, agents, gemini | all | Use when a Test loop stage should add real tests for ONE step of the step plan (TEST-PLAN.md) or ONE unit-test candidate file from TEST-MAP.… |
| `test-structure-setup` | claude, cursor, codex, agents, gemini | all | Use when a repo has no test folder or no runnable test command — reads the Loop's TEST-STRUCTURE.md (status: missing) and creates the smalle… |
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
| `mirror-web-to-native` | claude, cursor, codex, agents, gemini | all | Use when porting a web feature to iOS and Android, or ensuring feature parity across platforms. Choose this for mirroring, cascade, or multi… |
| `performance-budget` | agents | all | Set and enforce production performance budgets — LCP/CLS/INP for web, cold-start and memory for native, API p50/p95/p99, DB query timing, bu… |

