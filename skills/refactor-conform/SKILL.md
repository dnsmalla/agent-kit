---
name: refactor-conform
description: Use when a refactor batch has been applied and a second behaviour-preserving pass should fix any RULES.md violation that batch introduced.
---

# Refactor Conform

Fix the project-rule violations that the batch just applied brought in, without changing behaviour.

Paths: `Input:` is the batch (default `llm-doc/loop/refactor/NEXT-BATCH.md`), `Write output to:` the code. Relative paths are from the repo root, then the project root.

1. Read the batch and `RULES.md` beside it.
2. Check only what the batch changed against RULES.md: the added lines (`+`) when the message holds the batch's diff, and its removed lines (`-`) against any rule about names or imports that must keep working; otherwise the files the batch lists or created.
3. Fix style, naming, structure and docs there and nowhere else, and put back a name such a rule promises and what the message's list of lost names and signatures tells you to. Leave a rule that would need a behaviour change, and say so. Never edit tests, build config or the plan. Never commit. The code still builds.
4. Append one line per fix to `RULE-REVIEW.md` beside the Input: `file:line — rule source — what`. Keep earlier lines.
5. End with `Conformed: R<n> — <k> fixes`.
