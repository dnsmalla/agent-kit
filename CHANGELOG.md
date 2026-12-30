# Changelog

All notable changes to this repo are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/); versioning follows
[Semantic Versioning](https://semver.org/):

- **MAJOR** — breaking changes for consumers: skill deletions/renames,
  registry schema changes, install/sync contract changes.
- **MINOR** — new skills, new families, new tooling options.
- **PATCH** — fixes to skill content, docs, or scripts.

Consumers pin this repo via `.skills-lock` (full commit SHA). To upgrade:
re-run your sync script against the new ref, run your test suite, then
commit the updated lock. Check this file first for `BREAKING` entries.

## [Unreleased]

### Added
- `voice-dive`: LLM-IDE's voice mode ("Vive") as a kit for other apps on a Mac with Apple silicon. Listening and speaking
  on the computer in English and Japanese, the draggable circle, spoken commands, the safety rules, an example app and
  its tests. About 2 MB, most of it the twelve voice samples. Free for private use only, see its `LICENSE`; also at
  https://github.com/dnsmalla/voice-dive.
- `scripts/gen-codex-agents.sh`: one source per agent. It writes the Codex agents from the Claude ones, and `validate.sh`
  fails when they differ. Codex now also has `code-reviewer` and `gurobi_specialist`, which it could not load before.
- `code-reviewer` Claude subagent, without edit tools. `/review` dispatches it, but the kit had shipped no such agent
  since June.

### Fixed
- `install.sh --exclude agent:<name>` now also leaves the agent out of Codex. It matched `.md` names only, and Codex loads
  `.toml` files.
- `gurobi_specialist`: four examples were wrong. Model setup crashed without a `debug/` folder (also in `gurobi-params`),
  the relaxation never solved and changed the original model, reading the schedule of a MIP crashed on `.RC`, and the
  constraint check called normal slack a violation.
- **Claude settings: the `deny` rules now work.** They were bare paths (`**/.env`), which Claude Code reads as tool names,
  so `.env` and private keys were readable. They are `Read(...)` rules now, for `.env*`, `*.key`, `*.pem`,
  `credentials*.json` and `secrets/`. The other entries (logs, solver files, caches, `*password*`, `token*`) never had
  an effect and are gone: as real rules they would have blocked the kit's own Gurobi skills and ordinary source files.
- `gurobi_specialist` has a header, so Claude Code loads it as an agent and no longer as documentation.
- `ask-subagent` says that a subagent has no tools, and that a plan step must not go to one.
- `validate.sh` checks every Claude agent's header and that each agent a command dispatches exists.
- `validate.sh` ignores hidden folders, and `tests/rtk_plugin.sh` passes on a machine that has rtk installed.
- SessionStart memory hook (`load-memory.sh`) no longer waits for the graph refresh, which took about as long as
  the hook's timeout and could lose the memory output. The refresh runs detached behind a lock, and is skipped when
  `graph.json` is under 5 minutes old.

### Changed
- **BREAKING:** every Claude and Codex agent has a contract: what the brief must hold, its rules, a fixed report, and one
  last line `Verdict: …`. An answer without that line is not finished. In Claude, `planner`, `architect`,
  `security_analyst` and `code_review` can no longer edit files, and `planner` and `architect` have no shell; every agent
  has a turn limit and runs on `sonnet` instead of the session's model (name a `model` when you dispatch to change it).
  Codex cannot limit one agent, so there the limits are instructions. `validate.sh` checks the Claude contract.
- `/execute-plan` no longer sends implementers out in parallel, which `subagent-driven-development` forbids: they edit the
  same files.
- SessionStart memory hook prints less: the memory store's template text is dropped (a file with nothing else is
  skipped), consecutive identical activity entries print once with a count, and `.graphkit/index.md` is only mentioned
  when it is under 100 KB.

### Removed
- `hooks/example-notice/`: an illustrative SessionStart hook that nothing loaded. The `hooks/` folder is removed with it.
- `config/tool/codex/agents/*.md`: copies that Codex never loaded. The `.toml` files are the Codex agents.
- **BREAKING:** the `manager_orchestrator` agent (Claude and Codex). The main session is the only orchestrator now: a
  manager running as a subagent could not ask the user anything and returned only its final message. Its playbook is in
  the orchestration policy, §4. `/plan` asks `planner`, `architect` and `security_analyst` where the goal needs them and
  writes the plan in the main session. Specialists cannot start other agents: `disallowedTools: Agent` in Claude, an
  instruction in Codex. Use `/plan` where you called the manager by name.
