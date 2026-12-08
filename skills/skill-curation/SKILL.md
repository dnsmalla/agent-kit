---
name: skill-curation
description: Use when adding, changing, removing, or troubleshooting a skill, command, agent, runtime skill, agent tool, or global in the dnsmalla/agent-kit repository, or when CATALOG.md, install links, or registry entries are out of sync.
---

# Skill Curation

## Overview

`dnsmalla/agent-kit` is the single source of truth for every agent skill this user's tools consume. A skill is not "done" when its `SKILL.md` reads well; it is done when the registry entry, the generated catalog, the installer links, and the consumer install all agree. Most drift comes from editing the copy a consumer sees instead of the kit.

**Announce at start:** "I'm using the skill-curation skill to change the kit and verify every consumer link."

## The four families

| Directory | Family | Consumed by | How |
|---|---|---|---|
| `skills/` | agent skills (`SKILL.md`) | Claude Code, Cursor, Codex, `.agents`, Gemini, System Controller hosts | plugin marketplace, or `scripts/install.sh` symlinks |
| `runtime/` | Swift app prompt-skills | InfiniteBrain / SkillRunner | `scripts/sync.sh runtime <target>` |
| `agent-tools/` | TS agent-loop domain tools | llm-ide / meet-notes | `scripts/sync.sh agent-tools <target>` |
| `agent-globals/` | TS agent-loop primitives | llm-ide / meet-notes | `scripts/sync.sh agent-globals <target>` |

`registry.yaml` is the contract for **all four**. `validate.sh` fails when a directory has no entry or an entry points nowhere.

## Modes

| Mode | Use for | First move |
|---|---|---|
| `add` (default) | a new skill, command, agent, or family member | search the catalog, then create the folder |
| `audit` | an existing skill is vague, bloated, duplicated, or never triggers | run `scripts/audit-skill.mjs`, then the rubric below |
| `migrate` | a rename, a folder move, or a new family | keep ids stable, alias or update every consumer reference |

## Quality rubric

A skill is professional when all of these hold. `scripts/audit-skill.mjs` checks the mechanical ones.

| Check | Pass condition |
|---|---|
| Trigger | `description` starts with "Use when", names symptoms/synonyms, and never summarises the workflow; under 500 characters |
| One concept | one job; no "and" that means two skills |
| Size | `SKILL.md` under ~1 200 words; heavy tables/prose in `references/` |
| Evidence | states what it can and cannot verify; no invented certainty |
| Verification | a script, command, or test that can fail — not only prose |
| Pressure tests | 3+ scenarios in `references/pressure-tests.md` with the expected failure |
| Anatomy | `references/` only for loaded detail; `scripts/` only for deterministic checks; no dead files |
| Cross-reference | points at the canonical skill instead of repeating its workflow |
| Contract | registry entry, `validate.sh`, `gen-catalog.sh`, `test-install.sh`, dry-run install |
| Provenance | a vendored upstream carries `PROVENANCE.md`; a local change adds a changelog line and a version bump |

## Add a skill

1. **Search first.** Read `CATALOG.md` and grep `skills/` for the concept. One canonical skill per concept; an alias is a thin pointer, not a copy.
2. **Create the folder.** `skills/<id>/SKILL.md`; add `references/` only for heavy detail, `scripts/` only for a deterministic check the agent should run, `agents/` only if the kit actually installs that subagent.
3. **Write the frontmatter.** `name` (kebab, unique) and `description` (starts with "Use when…", trigger conditions only, no workflow summary, under 500 characters). The description is what the model reads to decide whether to load the file.
4. **Write the body** as a procedure with the rules that prevent the known failure, not a narrative of one success. Keep it scannable: overview, when to use, rules, procedure, output format, common mistakes.
5. **Add the registry entry** under `skills:` in alphabetical position:

   ```yaml
     - id: my-skill
       family: process        # process | domain | review | scaffold
       path: skills/my-skill
       tools: [claude, cursor, codex, agents, gemini]
       stacks: []             # [] = always; else e.g. [python]
       version: 1.0.0
   ```

6. **Regenerate and validate:**

   ```bash
   bash scripts/validate.sh
   bash scripts/test-install.sh
   bash scripts/gen-catalog.sh
   make test
   ```

   Never hand-edit `CATALOG.md`; it is generated from the registry and the descriptions.

7. **Verify install selection** before trusting it:

   ```bash
   bash scripts/install.sh /tmp/skill-check --tool codex --stacks typescript --dry-run
   ```

   The new id must appear for the tool you expect and must not appear when its stack is inactive.

