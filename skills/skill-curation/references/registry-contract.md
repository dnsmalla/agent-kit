# Registry contract

## Fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique slug; normally the directory name |
| `family` | yes | `process`, `domain`, `review`, `scaffold` (also command/agent/tool-config for config entries) |
| `path` | yes | Repo-relative path to the directory (skills) or file (agents) |
| `tools` | yes | Consumers that receive it via `install.sh`: `claude`, `cursor`, `codex`, `agents`, `gemini`. `[]` = none |
| `stacks` | yes | `[]` = always; otherwise a stack gate such as `python` or `swift` |
| `version` | yes | Semver; bump when behaviour changes |

Other sections in `registry.yaml`: `runtime`, `agentTools`, `agentGlobals`, `agents`, `commands`, `templates`, `config`. They are separate install routes — do not put a `SKILL.md` skill under one of them.

## Commands

| Command | Checks |
|---|---|
| `bash scripts/validate.sh` | Frontmatter (`name`, `description`), registry↔disk match, no orphaned entries, agent/command manifests |
| `bash scripts/test-install.sh` | Tool filter, stack gate, no dangling links, prune, relative symlinks, excludes, user-dir safety |
| `bash scripts/gen-catalog.sh` | Rewrites `CATALOG.md` from the registry and descriptions |
| `bash scripts/install.sh <host> --tool <t> --stacks <s>` | Real install into a host; add `--dry-run` to list selection |
| `make test` | `validate.sh` + `tests/app_forge_contract.sh` + `tests/sync_agent_tools.sh` + `tests/visual_verify.sh` + `tests/dead_code.sh` |

`install.sh` links each skill directory as a relative symlink, so one physical copy is shared and a moved parent path still resolves.

## Frontmatter

```yaml
---
name: kebab-case-name
description: Use when <trigger conditions>; <symptoms and situations>. Do not summarise the workflow.
---
```

- `name` and `description` are required; keep the whole frontmatter under 1024 characters.
- The description is the discovery surface. Start with "Use when"; include symptoms, error text, and synonyms the model would search for.
- Do **not** describe the procedure in the description; the model may follow the description instead of reading the body.
- Extra fields (`user-invocable`, `allowed-tools`, `argument-hint`) are tolerated by the kit but are not part of the core contract; check the consumer before relying on them.

## Folder anatomy

```text
skills/<id>/
  SKILL.md            # required
  references/*.md     # heavy detail, loaded on demand
  scripts/*           # deterministic checks; executable, dependency-light
  agents/*.md         # only if the consumer installs per-skill agents
```

Only add a file the agent will actually use. A `scripts/` helper that duplicates a test suite is noise.

## Consumers

| Consumer | Path |
|---|---|
| Claude Code | `.claude/skills/<id>` |
| Cursor | `.cursor/skills/<id>` |
| Codex | `.codex/skills/<id>` |
| `.agents` standard | `.agents/skills/<id>` |
| Gemini | `.gemini/skills/<id>` |

Links are relative. Windows checkouts without symlink support are the known limitation; the kit does not copy files into consumers.

## LLM-IDE specifics

- The kit lives at `.skills` (git submodule of `dnsmalla/agent-kit`).
- Do not edit the consumer copies under `.claude/skills`, `.cursor/skills`, `.codex/skills`, `.agents/skills`, `.gemini/skills`, or the app's `extension/llm_agent/{global,internal/skills}` mirrors.
- Author here, run the kit gates, then in the LLM-IDE repo:
  ```bash
  git -C .skills add -A && git -C .skills commit -m "feat(skills): ..."
  bash scripts/install-skills.sh
  ```
  Bump the submodule pointer only after the kit commit exists; ask before pushing `main`.
- The app's agent-loop tool definitions are a different sync: `cd extension && npm run sync:skills` (definitions mirror the kit; handlers stay local).
- The chat `/` menu lists the kit's `skills/` + `runtime/` families; the Loop references skills as `skills/<id>`. Renaming an id breaks both unless every reference is updated.