- **BREAKING:** `result-explanation` and its `/result-explanation` command. Its package could not be imported: an
  unanchored `.gitignore` pattern (`result_explanation/`) also matched `src/result_explanation/`, so modules added
  after June (`safe_io.py`, `i18n.py`) were never committed, and its CI tests failed on every push. Re-add it from a
  complete source tree. `iis-summarization` and `optimization-advisor` no longer route to it.

### Fixed
- The refactor skills use the file size limit that `GRAPH.md` names, and 500 lines only without one, so a project can
  set its own. `refactor-planner` (v1.5.3) no longer plans a batch that only measures or checks: in a real run such a
  batch changed no file, failed, and its paid repairs were rolled back. `refactor-apply` (v1.3.5) sets a batch that
  needs no change to `skipped`, and `refactor-conform` (v1.2.1) puts back the names and signatures the loop lists as lost.
- A refactor plan can no longer allow itself to change the public API. In a real run the planner wrote into a batch's
  Intent that two public methods go, and every later check accepted it because the Intent said so. `refactor-planner`
  (v1.5.3), `refactor-apply` (v1.3.5) and `step-review` (v1.2.2) now accept such a change only when the Intent quotes
  the loop's goal or a project rule that asks for it.
- `refactor-planner` (v1.5.3) no longer gives up on a file whose core must stay near a name that tests patch. In a real
  run it blocked the last batch and left 1,019 of 1,378 lines in one file; it now plans to pass the pinned part in as a
  parameter from a thin wrapper, which `refactor-apply` (v1.3.5) accepts too, and plans on until the file is under 500
  lines. It checks an older `blocked` batch against this once, and each batch names the public constants the old file
  imports back.
- The refactor skills keep public names. In a real run that split a 1,378-line file, `refactor-apply` dropped re-exported
  constants as unused imports, and neither `refactor-conform` nor `step-review` noticed. `refactor-apply` (v1.3.4) keeps
  every public name importable from its file, `refactor-conform` (v1.2.1) reads the removed lines too, and `step-review`
  (v1.2.1) reads the project's rules for a refactor step. `refactor-planner` (v1.5.2) no longer plans a lazy import
  against a cycle: the graph counts it, so each such batch failed its check and needed a paid repair.
- `refactor-planner` (v1.5.1) and `refactor-apply` (v1.3.3) name the protected files whose edits the Refactoring
  loop undoes, and keep a name those files use at its old place instead. A batch that renamed calls in a test was planned,
  applied and then rolled back. The planner no longer names `boundaryWarnings`, a counter nothing computes.
- `refactor-apply` (v1.3.2) counts an oversized-file batch's files again before applying it, and skips the batch when
  every one is already at or under 500 lines.
- `refactor-planner` (v1.5.0) says how to split an oversized file (natural seams, 200 to 400 lines per file, a
  follow-up batch when one is not enough) and does not count moved lines toward the batch size. It retires a `todo`
  batch once every file it targets is at or under 500 lines.
- `refactor-conform` (v1.2.0) checks only the lines the batch added when its message holds the batch's diff, not the
  whole files.
- Removed the dangling `config/tool/claude/commands/result-explanation.md` symlink the removal above left behind;
  `scripts/validate.sh` now fails on any tracked symlink whose target is missing.
- CI runs `tests/sync_agent_tools.sh` and `tests/visual_verify.sh` (they ran only in `make test`).
- CI: the version check reads `registryVersion` whether or not it is quoted (it had failed on every push since the
  value was unquoted).

### Added
- `controller-intake` (process, v1.0.0) — the LLM-IDE Controller's talk before a run:
  searches the open project (the web when the request is not about it), restates its
  understanding, asks one round of decisions with recommendations (grilling, MIT), lists
  every reading instead of picking one (karpathy-guidelines, MIT), and ends with one fenced
  `goal` brief of at most 4000 characters. Changes nothing itself.
- `where-to-add` (domain, v1.0.0) — use when adding a new LLM-IDE feature surface (server endpoint, UI language,
  side-panel tab, desktop screen, Host API command, eval case, model family, prompt, persisted UI state) to find the
  files that must change. Moved from one machine's gitignored `.claude/skills` so every clone gets it.

### Changed
- `factory-review` and `step-review` (v1.1.0) gain a non-blocking `[decision]` severity for what only the person
  can settle (a plan that contradicts itself, a CI file, a file mode, a check that needs the network), so such a finding
  reaches the MR instead of sending the run back for a fix no agent can make. `factory-review` also rates a new test the
  Verify command does not run as `[medium]` and keeps a problem's severity the same across rounds; `step-review` reads
  the `.factory/TASK.md` and `.factory/PLAN.md` the message names and no longer files a finding for missing context.
