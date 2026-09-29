---
name: refactor-planner
description: Use when a codebase needs a professional, AI-friendly restructuring plan — oversized files, duplicated logic, inconsistent naming, unclear module boundaries, or no CLAUDE.md/AGENTS.md. Surveys the repo and writes a batched, ordered, behaviour-preserving refactor plan without touching code.
---

# Refactor Planner

## Overview

Survey the code and write **one refactor plan file** made of small, safe batches that a later stage applies one at a time. This skill only plans; it never edits code.

**Announce at start:** "I'm using the refactor-planner skill to plan the refactor."

## When to use

- Start of a Refactoring loop, or whenever the plan file is missing or has no `todo` batches left.
- NOT for applying a batch (`refactor-apply`) and NOT for feature plans (`writing-plans`).

## Locating the paths

1. **Supplied paths win.** The task message carries `Input: <path>` and `Write output to: <path>` lines; they override every default. Always refer to them as "the Input" and "the Output path".
2. **Resolving a relative path**: try it against the **repo (git) root first** (the Loop path picker stores paths relative to it), then against the **project root** (the directory containing `system/project.json`, two levels up when the repo sits under `code/`); use whichever exists (for a new output, whichever parent directory exists).
3. **Input** = the repo, or a subtree of it, to survey. **Output path** = the plan file. Defaults when nothing is supplied: whole repo, `llm-doc/refactor/REFACTOR.md` (create the directory).

## What to survey

- Directory layout by responsibility (group by what code does, not by file type; flag misplaced files).
- Files over 500 lines to split (`wc -l`), along existing seams.
- Duplicated logic to consolidate into one shared place.
- Naming consistency (files, types, functions follow one convention per area).
- Dead code, **only when provably unreferenced** (grep every name, including dynamic/string use, config and tests). If in doubt, leave it out.
- **AI-preferable setup**: a root `CLAUDE.md`/`AGENTS.md` describing commands, architecture and invariants; a README per major area; an entry-point index; explicit module-boundary rules (who may import whom).
- Gather signals cheaply (grep, `wc -l`, directory listings); fully read a file only when writing its batch.

## Plan file contract

Frontmatter: `updated` (ISO date), `commit` (short repo HEAD). Then one section per batch:

```markdown
### R1 <short title>  (status: todo)
- Files: `path/a.ext`, `path/b.ext`
- Intent: <what changes and why, concretely>
- Risk: low | medium | high — <what could break, how to check>
```

## Rules

- **Stable IDs** `R1`, `R2`, …; status `todo` / `done` / `skipped`.
- **Small**: one concern per batch, at most ~10 files. Split larger work into several batches.
- **Behaviour-preserving**: no feature change, no public API change unless the batch states it in Intent.
- **Tests and build config**: a batch may update import/path references inside tests and build config (manifests, Makefile, CI) when a move requires it — list those files in Files. A batch never weakens, skips or deletes a test.
- **Ordered safest-first**: docs/setup and pure moves before splits, splits before cross-module consolidation.
- **Diff-first**: when the Output already exists, read it, run `git diff --name-status <frontmatter commit>..HEAD`, keep every existing batch and its status, and only append new batches (next free ID) and update statuses that the diff shows are now done or stale. **Never reorder or renumber.**
- Never edit code, tests or any file other than the Output path.
- Keep the plan under 250 lines; list only the highest-value batches (top ~15 candidates).
