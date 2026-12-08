# Stage contract

Source: `docs/explanation/loop-engineering.md`, `ui/screens/loop/native/model.ts`, `stage-exec.ts`, `worktree-run.ts`, `processes.ts`.

## Stage fields

| Field | Values | Notes |
|---|---|---|
| `id` | string | Stable within a template; generated ids for a copied template |
| `name` | string | Shown in the run timeline |
| `kind` | see kinds | Unknown kinds are kept but never run |
| `process` | process id | Derives the step family; set it when the default would be wrong |
| `order` | number | Execution order after the template is applied |
| `severity` | `blocking` / `advisory` | Advisory never fails the run or triggers repair |
| `enabled` | boolean | A disabled stage is skipped entirely, including preflight approval |
| `timeoutSeconds` | number / null | Per-stage override of the 600 s default |
| `runOnce` | boolean | After a pass, skipped in later iterations of the same run |
| `allowsRepair` | boolean | Whether a failed attempt can be repaired |
| `targetPath` / inputs | string | Resolved against the run root; outside repo + `llm-doc/` fails before the agent |
| `check` | object | `requiredPaths`, line caps, citations, `verdict: { path, line }` |
| `testOp` | `structure` / `map` / `ledger` | `testMap` only |
| `graphOp` | `snapshot` / `verify` | `codeGraph` only |
| `command` | string | `shellCommand` only; the approval is bound to its hash |
| `defaultKey` | string / null | Lets a later build revise a default stage |

## Kinds and execution

- `testMap` — native; writes `llm-doc/loop/test/TEST-STRUCTURE.md`, `system/loop/test/TEST-STRUCTURE.json`, `TEST-MAP.md`, `TEST-MAP.json`, or reads/writes the ledger. A `map` after Test Write is advisory.
- `testPrune` — native advisory report; never deletes.
- `artifactCheck` — native; no shell or agent. The `verdict` rule reads one file under the run root and requires a trimmed line to equal the expected line exactly.
- `codeGraph` — native; `snapshot` once per run, `verify` after a batch. Without a rescanner it passes with a note and never compares a stale graph.
- `regressionSweep` — native; re-runs the fault sweep. A fault whose verify still needs approval ends the run `needs approval`.
- `shellCommand` — `/bin/sh -c` in its own process group; stdin `/dev/null`; output capped at 64 KB head + 192 KB tail. Stop/timeout kills the group.
- `skill` — agent run; edits the tree; verify decides whether it helped.

## Budgets

| Budget | Field | Terminal status |
|---|---|---|
| Iterations | `maxIterations` 1–3, default 3 | `givenUp(maxIterations)` |
| Non-improving streak | `consecutiveFailureStop`, 3 new / 2 old | `givenUp(noProgress)` / `repeatedFailure` / `regressionStalled` |
| Wall clock | `wallClockBudgetSeconds`, default 3600, `nil` unlimited | `givenUp(wallClockExceeded)` |
| Repairs per stage | `maxRepairsPerStage`, default 3 | `givenUp(repairBudgetExhausted)` |

The wall clock is checked between iterations, not as a hard kill; the per-stage timeout stops the running stage. A run always gets one complete pass.

## Execution lanes

- Loop runs use their own lane in the Auto Task service, separate from other Auto Tasks.
- Two loop sweeps never overlap; runs on one git root queue (`LoopRunQueue`).
- Each lane has its own Stop; the Loop page shows a lane run and disables Run until it ends.
- A stage with no `timeoutSeconds` inherits Settings → Loop defaults (30 min shell, 20 min agent; 0 = no limit) and is clamped to the run's remaining wall clock.

## Worktrees and outputs

- A template can set `alwaysUseWorktree`; built-in recipes do.
- Generated loop output lives under `llm-doc/loop/<loop key>/`; `llm-doc/plans/` is input, not output.
- Doc stages resolve against the git root; other stages use the git root when the input/output parent exists there, else the project root.
- A non-doc stage writing `llm-doc/…` into a throwaway worktree is refused up front.
- At run start, leftover worktrees no live run owns are pruned when clean and already in the main checkout; dirty or divergent ones are kept and logged.

## Journal and recovery

- Live log is in memory; the journal is on disk:
  - `system/loop-runs/index-YYYY-MM.jsonl` — append-only index.
  - `system/loop-runs/YYYY-MM/<runId>.json` — full record with the config snapshot and per-attempt details.
- Every exit writes a record, including a preflight refusal.
- Events are appended per run under `<Application Support>/llm-ide/loop-events/<hash of the project root>/<runId>.jsonl`; an interrupted run is rebuilt as `aborted` at the next launch.
- The event folder is keyed by the project root path; moving the folder orphans an unreconciled log.

## Approval

- The desktop host reads `system/loop.json` itself and shows a native Cancel-first dialog listing the exact commands and folder.
- The token is bound to the command hashes, stage id, and folder. Editing a command invalidates it.
- A scheduled run never opens a dialog; it reuses a still-valid token for the exact same command set or skips the loop.

## Ship path

- `openMergeRequest` is a run-end action, not a stage.
- `runEndAction` returns `ship` only when the run passed, changed the tree, has no leftover files, and is not awaiting human review.
- A failed blocking stage prevents shipping; do not add a "ship anyway" stage.
