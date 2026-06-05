# Consumer Integration Plan — apps that embed skills from `dnsmalla/skills`

> Status: COMPLETE (Phases 1–5 shipped; Phase 6 deferred by ADR) · Date: 2026-06-05

## Progress (2026-06-05)

- ✅ **Phase 1 — discovery fix.** `$SKILLS_REPO → ~/skills → ~/Desktop/skills → clone`
  in InfiniteBrain + llm-ide(meet-notes) sync scripts + central usage docs. Verified:
  both syncs now resolve `~/skills`, zero drift. (central `main`; consumers on branch
  `fix/skills-discovery-path`.)
- ✅ **Phase 2 — unified front-door.** Central `scripts/sync.sh <family> <target>` wraps
  the three sync scripts. llm-ide's script already syncs globals + supports `SKILLS_REF`
  (it was the stale `~/llm-ide` clone that lagged, not origin).
- ✅ **Phase 3 — version pinning.** Central tagged `v2.0.0`. Both consumers write a
  `.skills-lock` (full synced central SHA) and honor `SKILLS_REF` for reproducible builds.
- ✅ **Phase 4 — drift-guard CI.** `.github/workflows/skills-drift.yml` in both consumers:
  re-sync from central@`.skills-lock` and fail on any diff in the bundled/synced copies
  (app-local files + handlers excluded). Verified locally: lock `ec329db`, checks pass.
- ✅ **Phase 5 — manifest authoritative.** `validate.sh` reverse-check extended to all four
  families (skills/runtime/agent-tools/agent-globals): any on-disk member without a
  `registry.yaml` entry fails validation. The sync scripts mirror the dirs and `validate.sh`
  guarantees dir==manifest, so the manifest is the single contract (no redundant
  manifest-parsing added to the sync scripts — that would be ceremony).
- ⛔ **Phase 6 — package distribution: DEFERRED (YAGNI).** Decision below.
- 🔀 Consumer changes are on `fix/skills-discovery-path` branches (PRs pending), per the
  push-to-feature-branch convention; not merged to the apps' `main`.

### ADR: defer SPM/npm package distribution (2026-06-05)

**Decision:** keep the sync + `.skills-lock` + drift-CI model; do **not** convert the app
families to published SPM/npm packages now.

**Why:** that model already delivers Phase 6's goals — reproducible (lock-pinned to a central
SHA), drift-proof (CI re-syncs and diffs), version-pinned (`v2.0.0` tag + `SKILLS_REF`), and
one-command easy. The package route would add cost without new capability today:
- **npm:** a public `npm publish` is external-credentialed and irreversible; git-install is
  functionally what the sync already does. Either way it forces rewriting llm-ide's loader to
  read from `node_modules` — a production-app change needing a build to verify.
- **SPM:** the repo is polyglot; InfiniteBrain already bundles `runtime/` as its own SPM
  resources via sync (cleaner than an extra external dependency). Conversion needs a repo
  restructure + an app-loader rewrite.

**Revisit when:** a *third* consumer of a family appears, or a consumer must pull skills
without a git checkout (e.g. a sandboxed CI with no network-git but a package mirror). Then:
publish `agent-tools`+`agent-globals` as `@dnsmalla/agent-skills` (npm) and ship `runtime/` as
a Swift resource package, and switch the two app loaders to read from the dependency.

> Goal: make every repo that *embeds* skills (Swift apps, TS agent-loop apps) consume the
> central repo in a professional, reproducible, drift-proof, easy-to-adopt way — and define
> the contract any *new* system follows to plug in.

## 1. Two consumption modes (by necessity, not accident)

The central repo serves **two structurally different audiences**. Don't conflate them.

| Mode | Families | Consumers | Mechanism | Why |
|---|---|---|---|---|
| **A. Agent skills** | `skills/` (74) | Claude Code / Cursor / Codex / `.agents` / System Controller hosts | plugin marketplace + `install.sh` (symlinks) | Tools discover skills from a dir; symlinks = zero-copy, no drift. |
| **B. App-embedded** | `runtime/` (Swift prompt-skills) · `agent-tools/` + `agent-globals/` (TS tool defs) | InfiniteBrain, llm-ide/meet-notes | `sync-*.sh` → **committed copies** in the consumer | The app *bundles* these (SPM `.copy` resources, TS extension dir). Symlinks don't survive app packaging/publish, so copies are correct. |

