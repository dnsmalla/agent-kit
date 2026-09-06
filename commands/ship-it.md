---
name: ship-it
description: >
  Illustrative example of the new commands/*.md convention. A release
  checklist prompt template that walks through pre-ship verification steps.
---

# ship-it

Run this checklist before shipping a change:

1. **Tests** — run the project's test suite; confirm it passes.
2. **Lint/format** — run the project's linter/formatter; confirm zero warnings.
3. **Diff review** — re-read the full diff for anything unintended (debug
   prints, commented-out code, secrets).
4. **Changelog/docs** — update if user-facing behavior changed.
5. **Commit** — one logical change per commit, clear message.

This file is a pattern demonstration for the `commands/` family (see
`registry.yaml`'s `commands:` section); it is not wired into any runtime yet.
