---
name: system-upgrade
description: Apply numbered limitations from a system-review systematically — plan, write tests where applicable, implement, verify, commit, propagate the chain. Distinct from sc.sh upgrade (which applies framework version updates).
---

# System upgrade

Use when the user asks to "upgrade the system", "fix the limitations", "apply the review findings", or anything that implements a fix to the System Controller stack itself (not application code in the host project).

Pairs with `system-review`. The natural flow is: `/review-system` → user picks limitations → `/upgrade-system` → fix them.

## What this skill is **not**

- Not `./sc.sh upgrade` (that's framework-version updates from upstream)
- Not `/code-review` follow-up (that's per-PR change implementation)
- Not bug-fixing in the host project's app code (that's `systematic-debugging`)

## Inputs

You need a **list of numbered limitations** to act on. Three sources:

1. The user pastes a list directly ("upgrade these: 1. X, 2. Y").
2. The output of a recent `/review-system` (read the prior assistant message).
3. If neither is available, run the `system-review` skill first — don't guess what to upgrade.

Confirm the list with the user before starting work, especially if any item is **Critical** or affects shared state (like a new hook that runs in every session).

## Methodology

For **each** limitation, run this sequence. Don't batch implementations across limitations — each one gets its own commit so the chain history stays readable.

### Step 1 — plan the fix

State explicitly:

- What file(s) will change, and how (one-line description per file)
- Whether tests are required (helper logic = yes; markdown content = no)
- Where the change lives (the `.skills` kit? system-controller? auto-system? host?) — this determines the propagate path
- Whether activation needs anything beyond a normal sync (re-running `./sc.sh sync`, reloading the editor, etc.)

If the change crosses repo boundaries, plan each repo's commit message before starting.

### Step 2 — write the test first when there's logic

Skill applies for: Python helpers in `core/utils.py`, scripts in `scripts/`, any new hook or installer logic.

Skill does **not** apply for: README updates, frontmatter additions, slash command authoring (unless you can spec a measurable behaviour).

For Python: add/extend the relevant skill's `tests/test_<feature>.py` under the `.skills` kit (e.g. `skills/<name>/tests/`), or the engine's `core/` tests. Run the new test and watch it fail first (TDD discipline — see `test-driven-development` skill). For shell scripts: add a `tests/*.bats` case (synthetic git-repo fixtures).

### Step 3 — implement

Smallest diff that makes the test pass. Resist scope creep. If you find adjacent issues, note them as new candidate limitations for the next review — don't fix them in this commit.

### Step 4 — verify

Run, in order:

- The new/extended test
- The full suite for the affected skill/module (e.g. `pytest skills/<name>/tests/`)
- The relevant kit / engine suite — must stay green
- For setup-affecting changes: a smoke install into a tmp workspace under `/Users/...` (NOT `/tmp` — macOS `/private/tmp` quirk causes false negatives)
- For host-installed changes: re-run `./sc.sh sync` and verify the surface in `.claude/` / `.codex/` / `.cursor/`

If a verification step fails, **stop and report**. Do not proceed to commit.

### Step 5 — commit

One commit per limitation. Message format:

```
<type>(<scope>): <one-line summary of the fix>

<why this matters — point back to the limitation>

<what changed, in 2–4 bullets>

<test command + result>

Co-Authored-By: <model> <noreply@anthropic.com>
```

Types: `feat` for new capability, `fix` for bug, `test` for test-only, `docs` for docs-only, `chore` for tooling.

Stage selectively. Never bundle pre-existing dirty WIP (e.g., the `ai/MASTER.md` that's locally rendered) into the commit.

### Step 6 — propagate when ready

After **all** limitations from the review are committed, propagate the chain by hand (there is no `propagate.sh` post-cutover). Don't propagate per-commit — it bloats the chain history with submodule-pointer commits.

If the changes span multiple repos (the `.skills` kit + auto-system + system-controller), commit/push each central repo first (branch + PR + merge), then bump pointers upward in order: `.skills` / auto-system → system-controller (re-pins the submodule + its own commit) → host (re-pins system-controller).

The propagator stops at the host by default. If `--auto-host` is appropriate (host has no unrelated WIP), use it; otherwise do the host bump manually.

### Step 7 — verify chain alignment

After propagation, the final state must be all five layers in sync (`HEAD == origin`). Print a five-row table confirming this.

## Required output shape

Per limitation, report at the end:

```
LIMITATION #N: <one-line summary>
  fix:    <one-line description>
  files:  <count> changed across <repo(s)>
  tests:  <count> added (passing) | n/a
  commit: <sha> "<commit subject>"
```

After all limitations: a final chain-state table.

## Anti-patterns

- **Don't bundle limitations.** Each gets its own commit.
- **Don't skip tests for "trivial" Python changes.** Chain/propagation helpers that "look obviously correct" have shipped real bugs; a synthetic-fixture test catches them.
- **Don't commit pre-existing WIP.** Stage the limitation's files explicitly; never `git add .`. Pre-existing modifications (e.g., `ai/MASTER.md` rendered locally) are not yours to ship.
- **Don't auto-acknowledge Tier-A while doing system upgrades.** This skill operates on the system itself, not on apps under `apps/<platform>/`, so the Tier-A hook generally won't fire here. If it does, you're in scope creep — back out.
- **Don't propagate per-commit.** Multiple submodule-pointer-bump commits in a row is noise. Group them.

## Pairs with

- `system-review` — the natural predecessor; produces the limitation list.
- `test-driven-development` — for the per-fix test discipline.
- `verification-before-completion` — for the "did the test really run" check before claiming success.
- `using-git-worktrees` — for fixes that need an isolated branch (rare; most upgrades land directly on `main`).
