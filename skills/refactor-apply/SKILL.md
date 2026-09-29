---
name: refactor-apply
description: Use when a refactor plan exists and the next batch should be applied — picks the first todo batch, applies it behaviour-preservingly, and marks it done or skipped. One batch per run, never commits.
---

# Refactor Apply

## Overview

Apply exactly **one** batch from a refactor plan (written by `refactor-planner`) to the repo, then record the outcome in the plan.

**Announce at start:** "I'm using the refactor-apply skill to apply the next refactor batch."

## When to use

- A Refactoring loop's apply stage; each run advances the plan by one batch.
- NOT for planning (`refactor-planner`) and NOT for ad-hoc edits outside a plan batch.

## Locating the paths

1. **Supplied paths win.** The task message carries `Input: <path>` and `Write output to: <path>` lines; they override every default. Always refer to them as "the Input" and "the Output path".
2. **Resolving a relative path**: try it against the **repo (git) root first** (the Loop path picker stores paths relative to it), then against the **project root** (the directory containing `system/project.json`, two levels up when the repo sits under `code/`); use whichever exists (for a new output, whichever parent directory exists).
3. **Input** = the refactor plan file. **Output path** = the repo (or subtree) the batch is applied to; it is also where the plan's Files are resolved. Defaults: plan `llm-doc/refactor/REFACTOR.md`, the whole repo.

## Procedure

1. Read the Input; pick the **first** batch whose status is `todo`. If none, change nothing and say "No todo batches."
2. Read the batch's files (and their importers) before editing.
3. Apply the batch's Intent, behaviour-preservingly:
   - Moves and renames update **every** import, reference, config entry, script path and doc link (grep the old name afterwards; zero hits expected).
   - No public API change unless the batch's Intent says so.
   - Tests and build config (package manifests, Makefile, CI scripts) may have their import/path references updated when a move requires it — that is allowed. Weakening, skipping or deleting a test never is.
   - Dead-code removal only if re-grep confirms it is still unreferenced.
4. Mark the batch in the plan: `status: done` plus a one-line note (what was done), or `status: skipped` plus the reason when it cannot be done safely. Do not fix a skipped batch by widening scope.

## Rules

- **Only that batch.** Never touch files outside it except references that must change with it; never start a second batch; never reorder or renumber the plan.
- **Never commit** (no `git add`/`commit`); the run's changes are reviewed by a human afterwards.
- A later stage runs the project's tests; leave the tree in a state that builds.
- Edits to protected paths (tests, manifests, build files) are kept but logged and journalled by the loop for the human's Run Changes review — touch them only for the references the batch requires.
