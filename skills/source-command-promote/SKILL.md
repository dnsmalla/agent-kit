---
name: "source-command-promote"
description: "Harvest a project-local skill, agent, or slash command into env_setting so other projects pull it in via submodule sync"
---

# source-command-promote

Use this skill when the user asks to run the migrated source command `promote`.

## Command Template

The user wants to **promote** a useful skill / agent / slash command from the current project into the shared `env_setting` so other projects get it on their next sync. You execute the workflow below.

## Argument shape

```
/promote <path> [--yes] [--force] [--no-push]
```

- `<path>` — file path inside the current project. Required.
- `--yes` — skip the dry-run confirm step. Off by default.
- `--force` — overwrite if a target with the same name already exists in env_setting. Off by default; abort on collision instead.
- `--no-push` — promote and commit, but don't run `scripts/propagate.sh` afterward.

If `<path>` is missing or the file does not exist, abort with a one-line error and a usage hint. Do not guess.

## Step 1 — Detect the kind

Open the file and decide what it is:

| Kind | Detection |
|---|---|
| **skill** | Path ends in `SKILL.md` (any depth). The skill's name is the parent directory name. The file must have YAML frontmatter with at least `name:` and `description:`. |
| **agent** | Single `.md` file, name = filename without extension. Must have YAML frontmatter with `name:` and `description:`. Typically lives in a `.Codex/agents/` or `.codex/agents/` style location. |
| **command** | Single `.md` file, name = filename without extension. Must have YAML frontmatter with `name:` and `description:`. Typically lives in a `.Codex/commands/` style location. |

If the path is a single `.md` file but you cannot tell whether it's an agent or a command (frontmatter could be either), ask the user once: "agent or command?" Do not guess.

If frontmatter is missing or malformed, abort. Do not silently fix.

## Step 2 — Validate genericity

Promotion only makes sense for content that's reusable across projects. Read the file and **fail loudly** if it contains any of:

- The active project's name from `.auto_system/system.yaml` (`project.name`). Read the yaml; grep the file for the literal name.
- Absolute paths beginning with `/Users/`, `/home/`, `/private/`, `C:\`, etc.
- Hardcoded URLs to project-specific hosts (e.g. anything matching the project's known domains in system.yaml).
- Hardcoded design tokens that should come from system.yaml — primary color, font name, theme color values from `theme.colors.*` in system.yaml.

For each violation, print the offending line + line number and refuse to promote. Tell the user to parameterise (e.g., replace with `${project_name}` placeholders or a generic example) and re-run. Do **not** auto-rewrite — that's a Phase-2 feature and can mask real problems.

## Step 3 — Resolve the target

Locate `env_setting` at:

```
<workspace_root>/.system-controller/submodules/.env_setting
```

If that path doesn't exist (project doesn't use System Controller), abort with a clear error.

Compute target paths by kind:

| Kind | Target |
|---|---|
| skill | `<env_setting>/agents/skills/<name>/` (shared dir read by Cursor, Codex, Codex via the `.agents/skills` standard) |
| agent | **Both** `<env_setting>/modules/Codex/agents/<name>.md` **and** `<env_setting>/modules/codex/agents/<name>.md` (per-tool parity; Cursor has no agents directory) |
| command | `<env_setting>/modules/Codex/commands/<name>.md` (Codex only — Codex/Cursor have no native slash-command discovery) |

## Step 4 — Collision check

If any target path exists and `--force` was not passed, abort and print the existing path. Suggest either renaming the source or re-running with `--force`.

If `--force` is passed, proceed and overwrite.

## Step 5 — Dry run / confirm

Unless `--yes` was passed, print a plan:

```
PROMOTE PLAN
  kind:      <skill|agent|command>
  name:      <name>
  source:    <abs path>
  target(s): <abs path(s)>
  validation: ✓ no project-name leaks / absolute paths / hardcoded tokens
  collision:  ✓ none / ✗ exists at <path>
```

Then ask: "Proceed? (yes / no)" and wait for the user's reply. Anything other than `yes` aborts cleanly with no changes.

If `--yes` was passed, skip the prompt and proceed.

## Step 6 — Place

Copy (do not move — leave the source intact for now) the file(s) to the target path(s). For skills (which are directories), copy the entire directory.

After placement:

```
cd <env_setting>
git add <relative target paths>
git status --short
```

Show the user what's staged.

Commit with a focused message:

```
git commit -m "feat(<plural-kind>): promote <name> from <source-project>"
```

Where `<plural-kind>` is `skills` / `agents` / `commands`, and `<source-project>` comes from the host project's `.auto_system/system.yaml` `project.name` (or basename of the workspace root if no system.yaml).

Include a body listing the target file(s) for traceability. Append the standard `Co-Authored-By` line if you authored the commit.

## Step 7 — Propagate (unless `--no-push`)

```
cd <env_setting>
./scripts/propagate.sh
```

The propagator pushes env_setting, then bumps the `.system-controller` submodule pointer and pushes that, then stops at the host (host bumps stay manual unless the user passes `--auto-host` themselves). If propagate fails clean-check on a layer (uncommitted WIP), surface the error verbatim — do not auto-stash.

If `--no-push` was passed, print:

```
Promoted locally. To propagate to other projects:
  cd .system-controller/submodules/.env_setting && ./scripts/propagate.sh
```

## Step 8 — Tell the user where it landed

Print, with full paths, where the promoted artifact ended up. Include the env_setting commit SHA. Mention that other projects will see it after their next `./sc.sh sync` (or after a `git submodule update --remote` for `.env_setting`).

## Failure handling — do not paper over

- If validation fails, **stop**. Don't promote a partially-cleaned file.
- If the commit fails (pre-commit hook, etc.), **stop and surface the hook output**. Do not retry with `--no-verify`.
- If `propagate.sh` fails partway, **stop and report which layer broke**. The user can resume manually after fixing.

You are an editor and a courier, not a janitor — never silently rewrite the user's content to make it pass validation.
