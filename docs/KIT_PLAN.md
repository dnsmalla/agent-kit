# Plan — fold `environment-settings` into `skills` ("AI dev-environment kit")

> Status: ✅ DONE (2026-06-05) — env_setting retired; kit is the sole AI-config source.
> Goal: dissolve `env_setting` — drop its Python installer machinery + editor
> settings, fold its portable content + the one per-project render into `skills`,
> so a project pulls ONE compact, version-pinned kit. Drift stays handled by pinning.
>
> **Outcome:** all phases executed + verified. `skills` carries config/ (per-tool
> rules — claude/codex `.md`, cursor `.mdc` incl agent-routing — + commands/agents/
> prompts/settings) + render/ (render.py + render.sh + wizard). System Controller
> repointed to the kit and the `.env_setting` submodule removed (3 subs: `.skills`,
> `.auto_system_engine`, `.doc`); 215 committed env_setting dogfood symlinks deleted.
> affilite adopted the cutover on main (`f6ecad21`) — 0 dangling / 0 env_setting refs,
> verified on the real host. Final mains: skills `ea59260`, system-controller `af9915a`.
> Real-host gotchas the scratch tests missed (now handled): cursor `.mdc` rules,
> `.vscode` links, an upstream-broken `code-reviewer.md`, the bundle's own dogfood config.

## End state

`skills` becomes the complete kit; the `.env_setting` submodule is **removed** from
the System Controller bundle (4 submodules → 3: `.skills`, `.auto_system_engine`,
optional `.doc`).

```
skills/
  skills/            agent skills (content)            ── unchanged
  runtime/ agent-tools/ agent-globals/                 ── unchanged (app families)
  config/            NEW — env_setting's portable content
    rules/           coding rules, orchestration_policy, agent-routing, design policies
    stacks/          swift.md typescript.md nodejs.md kotlin.md python.md  (stack-gated)
    core.md          universal coding rules
    commands/        slash commands
    agents/          subagents
    tool/            per-tool STATIC config: claude_code/{settings.json,…}, codex/…, gemini/…
  render/            NEW — the one per-project step (skills already uses python3)
    render.py        system.yaml → MASTER.md  (→ CLAUDE.md / AGENTS.md / .cursorrules)
    MASTER.md.tmpl
    wizard.py        system.yaml generator (moved from env_setting)
  registry.yaml      EXTENDED — also lists config items (family: rule|command|agent|tool-config) with tools + stacks
  scripts/
    install.sh       EXTENDED — wires skills + config (rules/commands/agents/tool-config), stack-filtered
    render.sh        thin wrapper → render/render.py <system.yaml>
    validate.sh sync.sh test-install.sh   ── existing
```

## What happens to each env_setting bucket (from the audit)

| Bucket | Items | Destination |
|---|---|---|
| **Machinery (DELETE)** | `setup.py` (768 L), `core/utils.py` (1085 L), `modules/*/setup_*.py` (1283 L), `python_setup.py` (venv), `scripts/{update,upgrade,check_status}.py`, tests, `__pycache__`, `install.sh`, `uninstall.py` | **deleted** — replaced by bash `install.sh` (which already does skills + stack filtering) |
| **Editor settings (DELETE)** | `core/vscode_settings.json`, `keybindings.json`, `ruff.toml`, `modules/cursor/*` | **deleted** (not wanted) |
| **Portable content (FOLD)** | `rules/`, `ai/stacks/*.md`, `ai/core.md`, per-tool `commands/agents/settings`, `config/`, `snippets/`, `templates/` | **→ `skills/config/`**, registered in `registry.yaml`, wired by `install.sh` |
| **Per-project render (FOLD)** | `ai/render.py`, `ai/templates/MASTER.md.tmpl`, `ai/wizard.py` | **→ `skills/render/`** (one small step; no new dep — skills already runs python3) |

## How `install.sh` absorbs the wiring

`install.sh` already: reads `registry.yaml`, filters by `--tool` + `--stacks`, creates
per-skill relative symlinks, handles legacy dir-symlinks, prunes. Extend it to also wire
the `config/` families using the **same** filter:

- `config/rules/*` → `<tool>/rules/` — **stack-filtered** (a rule tagged `stacks:[swift]`
  installs only on swift hosts; the registry `stacks` mechanism already does this for skills).
