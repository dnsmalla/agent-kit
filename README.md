# grid-skills

Claude Code plugin for GRID — optimization diagnostics, mathematical problem solving, development workflows, and code review.

## Installation

```bash
# Load for a single session
claude --plugin-dir ~/Desktop/skills

# Or install permanently
claude plugin install --plugin-dir ~/Desktop/skills
```

Restart Claude Code after installation for skills to become available.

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
| [iis-summarization](./iis-summarization/) | `.lp` file, "model is infeasible" | IIS computation + Chinneck reduction + plain-language root cause report |
| [iis-summarization_score](./iis-summarization_score/) | Scored IIS variant | Same pipeline with numeric remediation ranking |
| [lp-compare](./lp-compare/) | "compare LP", two `.lp` paths | Structured diff of objectives, constraints, and variables |
| [optimization-advisor](./optimization-advisor/) | "formulation", "solver is slow", "Big-M" | Modeling advice backed by 10 reference files (solvers, decomposition, anti-patterns, benchmarks) |
| [math-olympiad](./math-olympiad/) | "IMO", "Putnam", "prove this" | Competition math solver with adversarial verification and LaTeX/PDF output |

### Document & Data Processing

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [excel-diff-extractor](./excel-diff-extractor/) | "compare Excel", two files/dirs | Cell-by-cell comparison with bilingual (JP + EN) Markdown summary |
| [grid-pptx](./grid-pptx/) | "create presentation", "PPTX" | Generate or convert GRID-branded PowerPoint decks |

### Code Review

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [code-review](./code-review/) | "review this", local diff | 2-agent review (Haiku), memory-cached conventions, max 10 findings |
| [reviewer](./reviewer/) | PR URL, "review this PR" | 5 parallel Sonnet agents, confidence scoring (80+ threshold), auto-comment |

### Development Workflows

| Skill | Trigger | What It Does |
|-------|---------|--------------|
| [brainstorming](./brainstorming/) | Before building features | Explore intent, requirements, and design before implementation |
| [writing-plans](./writing-plans/) | Multi-step tasks | Design implementation plans with dependencies and checkpoints |
| [executing-plans](./executing-plans/) | After writing a plan | Follow a plan step-by-step with progress tracking |
| [subagent-driven-development](./subagent-driven-development/) | Independent parallel tasks | Execute plan tasks using parallel subagents |
| [dispatching-parallel-agents](./dispatching-parallel-agents/) | Fan-out work | Patterns for distributing work across subagents |
| [systematic-debugging](./systematic-debugging/) | Bug investigation | Reproduce, hypothesize, test, fix — structured debugging |
| [test-driven-development](./test-driven-development/) | Writing tests | Red-green-refactor TDD cycle |
| [requesting-code-review](./requesting-code-review/) | After completing a task | Dispatch a reviewer subagent to catch issues early |
| [receiving-code-review](./receiving-code-review/) | When feedback arrives | Handle review feedback with technical rigor |
| [finishing-a-development-branch](./finishing-a-development-branch/) | Branch ready to merge | Tests, cleanup, commit message, PR creation |
| [verification-before-completion](./verification-before-completion/) | Before reporting done | Verify changes actually work as intended |
| [using-git-worktrees](./using-git-worktrees/) | Parallel isolated work | Use git worktrees without stashing |
| [using-superpowers](./using-superpowers/) | Finding available skills | Discover and invoke the right skill for a task |
| [writing-skills](./writing-skills/) | Creating new skills | Author, test, and iterate on skills using TDD |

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
grid-skills/
  .claude-plugin/
    plugin.json              # Plugin metadata (name, version, author)
  <skill-name>/
    SKILL.md                 # Skill definition with YAML frontmatter (required)
    references/              # Reference documents loaded on demand
    scripts/                 # Bundled Python/shell scripts
    agents/                  # Subagent system prompts
    evals/                   # Evaluation and trigger test data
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

**Creating a new skill:** Create a folder with a `SKILL.md`, add `references/` or `scripts/` as needed, update this README, and restart Claude Code.

**Testing a skill:** Invoke with `/skill-name` and verify it triggers correctly. Store test cases in `evals/`.
