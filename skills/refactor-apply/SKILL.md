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
3. **Input** = the refactor plan file. **Output path** = the repo (or subtree) the batch is applied to; it is also where the plan's Files are resolved. Defaults: plan `llm-doc/loop/refactor/REFACTOR.md`, the whole repo.

## Inputs

Before editing, read `RULES.md` beside the plan (the project's own rules digest) — the result must satisfy it for every file the batch touches. Then read GRAPH.md's cycle and fan-in entries (`llm-doc/loop/refactor/GRAPH.md`) for the batch's files, and the `calls` and `usedBy` lists in `llm-doc/loop/refactor/graph/before.json` to find every dependant. Update each import/reference you find there AND by grep. If GRAPH.md or before.json is absent, rely on Grep alone.

## Procedure

1. Read the Input; pick the **first** batch whose status is `todo`. If none, change nothing, say "No todo batches.", and end with `Applied: none`.
2. Read the batch's files (and their importers) before editing.
3. Apply the batch's Intent, behaviour-preservingly, and satisfying RULES.md for every file touched:
   - Moves and renames update **every** import, reference, config entry, script path and doc link (grep the old name afterwards; zero hits expected).
   - No public API change unless the batch's Intent says so.
   - Tests and build config (package manifests, Makefile, CI scripts) may have their import/path references updated when a move requires it — that is allowed. Weakening, skipping or deleting a test never is.
   - Dead-code removal only if re-grep confirms it is still unreferenced.
4. Verify the batch: every symbol listed under `- Symbols:` must still exist (moved is fine; renamed only if the Intent says so). Build-config references to moved paths (Package.swift excludes, feature maps, scripts, CI) must be updated; list them under the batch's Files in the plan when you touch them. Re-check the batch's files against RULES.md before marking it done.
5. Mark the batch in the plan: change its header to exactly `(status: done)` or `(status: skipped)` with the reason, and put the one-line note on its own `- Note: …` line directly under the batch header. Do not fix a skipped batch by widening scope. End your reply with `Applied: R<n>`.

## Rules

- **Only that batch.** Never touch files outside it except references that must change with it; never start a second batch; never reorder or renumber the plan.
- **RULES.md compliance is part of the batch**, not a separate pass — every file the batch lists must satisfy it before the batch is marked done. (A `refactor-conform` stage may run after this one, when the central skills kit has it installed, as a second look; apply still owes its own best effort regardless.)
- **Never commit** (no `git add`/`commit`); the run's changes are reviewed by a human afterwards.
- A later stage runs the project's tests; leave the tree in a state that builds.
- Edits to protected paths (tests, manifests, build files) are kept but logged and journalled by the loop for the human's Run Changes review — touch them only for the references the batch requires.
