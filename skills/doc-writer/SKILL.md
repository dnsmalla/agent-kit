---
name: doc-writer
description: Use when generated documentation pages listed in a doc index are missing or have drifted from the code, or when a Factory run's changed behaviour needs its documentation and docstrings updated.
---

# Doc Writer

## Overview

For every page listed in the doc index (from `doc-structure-index`), write or update a page that explains the code accurately and cites it precisely, so the knowledge graph can link the docs to the code.

**Announce at start:** "I'm using the doc-writer skill to write the docs."

## When to use

- After the doc index is current; when code changed and pages may have drifted.
- NOT for hand-written docs (never edit those) and NOT for the index (`doc-structure-index`).

## Doc review mode

When the Input is `.factory/PLAN.md` (the Factory's Doc review stage), this is diff-driven, not index-driven.

1. Read the plan and the changed files (the prompt's changed-file list, else `git status --short` and `git diff` against the run's base).
2. Find the documentation and docstrings that describe the changed behaviour; update only those. Do not regenerate the doc tree, do not follow a doc index, and never edit code, tests, build config, or `.factory/`.
3. In this mode the page contract applies only to doc pages; a docstring gets the same facts in its own language.
4. If nothing describes the changed behaviour, write no file.
5. End with `Docs: <paths>` or `Docs: none — <reason>`.

## Locating the paths

1. **Supplied paths win.** The task message carries `Input: <path>` and `Write output to: <path>` lines; they override every default. Always refer to them as "the Input" and "the Output path".
2. **Resolving a relative path**: resolve the Input and the Output path against the **repo (git) root only** — never the project root — and create the Output's directory there when it is missing. The docs must be inside the git tree so the code graph scans and links them; a doc tree outside the repo is never seen by the scanner.
3. **Input** = the doc index file. **Output path** = the doc directory (pages are written there, beside the index). Defaults: `llm-doc/docs/INDEX.md`, `llm-doc/docs/`. Write only inside the Output path.

## Page contract

Each page: **Purpose**; **How it works** (the logic, step by step); **Key files and functions**; **Invariants**; **How to change it safely**; **Related pages** (relative links).

## Citation format (the graph reads it)

Code is cited **only** as a backticked repo-relative path (``extension/graphkit/graph.mjs``), path with line (``extension/graphkit/graph.mjs:165``), or a backticked bare symbol name (``searchCodeIndex``). No other code-reference form (no absolute paths, no `./`, no unbackticked names) and no backticks around anything that is not a real code reference. **Every citation must exist**: verify with the check-citations / find-code tools when available, otherwise by reading the file. Never guess a line number; cite the path alone when unsure.

## Rules

- **Only drifted sections**: for existing pages compare against the code (and `git diff` since the index commit); rewrite only sections whose claims no longer hold. Leave accurate text untouched.
- **Never delete** a page the index still lists; a page for removed code says so and keeps its history.
- Read the code before writing about it; document what it does, not what it should do.
- Each page under 250 lines; split by adding a section in the index only via `doc-structure-index`, otherwise tighten.
- Never edit code, hand-written docs, or the index.
