---
name: environment-audit
description: Check the local environment, available tools, and constraints before deciding a workflow.
---

# Environment Audit

Use this skill before orchestration to select the right tools and commands.

## Checklist

- OS and shell
- Workspace permissions and sandbox constraints
- Availability of: `rg`, `git`, `python`, `node`, `tmux`, `rtk`
- Availability of AI CLIs: `codex`, `claude`, `cursor` (if needed)
- Project-managed toolchains (e.g., `.venv`, `package.json`, `pyproject.toml`)

## Preferences

- Prefer `rg` over `grep`
- Prefer `rtk` for large outputs if installed
- Prefer project-managed tools over global installs
