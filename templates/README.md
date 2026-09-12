# `templates/` — document structures

One file per template. A template supplies document **structure** (`##`
sections); a command (see `../commands/`) supplies **instructions**. A
consuming app can use either alone, or both together.

## Adding one

Create `templates/<id>.md`:

```markdown
---
name: image-analysis
description: >
  Structure for reading an image: what it shows, what is worth noting, and
  what it leaves open.
surface: visual
---

# Image Analysis

## What It Shows

## Details Worth Noting
```

Then add it to `registry.yaml`'s `templates:` list. That is the whole job —
no change is needed in any consuming app.

## `surface`

Which menu the template belongs to in an app that has more than one
generation surface. Omit it for document generation, which is the default and
what every template written before this field existed is.

| value | meaning |
|---|---|
| *(omitted)* / `doc` | Document generation — sources are meetings, notes, files |
| `visual` | Visual generation — sources are images and screenshots |

Pick by what the **sources** are, not by what the output looks like: a
template that reads a screenshot is `visual` even though it produces prose.

An unrecognised value is treated as `doc` rather than hiding the template from
every menu — a typo should not lose the file.

## Sections

`##` headings are the structure a consuming app offers the model. Keep them
short and noun-shaped ("Blockers", not "What is currently blocked?"), and
leave the bodies empty: the model fills them, and prose here reads to it as
content to preserve rather than a slot to fill.
