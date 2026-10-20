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

Read `llm-doc/loop/refactor/GRAPH.md` (the Loop's Code Graph snapshot: counters, files over 500 lines, cycles, most-depended-on files, roles) and `llm-doc/loop/test/TEST-MAP.md` (which files still need unit or integration tests, which are refactor-first or trivial) before surveying. If GRAPH.md is missing, say `graph: none` in the frontmatter and fall back to counting lines with the Grep tool (you have no shell).

## What to survey

Use the professional-structure criteria:

1. **Files over 500 lines** → split along responsibility seams.
2. **Import/call cycles** → break by extracting the shared piece downward.
3. **Files with the highest fan-in that mix roles** → separate the roles.
4. **One responsibility per file**, named for what it does.
5. **Explicit layering**: lower layers never import upper layers.
6. **Duplicated logic** → one owner.
7. **Dead code only when provably unreferenced** (grep incl. strings, configs and tests). If in doubt, leave it out.
8. **AI-friendly root**: CLAUDE.md/AGENTS.md, a per-area README, an entry-point index, module-boundary rules.

Gather signals cheaply (Grep, directory listings, GRAPH.md counters); fully read a file only when writing its batch.

## Plan file contract

Frontmatter: `updated` (ISO date), `commit` (the short commit from GRAPH.md's `# Code graph (<version>, <commit>, <date>)` line, or `unknown` when GRAPH.md is absent), `graph` (`present` or `none`). Then one section per batch:

```markdown
### R1 <short title>  (status: todo)
- Files: `path/a.ext`, `path/b.ext`
- Symbols: <types/functions moved or split>
- Tests: present | missing `src/a.ext` `src/b.ext`
- Intent: <what changes and why, concretely>
- Risk: low | medium | high — <what could break, how to check>
- Expect: <counter> <before> → <after>
```

- `- Symbols:` lists the types and functions the batch moves or splits.
- `- Tests:` comes from TEST-MAP.md. Write `missing` followed by each batch source file listed under `## Unit-test candidates` or `## Integration-test candidates` (the test writer reads this list); otherwise `present`. A file under `## Refactor first` is not missing unit tests: before splitting it, rely on the end-to-end regression test. A file under `## Not tested by policy` is never missing.
- `- Expect:` uses a GRAPH.md counter name verbatim (`filesOver500Count`, `cycleCount`, `filesInCycles`, `maxFanIn`, `boundaryWarnings`); `none` only for docs/setup batches.
- When the frontmatter says `graph: none`, the only measurable counter is `filesOver500Count` (count lines with the Grep tool, pattern `^`, per-file counts); use it or `none`.

## Rules

- **Stable IDs** `R1`, `R2`, …; status `todo` / `done` / `skipped`.
- **Small**: one concern per batch, at most ~10 files and ~250 changed lines per batch. Split larger work into several batches.
- **Behaviour-preserving**: no feature change, no public API change unless the batch states it in Intent.
- **Tests and build config**: a batch may update import/path references inside tests and build config (manifests, Makefile, CI) when a move requires it — list those files in Files. A batch never weakens, skips or deletes a test.
- **Ordering by measured value**: cycles first (highest `filesInCycles` gain), then oversized files (largest first), then fan-in/role mixing, then naming/docs. Within equal value, safest first.
- **Diff-first**: when the Output already exists, read it and keep every existing batch and its status. With no shell, re-check each existing `todo` batch: Glob every path under its `- Files:`; when a listed file no longer exists, mark that batch `skipped` and add a `- Note:` line directly under its header. Never change a `done` or `skipped` batch (a `done` move batch legitimately leaves its old paths missing). Then append new batches (next free ID). **Never reorder or renumber.**
- Never edit code, tests or any file other than the Output path.
- The plan file stays under 250 lines; list only the highest-value batches (top ~15 candidates).
