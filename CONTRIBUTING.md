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
       family: process        # domain | scaffold | design | process | command | review | loop (a Loop step's skill; set tools: [] when only a Loop uses it)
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
- **A command lives once, in `commands/`.** The plugin marketplace serves that dir
  directly; installer hosts get it through a *relative symlink* under
  `config/tool/claude/commands/` (see `slides.md`), because `install.sh` links that
  whole directory into a host's `.claude/commands`. Link it, never copy it — a second
  copy is a second thing to forget. Windows checkouts without symlink support are the
  one known limitation. **Moving a command inside `commands/` means re-pointing that
  symlink** — `registry_integrity.sh` fails on a dangling one.
- **A slash command goes in `commands/cli/`, not `doc/` or `vis/`.** Those two are
  generation menus in a consuming app, which hand a body to a model as a fixed
  instruction: no skill invocation, no `$ARGUMENTS`. See `commands/README.md`
  (example: `html-slides.md`).
- **A freshly vendored upstream skill carries a `PROVENANCE.md`** naming the
  upstream, version, license and every local deviation, so the next re-vendor
  knows exactly what to re-apply. Once local changes outgrow "a few edits from
  one cause" — the skill has genuinely diverged, not just been patched for an
  install-route quirk — retire `PROVENANCE.md` rather than let it drift out of
  sync with reality: say so in the changelog entry and let the skill's own
  `SKILL.md` be the record from then on (see `skills/html-slides/`'s changelog
  history for the retirement rationale).
- CI (`.github/workflows/validate.yml`) runs `validate.sh` + `test-install.sh` on every push/PR.
