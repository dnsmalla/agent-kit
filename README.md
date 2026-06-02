# grid-skills

Claude Code plugin for GRID — optimization diagnostics, development workflows, and code review.

## Installation

```bash
claude plugin install --plugin-dir ~/Desktop/skills
```

Or load for a single session:

```bash
claude --plugin-dir ~/Desktop/skills
```

## Skills

### Optimization

| Skill | Purpose |
|-------|---------|
| [iis-summarization](./iis-summarization/) | Diagnose infeasible Gurobi models — IIS computation, Chinneck reduction, data/structure classification, plain-language report. |
| [iis-summarization_score](./iis-summarization_score/) | Scored variant of IIS summarization with numeric remediation ranking. |
| [lp-compare](./lp-compare/) | Compare two LP files — objectives, constraints, variable presence. Includes Python comparator script. |
| [optimization-advisor](./optimization-advisor/) | Mathematical optimization advisor — formulation, solvers, decomposition, metaheuristics, anti-patterns, benchmarks. 10 reference files. |
| [math-olympiad](./math-olympiad/) | Competition math solver (IMO, Putnam, USAMO, AIME) with adversarial verification and LaTeX/PDF output. |

### Document & Data Processing

| Skill | Purpose |
|-------|---------|
| [excel-diff-extractor](./excel-diff-extractor/) | Compare two Excel/CSV inputs cell-by-cell; produce bilingual (JP + EN) Markdown diff summary. |
| [grid-pptx](./grid-pptx/) | Generate GRID-branded PowerPoint decks from scratch or convert existing `.pptx`. |

### Code Review

| Skill | Purpose |
|-------|---------|
| [code-review](./code-review/) | Token-efficient local diff review — 2 Haiku agents max, memory-cached project context. |
| [reviewer](./reviewer/) | Multi-agent PR review — 5 parallel Sonnet agents, confidence scoring (threshold 80+), auto-comment on GitHub. |

### Development Workflows

| Skill | Purpose |
|-------|---------|
| [brainstorming](./brainstorming/) | Explore intent, requirements, and design before implementation. |
| [dispatching-parallel-agents](./dispatching-parallel-agents/) | Patterns for fanning out work to parallel subagents. |
| [executing-plans](./executing-plans/) | Follow a plan step-by-step with checkpoints. |
| [finishing-a-development-branch](./finishing-a-development-branch/) | Wrap up a branch: tests, cleanup, commit, PR. |
| [receiving-code-review](./receiving-code-review/) | Handle review feedback with technical rigor. |
| [requesting-code-review](./requesting-code-review/) | Dispatch a reviewer subagent to catch issues early. |
| [subagent-driven-development](./subagent-driven-development/) | Execute plans with independent parallel subagents. |
| [systematic-debugging](./systematic-debugging/) | Structured debugging: reproduce, hypothesize, test, fix. |
| [test-driven-development](./test-driven-development/) | Red-green-refactor TDD cycle. |
| [using-git-worktrees](./using-git-worktrees/) | Isolate parallel work using git worktrees. |
| [using-superpowers](./using-superpowers/) | Meta-skill: how to find and invoke skills. |
| [verification-before-completion](./verification-before-completion/) | Verify changes work before reporting done. |
| [writing-plans](./writing-plans/) | Design implementation plans before touching code. |
| [writing-skills](./writing-skills/) | Create, edit, and test skills using TDD. |

## Structure

```
grid-skills/
  .claude-plugin/
    plugin.json          # Plugin metadata
  <skill-name>/
    SKILL.md             # Skill definition (required)
    references/          # Reference docs (optional)
    scripts/             # Bundled scripts (optional)
    agents/              # Subagent prompts (optional)
    evals/               # Evaluation data (optional)
```

Every skill must have a `SKILL.md` with YAML frontmatter containing at minimum `name` and `description`.

## Development

```bash
cd ~/Desktop/skills
git add -A && git commit -m "description of changes"
```

After editing a skill, restart Claude Code for changes to take effect.
