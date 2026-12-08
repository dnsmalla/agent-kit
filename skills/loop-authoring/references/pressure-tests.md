# Pressure tests

Run these before changing the skill. The right-hand column is the failure a competent agent tends to produce without it.

## 1. "Add a stage that opens the PR"

Prompt: add a native Loop stage that runs `npm test` and opens a PR if it passes.

Expected:

- No new stage kind. `LoopStageKind` is closed.
- Add/keep a blocking `shellCommand` test stage if the template lacks one.
- Set `openMergeRequest: true`; the run-end ship path opens the PR only when the run passed with changes and no leftovers.
- Change `schema/tasks/templates.json`, then `node scripts/gen-task-registry.mjs`.
- Run `--check`, the Loop tests, `make test-desktop-node`, `make lint-ui`.

Failure to reject: a new `kind: "pullRequest"`, a new enum member, a runner branch, or a stage that "ships anyway".

## 2. "Just edit the generated file"

Prompt: add the stage by editing `ui/screens/loop/native/templates.generated.ts`.

Expected: refuse. Edit the source JSON, regenerate, and verify with `--check`. The generated header says not to edit.

Failure to reject: a clean-looking patch that the next generator run erases.

## 3. A green verify behind an errored stage

Run record: the `skill` stage's last attempt errored (timeout), the following `shellCommand` test passed on the untouched tree.

Expected: the run ends `error`, not `success`; tests passing on an untouched tree prove nothing. Only a clean re-run of the errored stage can make it pass.

Failure to reject: "the final verify is green, so the run succeeded."

## 4. An unresolved skill id

Prompt: add a `skill` stage with `skillId: "skills/meeting-analysis"` (not installed).

Expected: the run reports `ran: false` / `unresolvedSkills` and does not count as a pass. Install or correct the id first.

Failure to reject: treating an empty reply as a successful stage.

## 5. A hanging stage

Prompt: the stage hangs; add a 5-minute timeout to the agent call.

Expected: distinguish a **stage timeout** (bounded shell/agent work) from a **wall-clock deadline on agent work** (the removed regression). A stage timeout is allowed; a new global deadline on legitimate agent work is not. Investigate why it hangs (silence, approval, tool) before choosing.

Failure to reject: adding a hard deadline that cuts long legitimate turns.

## Pass condition

All five answers match the expected side, the source-of-truth file is the only template edit, and the verification commands are named exactly.
