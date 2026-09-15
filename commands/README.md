# `commands/` — reusable instructions

One file per command. A command supplies **instructions** ("summarise these
sources, most important point first"); a template (see `../templates/`)
supplies document **structure**. A consuming app can use either alone, or both
together.

## Layout

Commands are split by surface exactly as `templates/` is, plus one folder that
is not a surface at all:

```
commands/
├── doc/   ← Document generation — sources are meetings, notes, files
├── vis/   ← Visual generation — sources are images and screenshots
└── cli/   ← A slash command for an agent CLI — NOT a generation menu entry
```

The folder IS the surface — there is no `surface:` frontmatter field. See
`../templates/README.md` for the full rule, including why a loose `.md` at the
family root still reads as `doc/`.

`cli/` holds the other kind of command this family carries: a slash command
an agent CLI runs (`/html-slides`), which can invoke a skill, take `$ARGUMENTS`,
and declare `argument-hint`. A generation menu has none of those — it hands
the body to a model as a fixed instruction — so a CLI command listed there
offers the user something it cannot do. A consuming app reads `doc/` and
`vis/` and ignores every other folder, which is what keeps these apart.

Installer hosts get a `cli/` command through a relative symlink under
`config/tool/claude/commands/`; the marketplace serves this directory
directly. Link it, never copy it — see `../CONTRIBUTING.md`.

## Adding one

Create `commands/<doc|vis|cli>/<id>.md`:

```markdown
---
name: describe-image
description: >
  Describe what an image shows, concretely and in reading order.
---

# Describe Image

Describe what the selected image shows, in the order a reader would notice it.
Name concrete elements rather than summarising the impression.
```

Then add it to `registry.yaml`'s `commands:` list with its full path. Nothing
in a consuming app needs to change.

The body below the `# Title` is the instruction, sent as written. The
frontmatter `description` is what a user sees when choosing — it describes the
command, it is not sent.