- `config/commands/*` → `<tool>/commands/`; `config/agents/*` → `<tool>/agents/`.
- `config/tool/<tool>/settings.json` etc. → the tool's settings path.
- Every item is a `registry.yaml` entry (`family: rule|command|agent|tool-config`, `tools`, `stacks`)
  → one declarative pass wires skills + config together. `validate.sh` guards it (already
  validates all families). This is the professional unification: **one manifest, one installer.**

## The MASTER render (the one non-static piece)

Keep `render.py` in `skills/render/`. `install.sh --render <system.yaml>` (or `render.sh`)
produces `MASTER.md` from the project blueprint. Skills already depends on python3, so this
adds **no new dependency**. (Alternative, if you ever want zero per-project logic: ship a
static generic instruction file and drop the project-name/domain/stack baking — not recommended;
you lose the auto-tailored master file.)

## System Controller repointing

| Today (env_setting) | After |
|---|---|
| `post-env-settings.sh`: `python3 env_setting/setup.py --module claude_code --module codex` + `install.sh` for cursor/agents/gemini | single `skills/scripts/install.sh <host> --tool … --stacks …` (skills + config, all tools) + `skills/render.sh <system.yaml>` for MASTER |
| `sc.sh sync`: `env_setting/ai/render.py` | `skills/render.sh` |
| `sc.sh status`: `env_setting/scripts/check_status.py` | drop (— `doctor` already covers deps); add a skills-wiring health check |
| `sc.sh wizard`: `env_setting/ai/wizard.py` | `skills/render/wizard.py` |
| `.gitmodules`: 4 submodules | **remove `.env_setting`** → 3 (`.skills`, `.auto_system_engine`, optional `.doc`) |

## Migration phases (each verified by byte-compare, like the skill migration)

1. **Fold content + extend installer.** Move Bucket-B content into `skills/config/`, add
   registry entries, extend `install.sh` to wire rules/commands/agents/tool-config (stack-filtered).
   *Verify:* on a scratch host, the generated `.claude/.codex/.gemini` rules+commands+agents+settings
   are **byte-identical** to what env_setting's `setup_*.py` produced.
2. **Fold render + wizard.** Move `render.py`/`MASTER.md.tmpl`/`wizard.py` → `skills/render/`;
   add `render.sh`. *Verify:* `render.sh system.yaml` produces a `MASTER.md` byte-identical
   (modulo timestamp) to env_setting's render for the same `system.yaml`.
3. **Repoint System Controller.** Rewrite `post-env-settings.sh` + `sc.sh` (sync/status/wizard)
   to call skills' installer + render; remove `.env_setting` from `.gitmodules`; bump `.skills` pin.
   *Verify:* fresh `sc.sh init` + `sync` on a scratch host yields the same `.claude/.codex/.cursor/
   .agents/.gemini` set + `MASTER.md` as before; `bats` green; bundle CI green.
4. **Decommission env_setting.** Delete the machinery; archive the repo (or keep read-only).
   Update README/CONTRIBUTING/CONSUMERS_PLAN to the new one-kit model.

## Risks & rollback

| Risk | Mitigation |
|---|---|
| Wiring reimplementation drops stack-filtering or per-tool layering | Phase 1 gated by byte-compare of generated tool config vs env_setting output |
| Render output drifts | Phase 2 byte-compares `MASTER.md` (modulo timestamp) |
| Removing the `.env_setting` submodule breaks hosts | Phase 3 verified on a scratch host before any pin bump; rollback = revert the `.gitmodules` + pin |
| Lost wizard / status UX | wizard moves to `skills/render/`; status folds into `doctor` |

**Rollback:** every phase is a revertable commit; the submodule removal is a pin/gitmodules
revert. Hosts stay on their pinned bundle until they upgrade.

## Acceptance criteria

1. `.env_setting` no longer in the bundle; `skills` carries content + render + wizard.
2. `install.sh` wires skills **and** config (rules/commands/agents/tool-config), stack-filtered,
   byte-identical to the old env_setting output on a scratch host.
3. `render.sh system.yaml` reproduces `MASTER.md`.
4. `sc.sh init`/`sync`/`doctor` + bats + bundle CI all green; no editor/VS Code settings remain.
5. A project pulls ONE kit (`.skills`) + the scaffold engine — compact, pinned, drift-proof.
