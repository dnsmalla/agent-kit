# `commands/` — reusable instructions

One file per command. A command supplies **instructions** ("summarise these
sources, most important point first"); a template (see `../templates/`)
supplies document **structure**. A consuming app can use either alone, or both
together.

## Layout

Commands are split by surface exactly as `templates/` is:

```
commands/
├── doc/   ← Document generation — sources are meetings, notes, files
└── vis/   ← Visual generation — sources are images and screenshots
```

The folder IS the surface — there is no `surface:` frontmatter field. See
`../templates/README.md` for the full rule, including why a loose `.md` at the
family root still reads as `doc/`.

## Adding one

Create `commands/<doc|vis>/<id>.md`:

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
