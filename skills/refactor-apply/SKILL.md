---
name: refactor-apply
description: Use when a refactor plan exists and the next batch should be applied — picks the first todo batch, applies it behaviour-preservingly, and marks it done or skipped. One batch per run, never commits.
---

# Refactor Apply

Apply exactly one batch of the refactor plan without changing behaviour, then record it.

Paths: `Input:` is the plan (default `llm-doc/loop/refactor/REFACTOR.md`), `Write output to:` the code it applies to. Relative paths are from the repo root, then the project root.

## Work

1. Take the first `(status: todo)` batch. With none, change nothing and end with `Applied: none`.
2. When the batch's Intent is to bring an oversized file under the line-count signal, count that file now: already
   at or under 500 lines (an earlier batch, or someone else, already fixed it) ends the batch here as
   `(status: skipped)` with a `- Note:` giving the current count — apply nothing to an already-fixed file.
3. Read `RULES.md` beside the plan, the batch's files, and their dependants: `GRAPH.md` cycle and fan-in entries and the `calls` and `usedBy` lists in `graph/before.json` beside the plan when they exist, plus a Grep.
4. Apply the batch's Intent.
5. Check it against the criteria below.
6. Set the batch's header to `(status: done)`, or `(status: skipped)` when it cannot be done safely, with one `- Note: …` line right under it. End with `Applied: R<n>`.

## Criteria

- Behaviour and public API are unchanged, unless the Intent says otherwise. Every name under `- Symbols:` still exists.
- A Grep of each old name or path finds nothing: imports, config, scripts, build files and doc links included. Add the build files you touch to the batch's Files.
- Every touched file follows RULES.md.
- Tests and build config change only in import and path references. No test is weakened, skipped or deleted.
- Dead code goes only when a fresh Grep finds no use.
- Only this batch: no second one, no wider scope, no renumbering. Never commit. The code still builds.
