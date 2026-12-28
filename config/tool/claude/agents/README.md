# Claude Code Subagents (GRID Project)

Large, comprehensive agents for extended specialized work.

## What are Subagents?

**Subagents** are comprehensive markdown files (no size limit) that Claude loads entirely when invoked. They provide deep domain expertise for extended work sessions, acting as specialized team members.

**Reference**: [Claude Code Agent Skills解説](https://note.com/npaka/n/n6e221d209d90)

## Subagents vs Skills

| 観点 | Subagent | Skill |
|------|----------|-------|
| **Location** | `.claude/agents/*.md` | `.claude/skills/*.md` |
| **Context** | 全部読み込む（圧迫）| 必要な部分だけ |
| **適した作業** | 長時間の専門作業 | 短時間の参照 |
| **ファイルサイズ** | 制限なし | **100行程度を推奨** |
| **使い分け** | Phase別の大きな作業 | 特定の小さなタスク |

**Use subagents when**:
- Complex, multi-step workflows
- Extended code review sessions
- Deep optimization work
- Phase-based project work
- Need comprehensive domain knowledge

**Use skills when**:
- Quick reference needed
- Single specific task
- Want to minimize context usage
- Composing multiple small tasks

---

## Available Subagents

There is no manager agent. **The main session is the only orchestrator**: it asks the user, plans, dispatches these specialists and checks their work. They do not start other agents. Rules: orchestration policy §4.

| Agent | Use it for | May change | Verdict |
|---|---|---|---|
| `planner` | unclear scope or requirements, before a plan | nothing | ready · needs-decision |
| `architect` | structural change, new subsystem, several valid designs | nothing | ready · needs-decision |
| `security_analyst` | auth, secrets, input, files, network | nothing | approve · changes · blocked |
| `code_review` | Python changes against the GRID standards | nothing | approve · changes · blocked |
| `code-reviewer` | changes in any language: bugs, security, regressions, missing tests | nothing | approve · changes · blocked |
| `implementer` | one task of the plan, one agent at a time | code and tests | done · blocked |
| `qa_tester` | proof against the acceptance criteria | test files | pass · fail · blocked |
| `docs_writer` | setup, usage or architecture changed | documentation | done · blocked |
| `gurobi_specialist` | infeasible, unbounded or slow Gurobi models | model code | done · blocked |

**What Claude Code enforces** (the lines at the top of each file):

- `tools:` — an agent that changes nothing gets a fixed list without `Edit` and `Write`. `planner` and `architect` have no `Bash` either. The three reviewers have it for `git diff`; that they only read with it is an instruction.
- `disallowedTools: Agent` — an agent that changes files gets the session's tools, but cannot start other agents.
- `model: sonnet` — a scoped task does not need the main session's model. Name another model when you dispatch (`model: opus`) and that one is used.
- `maxTurns` — 100 for reading, 200 for changing files. It stops an agent that runs away; it is not a budget. The answer then comes back marked as partial.

**Every agent has the same contract:** `## Input` (what the brief must hold), `## Rules`, and `## Report` (a fixed format). The last line of the answer is one verdict, for example `Verdict: ready`. An answer without a verdict line is not finished: resume the agent or send the task again, and never read it as a yes.

---

## How Subagents Work

### Invocation
Subagents are invoked when:
1. **Explicitly requested**: "Use the code_review agent"
2. **Context detected**: Claude detects need for specialized work
3. **Phase transition**: Moving to review/optimization phase

### Context Loading
- **Full context**: Entire agent file is loaded
- **One answer**: Only its final message comes back
- **Isolated**: Separate from main context (for review separation)

### Best Practices
1. **Explicit invocation**: Clearly state which agent to use
2. **Parallel only for reading**: Planner, architect and reviewers may run together; one implementer at a time
3. **Phase-based**: Switch agents when transitioning phases
4. **Review separation**: Use code_review agent separately from implementation

---

## Creating New Subagents

Copy an agent that does the same kind of work and keep its contract. Then run `scripts/gen-codex-agents.sh`, which writes the Codex version.

```markdown
---
name: my_agent            # the file name without .md
description: Use when … Read-only. Returns …
tools: Read, Grep, Glob   # or `disallowedTools: Agent` if it changes files
model: sonnet
maxTurns: 100
---

# Subagent: my_agent

**Role**: …

## Input
What the brief must hold. Say that the agent sees nothing else and cannot ask the user.

## Rules
What it may and may not do. Domain knowledge goes in sections of its own after this one.

## Report
The headings of the answer, then the verdicts:

- `Verdict: done` — what must be true
- `Verdict: blocked` — what must be true
```

Use the verdict words that exist: `ready`, `approve`, `done`, `pass` mean go on; `needs-decision`, `changes`, `fail`, `blocked` mean stop and act. `scripts/validate.sh` checks all of this, and that the Codex versions are up to date.

---

## When to Use What?

### Use a Skill
```python
# Quick: Add type hints to this function
def process_data(df, config):  # ← Use type-hints skill
    pass
```

### Use a Subagent
```python
# Extended: Review entire module for GRID compliance
# 500 lines of code with multiple functions
# ← Use code_review subagent
```

### Example Workflow

**Phase 1: Implementation** (No agent)
- Write code
- Use skills for quick reference (type hints, error handling)

**Phase 2: Optimization** (Gurobi subagent)
- Invoke gurobi_specialist agent
- Extended debugging and tuning session
- Multiple iterations

**Phase 3: Review** (Code review subagent)
- Invoke code_review agent (fresh context!)
- Comprehensive standards check
- Detailed feedback report

---

## Installation

Subagents are installed from the `.skills` kit when the host syncs:

```bash
# from the host project root
.system-controller/sc.sh sync
```

Creates: `.claude/agents/` with all agent files

---

## Tips

### Effective Use
1. **Explicit**: "Use the X agent" in your request
2. **Focused**: One task per agent, with everything it needs in the brief
3. **Phase-aware**: Switch agents between phases
4. **Context separation**: Fresh agent for review (catches more issues)

### Avoid
- ❌ Running two implementers at once (they edit the same files)
- ❌ Mixing implementation and review contexts
- ❌ Using agents for quick single-line fixes (use skills)
- ❌ Forgetting to invoke explicitly

---

**Last Updated**: December 2026  
**For**: Claude Code with GRID Projects  
**Reference**: [Skills vs Subagents 詳細](https://note.com/npaka/n/n6e221d209d90)
