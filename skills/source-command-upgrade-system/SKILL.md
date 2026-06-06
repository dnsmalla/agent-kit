---
name: "source-command-upgrade-system"
description: "Apply numbered limitations from a system-review systematically — plan, test, implement, verify, commit per limitation, then propagate the chain at the end"
---

# source-command-upgrade-system

Use this skill when the user asks to run the migrated source command `upgrade-system`.

## Command Template

The user wants to **fix the limitations identified by `/review-system`** (or a list they're providing inline). Invoke the `system-upgrade` skill and follow its methodology end-to-end.

This is the **write** half of the review-then-upgrade loop. The **read** half is `/review-system`.

## Argument shape

```
/upgrade-system [<n[,m,...]>] [--no-propagate]
```

- `<n[,m,...]>` — comma-separated limitation numbers from the most recent review (e.g. `1,3,5` to fix three of seven). If omitted, ask which to fix; default to "all" only if the user explicitly says so.
- `--no-propagate` — skip the `propagate.sh` chain push at the end. Useful when batching several `/upgrade-system` runs before pushing once.

## Procedure

1. **Get the limitations list.**
   - If the user pasted a list in their message, use that.
   - Otherwise scan recent assistant messages for a `/review-system` output and extract the numbered limitations.
   - If neither is available, run `/review-system` first — don't guess what to upgrade.

2. **Confirm before starting** if any selected limitation is Critical or affects shared state (a new hook, a `claude_settings.json` change, a renamed skill). One short confirmation message; respect their answer.

3. Read the `system-upgrade` skill at `agents/skills/system-upgrade/SKILL.md` and follow its 7-step procedure **per limitation**:

   1. Plan the fix
   2. Write the test first (when there's logic)
   3. Implement the smallest diff
   4. Verify (new test → file suite → full suite → install smoke if relevant)
   5. Commit with the message format specified in the skill
   6. *(Skip — runs once at the end)*
   7. *(Skip — runs once at the end)*

   Each limitation gets its own commit. Don't bundle.

4. **After all limitations are committed:**
   - There is no `propagate.sh` post-cutover. Propagate by hand: land each central-repo fix (the `.skills` kit or the `auto-system` engine) on a branch, push/merge it, then bump the consuming pointer upward — `.skills` / `auto-system` → `.system-controller` (re-pins the submodule + its own commit) → host (re-pins `.system-controller`).
   - Skip propagation with `--no-propagate` when batching several runs before pushing once.
   - Verify all layers `HEAD == origin` (or the intended pinned sha) in a chain table.

5. **Report back** in the shape specified by the skill: per-limitation summary block, then chain alignment table.

## Sandbox / hook considerations

- The Tier-A hook should generally **not** fire during system upgrades — you're touching the `.skills` kit, `system-controller/`, `auto-system/`, not `apps/<platform>/` or `services/`. If it does fire, you're likely in scope creep; back out and reconsider.
- Pre-commit hooks may trip on tracked files outside the upgrade scope (e.g., a project-specific type-parity check). Surface those as warnings to the user but don't bypass them with `--no-verify`.
- If a sandbox restriction blocks a step (e.g., `pytest` writing to `/var/folders/...`), retry with `dangerouslyDisableSandbox: true` per the system prompt's guidance and mention it in the report.

## Hard rules

- One commit per limitation. The chain history must be readable.
- Never bundle pre-existing dirty WIP (`ai/MASTER.md`, `apps/web/tsconfig.tsbuildinfo`, etc.) into a fix commit. Stage explicitly by file.
- Tests before implementation when there's logic. Today's session caught two real `propagate.sh` bugs that "looked correct" but weren't tested.
- Stop and report on the first verification failure. Do not retry-with-`--no-verify` or paper over.
- No autonomy on shared-state changes without confirming. If a fix touches `claude_settings.json` hooks, the orchestration policy, or rule manifests, surface what would change before committing.

## Token budget

Per limitation: a plan paragraph, a diff or implementation summary, a test result line, and a commit SHA. Keep it tight — the user doesn't need the full diff narrated. The chain table at the end is the proof of completion.
