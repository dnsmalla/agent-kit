# `commands/` — reusable instructions

One file per command. A command supplies **instructions** ("summarise these
sources, most important point first"); a template (see `../templates/`)
supplies document **structure**. A consuming app can use either alone, or both
together.

## Adding one

Create `commands/<id>.md`:

```markdown
---
name: describe-image
description: >
  Describe what an image shows, concretely and in reading order.
surface: visual
---

# Describe Image

Describe what the selected image shows, in the order a reader would notice it.
Name concrete elements rather than summarising the impression.
```

Then add it to `registry.yaml`'s `commands:` list. Nothing in a consuming app
needs to change.

The body below the `# Title` is the instruction, sent as written. The
frontmatter `description` is what a user sees when choosing — it describes the
command, it is not sent.

## `surface`

Identical to `templates/`: omit for document generation, `visual` for image
sources. See `../templates/README.md` for the full rule.
