# skills

**The single source of truth for skills.** A self-contained Claude Code plugin marketplace of
development-workflow process-skills (brainstorming, TDD, debugging, planning, code review),
design skills, auto-system scaffold/codegen skills, and GRID domain skills
(IIS diagnosis, LP comparison, optimization advising) — **60 skills** in `skills/`, governed
by a single [`registry.yaml`](registry.yaml) manifest. Install it in any project via the
marketplace (no copies) or the manifest-driven [`scripts/install.sh`](scripts/install.sh).

📖 Browse every skill in [`CATALOG.md`](CATALOG.md) · add or change one via [`CONTRIBUTING.md`](CONTRIBUTING.md).

### Skill families in this repo

| Family | Dir | Consumed by | How |
|---|---|---|---|
| **Agent skills** (domain · scaffold · design · process · command · review) | `skills/` | any Claude Code / Cursor / Codex / `.agents` project | plugin marketplace (below), or `scripts/install.sh` (manifest-filtered symlinks) |
| **App-runtime prompt-skills** | `runtime/` | Swift apps with a `SkillRunner` (InfiniteBrain) | `scripts/sync-runtime.sh` → app's bundled skills dir |
| **Agent-loop domain tools** | `agent-tools/` | TS agent-loop apps (LLM IDE extension) | `scripts/sync-agent-tools.sh` → app's `internal/skills` dir (mirrored with `--delete`) |
| **Agent-loop global tools** | `agent-globals/` | TS agent-loop apps (LLM IDE extension) | `scripts/sync-agent-globals.sh` → app's `global` dir (copies the `.md` defs; app-local `prompt.md`/helpers preserved) |

> Tool **definitions** (`.md`: name/kind/schema) live here; their **handlers**
> (the code that executes a `read`/`write` tool) stay in the consuming app, resolved by
> name at load time. Author the definition here; keep the handler with the app.
>
> **agent-tools vs agent-globals:** `agent-tools/` are *domain* tools (e.g. create-gitlab-issue)
> that fully mirror into the app's `internal/skills`. `agent-globals/` are the *always-on*
> agent-loop primitives (ask-internal, ask-subagent, update-file) that sit in the app's
> `global` dir next to the app's own (non-central) system `prompt.md`.

The point: **all skills are authored here, in one place.** A consuming system doesn't
maintain its own skills — it pulls the family its runtime understands from this repo.

### Which skill source should I use?

| Your project | Skill source |
|---|---|
| **Plain Claude Code anywhere** | This repo via the marketplace (below) — nothing copied in. |
| **Cursor / Codex / `.agents`** | This repo via `scripts/install.sh` (manifest-filtered relative symlinks). |
| **Managed by the System Controller** (`auto_sys/*`, `.system-controller/`) | This repo, wired in as the `.skills` submodule + `install.sh` during setup. See [docs/CENTRALIZATION_PLAN.md](docs/CENTRALIZATION_PLAN.md) for the migration that makes `environment-settings`/`auto-system` consume from here instead of shipping their own copies. |

