---
name: refactor-planner
description: Use when a codebase needs a professional, AI-friendly restructuring plan — oversized files, duplicated logic, inconsistent naming, unclear module boundaries, or no CLAUDE.md/AGENTS.md. Surveys the repo and writes a batched, ordered, behaviour-preserving refactor plan without touching code.
---

# Refactor Planner

Write one refactor plan of small, safe batches that a later stage applies one at a time. Plan only; never edit code or tests.

Paths: `Input:` is the code to survey (default the whole repo), `Write output to:` the plan (default `llm-doc/loop/refactor/REFACTOR.md`; create the folder). Relative paths are from the repo root, then the project root.

## Survey

1. Read, beside the plan, `GRAPH.md` (counters, big files, cycles, fan-in) and `RULES.md` (the project's rules), and `llm-doc/loop/test/TEST-MAP.md` (what lacks tests). Without GRAPH.md write `graph: none` and count lines with Grep. The file size limit is the one GRAPH.md names, else 500 lines.
2. Pick batches in this order: import cycles; files over the size limit; high fan-in files with mixed roles; RULES.md violations; duplicated logic; layering; naming and docs. Within a kind, the fewest dependants first.
3. Read a file fully only when you write its batch.

## Plan file

Frontmatter: `updated` (ISO date), `commit` (from GRAPH.md's `# Code graph (<version>, <commit>, <date>)` line, or `unknown`), `graph` (`present` or `none`). Then one section per batch; no other heading starts with `### R`:

```markdown
### R1 <title> (status: todo)
- Area: <only with an area roadmap>
- Files: `path/a.ext`, `path/b.ext`
- Symbols: <types, functions and constants moved or split; which public ones the old file imports back>
- Tests: present | missing `src/a.ext` `src/b.ext`
- Intent: <what changes and why>
- Risk: low | medium | high — <what could break, how to check>
- Expect: <counter> <before> → <after>
- Rules: <rule sources it touches, or `none found`>
```

- `Tests: missing` lists the batch's files under "Unit-test candidates" or "Integration-test candidates" in TEST-MAP.md. Files under "Refactor first" or "Not tested by policy" are not missing.
- `Expect` uses a GRAPH.md counter by name (`filesOver500Count`, `cycleCount`, `filesInCycles`, `maxFanIn`); only `filesOver500Count` with `graph: none`; `none` only for docs or setup.

## Batch criteria

- Every batch changes files: never one that only measures, checks or decides later. One concern, at most about 10 files and 250 changed lines. Lines that only move do not count.
- A batch for an oversized file splits that one file along its natural seams: one responsibility per new file. List each new file under `- Files:` marked `(new)`, and what moves to it under `- Symbols:`. Aim for 200 to 400 lines per file, and no new file over the size limit. When one batch cannot bring the original under it, write follow-up batches in the same plan until one expects that. Never split a file at or under the limit for its size, or a generated, vendored or existing test file at all.
- Behaviour and public API stay, also where no test uses them: every public name, method, constructor, signature and return type works from its old place as before. Plan a change to one only when the loop's goal or a rule in RULES.md asks for it, and quote that in the Intent. No test is weakened, skipped or deleted.
- The graph counts every import, also one inside a function or only for types. So a new file whose names the old file imports back never imports the old file: move what both need into a lower file, or leave the part that needs the old file where it is. Never plan a lazy import against a cycle.
- Code that must stay in the old file, such as a function or value a test patches there, does not block moving the code that calls it or constructs it. Pass it in, a value as a function that reads it, and keep the public name and signature in the old file as a thin subclass or wrapper. In Python:

  ```python
  # report.py, the new file: never imports the old one
  class Report:
      def __init__(self, style, fetch): ...

  # the old file: callers still write Report(style)
  from pkg import report

  def _read(key):  # looks _fetch up at each call, so a patched _fetch still works
      return _fetch(key)

  class Report(report.Report):
      def __init__(self, style):
          super().__init__(style, _read)
  ```

  Moved code builds another one only as `type(self)(style)`. This changes no public API. Block a batch only when this cannot work either, and say why. An older `blocked` batch or note that calls a move impossible is a claim to check against this once, not a fact: append smaller batches that `Replaces` it, unless it replaces another batch itself.
- The loop undoes a batch that edits a protected file: a test or anything in a test folder, `conftest.py`, `package.json`, `pyproject.toml`, `setup.cfg`, `pytest.ini`, `Package.swift`, a `Makefile`, or hook, test-runner and CI config. The one edit it keeps is a test's plain one-line import (or Python `from x import (…)` block, never `import type`) that takes the same names from a module in the batch's Files, by its full Python name or a `./` or `../` path. Plan moves that need no other edit there: a name such a file uses stays importable from its old place, and a name a test patches stays in the old module with the code that calls it, or with the thin wrapper above.
- Dead code goes only when a Grep of code, strings, configs and tests finds no use. In doubt, leave it. Public code goes only when the loop's goal or a rule asks for that.

## Updating a plan

- Keep every batch, its ID and its order. IDs are unique across REFACTOR.md and REFACTOR-DONE.md; append new ones.
- A `todo` batch with a file, not marked `(new)`, that no longer exists becomes `skipped`, with a `- Note:` line under its heading.
- A `todo` batch for oversized files becomes `skipped` the same way, with a `- Note:` giving the counts, once every one of them is at or under the size limit.
- Never change a `done`, `skipped` or `blocked` batch, except to add a missing `- Rules: none found`. Never retry a `blocked` one: append smaller batches with `- Replaces: R<n>`.
- Near 250 lines, move finished batches to `REFACTOR-DONE.md` beside the plan. Keep at most about 15 `todo` batches.

## Area roadmap

Only for a repo, or a folder with several areas. Keep `REFACTOR-AREAS.md` beside the plan; no other heading there starts with `### A`:

```markdown
### A1 src/billing (status: active)
- Files: 42
- Signals: 2 cycles, 3 files over the size limit, max fan-in 31, 1 rule violation
```

- An area is a top-level folder, split one level when it has over about 150 source files. Each source folder is in exactly one. IDs never change. Order them as in the survey.
- Exactly one area is `active`. Every `todo` batch is in it and names it under `- Area:`.
- When it has no `todo` batch and nothing worthwhile is left, set it `done` with a `- Done: <why>` line, make the next `todo` area `active` and write its batches in the same run.
- When all are `done`, write no `todo` batch and start the plan with `All areas are done.`
