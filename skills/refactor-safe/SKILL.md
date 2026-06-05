---
name: refactor-safe
description: Safe refactoring with behavior preservation. Use when reorganizing code without changing functionality.
---

# Safe Refactor

Refactor in small, verifiable steps while preserving behavior.

## Workflow

- Identify goals and non-goals
- Add or confirm tests before changes
- Make small, reversible edits
- Run tests and compare behavior

## Output format

- Refactor goals
- Changes made (files)
- Tests run and results
- Any behavior assumptions

## Guidelines

- Avoid large rewrites
- Keep diffs reviewable
- If behavior changes, document and test it
