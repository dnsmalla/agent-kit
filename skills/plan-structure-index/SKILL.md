---
name: plan-structure-index
description: Use when plans need a current structure index — before consolidating plans, after files or folders changed, or when the plans directory has no INDEX.md yet. Maintains the folder/file/function indexes and plan registry that ground all planning.
---

# Plan Structure Index

Keep the index every plan starts from: the folders, files and functions that matter, and which plans exist. With no plans yet, build it from the code. Only read plan files, never change them.

## Locating the roots

`plan-director` uses these rules too.

1. `Input:` (plans folder) and `Write output to:` (index file) in the message win. Relative paths are from the repo root, then the project root: the folder that holds `system/project.json` (the repo root, or two levels up when the repo is under `code/`).
2. Defaults: `<project root>/llm-doc/plans/` and `INDEX.md` in it. Create the folder.
3. No `system/project.json`: `docs/plans/` and `docs/plans/INDEX.md`.

## INDEX.md

Frontmatter: `updated` (ISO date), `commit` (short HEAD). Then, in this order:

1. `## Folder Structure Index`: a tree of 2 to 3 levels, `path/ — purpose`. No generated, vendored or `system/` folders.
2. `## File Index`: `| Path | Purpose | Lines | Plans |`. Files the active plans touch, plus entry points. Over 500 lines: `⚠ refactor candidate`. `Plans` holds master-plan task IDs or `—`. With no plans: entry points, each area's key module, and the 20 largest candidates.
3. `## Function Index`: `| ID | Function | File:Line | Plan task | Status |`. `ID` is `F1`, `F2`, …, never reused, and not a plan task ID (`A1.F1.1`), which goes only under `Plan task`. `Status` is `proposed`, `planned`, `in-progress` or `done`, taken from the master plan's checkboxes. With no plans: the public functions of key modules and candidates, found with Grep, as `proposed` and `—`.
4. `## Plan Registry`: `| File | Title | Status | Consolidated into |`. One row per plan in the input folder, without the index, the master plan and `areas/`. `Status` is `active`, `done` or `superseded`; `Consolidated into` is the area or `—`.

## Update

- Use `git diff --name-status <commit>..HEAD` when you can. No change and no new plan: leave the index. Otherwise redo only the rows the diff names, and the tree only when a folder came or went.
- `Plans`, `Plan task`, `Status` and `Consolidated into` belong to `plan-director`: copy them unchanged.
- Under 300 lines. Keep removed and done rows, marked.