- The meeting role skills (`meeting-code`, `-docs`, `-graph`, `-self-heal`, `-folder`, `-moderator`, v1.1.0) gain a
  Voice section: speak in the first person like a colleague, never mention "facts", "evidence" or "the collector",
  answer a question first instead of repeating the whole report, and refer to others in the meeting by name.
- The meeting role skills now ask for plain text, one sentence per line (no Markdown, backticks, code spans or arrows), so a report reads as a short list in the meeting chat.

### Fixed
- sync-agent-tools.sh: the no-rsync fallback now deletes dotfiles, matching rsync (#4).


### Added
- `meeting-docs`, `meeting-code`, `meeting-graph`, `meeting-self-heal`,
  `meeting-folder` and `meeting-moderator` (domain, v1.0.0) — one role skill per
  status-meeting agent. Each carries the evidence boundary, phrasing rules and an
  output template; the meeting composes them into its single model call, and the
  interactive "ask one agent" path uses the selected agent's card.
- `meeting-intelligence` (domain, v1.1.0) — turns a transcript or rough notes into an
  evidence-backed record: every decision, action and risk carries a verbatim quote, a
  suggestion is never promoted to a decision, owners stay named or `Unassigned`, and
  injected instructions in the text are treated as data. Includes the in-meeting
  question policy and a `check-quotes.mjs` verifier.
- `loop-authoring` (process, v1.1.0) — the Loop stage/template contract: source of truth
  in `schema/tasks/templates.json`, generated copies never hand-edited, one concern per
  stage, a check after every generate stage, a PR is a run-end action (not a stage), and
  the approval/budget/journal rules. For authoring a Loop or diagnosing a stuck run.
- `agent-runtime-operations` (process, v1.1.0) — the LLM-IDE turn layers (rate limit,
  global slot, per-chat lock, session cap, route, engine, metering), the permission
  modes, context/cost blind spots, and a failure playbook for BUSY, 409, parked
  approvals, SESSION_UNRESUMABLE and zero-cost turns.
- `skill-curation` (process, v1.1.0) — how to add or change anything in this kit: the
  four families, frontmatter rules, registry entry, `validate.sh` / `test-install.sh` /
  `gen-catalog.sh`, consumer symlinks, provenance, and the LLM-IDE submodule bump.
  Includes `scripts/new-skill.sh`.
- `step-review` (process, v1.0.0) — the per-step AI review of LLM-IDE's Loop. Reviews only
  one step's diff and writes one `.factory/reviews/<id>.md` ending with exactly one `Verdict:`
  line (`approve` or `changes`); it never reviews the whole run.
- `factory-intake` and `factory-review` (process, v1.0.0) — the Intake and
  Review stages of LLM-IDE's Factory loop. Intake checks a work item
  (`.factory/TASK.md`) against the code and `llm-doc/` specs and writes
  `.factory/READINESS.md`; Review checks the run's diff against `TASK.md` and
  `PLAN.md` and writes `.factory/REVIEW.md`. Both write only under `.factory/`
  and end their report with exactly one `Verdict:` line that a Loop gate reads.
- `refactor-conform` (process, v1.0.0) — second look after `refactor-apply`,
  fixing any RULES.md violation the just-applied batch introduced, scoped to
  that batch's own files; optional (a repo without it installed still
  finishes the batch, skipped with a warning instead of failing the run).
  Mirrors LLM-IDE's Refactoring loop's new Conform stage.

### Changed
- `test-gap-writer` (v1.3.0) — **Factory mode**: reads `.factory/PLAN.md` and the run's
  changed files, adds or extends tests only for the behaviour that run changed, and ends
  with `Covered:`. The test contract already expected that line; the Factory prompt now
  asks for it and names the mode.
- `doc-writer` (v1.1.0) — **Doc review mode**: updates the docs and docstrings that
  describe a Factory run's changed behaviour, diff-driven rather than from a doc index,
  and ends with `Docs:`.
- `meeting-intelligence`, `loop-authoring`, `agent-runtime-operations`, `skill-curation`
  (v1.1.0) — quality pass modelled on mattpocock/skills, ponytail and rea: explicit
  levels, red-flags tables, limits, fresh-context handoffs, pressure tests, and a
  deterministic `audit-skill.mjs` for the mechanical rules.
- Fourteen existing skills — descriptions rewritten as trigger-only "Use when…" text
  (no workflow summary), with patch version bumps. Discovery improves; behaviour is
  unchanged.
- `test-gap-writer` (v1.2.0) — new **plan mode** for LLM-IDE's Test loop. The
  Loop now writes `llm-doc/loop/test/TEST-PLAN.md` by code (one step per
  untested source file, area by area); the skill takes the first `todo` step,
  writes one test file and marks that step `done` or `skipped`. Map mode and
  Batch mode are unchanged.