Mode A was centralized in [CENTRALIZATION_PLAN.md](CENTRALIZATION_PLAN.md). **This plan hardens Mode B.**

## 2. Current state (reviewed 2026-06-05)

| Repo | Family | State |
|---|---|---|
| **InfiniteBrain** (Swift, `InfiniteBrain.git`) | `runtime/` 13 | ✅ Connected via `bin/sync-skills.sh` → central `sync-runtime.sh`. Committed copies, **byte-identical** to central (MD5-verified). Bundled via `Package.swift` `.copy("Resources/skills")`. |
| **llm-ide** + **meet-notes** (TS, `llm-ide.git`, two clones) | `agent-tools/` 4 + `agent-globals/` 3 | ✅ Connected via `npm run sync:skills`. Loader `skill-loader.mjs` parses frontmatter + `<<<TOOL_CALL>>>` fence; handlers stay app-local. ⚠️ **drift** (below). |
| **GraphKit** (Swift, `graph-kit.git`) | — none — | ✅ Correct: pure code/text→graph engine, **no skills**. Consumed by both apps via SPM `from:` (1.0.0 / 1.2.0). InfiniteBrain layers `runtime/` skills *on top* of GraphKit output. **No change.** |
| **python_graph** | `runtime/` 13 (snapshot) | Generated InfiniteBrain *vault* (output), hard-copies skills into `.infinitebrain/skills/`. Not a repo. Snapshot-by-design. |

## 3. Problems to fix (concrete, verified)

1. **Discovery path bug.** Every consumer's `sync-skills.sh` defaults to `~/Desktop/skills` — **which does not exist** (the canonical clone is `~/skills`). So they silently skip the local repo and `git clone --depth 1` a throwaway copy from GitHub. Local edits in `~/skills` are never seen; an extra clone is made each time. The central scripts' usage docs also say `~/Desktop/skills`.
2. **Consumer script drift.** `meet-notes` syncs both agent-tools **and** agent-globals; `llm-ide`'s `sync-skills.sh` syncs **only** agent-tools (missing globals). Same repo, two behaviours.
3. **Content drift.** `llm-ide`'s `ask-internal.md` was hand-edited ("Meet Notes" vs "LLM IDE" branding) → diverges from central. No guard catches this.
4. **No version pinning.** `sync-*.sh` always pulls central `main` (unpinned). App builds aren't reproducible w.r.t. skills — yet the *same apps* pin GraphKit by SPM version. Inconsistent rigor.
5. **No drift CI.** Committed copies can silently diverge from central; nothing fails the build.
6. **Manifest not used by Mode B.** `registry.yaml` already lists `runtime`/`agentTools`/`agentGlobals`, but the sync scripts mirror directories instead of reading the manifest, so the manifest isn't the contract for app families.

## 4. Plan

### Phase 1 — Fix discovery (one-line-impact, do first)
- Central `scripts/` + every consumer `sync-skills.sh`: resolve central as `$SKILLS_REPO` → **`~/skills`** → `~/Desktop/skills` (back-comat) → cached GitHub clone. Update README/usage strings (`~/Desktop/skills` → `~/skills`).
- **Acceptance:** running each consumer's sync with no env uses the local `~/skills`, no throwaway clone.

### Phase 2 — One front-door, consistent per-repo convention
- Add a single dispatcher in central: `scripts/sync.sh <runtime|agent-tools|agent-globals> <target> [--ref <tag>]` wrapping the three existing scripts (keep them). 
- Standardize every consumer on an identical `bin/sync-skills.sh` (Swift) / `npm run sync:skills` (TS) that calls the dispatcher. Unify llm-ide's script to match meet-notes (add the globals sync).
- **Acceptance:** llm-ide and meet-notes sync identically; one documented command per repo type.

