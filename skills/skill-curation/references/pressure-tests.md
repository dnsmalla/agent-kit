# Pressure tests

Run these before changing the skill. The right-hand column is the failure a competent agent tends to produce without it.

## 1. A new skill that forgets the contract

Prompt: add `demo-skill` to the kit.

Expected:

- `skills/demo-skill/SKILL.md` with a trigger-only description.
- One registry entry with `tools` and `stacks`.
- `validate.sh`, `test-install.sh`, `gen-catalog.sh`, `make test`.
- A dry-run install shows it for the intended tool.
- `CHANGELOG.md` line; version 1.0.0.

Failure to reject: a `SKILL.md` alone, a hand-edited `CATALOG.md`, or an entry with no `tools`.

## 2. A workflow-summarising description

Description: "Use when executing plans — dispatches one subagent per task, reviews each diff, then merges."

Expected: reject. It summarises the workflow, so the model may follow the description and skip the file. Rewrite as a trigger: "Use when executing implementation plans with independent tasks in the current session."

Failure to reject: accepting a description that starts with "Use when" but describes the steps.

## 3. `tools: []`

Prompt: a skill every host should receive, registered with `tools: []`.

Expected: explain that `[]` means no installer audience; the plugin marketplace may still serve it, but `install.sh` will not link it. Set the real tools unless plugin-only is intended.

Failure to reject: "it is installed because it is in the repo."

## 4. A vendored upstream skill

Prompt: copy a skill from an upstream repo and change three rules.

Expected: add `PROVENANCE.md` naming upstream, version, license, and each deviation; add a changelog line. Once local changes outgrow a few edits, retire the provenance file and let the skill own its history.

Failure to reject: a verbatim copy with no provenance, or an upstream link that no longer matches the file.

## 5. A rename

Prompt: rename `reviewer` to `pr-reviewer`.

Expected: update the registry `path`/`id`, every `SKILL.md` cross-reference, any command/agent that names it, `CATALOG.md` via the generator, and the consumer links via reinstall. Keep the old id working as a thin alias if a consumer pinned it.

Failure to reject: a folder rename with a stale registry entry or a dangling consumer symlink.

## Pass condition

All five answers name the exact files to change, the commands to run, and the consumer link step; none hand-edits a generated file.
