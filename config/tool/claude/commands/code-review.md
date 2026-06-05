---
description: "Alias of /review — same canonical pipeline. Kept for backward compatibility."
---

# /code-review — Alias

This command is an **alias of [/review](.claude/commands/review.md)**.

The canonical review pipeline (project orchestration + vendored superpowers) lives in `review.md`. This file exists only so that older muscle memory and references to `/code-review` keep working.

## What to do

1. Read [.claude/commands/review.md](.claude/commands/review.md).
2. Execute it with `$ARGUMENTS` (whatever the user passed to `/code-review` — could be empty, a PR#, or a `<ref>..<ref>` range).

That's it. Do not duplicate logic here — single source of truth.

## Why this is a stub

Naming sprawl (review, code-review, code_review, code-reviewer, code-review-pro) was creating multiple drift-prone pipelines. The fix is **one canonical command per concept**; aliases delegate. Change `/review` once, every alias updates.

## Related

- Canonical: [/review](.claude/commands/review.md)
- For security-only on the current branch: `/security-review` (built-in)
- For PR cloud review: `/ultrareview` (user-triggered, billed)
