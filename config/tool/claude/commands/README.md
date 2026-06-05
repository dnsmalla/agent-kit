# Custom Slash Commands for Claude Code & Cursor

This directory contains reusable slash commands for Claude Code and Cursor AI.

## 📚 What are Slash Commands?

Slash commands are reusable shortcuts for repetitive AI instructions. Instead of typing long prompts repeatedly, you can type `/command-name` to execute predefined tasks.

## 🎯 Benefits

- **Time Saving**: No need to type the same instructions repeatedly
- **Standardization**: Share quality standards and procedures across teams
- **Version Control**: Manage commands in Git, share with team
- **Consistency**: Maintain consistent development processes

## 📋 Available Commands

| Command | Description | Use Case |
|---------|-------------|----------|
| `/code-standardize` | Apply GRID coding standards | Standardize code formatting, linting |
| `/lint-fix` | Fix all linting issues | Auto-fix Black/Ruff issues |
| `/add-tests` | Generate unit tests | Create pytest tests for code |
| `/code-review` | Comprehensive code review | Review against GRID standards |
| `/debug-gurobi` | Debug Gurobi models | Diagnose optimization issues |
| `/create-cursor-hook` | Create Git hooks | Automate pre-commit/pre-push |
| `/serena` | Use Serena MCP | Advanced code navigation/refactoring |
| `/staged-work` | Run staged workflow | Plan → Implement → Test → Docs |
| `/health-check` | Validate wiring | Verify symlinks and setup |

## 🚀 How to Use

### In Claude Code
1. Type `/` in the chat
2. Select or type command name (e.g., `/code-standardize`)
3. Follow the command's instructions

### In Cursor
1. Type `/` in the chat
2. Commands from `.claude/commands/` are automatically loaded
3. Select command and use

**Note**: Cursor automatically reads `.claude/commands/`, so you don't need Cursor-specific configuration!

## 📁 Directory Structure

### Project-Specific Commands
```
your-project/
└── .claude/
    └── commands/
        ├── lint-fix.md
        ├── code-review.md
        └── add-tests.md
```

### Global Commands (All Projects)
```
~/.claude/
└── commands/
    ├── explain-code.md
    ├── review-changes.md
    └── optimize-performance.md
```

## ✍️ Creating Custom Commands

### Basic Template
```markdown
# Command Name

Brief description of what this command does.

## Description
Detailed explanation of the command's purpose.

## Instructions
1. Step 1: What to do first
2. Step 2: What to do next
3. Step 3: Final steps

## Example Usage
\```
/command-name
\```

## Related
- Links to related skills, subagents, or documentation
```

### Tips for Writing Commands
- **Be specific**: Clear, actionable instructions
- **Keep focused**: One command, one purpose
- **Include examples**: Show expected usage
- **Add context**: Link to related files/docs
- **Test thoroughly**: Verify command works as expected

## 🔄 Command vs. Skill vs. Subagent

| Feature | Command | Skill | Subagent |
|---------|---------|-------|----------|
| **Invocation** | Manual (`/cmd`) | Auto-detected | Explicit |
| **Size** | Any length | ~100 lines | No limit |
| **Purpose** | User workflow | Knowledge reference | Extended task |
| **Context** | On-demand | Minimal | Full |

### When to Use What?

- **Command**: Repetitive tasks you manually trigger (code review, testing)
- **Skill**: Small knowledge pieces AI auto-loads (Gurobi params, Excel I/O)
- **Subagent**: Large specialized tasks (Gurobi specialist, full code review)

## 📖 Examples from GRID Template

### Code Standardization
```
/code-standardize
```
Applies GRID coding standards: Black (line-length=100), Ruff, type hints, docstrings.

### Gurobi Debugging
```
/debug-gurobi
```
Diagnoses infeasible/unbounded models, suggests fixes.

### Serena MCP
```
/serena find all optimization models
```
Uses Serena MCP for symbol search, refactoring, navigation.

## 🔧 Setup

### Automatic Setup
```bash
python setup.py --claude-code
```
Installs all commands to your project's `.claude/commands/` directory.

### Manual Setup
1. Copy desired `.md` files to `.claude/commands/`
2. Restart Claude Code or Cursor
3. Commands are now available via `/`

## 📚 Documentation

- **Claude Code**: Commands in `.claude/commands/` are automatically detected
- **Cursor**: Reads `.claude/commands/` for compatibility
- **Creating Commands**: Ask AI to help write custom commands for your needs

## 🎨 Customization

### Project-Specific Commands
Add commands unique to your project in `.claude/commands/`:
```bash
your-project/.claude/commands/
├── deploy-staging.md
├── generate-report.md
└── update-dependencies.md
```

### Global Commands
Add commands for all projects in `~/.claude/commands/`:
```bash
~/.claude/commands/
├── explain-architecture.md
├── review-pr.md
└── refactor-code.md
```

## 🌟 Best Practices

1. **Start Simple**: Begin with common tasks (lint, test, review)
2. **Iterate**: Refine commands based on usage
3. **Share**: Commit commands to Git for team use
4. **Document**: Add clear descriptions and examples
5. **Organize**: Group related commands in subdirectories

## 🔗 Related

- `skills/` - Small auto-loaded knowledge pieces
- `agents/` - Large specialized subagents
- `prompts/` - Custom prompt templates (manual reference)
- `CLAUDE.md` - Main AI instructions
- `docs/CLAUDE_CODE_USAGE.md` - Full usage guide

---

**Pro Tip**: If you find yourself typing the same prompt more than 3 times, create a slash command for it!