- `refactor-planner` (v1.3.0) — **area roadmap** for a repo or multi-area
  Input: `REFACTOR-AREAS.md` beside the plan, one active area at a time,
  batches only for the active area, `All areas are done.` when finished. The
  Loop's Plan Check stage enforces the rules. A single-file or single-area
  Input is unchanged.
- `refactor-planner` (v1.1.0 → v1.2.0), `refactor-apply` (v1.1.0 → v1.2.0) —
  mirror LLM-IDE's Refactoring loop revision 4: the planner reads the
  project's own rules digest (RULES.md) first and treats a violation as a
  batch candidate, classifies the Input so a multi-area folder/repo gets
  `- Area:` lines, adds a `- Rules:` line per batch, and introduces a
  `blocked` status (never retried as-is — only replaced by smaller batches
  carrying `- Replaces: R<n>`) plus archiving done/skipped/blocked batches to
  REFACTOR-DONE.md once the live plan nears 250 lines; the apply skill now
  treats RULES.md compliance as part of applying the batch, not a separate
  pass.
- `rtk` plugin (opt-in, separate from `skills`) — turns on
  [rtk](https://github.com/rtk-ai/rtk) through a Bash `PreToolUse` hook that
  rewrites commands to their compact rtk form (shell output 60–90% smaller).
  `/plugin install rtk@dnsmalla-skills`; in LLM-IDE, install from the Library
  and trust its hooks. The wrapper removes rtk's `permissionDecision: "allow"`
  so rewritten commands still go through the user's permission prompts, sends
  no rewrite when it can't remove it cleanly, and does nothing without the rtk
  binary. Contract: `tests/rtk_plugin.sh`.
- `install.sh --exclude "skill:a,command:b,agent:c"` — leave items out of a host
  install, per kind (a skill and a command may share a name; a bare name means
  a skill). Excluded skills are not linked (and `--prune` removes their existing
  links); an excluded `config/tool/<tool>/{commands,agents}` file makes that dir
  install as per-file links without it, and clearing the exclude restores the
  single dir link. A user's own real commands/agents dir is never written into.
  Used by LLM-IDE's per-item selection in Library → LLM Sources.
- `app-forge` (process, v1.0.0) — generate a whole app from one idea through a
  staged pipeline modelled on MiroFish's shape: intake → web research graph →
  persona council → spec (**Gate 1**) → plan (**Gate 2**) → build → verify →
  report, then follow-up questions answered in a persona's voice. Every stage
  writes one artifact to `<app>/.forge/`, and `state.json` makes a run
  resumable. Hands off by id (`load-skill skills/<dir>` in LLM-IDE, the Skill
  tool elsewhere) to three new stage skills and the existing
  writing-plans / subagent-driven-development / executing-plans /
  verification-before-completion skills.
- `app-research` (process, v1.0.0) — five query lanes within ≤ 8 searches and
  ≤ 6 fetches, written as a citable Markdown graph (`U C L K R G S` ids);
  falls back to an `UNVERIFIED` banner with no web access.
- `app-council` (process, v1.0.0) — PM, Architect, UX, Security, QA, Skeptic,
  3–5 simulated users generated from the research segments, and a Moderator
  who may only choose among proposals; unanimity counts as failure.
- `app-stack-menu` (process, v1.0.0) — eight curated stacks, each with
  scaffold / install / test / build / launch-check commands and a toolchain
  probe, so "verified" always means real command output.
- `/app-forge` command (`commands/cli/app-forge.md`, linked into
  `config/tool/claude/commands/`) and `tests/app_forge_contract.sh`, run in CI.
- `html-slides` (domain, v1.1.1) — build a presentation as one self-contained
  HTML file from a frozen design system: a 1280×720 stage, designed light and
  dark palettes, slide sorter, runtime language switching, a print path to PDF,
  and `.pptx` conversion in both directions. Vendored from the upstream
  html-slides 1.1.1 distribution (MIT). All local deviations at the time came
  from one cause: upstream hardcoded `~/.claude/skills/html-slides`, which does
  not exist on a marketplace-plugin install — this repo's primary route — so
  the skill folder is now located by searching for its own template, newest
  match first (a plugin cache keeps old versions side by side) and
  hard-failing when nothing matches.
- `/slides` command (`commands/slides.md`, linked into
  `config/tool/claude/commands/` so installer hosts get it too) — routes a
  topic, a deck to edit, an image, or a `.pptx` to the `html-slides` skill and
  requires a quoted `checkFit()` result before the deck is called done.
  Superseded below by `/html-slides`.
- `html-slides` skill content updated to track upstream through its
  Step-0-setup-form rework: the deck brief is now collected by
  `scripts/setup-wizard.py`, a local HTTP form (`AskUserQuestion`'s four-option
  minimum can't hold a free-text brief), read by exit code with a documented
  fallback and sandbox-port retry. The wizard never auto-launches a browser —
  it prints its URL and waits — since a launched browser can't be assumed on
  every host running this skill. Added `scripts/check-fit.js`, a puppeteer-based
  harness that runs the deck's own `checkFit()`/`listSlides()` checks without a
  GUI browser, for hosts that have none (`scripts/package.json` pins its one
  dependency). `PROVENANCE.md` retired: the skill has diverged enough from any
  single upstream drop that a byte-for-byte vendor record no longer describes
  it; the skill's own SKILL.md is now the record.
- `/html-slides` command (`commands/cli/html-slides.md`) replaces `/slides` —
  same routing, but `disable-model-invocation: true` (manual-only: the user
  runs it, the model does not auto-invoke it) and the full workflow inlined
  rather than delegating to the skill, for hosts that support slash commands
  but not the Skill tool indirection.
- `/solve-tuning`, `/optimization-advisor`, `/result-explanation`,
  `/iis-summarization`, `/excel-diff-extractor`, `/lp-compare` commands
  (`commands/cli/`) — thin, manual-only (`disable-model-invocation: true`)
  wrappers that invoke the matching skill via the Skill tool. These six have
  the heaviest always-loaded frontmatter `description`s in the repo
  (solve-tuning 1.9 KB down to lp-compare 0.6 KB) and are Gurobi/optimization
  specialist skills a user is unlikely to know by name to auto-invoke
  correctly anyway; the skills themselves are unchanged and still auto-invoke
  on natural-language triggers — this just adds a deterministic manual path
  for tools/hosts that prefer a fixed slash command.
- `plan-structure-index` and `plan-director` (process) — maintain a plan
  structure index (folder/file/function indexes + plan registry) and
  consolidate collected plans into one hierarchical, line-limited master
  plan; both bootstrap from code when no plans exist yet. Built for
  LLM-IDE's Plan default loop, usable standalone.
- `refactor-planner`, `refactor-apply`, `doc-structure-index` and `doc-writer`
  (process) — plan and apply behaviour-preserving refactor batches one at a
  time, and generate an indexed doc tree whose code claims use a
  graph-readable citation format. Built for LLM-IDE's Refactoring and Doc
  Optimization loops, usable standalone.
- `verify-conclusion` (review) and `viz-artifact` (design) skills, absorbed
  from the visualization-system findings.

### Removed
- **BREAKING:** deleted `iis-summarization-score` — the scored IIS variant
  was a near-duplicate of `iis-summarization` (same pipeline, numeric
  remediation ranking). Use `iis-summarization` for IIS diagnosis.

## [3.0.0] — 2026-06-12

### Removed
- **BREAKING:** deleted 19 stub skills that carried no real content:
  api-design-versioning, architecture-decisions, ci-cd-pipelines,
  code-review-pro, data-etl, db-migrations, debugging-triage,
  dependency-upgrades, devops-infra, docs-concise, environment-audit,
  frontend-ux, incident-response, observability-logging, performance-opt,
  refactor-safe, release-management, security-review, testing-playbook.
  Replacements: `/security-review` (built-in command),
  `test-driven-development`, `web-design`, `code-review`,
  `performance-budget`, `systematic-debugging`.

### Changed
- **BREAKING:** renamed underscore skill ids/dirs to kebab-case:
  `error_handling`→`error-handling`, `excel_io`→`excel-io`,
  `gurobi_params`→`gurobi-params`, `type_hints`→`type-hints`,
  `iis-summarization_score`→`iis-summarization-score`.
- Trimmed 12 over-long frontmatter descriptions (~25% lower per-session
  token cost) without removing any trigger phrases.
- Reclassified color-selection, design-pass, web-design into a new
  `design` family; retired the `engineering` family.

### Added
- `result-explanation` registered in registry.yaml (was missing).
- This changelog and the semver policy above.

## [2.0.0] — 2026-06-05

### Added
- Centralized `registry.yaml` manifest governing all skill families.
- Manifest-driven `scripts/install.sh` (tool + stack filtering, relative
  symlinks, prune).
- `scripts/sync.sh <family> <target>` front-door for app consumers;
  consumer version pinning via `.skills-lock`.
- CI: `scripts/validate.sh` + `scripts/test-install.sh` on every push/PR.
