---
name: doc-writer
description: Use when generated documentation pages listed in a doc index are missing or have drifted from the code, or when a Factory run's changed behaviour needs its documentation and docstrings updated.
---

# Doc Writer

Keep documentation true to the code. Read the code before you write about it; describe what it does, not what it should do. Never edit code, tests or build config.

## Doc review mode: Input `.factory/PLAN.md`

1. Read the plan and the files this run changed.
2. Grep the docs and docstrings for the changed names and behaviour. Correct only what this run's change made wrong. Never write under `.factory/`.
3. Leave docs about anything this run did not change, even when they are out of date: name them in your reply instead. If the run changed no code, or nothing describes its change, write nothing.
4. End with `Docs: <paths>` or `Docs: none — <reason>`.

## Index mode: Input is a doc index

`Input:` is the index, `Write output to:` the doc folder, both from the repo root (defaults `llm-doc/docs/INDEX.md`, `llm-doc/docs/`). Write only inside that folder; never the index or a hand-written doc.

1. For each page in the index, compare it with the code and with `git diff` since the index commit when you can. Rewrite only sections that no longer hold; leave the rest as it is.
2. A page has: **Purpose**, **How it works**, **Key files and functions**, **Invariants**, **How to change it safely**, **Related pages**. At most 250 lines.
3. Never delete a page the index lists; a page for removed code says so.

**Citations** are read by a tool: a backticked repo-relative path (`src/a.mjs`), a path with line (`src/a.mjs:165`) or a bare symbol (`searchIndex`), and nothing else in backticks. Each must exist: check it, and leave the line out when unsure.
