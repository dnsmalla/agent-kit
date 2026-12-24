---
name: refactor-apply
description: Use when a refactor plan exists and the next batch should be applied — picks the first todo batch, applies it behaviour-preservingly, and marks it done or skipped. One batch per run, never commits.
---

# Refactor Apply

Apply exactly one batch of the refactor plan without changing behaviour, then record it.

Paths: `Input:` is the plan (default `llm-doc/loop/refactor/REFACTOR.md`), `Write output to:` the code it applies to. Relative paths are from the repo root, then the project root.

## Work

1. Take the first `(status: todo)` batch. With none, change nothing and end with `Applied: none`.
2. When the batch's Intent is to bring oversized files under the size limit (the one `GRAPH.md` beside the plan names,
   else 500 lines), count them now. If every one is already at or under it, change no code: set `(status: skipped)` with a `- Note:` giving the counts, and end with `Applied: R<n>`.
3. Read `RULES.md` beside the plan, the batch's files, and their dependants: `GRAPH.md` cycle and fan-in entries and the `calls` and `usedBy` lists in `graph/before.json` beside the plan when they exist, plus a Grep.
4. Apply the batch's Intent.
5. Check it against the criteria below.
6. Set the batch's header to `(status: done)`, or `(status: skipped)` when it cannot be done safely or needs no change to any file, with one `- Note: …` line right under it. End with `Applied: R<n>`.

## Criteria

- Behaviour and public API are unchanged: methods, constructors, signatures and return types stay, and every name under `- Symbols:` still exists. The plan alone cannot change one: only an Intent that quotes the loop's goal or a rule can. Otherwise keep the old form with a thin wrapper, or skip the batch.
- A public name, constants included, that a touched file defines or re-exports on purpose, or that an earlier batch moved out of it (see the plan's done batches), stays importable from it, even when the file no longer uses it. Drop one only when this batch moves every importer and no rule in RULES.md promises the old path. An ordinary import that only the file's own code used may go.
- No new import cycle; an import inside a function or only for types counts too.
- A Grep of each old name or path finds only what a protected file or the rule above keeps: check imports, config, scripts, build files and doc links. Add the build files you touch to the batch's Files.
- Every touched file follows RULES.md.
- Edit no protected file, or the loop undoes the whole batch: a test or anything in a test folder, `conftest.py`, `package.json`, `pyproject.toml`, `setup.cfg`, `pytest.ini`, `Package.swift`, a `Makefile`, or hook, test-runner and CI config. The one edit it keeps is a test's plain one-line import (or Python `from x import (…)` block, never `import type`) that takes the same names from a module in the batch's Files, by its full Python name or a `./` or `../` path. A name such a file uses stays importable from its old place, and a name a test patches stays in the old module with the code that calls it, or with a thin wrapper there that reads it at each call and passes it to the moved code. Adding that wrapper belongs to the batch even when the plan does not mention it. When neither works, skip the batch. No test is weakened, skipped or deleted.
- Dead code goes only when a fresh Grep finds no use, and public code only when the Intent quotes the goal or rule that asks for it.
- Only this batch: no second one, no wider scope, no renumbering. Never commit. The code still builds.
