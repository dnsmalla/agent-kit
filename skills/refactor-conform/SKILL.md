---
name: refactor-conform
description: Use after a refactor batch has been applied, as a second look that fixes any RULES.md violation the batch introduced — behaviour-preservingly, scoped to exactly that batch's files. Optional — a repo without this skill installed still finishes the batch; the Loop skips this stage with a warning instead of failing the run.
---

# Refactor Conform

## Overview

Take a second look at the batch `refactor-apply` just applied, and fix any violation of the project's own rules (`RULES.md`) it introduced in the files it touched — never widening the change beyond that batch.

**Announce at start:** "I'm using the refactor-conform skill to conform the applied batch to the project's rules."

## When to use

- The Refactoring loop's conform stage, immediately after `refactor-apply` and before Check/Test/Graph Check verify the batch.
- NOT for planning (`refactor-planner`), NOT for applying a batch (`refactor-apply`), and NOT for fixing anything outside the batch just applied.
- Optional by design: when this skill is not installed in a project, the Loop runner skips the stage with the warning "Apply Central Skills to the project to enable Conform" and the batch still finishes — Conform is an improvement pass, not a dependency the batch needs to succeed.

## Locating the paths

1. **Supplied paths win.** The task message carries `Input: <path>` and `Write output to: <path>` lines; they override every default. Always refer to them as "the Input" and "the Output path".
2. **Resolving a relative path**: try it against the **repo (git) root first** (the Loop path picker stores paths relative to it), then against the **project root** (the directory containing `system/project.json`, two levels up when the repo sits under `code/`); use whichever exists.
3. **Input** = the batch file the runner just wrote for this stage (`llm-doc/loop/refactor/NEXT-BATCH.md` by default) — the same batch `refactor-apply` applied. **Output path** = the repo (or subtree) the batch was applied to, where the rule-review file is also written. Default: the whole repo.

## Inputs

Read, both beside the Input: `RULES.md` (the project's rules digest) and the batch just applied (its Files, Symbols and Intent). Then look at the code those files reference under the Output path — only the files the batch lists, plus any file the batch created.

## Procedure

1. Read RULES.md and the batch.
2. For every file the batch lists as touched, and any file it created, check it against RULES.md.
3. Fix any violation **behaviour-preservingly** — a RULES.md fix changes style, naming, structure or documentation within those files; it never changes what the code does.
4. Never widen the change to any file outside the batch's own list, and never edit tests or build config — those are `refactor-apply`'s territory, not this stage's.
5. Record every fix as one line, `file:line — rule source — what`, appended to the rule-review file (`RULE-REVIEW.md`) beside the Input. Create the file if it does not exist; never remove a prior run's lines.
6. End your reply with `Conformed: R<n> — <k> fixes` (naming the batch's ID and how many fixes were made; `0 fixes` when the batch was already compliant).

## Rules

- **Only the batch just applied.** Scope is the batch's own Files plus anything it created — never any other file in the repo.
- **Behaviour-preserving only.** A conform fix changes how code looks or is organized within RULES.md's terms, never what it does; when a RULES.md requirement would change behaviour to satisfy, leave it and say so in the rule-review line instead of guessing.
- **Never edit tests or build config.** Never edit the plan file either — that is `refactor-apply`'s and `refactor-planner`'s territory.
- **Never commit** (no `git add`/`commit`); the run's changes are reviewed by a human afterwards.
- A later stage (Check/Test/Graph Check) verifies the batch still builds, passes and does not regress the code graph — leave the tree in a state that does.
