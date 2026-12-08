---
name: loop-authoring
description: Use when adding or changing a Loop stage, template, gate, verify step, or budget in LLM-IDE, or when a Loop run keeps failing, stalls, never ships, or reports success without doing the work.
---

# Loop Authoring

## Overview

A Loop is a checked sequence of stages, not a prompt with extra steps. Every generate stage must be followed by a check that can fail it, every check must be outside the repair's reach, and every run must leave a journal a human can read. Authoring a Loop means changing the source of truth and its tests, not editing the generated files.

**Announce at start:** "I'm using the loop-authoring skill to change the Loop contract and its checks."

## When to use

- Add, remove, reorder, or edit a stage in a template or a project's `system/loop.json`.
- Change a gate, verify command, artifact check, repair policy, or budget.
- A run is stuck, loops without progress, never ships, or marks success while the tree is unchanged.
- A Loop template references a skill that may not be installed.

**Not for:** writing the code a stage asks for (that is normal implementation), or editing the app's task registry.

## Where the contract lives

| Thing | Source of truth | Generated copy (never edit) |
|---|---|---|
| Loop templates | `schema/tasks/templates.json` | `ui/screens/loop/native/templates.generated.ts`, `defaults.generated.ts` |
| Auto Tasks | `schema/tasks/registry.json` | `ui/screens/tasks/tasks.generated.ts` and prompt files |
| Stage model | `ui/screens/loop/native/model.ts` | — |
| Stage execution | `ui/screens/loop/native/stage-exec.ts` | — |
| Run end and ship | `ui/screens/loop/native/worktree-run.ts`, `run-manager-host.ts` | — |
| Contract prose | `docs/explanation/loop-engineering.md` | — |

After a template or task edit run `node scripts/gen-task-registry.mjs`; `--check` must pass in CI. Do not add a stage by editing `templates.generated.ts` — the next generator run erases it.

## Hard rules

1. **A pull request is not a stage.** `LoopStageKind` is a closed enum; the PR/MR is opened by the run-end ship path when `openMergeRequest` is set and the run passed with changes and no leftover files. To gate shipping on tests, add a blocking test stage; the ship path already refuses a failed run. A literal PR stage would need a new kind, runner branch, process entry, and host command — treat that as a product change, not a template edit.
2. **One concern per stage.** A stage that tests, formats, and edits is three stages. A stage that does two things cannot be repaired or reviewed.
3. **A generate stage needs a check.** A `skill` stage edits the tree; a following `artifactCheck`, `shellCommand`, `codeGraph`, or `testMap` stage must be able to fail it. Tests passing on an untouched tree prove nothing.
4. **Repairs cannot edit the verifier.** Do not let a repair step rewrite the test, the artifact check, the verdict file, or `system/loop.json`. The app's protected-path guard exists for this; a design that needs to edit the guard is wrong.
5. **Skill ids must resolve.** A skill stage uses `skills/<id>` from the user's skill library. If the id is not installed, the run is `ran: false` with `unresolvedSkills`; that is a failure, never a pass. Check the library before adding the stage.
6. **No new wall-clock deadline on agent work.** Bound agent work with iterations, repairs, and the run's wall-clock budget. A per-call timeout that kills a legitimate long turn is the regression the app already removed.
7. **Shell stages are approved, not trusted.** The desktop host asks for a native approval pinned to the exact command hash, stage id, and folder. Never construct a command the approval did not show, and never reuse an approval after editing the command.
8. **Outputs are explicit.** A stage names its input and output; paths outside the repo and the project's `llm-doc/` fail before the agent runs. Do not rely on the agent guessing a folder.

## Stage kinds

| Kind | Runs | Use for |
|---|---|---|
| `testMap` | native, deterministic | test structure, map, ledger; `testOp` is `structure`, `map`, or `ledger` |
| `testPrune` | native, advisory | prune report; never deletes |
| `artifactCheck` | native | required files, line caps, citation checks, verdict lines |
| `codeGraph` | native | graph snapshot and verify (`graphOp`) |
| `regressionSweep` | native | re-run the regression sweep over fault reports |
| `shellCommand` | native shell | a bounded command such as `npm test` |
| `skill` | agent | a central skill that edits the tree |

`incidentTriage` and `sdkSurfaceDiff` exist in the enum but are not covered by the main contract page; do not add them casually.

## Procedure to add or change a stage

1. Read `docs/explanation/loop-engineering.md` (Stages, budgets, verification) and the current template in `schema/tasks/templates.json`.
2. Decide the smallest change: a new stage, a changed command, a new check, or only a budget. Prefer changing the check over adding a generate step.
3. Write the stage with a stable `id`, `name`, `kind`, `process`, `order`, `severity`, and the fields its kind requires. Use `defaultKey` only for a default stage that later builds must be able to revise.
4. If it runs a shell, set a realistic `timeoutSeconds`; the default is 600 s, and the run's wall-clock budget clamps it.
5. If it writes, add the check that can fail it. If it is advisory, say why it must not block (for example, a formatter).
6. For a skill stage, confirm the skill is installed and that the stage's output path is inside the run root.
7. Regenerate: `node scripts/gen-task-registry.mjs`.
8. Test: `node scripts/gen-task-registry.mjs --check`, the Loop node tests (`ui/screens/loop/tests/`), `make test-desktop-node`, `make lint-ui`; run `make regression` before merging.
9. Run the loop once against a scratch project with a failing test and with a passing one. Confirm the failing run does not ship and the passing run does.

## Debugging a stuck or wrong run

- Read the journal at `system/loop-runs/` (index + full record). The record snapshots the config the run actually used, so compare that, not today's editor state.
- Check the four budgets: iterations, non-improving streak, wall clock, repairs per stage.
- Check for a stage that errored. Any stage whose last attempt errored makes the run `error`, even if a later verify passes.
- Check for `unresolvedSkills`, a missing approval (`needs approval`), a missing test command, or leftover files after the run.
- For a worktree run, check whether the stage wrote to the main checkout or the run root; outputs and reads use different roots.
- Never fix a stuck run by weakening the verify. Fix the stage, the input, or the budget.

## Reference

- `references/stage-contract.md` — the fields, budgets, lanes, worktree and approval details with the exact source files.
