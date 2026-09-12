# `templates/` — document structures

One file per template. A template supplies document **structure** (`##`
sections); a command (see `../commands/`) supplies **instructions**. A
consuming app can use either alone, or both together.

## Layout

Templates are split by the **surface** they belong to — which generation menu
an app lists them under:

```
templates/
├── doc/   ← Document generation — sources are meetings, notes, files
└── vis/   ← Visual generation — sources are images and screenshots
```

The folder IS the surface. There is no `surface:` frontmatter field any more:
a file's folder decides its menu, so the two can never disagree. Move a file
between `doc/` and `vis/` to move it between menus.

Pick by what the **sources** are, not by what the output looks like: a
template that reads a screenshot goes in `vis/` even though it produces prose.

A loose `.md` left directly in `templates/` still reads as `doc/`, so an older
kit or a third-party source that never adopted the split keeps working.

## Adding one

Create `templates/<doc|vis>/<id>.md`:

```markdown
---
name: image-analysis
description: >
  Structure for reading an image: what it shows, what is worth noting, and
  what it leaves open.
---

# Image Analysis

## What It Shows

## Details Worth Noting
```

Then add it to `registry.yaml`'s `templates:` list with its full path. That is
the whole job — no change is needed in any consuming app.

## Sections

`##` headings are the structure a consuming app offers the model. Keep them
short and noun-shaped ("Blockers", not "What is currently blocked?"), and
leave the bodies empty: the model fills them, and prose here reads to it as
content to preserve rather than a slot to fill.
