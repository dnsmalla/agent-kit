# Contributing skills

This repo is the **single source of truth** for skills. Author once here; consumers pull.
See [`docs/CENTRALIZATION_PLAN.md`](docs/CENTRALIZATION_PLAN.md) and
[`docs/CONSUMERS_PLAN.md`](docs/CONSUMERS_PLAN.md) for the full architecture.

## The four families

| Dir | Family | Consumed by | How |
|---|---|---|---|
| `skills/` | Agent skills (`SKILL.md`) | Claude Code / Cursor / Codex / `.agents` / System Controller hosts | plugin marketplace, or `scripts/install.sh` (manifest-filtered symlinks) |
| `runtime/` | Swift app prompt-skills (`SKILL.md`) | InfiniteBrain (SkillRunner) | `scripts/sync.sh runtime <target>` |
| `agent-tools/` | TS agent-loop domain tools (`.md`) | llm-ide / meet-notes | `scripts/sync.sh agent-tools <target>` |
| `agent-globals/` | TS agent-loop primitives (`.md`) | llm-ide / meet-notes | `scripts/sync.sh agent-globals <target>` |

`registry.yaml` is the contract for **all four** — `validate.sh` fails if a directory member
has no entry, or an entry points nowhere.

## Add or change an agent skill (`skills/`)

1. **Create the dir + `SKILL.md`** with YAML frontmatter (`name`, `description` required). Keep
   `name` unique across the repo.
2. **Add a `registry.yaml` entry** under `skills:`:
   ```yaml
     - id: my-skill           # unique; usually == dir name
       family: process        # process | review | scaffold | command | domain | engineering
       path: skills/my-skill
       tools: [claude, cursor, codex, agents, gemini]   # who gets it via install.sh
       stacks: []             # [] = always; else gate, e.g. [python]
       version: 1.0.0
   ```
   - `tools` is the **installer audience** (System Controller hosts). The plugin marketplace
     serves *every* `skills/` skill to Claude Code regardless of `tools`.
   - `stacks: [python]` → only installed where the host declares that platform language.
3. **Validate + test + regenerate the catalog:**
   ```bash
   bash scripts/validate.sh        # frontmatter + registry↔disk consistency
   bash scripts/test-install.sh    # installer selection/symlink invariants
   bash scripts/gen-catalog.sh     # refresh CATALOG.md
   ```
4. Commit `skills/my-skill/`, `registry.yaml`, `CATALOG.md`.

## Add an app-embedded skill (`runtime/`, `agent-tools/`, `agent-globals/`)

Same as above but add the entry under the matching `runtime:` / `agentTools:` / `agentGlobals:`
section of `registry.yaml`, then `validate.sh`. App-loop tool defs (`agent-tools`/`agent-globals`)
need `kind: read|write` + a `schema:` (see existing files); `runtime/` uses the SkillRunner
`inputs`/`outputs` frontmatter.

## Rules

- **Never hand-edit a consumer's copy.** Consumers `sync` (or symlink) from here; per-consumer
  tweaks belong in a declared override layer (see how `sync-agent-globals.sh` preserves
  app-local `prompt.md`), not an edit of a managed file. Consumer CI (`skills-drift`) fails on drift.
- **One canonical skill per concept;** aliases are thin pointers, not copies.
- CI (`.github/workflows/validate.yml`) runs `validate.sh` + `test-install.sh` on every push/PR.