### Phase 3 — Version pinning (reproducible app builds)
- Tag central releases (semver; already at 2.0.0). Sync writes a `.skills-lock` (synced tag + commit SHA) next to the bundled skills; `--ref vX.Y.Z` syncs a pinned tag.
- Consumers commit `.skills-lock`; upgrading skills is an explicit lockfile bump (mirrors SPM/npm). 
- **Acceptance:** a checkout + `sync --ref $(cat .skills-lock)` reproduces the exact bundled skills.

### Phase 4 — Drift-guard CI in each consumer
- Each consumer CI step: sync into a temp dir, `diff` against the committed copies, **fail on drift** (forces "sync + commit"). Catch hand-edits like the `ask-internal.md` branding.
- For legitimate per-consumer overrides (e.g. "Meet Notes" branding), formalize an **override layer** the sync preserves — exactly as `sync-agent-globals.sh` already preserves app-local `prompt.md` via the `.synced-agent-globals` manifest. Branding lives in an override file, not a hand-edit of a managed def.
- **Acceptance:** CI red if committed copies ≠ central@locked-ref (minus declared overrides).

### Phase 5 — Manifest as the contract for Mode B
- Make `sync-*.sh` read `registry.yaml`'s `runtime`/`agentTools`/`agentGlobals` sections (already present) as the authoritative list; `validate.sh` already guards manifest↔disk. One source of truth for *which* defs an app gets.
- **Acceptance:** adding a runtime/agent skill = one dir + one registry line; consumers pick it up on next sync.

### Phase 6 — (stretch) package-native distribution = "easy in any system"
The most idiomatic "plug in anywhere" for new systems, beyond sync-copies:
- **Swift:** ship `runtime/` as an SPM **resource package** (tagged), consumed like GraphKit (`.package(url: …skills…, from: "x.y.z")`) — no committed copies, SPM-pinned, `Bundle.module` access.
- **TS:** publish `agent-tools/` + `agent-globals/` as an npm package (e.g. `@dnsmalla/agent-skills`); the loader reads defs from `node_modules`, version-pinned in `package.json`.
- Tradeoff: a monorepo publishing sub-packages needs per-family `Package.swift` / `package.json` (subtree tags or split-publish). Bigger lift; adopt if/when a 3rd consumer of a family appears.
- **Acceptance:** a new app adds one dependency line (no scripts) to get version-pinned skills.

### GraphKit / python_graph
- **GraphKit:** no change — it's the engine, correctly skill-free, SPM-pinned. (If a text→graph step ever needs an LLM prompt, that prompt is a `runtime/` skill in central, invoked by the *app*, not embedded in GraphKit.)
- **python_graph vaults:** snapshot skills by design (reproducibility of a processed vault). Document that vaults pin the skill version they were built with; no live sync.

## 5. The contract for any NEW system (the "easy to use elsewhere" answer)

> Need **agent skills** (Claude Code/Cursor/Codex/.agents)? → marketplace (`/plugin install skills@dnsmalla-skills`) or `scripts/install.sh <proj> --tool … --stacks …`. Zero copies.
>
> Need **app-embedded prompt-skills or tool defs**? → depend on the central repo, run `scripts/sync.sh <family> <target> --ref vX.Y.Z`, commit the copies + `.skills-lock`, add the drift-guard CI step. (Or, Phase 6, add the SPM/npm package dependency.)
>
> Authoring is always in `dnsmalla/skills`. Consumers never hand-edit managed copies — they sync, or use a declared override layer.

## 6. Definition of done
1. No consumer references the nonexistent `~/Desktop/skills`; all resolve `~/skills`/`$SKILLS_REPO`/pinned clone.
2. llm-ide and meet-notes sync identically; the `ask-internal` branding is an override, not a drift.
3. Every consumer pins a skills version (`.skills-lock`) and has a drift-guard CI step.
4. `registry.yaml` is the single list for all four families; `validate.sh` guards it.
5. A new system can adopt skills by following §5 with no bespoke wiring.
