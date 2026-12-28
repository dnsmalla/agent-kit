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

---

### 🧩 `planner.md`
**Role**: Requirements and scope planner

**When to invoke**: Before multi-step implementation or when requirements are unclear

---

### 🏗️ `architect.md`
**Role**: System design and tradeoff analysis

**When to invoke**: Structural changes or new subsystems

---

### 🛠️ `implementer.md`
**Role**: Execution of code changes following GRID standards

**When to invoke**: Implementation phase for features, refactors, or fixes

---

### ✅ `qa_tester.md`
**Role**: Verification and regression testing

**When to invoke**: After implementation or before release

---

### 📝 `docs_writer.md`
**Role**: Documentation updates and user-facing guidance

**When to invoke**: Any change that affects setup, usage, or architecture

---

### 🔐 `security_analyst.md`
**Role**: Security risk review and mitigations

**When to invoke**: Changes touching auth, secrets, networking, or file operations

---

### 🔍 `code_review.md` (170 lines)
**Role**: Code review specialist ensuring GRID standards compliance

**When to invoke**: For PR reviews, code quality checks, standards enforcement

**Capabilities**:
- GRID coding standards checklist
- Type hints & docstring verification
- Error handling review
- Performance considerations
- Japanese language support checks
- Detailed review reports with fix suggestions

**Invocation**:
```
"Review this code following GRID standards. Use the code_review agent."
```

**Key Features**:
- Fresh eyes approach (context separation from implementation)
- Comprehensive checklist (formatting, types, docs, errors, logging)
- Specific line-by-line feedback
- Code examples for fixes
- Pass/fail assessment

---

### 🔎 `code-reviewer.md`
**Role**: General-purpose review of any language: bugs, security, regressions, missing tests

**When to invoke**: `/review`, and any diff that is not Python

---

### 🚀 `gurobi_specialist.md` (280 lines)
**Role**: Gurobi optimization expert for power generation scheduling

**When to invoke**: For extended Gurobi model work, debugging, optimization

**Capabilities**:
- Model formulation (variables, constraints, objective)
- Infeasibility debugging (IIS analysis)
- Performance tuning (parameter selection)
- Solution analysis and verification
- Common issues troubleshooting

**Invocation**:
```
"Help me debug this Gurobi infeasibility issue. Use the gurobi_specialist agent."
```

**Key Features**:
- Domain knowledge (power generation scheduling)
- Complete model building patterns
- Comprehensive status handling
- Debug file generation
- Performance tuning strategies
- Solution extraction and verification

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

### Template Structure

```markdown
# Subagent: [Name]

**Role**: [What this agent specializes in]

**When to invoke**: [Specific scenarios]

**Context**: [Background and domain knowledge]

---

## Mission

[Detailed mission description]

---

## Domain Knowledge

[Comprehensive domain expertise]

---

## [Major Section 1]

[Detailed content with examples]

---

## [Major Section 2]

[More detailed content]

---

**Key Principle**: [Core philosophy]
```

### Guidelines
- ✅ **Comprehensive**: Include all domain knowledge needed
- ✅ **Examples**: Lots of code examples and patterns
- ✅ **Structured**: Clear sections with headers
- ✅ **Actionable**: Specific, practical advice
- ✅ **No size limit**: As large as needed for the domain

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

**Last Updated**: October 2025  
**For**: Claude Code with GRID Projects  
**Reference**: [Skills vs Subagents 詳細](https://note.com/npaka/n/n6e221d209d90)
