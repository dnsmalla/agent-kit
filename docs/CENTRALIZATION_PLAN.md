# Skill Centralization Plan — `dnsmalla/skills` as the single source of truth

> Status: LARGELY COMPLETE (see 2026-06-12 update below) · Author: derived with Claude · Date: 2026-06-05
> Goal: make `~/skills` (github.com/dnsmalla/skills) the one professional-grade,
> plug-in-anywhere home for every skill, consumed by Claude Code, Cursor, Codex,
> the System Controller hosts, and the Swift/TS apps — with no parallel copies.

## Progress

- ✅ **Phase 0–1** — `registry.yaml` manifest, manifest-driven `scripts/install.sh`
  (tool + stack filtering, `--dry-run`/`--force`/`--prune`), `validate.sh` extended
  with registry↔disk consistency. Fixed in-repo `iis-summarization` name collision.
- ✅ **Phase 2–3 (consolidation IN)** — physically copied every unique skill into
  `skills/`: 15 auto-system scaffold skills + 31 env_setting catalog skills (the 14
  superpowers were already here → skipped as canonical) + 5 `skills_python_grid`
  domain skills. **74 skills total**, all registered, `validate.sh` green, installer
  verified (claude 74 / cursor 65 / codex·agents 50; python-gated + scaffold filtering
  correct; no broken links). README / marketplace / docs updated to the new model.
- ⏳ **Phase 3 (rewire + DELETE sources) / 4 / 5 — REMAINING.** Make `auto-system`,
  `environment-settings`, and `system-controller` *consume* from this repo and delete
  their own copies. **Deliberately not done yet** — deleting the live System
  Controller skill trees before the rewire is verified would break the affilite host,
  and `~/environment-settings` + `~/system-controller` are outside this session's
  sandbox-writable roots (and the standalone env_setting clone is stale vs origin).
  This is a separately-verified change requiring a real `sc.sh init` run.

### Update 2026-06-12

- ✅ **system-controller rewire is DONE upstream** — it retired its `.env_setting`
  submodule, consumes this repo as the pinned `submodules/.skills` submodule, ships
  no parallel skill copies, and (pending commit) its `doctor` enforces a
  `>= 3.0.0` kit-version contract. Its docs were rewritten to the kit model.
- ✅ **v3.0.0 consolidation** — the catalogue was trimmed 77 → 58 skills (the
  19 engineering-family stubs deleted; underscore names normalized to
  kebab-case). Counts above ("74 skills", "claude 74 / cursor 65 / codex 50")
  describe the pre-3.0.0 state; `registry.yaml` / `CATALOG.md` are the live
  inventory.
- ⏳ Still open: bump system-controller's `.skills` pin past v3.0.0 once this
  repo is pushed, and decide whether `auto-system` / `environment-settings`
  still ship copies worth deleting.

---

## 1. Current state — three competing sources, real duplication

Skills are authored and shipped from **three** independent git repos today:

| Source repo | Skills it owns | How it ships them |
|---|---|---|
| **`dnsmalla/skills`** (`~/skills`) | `skills/` 23 Claude Code skills · `runtime/` 14 Swift prompt-skills · `agent-tools/` 4 · `agent-globals/` 3 | CC plugin marketplace (`.claude-plugin/`) + `sync-*.sh` / `link-skills.sh` |
| **`dnsmalla/auto-system`** (`~/auto-system`) | `agents/skills/` 15 scaffold/codegen skills (add-code, structure-setup, mirror-web-to-native, configure-*, …) | `scripts/env-setup.sh` symlinks + `core/registry.yaml` index |
| **`dnsmalla/environment-settings`** (`.env_setting` submodule) | `agents/skills/` 45 catalog · `agents/skills_vendor/superpowers/skills/` 14 vendored · `agents/skills_python_grid/` domain | `.system-controller` submodule → `modules/claude_code/setup_claude.py` per-skill symlinks into `.claude / .cursor / .codex / .agents` |

**The host project (affilite) only ever consumes the env_setting + auto-system sources** — via the `.system-controller` submodule. It does **not** consume `~/skills` at all, even though `~/skills/.claude-plugin/plugin.json` literally describes itself as *"One source of truth, installed everywhere."* The central repo is central in name only.

### Duplication confirmed (must be resolved by the move)

- **14 superpowers skills exist in THREE places** simultaneously:
  `brainstorming, dispatching-parallel-agents, executing-plans, finishing-a-development-branch, receiving-code-review, requesting-code-review, subagent-driven-development, systematic-debugging, test-driven-development, using-git-worktrees, using-superpowers, verification-before-completion, writing-plans, writing-skills`
  → in `~/skills/skills/`, in `env_setting/agents/skills/`, and in `env_setting/agents/skills_vendor/superpowers/skills/`.