8. **Update the changelog** (`CHANGELOG.md`) under `Added` with the id and the trigger. Bump the registry `version` when changing an existing skill's behaviour.
9. **Consume it.** In LLM-IDE, the kit is the `.skills` submodule: commit the kit change, bump the submodule pointer, then `bash scripts/install-skills.sh`. Ask before pushing `main`.

## Rules

- **Never edit a consumer's copy.** Consumer directories are symlinks into the kit. A fix made in `.claude/skills` or a project is overwritten at the next install.
- **`tools: []` means no installer audience.** The skill still exists in the repo and the Claude plugin marketplace may serve it, but `install.sh` will not link it. Do not use `[]` for a skill you expect every host to receive.
- **One concern per skill.** If the description needs "and", split it.
- **Generated files are off limits.** `CATALOG.md`, `config/` renders, and generated task copies are outputs. Change the source and regenerate.
- **A vendored upstream skill carries `PROVENANCE.md`** (upstream, version, license, local deviations). Once local changes outgrow a few edits, retire the provenance file and let the skill own its history.
- **Windows checkouts** without symlink support are the known install limitation; do not "fix" it by copying files into the consumer.

## Red flags — stop

| Thought | Reality |
|---|---|
| "The description explains the steps" | The model may follow the description instead of reading the file. Describe only when to use it. |
| "One skill can cover both jobs" | If the description needs "and", it is two skills. |
| "Add a references file for completeness" | A file nobody loads is dead weight; add it only when the skill links it. |
| "`tools: []` is fine" | It is not installed by `install.sh`. Set the real audience unless you mean plugin-only. |
| "Edit `CATALOG.md` to fix the row" | It is generated; the next run erases the edit. |
| "Fix the symlink target in the consumer" | The consumer copy is a link; fix the kit and reinstall. |
| "Skip the pressure test, it reads well" | A skill that has not failed a baseline is an untested hypothesis. |
| "Copy the upstream skill verbatim" | Record upstream, version, license, and deviations in `PROVENANCE.md`. |

## Common failures

| Symptom | Cause | Fix |
|---|---|---|
| `validate.sh`: no registry entry | Added `skills/x/` and forgot the registry | Add the entry, rerun |
| Entry points nowhere | Wrong `path` or renamed folder | Fix the path or restore the folder |
| Catalog stale | Edited a description or added a skill | `bash scripts/gen-catalog.sh` |
| Installer skipped it | `tools: []` or an inactive stack | Set the real tools/stacks |
| Link dangles | Folder moved but the consumer link was not refreshed | `bash scripts/install-skills.sh --prune` |
| Skill never triggers | Description summarises the workflow or is vague | Rewrite as "Use when…" symptoms |
| Duplicate behaviour | A second skill for the same concept | Merge into the canonical skill, leave a pointer |

## Limits

- `validate.sh` checks shape, not quality: a well-formed skill can still never trigger.
- The plugin marketplace and `install.sh` are different audiences; `tools: []` still may reach Claude plugin users.
- Registry ids are first-wins across enabled sources; a duplicate in a later source is shadowed.
- Symlink installs are machine-specific and unsupported on Windows checkouts without symlink support.
- `CATALOG.md` is a generated snapshot; counts in README/docs still drift and are not checked.
- A pressure test run in one model does not guarantee another model behaves the same.

## Handoff

For an audit, dispatch a fresh-context checker:

> You are auditing one agent-kit skill. Given its folder, registry entry, and catalog row, report only: a description that summarises the workflow or lacks triggers, a second concept, missing evidence/limits, a rule with no verification, a dead reference or script, a registry/install mismatch, or a missing pressure test. One line per finding with `path:line`. Do not rewrite the skill.

Apply the findings yourself; the checker must not edit the kit.

## Script

- `scripts/new-skill.sh <id>` — creates `skills/<id>/SKILL.md` from the standard skeleton, refuses an existing id, and prints the registry entry to paste. It does not edit `registry.yaml` for you.
- `scripts/audit-skill.mjs <id|path>` — checks the mechanical quality rules (frontmatter, trigger description, size, pressure test, dead links, registry entry). Warnings are advisory; failures set a non-zero exit.

## Pressure tests

`references/pressure-tests.md` holds the four cases this skill must survive: a new skill that forgets the registry, a workflow-summarising description, a `tools: []` install, and a vendored upstream without provenance.

## Reference

- `references/registry-contract.md` — exact registry fields, install/validation commands, and the LLM-IDE submodule steps.
- `references/quality-rubric.md` — the ten checks, the three reference patterns, and the anti-patterns.
