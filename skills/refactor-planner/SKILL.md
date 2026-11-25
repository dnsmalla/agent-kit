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
3. **Input** = the repo, or a subtree of it, to survey. **Output path** = the plan file. Defaults when nothing is supplied: whole repo, `llm-doc/loop/refactor/REFACTOR.md` (create the directory).

## Inputs

Read, beside the Output, `GRAPH.md` (the Loop's Code Graph snapshot: counters, files over 500 lines, cycles, most-depended-on files, roles), `llm-doc/loop/test/TEST-MAP.md` (which files still need unit or integration tests, which are refactor-first or trivial), and `RULES.md` (the project's own rules digest, quoted from its CLAUDE.md/AGENTS.md and rule files) — all three, before surveying. A RULES.md violation found in the Input is itself a batch candidate, same as a structural one. If GRAPH.md is missing, say `graph: none` in the frontmatter and fall back to counting lines with the Grep tool (you have no shell).

## What to survey

Classify the Input as a **file**, a **folder** or a **repo**. For a folder or a repo with more than one top-level area, give each batch an `- Area:` line naming it and keep the area roadmap described under "Area roadmap" below, so a whole repository is divided first and then worked one area at a time, never planned as one undifferentiated pile.

Rank by measured structure first, then by hygiene:

1. **Import/call cycles** → break by extracting the shared piece downward.
2. **Files over 500 lines** → split along responsibility seams.
3. **Files with the highest fan-in that mix roles** → separate the roles.
4. **RULES.md violations** found while surveying → their own batch(es).
5. **One responsibility per file**, named for what it does.
6. **Explicit layering**: lower layers never import upper layers.
7. **Duplicated logic** → one owner.
8. **Naming and docs** last: dead code only when provably unreferenced (grep incl. strings, configs and tests — if in doubt, leave it out); AI-friendly root (CLAUDE.md/AGENTS.md, a per-area README, an entry-point index, module-boundary rules).

Gather signals cheaply (Grep, directory listings, GRAPH.md counters); fully read a file only when writing its batch.

## Area roadmap

Only when the Input is a repo, or a folder with more than one area. For a single file or a single area, write no roadmap and no `- Area:` lines.

Keep `REFACTOR-AREAS.md` beside the plan. One heading per area, `### A<n> <area path> (status: todo|active|done)` — **no other heading in that file may start with `### A`**:

```markdown
### A1 src/billing (status: active)
- Files: 42
- Signals: 2 cycles, 3 files over 500 lines, max fan-in 31, 1 rule violation

### A2 src/auth (status: todo)
- Files: 18
- Signals: 0 cycles, 1 file over 500 lines, max fan-in 9

### A3 src/legacy (status: done)
- Files: 7
- Signals: none
- Done: nothing over 500 lines, no cycles, no rule violation left
```

- **What an area is**: a top-level folder, split one level further when it holds more than about 150 source files. Every source folder of the Input belongs to exactly one area. Leave out vendored, generated and build folders.
- **Order**: by measured value from GRAPH.md and RULES.md — cycles first, then oversized files, then fan-in and role mixing, then rule violations.
- **Stable**: area IDs never change. When the roadmap exists, keep it and only update it: append new areas, preserve statuses.
- **One active area**: exactly one area is `active` at a time, and batches are written only for it, each with `- Area:` naming the active area (or a path inside it). At most about 15 `todo` batches live.
- **Moving on**: when the plan has no `todo` batch left for the active area and a fresh look at that area finds nothing worthwhile, mark it `done` with a `- Done:` line saying why, make the next `todo` area `active`, and write its batches in the same run.
- **Finished**: when every area is `done`, write no `todo` batch and begin the plan with the line `All areas are done.`

The Loop's Plan Check stage enforces these rules: a second active area, a `todo` batch outside the active area, a `todo` batch without `- Area:`, a `done` area without `- Done:`, or `All areas are done.` beside a `todo` batch fails the stage.

## Plan file contract

