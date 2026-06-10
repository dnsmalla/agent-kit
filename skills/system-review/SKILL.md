---
name: system-review
description: Review the System Controller stack (.skills kit + auto-system + system-controller) for architecture drift, capability gaps, test coverage, chain alignment, and improvement opportunities. Distinct from code-review (which examines individual changes) — this examines the whole platform.
---

# System review

Use when the user asks "review the system", "audit our setup", or anything that's about the **architecture and capabilities of the whole stack**, not a code diff. Distinct from `code-review-pro` (per-PR review) and `environment-audit` (per-machine sanity check).

The output of this skill is a **structured review with numbered limitations**, suitable as input to the `system-upgrade` skill.

## What "the system" means here

The stack rooted at the host project:

```
host-project
└── .system-controller          (system-controller repo)
    ├── README.md
    ├── sc.sh
    ├── lib/
    ├── bin/
    └── submodules/
        ├── .skills             (central skills/kit repo — AI-tool config source)
        └── .auto_system_engine (auto-system repo; nests .graph-kit)
```

Plus the rendered/installed surfaces in the host project: `.claude/`, `.codex/`, `.cursor/`, `.agents/`, `AGENT_GUIDE.md`, `CLAUDE.md`, `AGENTS.md`, `.cursorrules`.

## Methodology

Run these phases **in order**. Each phase is a discrete data-gathering step with a clear output. Don't synthesise findings from memory — read the live state.

### Phase 1 — chain alignment

For each layer (.skills, auto_system_engine, system-controller, host), capture:

- branch, HEAD sha, upstream branch, remote sha
- ahead/behind counts (`git rev-list --left-right --count <upstream>...HEAD`)
- dirty tracked changes (`git status --short --untracked-files=no`)
- whether the superproject's committed pointer matches the submodule's actual HEAD (`git ls-tree HEAD -- <sub_path>` vs `rev-parse HEAD` inside)

Output a table. Anything misaligned is at minimum a **High** finding.

### Phase 2 — capability inventory

Count and list, by reading the live tree (not memory). Paths are relative to the
`.skills` kit root (`.system-controller/submodules/.skills/`):

- Skills: `skills/` — one dir per skill with `SKILL.md`; cross-check against `registry.yaml` (every dir registered, every registry path exists)
- Registry: `registry.yaml` — families, per-skill `tools` and `stacks` declarations
- Rules per tool: `config/rules/` (Claude `.md`) and `config/rules-cursor/` (`.mdc`), incl. `_manifest.yaml`; policy twins (e.g. `orchestration_policy`) must match in substance
- Tool config: `config/tool/{claude,codex}/` — `settings.json` (permissions/hooks blocks) and `hooks/` scripts
- Stacks/templates: `config/stacks/`, `config/templates/`
- Helper scripts: `scripts/` (install/render/sync*)
- Render/runtime surfaces: `render/`, `runtime/`, `agent-globals/`, `agent-tools/`

For the host project's installed surfaces, also count:

- `.claude/skills/` (vs the `.skills` kit's expected count under the active stacks)
- `.claude/rules/` (vs the kit's rule set filtered by active stacks)

A drift between expected and installed is a **Critical** finding (means a setup didn't run after a change).

### Phase 3 — test and verification coverage

- Test suites: the `.skills` kit's per-skill `pytest` suites (e.g. `skills/*/tests/`) and the system-controller `tests/*.bats`. Capture pass/fail counts.
- `./sc.sh doctor`, `./sc.sh status`, `./sc.sh test`, `./sc.sh verify` — capture outcomes.
- Helper scripts that lack tests (e.g., `scripts/sync_superpowers.sh`).

Anything red here is **Critical** (fix before proceeding); untested helpers are **Medium**.

### Phase 4 — recent activity

`git log --oneline -20` per layer. Identify:

- New capabilities that landed without tests
- Renames or removals that other layers might still reference
- TODO / HACK / XXX markers in recent commits' files

This usually surfaces "we shipped X but never wrote a test / never updated docs / never wired Y" findings.

### Phase 5 — capability gaps

Compare what the system **claims** to do (READMEs, orchestration policy) against what it actually has installed. Common gaps to look for:

- Skills documented but missing from `skills/` (or present but unregistered in `registry.yaml`)
- Hooks listed in policy but not registered in `config/tool/claude/settings.json`
- `system.yaml` features (memory, schema versioning, design tokens) referenced in templates but with no live wiring
- Engine commands (`master.sh <cmd>`) that exist but are referenced by no skill, guide, or doc — capability shipped without AI-layer adoption

Each gap is at least **Medium**.

### Phase 6 — score and write the review

Use four severities:

| Severity | Meaning |
|---|---|
| **Critical** | Something is broken or actively misleading. Fix before any other work. |
| **High** | A real capability gap or significant friction; warrants dedicated upgrade work. |
| **Medium** | Improvement with clear value but not blocking. |
| **Low** | Nice-to-have; defer unless the user asks to clean up. |

## Required output shape

Produce a concise markdown report with these sections **in order**:

1. **Chain state table** — four rows (.skills / auto_system / system-controller / host). Each row: branch, HEAD, in sync (✓/✗), dirty count.
2. **What changed since last review** — `git log` summary across all layers since the last review commit (search for prior `feat(...): upgrade`-style commits to find the boundary).
3. **Strengths** — three to five bullets, things genuinely working well *and* relied upon (e.g., "stack-aware filter is tested with 15 cases and proven against affilite + python projects").
4. **Limitations** — numbered, with severity tag. For each: one-line description, why it matters, and a hint at what an upgrade would look like (don't design the fix in detail — that's the upgrade skill's job).
5. **Single recommendation** — one sentence: "if you only do one thing next, do X."

Keep it focused. A good review is 30–60 lines, not a wall of text. Cut findings that are duplicates of higher-severity ones.

## Anti-patterns

- **Don't grade from memory.** Open the files. Run the commands. Cite paths and counts.
- **Don't propose fixes inline.** That's the `system-upgrade` skill. Reviews list limitations; upgrades implement them.
- **Don't bundle severities.** "Critical" must be reserved for actually-broken things. If everything is Critical, nothing is.
- **Don't omit positives.** A review that says only what's wrong gives the user no signal about what's stable enough to build on top of.
- **Don't review code style.** That's `/code-review` / `code-review-pro`. This skill is about *the system* — chain integrity, capability completeness, test coverage of system-level helpers.

## Pairs with

- `system-upgrade` — the natural follow-up. Take a numbered limitation from this review and pass it to upgrade.
- `requesting-code-review` / `receiving-code-review` — for individual change review (different scope).
- `environment-audit` — for "is my machine set up correctly" checks (different scope).