- **Near-duplicate concepts** (different names, overlapping intent) — need a canonical/alias decision per the established canonical+alias pattern:
  - review: `code-review` (~/skills) · `reviewer` (~/skills) · `code-review-pro` (env) · `source-command-review` (env)
  - docs: `documentation` (auto-system) · `docs-concise` (env)
  - perf: `performance-budget` (auto-system) · `performance-opt` (env)
  - refactor: `refactor-safe` (env) · auto-system refactor routing

### Deduped union to migrate

- **~70 unique Claude Code skills** (23 ∪ (45−14 superpowers overlap) ∪ 15 auto-system), after collision resolution.
- **3 app families** already in `~/skills`: `runtime/`, `agent-tools/`, `agent-globals/` (unchanged by this plan).

---

## 2. Target architecture — one repo, manifest-driven

`~/skills` becomes the **canonical skill monorepo**. Everything else is a thin consumer.

```
~/skills/
├── .claude-plugin/            # marketplace + plugin.json  (already present)
├── registry.yaml              # NEW — single manifest: every skill, family, tags, tools, stacks, version
├── skills/                    # ALL Claude Code skills, flat dirs (CC discovers flat)
│   ├── brainstorming/           family: process
│   ├── add-code/                family: scaffold     (moved from auto-system)
│   ├── python-standards/        family: domain, stacks:[python]
│   ├── iis-summarization/       family: domain, stacks:[python]
│   └── … (~70 deduped)
├── runtime/                   # Swift app prompt-skills    (unchanged)
├── agent-tools/               # TS agent-loop write/read    (unchanged)
├── agent-globals/             # TS agent-loop globals       (unchanged)
├── scripts/
│   ├── install.sh             # NEW — unified, manifest-driven installer (the "plug-in anywhere" entry)
│   ├── link-skills.sh         # existing (symlink for cursor/codex/.agents)
│   ├── sync-runtime.sh        # existing (Swift)
│   ├── sync-agent-tools.sh    # existing (TS)
│   ├── sync-agent-globals.sh  # existing (TS)
│   └── validate.sh            # existing — extended to validate registry.yaml
└── docs/
    └── multi-tool.md          # existing consumption guide (updated)
```

Skills stay **flat dirs** (not nested by category) so the Claude Code plugin marketplace keeps discovering them with zero changes. **Categorization lives in the manifest, not the directory tree.**

### `registry.yaml` — the professional backbone

One entry per skill is what makes this "professional level" and "use from everywhere when needed": consumers *query* it instead of hard-coding paths.

```yaml
registryVersion: "2.0.0"
skills:
  - id: brainstorming
    family: process            # process | scaffold | domain | review | docs
    path: skills/brainstorming
    description: "Explore intent/requirements/design before implementation."
    tags: [planning, creative]
    tools: [claude, cursor, codex, agents]   # who should install it
    stacks: []                                # [] = all; else gate e.g. [python, swift]
    version: 1.2.0
    deprecated: false
    aliases: []                               # e.g. brainstorm -> brainstorming

  - id: add-code
    family: scaffold
    path: skills/add-code
    tools: [claude, cursor]
    stacks: []
    version: 1.0.0

  - id: python-standards
    family: domain
    path: skills/python-standards
    tools: [claude, cursor, codex]
    stacks: [python]            # replaces env_setting's skills_python_grid gating
```

The installer filters by `tools` + the host's active `stacks` (read from `.auto_system/system.yaml`), then symlinks the matching skill dirs. This replaces the three hand-rolled layers in `setup_claude.py` (`per-tool / cross-tool / domain`) with one declarative pass.

---

## 3. Distribution — manifest-driven, two complementary mechanisms

Both mechanisms read the **same** `registry.yaml`. "Do the best" = keep what already works and unify the rest:

**A. Claude Code plugin marketplace (zero-copy, ad-hoc).** Already functional. Any CC project:
```
/plugin marketplace add dnsmalla/skills
/plugin install skills@dnsmalla-skills
```
Best for standalone / non-System-Controller Claude Code use. Keep it.

**B. Submodule + unified installer (pinned, offline, multi-tool).** For System Controller hosts and any repo wanting version-pinned, symlink-based skills across Claude / Cursor / Codex / .agents:
```
git submodule add https://github.com/dnsmalla/skills .system-controller/submodules/.skills
bash .system-controller/submodules/.skills/scripts/install.sh <host> \
     --tool claude --tool cursor --tool codex --stacks "$(yq '.stacks[].name' system.yaml)"
```
`install.sh` reads `registry.yaml`, filters, and creates per-skill symlinks — the same shape `setup_claude.py` produces today, but sourced from one place.

---

## 4. Migration phases (ordered, each independently shippable)

### Phase 0 — Inventory & collision resolution (no moves yet)
- Generate a deduped master list of all ~70 skills with their winning source.
- Decide canonical vs alias for each collision (review/docs/perf/refactor) per the canonical+alias rule. Record decisions in `registry.yaml` `aliases:`.
- **Acceptance:** a reviewed `registry.yaml` draft listing every skill exactly once.

