# Using the central skills from any tool

This repo is the single source of truth for skills. How a project consumes it
depends on the tool.

## Claude Code — use the marketplace (preferred)

Nothing is copied into the project. Add once, install, done:

```text
/plugin marketplace add dnsmalla/agent-kit
/plugin install skills@dnsmalla-skills
```

Update everywhere after pushing changes:

```text
/plugin marketplace update dnsmalla-skills
```

## Codex / Cursor / open-standard `.agents` — manifest-driven install (preferred)

These tools read skills from a per-project directory (`.codex/skills`,
`.cursor/skills`, `.agents/skills`) and don't understand Claude Code's
marketplace. Use the **manifest-driven installer** so each tool gets exactly the
skills declared for it in [`registry.yaml`](../registry.yaml), as relative
symlinks (one physical copy: this clone):

```bash
# from this repo — filter by tool and the host's active stacks
scripts/install.sh ~/Desktop/meet-notes --tool codex --tool cursor
scripts/install.sh ~/Desktop/InfiniteBrain --stacks "python,typescript"
scripts/install.sh <project> --dry-run         # preview
scripts/install.sh <project> --prune           # drop links no longer selected
```

A skill is installed for a tool when the tool is in its `tools:` **and** its
`stacks:` are satisfied (empty = always eligible) — so Claude-only review skills
and python-gated domain skills don't get pushed to every tool.

`scripts/link-skills.sh` (link *every* skill, unfiltered) remains for the simple
"point everything at one clone" case, but `install.sh` is preferred.

## Removing old local copies

If a project previously vendored real skill folders (not symlinks), delete them
after linking:

```bash
# inspect first — only remove non-symlink skill folders
find <project>/.claude/skills -maxdepth 1 -type d -not -name skills
```

Re-running `link-skills.sh` overwrites stale links with `ln -sfn` but does not
delete unrelated folders, so remove leftover copies explicitly.

## The System Controller repos (auto_sys/*)

These repos are being migrated to consume skills from **this** repo instead of
shipping their own copies inside `environment-settings`/`auto-system`. The target
wiring adds this repo as the `.skills` submodule and calls `scripts/install.sh`
during `sc.sh init`. Until that migration lands, do skill changes here and follow
[`docs/CENTRALIZATION_PLAN.md`](CENTRALIZATION_PLAN.md) — don't hand-edit the
old per-repo copies.
```
