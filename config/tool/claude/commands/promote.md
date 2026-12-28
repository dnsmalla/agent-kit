---
name: promote
description: Harvest a project-local skill, agent, or slash command into the central .skills kit so other projects pull it in via submodule sync
---

The user wants to **promote** a useful skill / agent / slash command from the current project into the central `.skills` kit so other projects get it on their next sync. You execute the workflow below.

## Argument shape

```
/promote <path> [--yes] [--force] [--no-push]
```

- `<path>` — file path inside the current project. Required.
- `--yes` — skip the dry-run confirm step. Off by default.
- `--force` — overwrite if a target with the same name already exists in the `.skills` kit. Off by default; abort on collision instead.
- `--no-push` — promote and commit in the kit, but don't push / bump the chain afterward.

If `<path>` is missing or the file does not exist, abort with a one-line error and a usage hint. Do not guess.

## Step 1 — Detect the kind

Open the file and decide what it is:

| Kind | Detection |
|---|---|
| **skill** | Path ends in `SKILL.md` (any depth). The skill's name is the parent directory name. The file must have YAML frontmatter with at least `name:` and `description:`. |
| **agent** | Single `.md` file, name = filename without extension. Must have YAML frontmatter with `name:` and `description:`. Typically lives in a `.claude/agents/` style location. A Codex `.toml` agent is not promoted directly: write it as a Claude agent first. |
| **command** | Single `.md` file, name = filename without extension. Must have YAML frontmatter with `name:` and `description:`. Typically lives in a `.claude/commands/` style location. |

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

Locate the `.skills` kit at:

```
<workspace_root>/.system-controller/submodules/.skills
```

If that path doesn't exist (project doesn't use System Controller), abort with a clear error.

Compute target paths by kind:

| Kind | Target |
|---|---|
| skill | `<.skills>/skills/<name>/` (the canonical skill source; the render step links it into each tool's skills dir) |
| agent | `<.skills>/config/tool/claude/agents/<name>.md`, the one source. Then run `scripts/gen-codex-agents.sh` in the kit, which writes `config/tool/codex/agents/<name>.toml` (Cursor has no agents directory). `scripts/validate.sh` must pass: it checks the agent contract in that folder's README |
| command | `<.skills>/config/tool/claude/commands/<name>.md` (Claude Code only — Codex/Cursor have no native slash-command discovery) |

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

After placement, work inside the kit submodule on a branch (it is checked out detached at its pinned sha):

```
cd <.skills>
git checkout -b promote/<name>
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

There is no `propagate.sh` — propagation is a manual pointer bump up the chain:

```
cd <.skills>
git push -u origin promote/<name>      # open a PR; merge to main
```

After the kit PR merges to `.skills` `main`, bump the consuming pointers upward:

1. In `.system-controller`: re-pin `submodules/.skills` to the new sha, commit, push.
2. In the host: re-pin `.system-controller` to the new sha, commit (on a branch).

Surface any clean-check failure verbatim — do not auto-stash WIP.

If `--no-push` was passed, print:

```
Promoted locally on branch promote/<name> in the .skills kit. To propagate to other projects:
  cd .system-controller/submodules/.skills && git push -u origin promote/<name>   # then merge + bump pointers
```

## Step 8 — Tell the user where it landed

Print, with full paths, where the promoted artifact ended up. Include the `.skills` commit SHA and branch. Mention that other projects will see it after the kit branch merges to `main` and their `.skills` pointer is bumped (then `./sc.sh sync`, or `git submodule update --remote` for `.skills`).

## Failure handling — do not paper over

- If validation fails, **stop**. Don't promote a partially-cleaned file.
- If the commit fails (pre-commit hook, etc.), **stop and surface the hook output**. Do not retry with `--no-verify`.
- If a push or pointer bump fails partway, **stop and report which layer broke**. The user can resume manually after fixing.

You are an editor and a courier, not a janitor — never silently rewrite the user's content to make it pass validation.