This repo is the canonical home for **every** skill: GRID domain skills, the workflow skills
tracking [obra/superpowers](https://github.com/obra/superpowers), `grilling` from
[mattpocock/skills](https://github.com/mattpocock/skills) (MIT), the auto-system scaffold
skills, and the design/process/command/review catalogues.

**Mirrored skills are verbatim copies.** `brainstorming`, `writing-plans`,
`executing-plans`, `subagent-driven-development` and `grilling` are byte-for-byte
copies of their upstreams so a refresh is a clean re-pull and any drift shows up as a
diff. Adapt them at the consumer instead: LLM-IDE, for example, injects them into its
planning modes with a bindings block that redirects file writes to its `save-plan`
tool (see `extension/llm_agent/runtime/plan-pipeline.mjs` there). Do not edit these
five in place. `system-controller` already consumes this repo as a pinned submodule;
see the plan above for remaining consumers.

**`html-slides` started as a vendored skill**, but has since diverged enough
(setup-form rework, headless verification harness) that a byte-for-byte
vendor record no longer describes it — `skills/html-slides/SKILL.md` is now
the source of truth, with changes recorded in the changelog.

## Install in any project (the central way)

```text
# 1. Add the marketplace (once per machine)
/plugin marketplace add dnsmalla/agent-kit

# 2. Install the plugin
/plugin install skills@dnsmalla-skills
```

Restart Claude Code afterward. Skills are now available in every session — nothing is
vendored into the project, so there are no local copies to keep in sync.

To update everywhere: push changes here, then `/plugin marketplace update dnsmalla-skills`.

### Install via the manifest (Cursor / Codex / `.agents` / System Controller)

For tools that don't read the marketplace, or when you want version-pinned, stack-filtered
skills as relative symlinks from one clone:

```bash
# all tools, gated by the host's active stacks
scripts/install.sh <project> --stacks "python,typescript"
# specific tools only
scripts/install.sh <project> --tool cursor --tool codex
# preview / clean up
scripts/install.sh <project> --dry-run
scripts/install.sh <project> --tool claude --prune   # drop links no longer selected
```

`install.sh` reads [`registry.yaml`](registry.yaml) and installs each skill whose `tools:`
includes the target tool **and** whose `stacks:` are satisfied (empty = always). Adding a
skill = one directory in `skills/` + one entry in `registry.yaml`; `scripts/validate.sh`
enforces they stay in lock-step.

### Local development

```bash
# Load the working copy for a single session (for authoring/testing)
claude --plugin-dir ~/Desktop/skills
```

### Other tools (Codex / Cursor / .agents)

Those tools don't read Claude Code's marketplace. For them, symlink from this single
central clone instead of copying — see [`docs/multi-tool.md`](./docs/multi-tool.md).

## Usage

Skills activate automatically when Claude detects a matching context. You can also invoke them directly with `/skill-name`:

```
/iis-summarization path/to/model.lp
/lp-compare file1.lp file2.lp
/optimization-advisor
/math-olympiad
/code-review
/reviewer https://github.com/org/repo/pull/42
```

## Skills

### Optimization & Math

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [iis-summarization](./skills/iis-summarization/) | `.lp` file, "model is infeasible" | IIS computation + Chinneck reduction + plain-language root cause report |
| [lp-compare](./skills/lp-compare/) | "compare LP", two `.lp` paths | Structured diff of objectives, constraints, and variables |
| [optimization-advisor](./skills/optimization-advisor/) | "formulation", "solver is slow", "Big-M" | Modeling advice backed by 10 reference files (solvers, decomposition, anti-patterns, benchmarks) |
| [math-olympiad](./skills/math-olympiad/) | "IMO", "Putnam", "prove this" | Competition math solver with adversarial verification and LaTeX/PDF output |

### Document & Data Processing

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [excel-diff-extractor](./skills/excel-diff-extractor/) | "compare Excel", two files/dirs | Cell-by-cell comparison with bilingual (JP + EN) Markdown summary |
| [grid-pptx](./skills/grid-pptx/) | "create presentation", "PPTX" | Generate or convert GRID-branded PowerPoint decks |

### Code Review

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [code-review](./skills/code-review/) | "review this", local diff | 2-agent review (Haiku), memory-cached conventions, max 10 findings |
| [reviewer](./skills/reviewer/) | PR URL, "review this PR" | 5 parallel Sonnet agents, confidence scoring (80+ threshold), auto-comment |

### Development Workflows

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [brainstorming](./skills/brainstorming/) | Before building features | Explore intent, requirements, and design before implementation |
| [grilling](./skills/grilling/) | Stress-testing a stated plan | Interrogate a design tree in rounds until nothing is silently assumed |
| [assist-plan](./skills/assist-plan/) | "Grill me", "plan this with me" | The grilling-first planning pipeline: grill → write plan → save → execute |
| [writing-plans](./skills/writing-plans/) | Multi-step tasks | Design implementation plans with dependencies and checkpoints |
| [executing-plans](./skills/executing-plans/) | After writing a plan | Follow a plan step-by-step with progress tracking |
| [plan-structure-index](./skills/plan-structure-index/) | Plans/structure changed | Maintain the folder/file/function indexes + plan registry that ground planning |
| [plan-director](./skills/plan-director/) | Plans piling up unlinked | Consolidate collected plans (or bootstrap from code) into one indexed master plan |
| [refactor-planner](./skills/refactor-planner/) | Code needs restructuring | Plan small, ordered, behaviour-preserving refactor batches plus an AI-friendly setup |
| [refactor-apply](./skills/refactor-apply/) | Refactor plan has todo batches | Apply the first todo batch only, satisfying RULES.md, mark it done/skipped, never commit |
| [refactor-conform](./skills/refactor-conform/) | A refactor batch was just applied | Second look that fixes any RULES.md violation the batch introduced, only on the lines it changed; optional, skipped with a warning if not installed |
| [factory-intake](./skills/factory-intake/) | A Factory run starts its Intake stage | Check the work item against the code and llm-doc/ specs; write .factory/READINESS.md ending in `Verdict: ready` or `Verdict: needs-decision` |
| [factory-review](./skills/factory-review/) | A Factory run reaches its Review stage | Review the run's diff against TASK.md and PLAN.md; write .factory/REVIEW.md ending in `Verdict: approve` or `Verdict: changes` |
| [doc-structure-index](./skills/doc-structure-index/) | Doc tree needs an index | Map codebase areas to doc pages and the files/symbols each must cover |
| [doc-writer](./skills/doc-writer/) | Doc pages missing or drifted | Write/update indexed pages with graph-readable code citations |
| [subagent-driven-development](./skills/subagent-driven-development/) | Independent parallel tasks | Execute plan tasks using parallel subagents |
| [dispatching-parallel-agents](./skills/dispatching-parallel-agents/) | Fan-out work | Patterns for distributing work across subagents |
| [systematic-debugging](./skills/systematic-debugging/) | Bug investigation | Reproduce, hypothesize, test, fix — structured debugging |
| [test-driven-development](./skills/test-driven-development/) | Writing tests | Red-green-refactor TDD cycle |
| [requesting-code-review](./skills/requesting-code-review/) | After completing a task | Dispatch a reviewer subagent to catch issues early |
| [receiving-code-review](./skills/receiving-code-review/) | When feedback arrives | Handle review feedback with technical rigor |
| [finishing-a-development-branch](./skills/finishing-a-development-branch/) | Branch ready to merge | Tests, cleanup, commit message, PR creation |
| [verification-before-completion](./skills/verification-before-completion/) | Before reporting done | Verify changes actually work as intended |
| [using-git-worktrees](./skills/using-git-worktrees/) | Parallel isolated work | Use git worktrees without stashing |
| [using-superpowers](./skills/using-superpowers/) | Finding available skills | Discover and invoke the right skill for a task |
| [writing-skills](./skills/writing-skills/) | Creating new skills | Author, test, and iterate on skills using TDD |

## Token Efficiency

Several skills in this plugin are designed to minimize token consumption compared to their stock equivalents.

### code-review (custom) vs stock code-review

| Step | Stock (Anthropic default) | Custom (this plugin) |
|------|---------------------------|----------------------|
| Eligibility check | 1 Haiku agent | Bash `gh pr view` only |
| Gather CLAUDE.md rules | 1 Haiku agent per run | Memory cache (reads once, reuses across reviews) |
| Summarize PR | 1 Haiku agent | Inline — no agent |
| Review changes | 5 Sonnet agents in parallel | 1 Haiku agent |
| Score each finding | N Haiku agents (one per finding) | 1 Haiku agent (batch verification) |
| Post comment | 1 Haiku agent | Bash `gh pr comment` only |
| **Total agents** | **~10** | **2** |
| **Estimated tokens per review** | **~150k-300k** | **~20k-40k** |

The custom `code-review` skill achieves this by:
- **Memory caching**: CLAUDE.md rules and project conventions are saved to memory after the first review. Subsequent reviews skip re-reading and re-parsing those files entirely.
- **Single-pass review**: One focused Haiku agent replaces five parallel Sonnet agents. Haiku is sufficient for code review — the quality bottleneck is false positive filtering, not model capability.
- **Bash over agents**: Eligibility checks and comment posting use direct `gh` commands instead of spawning agents.

### optimization-advisor — on-demand reference loading

The optimization-advisor has 10 reference files (~3,800 lines total). Instead of loading all references into context, the skill instructs Claude to read only the 2-3 files relevant to the user's specific question. A scheduling question loads `problem-catalog.md` + `solvers.md`; a "solver is slow" question loads `parameter-tuning.md` + `antipatterns.md`. This keeps per-query token usage at ~30-50% of what a monolithic skill would consume.

### iis-summarization — reduced IIS for the summarizer

The IIS from Gurobi can be thousands of constraints. The `--agent-mode` flag runs a Chinneck deletion filter with a `--reduce-target 100` cap, so the summarizer subagent receives at most ~100 constraints instead of the full IIS. On large models (10k+ constraints), this can reduce the summarizer's input from ~50k tokens to ~5k tokens — a 10x reduction.

### General design principles

- **Haiku over Sonnet/Opus**: Use the smallest model that produces correct output. Code review, eligibility checks, and scoring don't need frontier-tier reasoning.
- **Bash over agents**: When a task is just running a command and parsing output (git diff, gh pr view, file reads), use Bash directly instead of spawning an agent.
- **Memory caching**: Store project context (conventions, rules, false positive patterns) in Claude's memory system. Avoids re-discovering the same information every session.
- **On-demand references**: Large reference collections are loaded selectively, not wholesale. Each skill's SKILL.md specifies which references to read based on the query type.
- **Capped output**: Skills like code-review limit findings to 10 and filter by confidence score, preventing runaway token usage on noisy reviews.

## Plugin Structure

```
skills/                        ← repo root (a Claude Code marketplace)
  .claude-plugin/
    marketplace.json           # Marketplace manifest (lists the `skills` plugin)
    plugin.json                # Plugin metadata (name, version, author)
  skills/                      # All skills live here
    <skill-name>/
      SKILL.md                 # Skill definition with YAML frontmatter (required)
      references/              # Reference documents loaded on demand
      scripts/                 # Bundled Python/shell scripts
      agents/                  # Subagent system prompts
      evals/                   # Evaluation and trigger test data
  docs/
    multi-tool.md              # Consuming skills from Codex/Cursor/.agents
```

Each `SKILL.md` requires YAML frontmatter with at minimum `name` and `description`:

```yaml
---
name: skill-name
description: >
  What this skill does and when to trigger it.
---
```

## Contributing

```bash
cd ~/Desktop/skills
git add -A && git commit -m "description of changes"
git push
```

**Creating a new skill:** Create `skills/<name>/SKILL.md` (YAML frontmatter with `name` + `description`), add `references/` or `scripts/` as needed, update this README. Push, then consumers get it via `/plugin marketplace update dnsmalla-skills`.

**Testing a skill:** Load locally with `claude --plugin-dir ~/Desktop/skills`, invoke `/skill-name`, verify it triggers. Store test cases in `evals/`.
