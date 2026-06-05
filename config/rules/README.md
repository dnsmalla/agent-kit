# Claude Code Rules

This directory contains additional context rules for Claude Code AI assistant.

## 📋 What are Rules?

Rules provide additional guidelines and standards that Claude Code can reference when working on your project. Unlike skills (auto-detected) or agents (explicit invocation), rules are **reference materials** that can be explicitly loaded when needed.

## 📁 Included Rules

| File | Description | Size |
|------|-------------|------|
| `coding_rule_all.md` | GRID Python coding standards and conventions | 11KB |
| `guideline_jp_2_module-design.md` | Module design guidelines (5 design rules) | 9.5KB |
| `new_design_policy.md` | Logic architecture design policy | 13KB |
| `task_rule.md` | Task execution rules and testing requirements | 1.7KB |
| `orchestration_policy.md` | Same substance as `rules/orchestration_policy.mdc` (Claude Code; no frontmatter) | see file |
| `response_optimization.md` | Concise, professional response style | 0.3KB |

## 🎯 How to Use

### Method 1: Explicit Reference (Recommended)
```
You: "Follow the coding standards in .claude/rules/coding_rule_all.md"
Claude: [Reads and applies the rules]
```

### Method 2: General Reference
```
You: "Check if this code follows the GRID coding rules"
Claude: [May reference rules from .claude/rules/]
```

## 📖 Rule Content

### Coding Standards (`coding_rule_all.md`)
- Code style guidelines (ruff, black, isort)
- Naming conventions
- Prohibited practices
- Documentation requirements

### Module Design (`guideline_jp_2_module-design.md`)
- 5 design rules for class implementation
- Interface-based design
- Factory pattern usage
- Testing requirements

### Architecture Policy (`new_design_policy.md`)
- Component organization
- Dependency direction
- Data flow with DTOs
- Folder structure

### Task Rules (`task_rule.md`)
- Testing requirements
- Implementation guidelines
- Logging requirements

## ✨ Benefits

- ✅ **Comprehensive Guidelines**: Detailed standards beyond main instructions
- ✅ **On-Demand Loading**: Load specific rules when needed
- ✅ **Team Standards**: Share coding conventions across team
- ✅ **Reference Material**: Claude can cite specific sections

## 🔗 Related

- `.claude/skills/` - Auto-detected small helpers
- `.claude/agents/` - Comprehensive subagents
- `.claude/commands/` - Slash commands
- `CLAUDE.md` - Main startup instructions

---

**Note**: These rules supplement `CLAUDE.md` and provide detailed standards for GRID projects.