Frontmatter: `updated` (ISO date), `commit` (the short commit from GRAPH.md's `# Code graph (<version>, <commit>, <date>)` line, or `unknown` when GRAPH.md is absent), `graph` (`present` or `none`). Then one section per batch, heading `### R<n> <title> (status: todo)` — **no other heading in the file may start with `### R`**:

```markdown
### R1 <short title> (status: todo)
- Area: <top-level area, when the Input has more than one>
- Files: `path/a.ext`, `path/b.ext`
- Symbols: <types/functions moved or split>
- Tests: present | missing `src/a.ext` `src/b.ext`
- Intent: <what changes and why, concretely>
- Risk: low | medium | high — <what could break, how to check>
- Expect: <counter> <before> → <after>
- Rules: <rule source(s) this batch touches or fixes, or `none found`>
```

A batch the runner could not finish safely is marked `(status: blocked)` instead, with a `- Blocked:` line directly under the header explaining why. **Never retry a blocked batch as written** — instead append one or more smaller batches that first remove the blocker, each carrying `- Replaces: R<n>` pointing at the blocked batch.

- `- Area:` only when the Input classifies as a multi-area folder or repo; omit it for a single-area file/folder.
- `- Symbols:` lists the types and functions the batch moves or splits.
- `- Tests:` comes from TEST-MAP.md. Write `missing` followed by each batch source file listed under `## Unit-test candidates` or `## Integration-test candidates` (the test writer reads this list); otherwise `present`. A file under `## Refactor first` is not missing unit tests: before splitting it, rely on the end-to-end regression test. A file under `## Not tested by policy` is never missing.
- `- Expect:` uses a GRAPH.md counter name verbatim (`filesOver500Count`, `cycleCount`, `filesInCycles`, `maxFanIn`, `boundaryWarnings`); `none` only for docs/setup batches.
- When the frontmatter says `graph: none`, the only measurable counter is `filesOver500Count` (count lines with the Grep tool, pattern `^`, per-file counts); use it or `none`.
- `- Rules:` names the RULES.md source file(s) (e.g. `CLAUDE.md`, `.claude/rules/module-design.md`) the batch's intent touches or fixes; `none found` when the batch has no rule bearing.

## Rules

- **Stable IDs** `R1`, `R2`, …, unique across REFACTOR.md and REFACTOR-DONE.md (see below); status `todo` / `done` / `skipped` / `blocked`.
- **Small**: one concern per batch, at most ~10 files and ~250 changed lines per batch. Split larger work into several batches.
- **Behaviour-preserving**: no feature change, no public API change unless the batch states it in Intent.
- **Tests and build config**: a batch may update import/path references inside tests and build config (manifests, Makefile, CI) when a move requires it — list those files in Files. A batch never weakens, skips or deletes a test.
- **Ordering by measured value**: cycles first (highest `filesInCycles` gain), then oversized files (largest first), then fan-in/role mixing, then RULES.md violations, then naming/docs. Within equal value, order by fewest dependants first (GRAPH.md `usedBy`) — safest first.
- **Diff-first**: when the Output already exists, read it and keep every existing batch and its status. With no shell, re-check each existing `todo` batch: Glob every path under its `- Files:`; when a listed file no longer exists, mark that batch `skipped` and add a `- Note:` line directly under its header. Never change a `done`, `skipped` or `blocked` batch's own content (a `done` move batch legitimately leaves its old paths missing) — a blocked batch is only ever addressed by a new, smaller batch that `- Replaces:` it. If an existing `done`, `skipped` or `blocked` batch lacks `- Rules:`, add `- Rules: none found` to it — this is the only edit ever allowed to a non-todo batch's content (the plan check requires the line on every batch). Then append new batches (next free ID). **Never reorder or renumber.**
- **Keep it short**: when the plan nears 250 lines, move its `done`, `skipped` and `blocked` batches to `REFACTOR-DONE.md` beside it, keeping IDs unique across both files; list only the highest-value remaining batches (top ~15 candidates; with an area roadmap, of the active area) in the live plan.
- Never edit code, tests or any file other than the Output path (and, beside it, REFACTOR-DONE.md when archiving and REFACTOR-AREAS.md for the roadmap).