### Phase 1 — Land the manifest + installer in `~/skills`
- Write `registry.yaml` for the 23 skills already present + 3 app families.
- Write `scripts/install.sh` (manifest-driven symlink installer; mirror `setup_claude.py` semantics: per-skill symlink, skip-if-exists, `--force`, stack gating).
- Extend `scripts/validate.sh` to assert every `skills/*/SKILL.md` has a registry entry and vice-versa (CI gate).
- **Acceptance:** `validate.sh` green; `install.sh` populates a throwaway test dir's `.claude/skills` correctly.

### Phase 2 — Move auto-system's scaffold skills into `~/skills`
- `git mv` the 15 `auto-system/agents/skills/*` → `~/skills/skills/`, add registry entries `family: scaffold`.
- Re-point `auto-system/core/registry.yaml` + `core/src/memory/graph.ts` `readRegistrySkills()` to read the central registry (auto-system gains `~/skills` as a submodule, or reads a published registry URL).
- Update `auto-system/scripts/env-setup.sh` to symlink from the central repo.
- Delete the now-empty `auto-system/agents/skills/`.
- **Acceptance:** `master.sh memory refresh` still lists the scaffold skills; affilite's `.cursor/skills` still resolves them.

### Phase 3 — Move env_setting's catalog + drop vendored duplication
- `git mv` the 31 unique `env_setting/agents/skills/*` (catalog minus the 14 superpowers) + `skills_python_grid/*` → `~/skills/skills/` with registry entries (`family: process|domain|review|docs`, `stacks:` for python-grid).
- **Delete** `env_setting/agents/skills_vendor/superpowers/` and the 14 superpowers copies in `agents/skills/` — they now live once in `~/skills`. (Superpowers upstream sync, if still desired, re-targets `~/skills/skills/` via `sync_superpowers.sh`.)
- Rewrite `env_setting/modules/claude_code/setup_claude.py` + `core/utils.py` to source skills from the new `.skills` submodule via the manifest, replacing the per-tool/cross-tool/domain layers with one filtered pass.
- **Acceptance:** fresh `./sc.sh init` on a clean host produces the same `.claude/skills` symlink set (now pointing at `.skills/skills/*`), validated against the current set.

### Phase 4 — Wire `.skills` into System Controller
- Add `submodules/.skills` to `system-controller/.gitmodules`.
- Update `integrations/standard/setup/post-env-settings.sh` / `run-all.sh` to call `.skills/scripts/install.sh`.
- **Acceptance:** affilite `./sc.sh init` from scratch wires every tool from `.skills`; `git status` shows only expected symlink retargets.

### Phase 5 — Cleanup, docs, release
- Update `docs/multi-tool.md` + each repo's README to point at the central repo.
- Bump `~/skills` to a tagged release (e.g. `2.0.0`); update `marketplace.json`.
- Run `validate.sh` in CI for all three repos' skill paths (now just one).
- **Acceptance:** no `agents/skills` dir remains in auto-system or env_setting; one `registry.yaml` governs all.

---

## 5. Professional-grade concerns (the "professional level" ask)

- **Versioning:** SemVer per skill in the manifest + a repo-level tag. Consumers pin a submodule SHA; marketplace users `update`.
- **Validation/CI:** extend `validate.sh` → registry/skill bidirectional consistency, frontmatter lint, alias resolution, size cap. Already runs in GitHub Actions.
- **Single discovery contract:** every consumer reads `registry.yaml`; no consumer hard-codes skill paths.
- **Canonical + alias discipline:** one canonical skill per concept; aliases declared in manifest, not duplicate dirs.
- **Stack gating via manifest** (`stacks:`) replaces the bespoke `skills_python_grid` / domain-loop logic.
- **Governance:** new skills land only in `~/skills` with a registry entry; `writing-skills` skill + CI enforce the format.

---

## 6. Risks & rollback

| Risk | Mitigation |
|---|---|
| Breaking affilite's live `.claude/.cursor/.codex/.agents` wiring | Phases 2–4 each verified by re-running `sc.sh init` on a scratch clone and diffing the symlink set before merge. |
| auto-system codegen depends on local skill paths | Phase 2 keeps `readRegistrySkills()` behavior; only the source path changes. Verify `memory refresh`/graph. |
| Submodule sprawl (a 4th nested submodule) | Acceptable: it replaces two existing skill-bearing trees. Net complexity drops. |
| Losing upstream superpowers updates | `sync_superpowers.sh` re-targets `~/skills/skills/` instead of env_setting. |
| Collision mis-resolution | Phase 0 is review-gated before any `git mv`. |

**Rollback:** each phase is a revertable PR; submodule pins make it trivial to point a host back at the pre-move SHA.

---

## 7. Definition of done

1. `~/skills/registry.yaml` lists every skill exactly once; `validate.sh` green.
2. `agents/skills/` no longer exists in auto-system or environment-settings.
3. A clean `./sc.sh init` on affilite wires all tools from `.skills/` and matches the pre-migration skill set.
4. Claude Code marketplace install still works standalone.
5. Adding a new skill = one dir + one registry line, available everywhere on next install/update.
