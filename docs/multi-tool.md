# Using the central skills from any tool

This repo is the single source of truth for skills. How a project consumes it
depends on the tool.

## Claude Code — use the marketplace (preferred)

Nothing is copied into the project. Add once, install, done:

```text
/plugin marketplace add dnsmalla/skills
/plugin install skills@dnsmalla-skills
```

Update everywhere after pushing changes:

```text
/plugin marketplace update dnsmalla-skills
```

## Codex / Cursor / open-standard `.agents` — symlink from one clone

These tools read skills from a per-project directory (`.codex/skills`,
`.cursor/skills`, `.agents/skills`) and don't understand Claude Code's
marketplace. Point them at this central clone with **relative symlinks** so
there's still exactly one physical copy:

```bash
# from this repo
scripts/link-skills.sh ~/Desktop/InfiniteBrain          # all tools
scripts/link-skills.sh ~/Desktop/meet-notes codex cursor # specific tools
```

Each `<tool>/skills/<name>` becomes a symlink into `skills/<name>` here. Because
they're symlinks, the project can never drift from the source — it *is* the
source. To update, just `git pull` this repo.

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

Repos managed by the System Controller already receive skills via the
`environment-settings` submodule's installer (relative symlinks). Migrating
those to this central repo is a separate, staged change — do it through the
System Controller's setup, not by hand, so the fan-out stays consistent.
```
