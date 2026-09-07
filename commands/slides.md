---
name: slides
description: >
  Build, edit, or convert a slide deck as one self-contained HTML file via the
  html-slides skill — new deck, change a slide, a slide from an image, or
  .pptx in either direction.
argument-hint: "<topic | deck.html | image | deck.pptx> [instruction]"
---

# /slides

Invoke the **`html-slides`** skill with the Skill tool, then follow it. Do not
author a deck by hand and do not write CSS — the template's stylesheet is a
finished design system and is frozen.

## Routing the argument

| `$ARGUMENTS` looks like | Do this |
|---|---|
| a topic, a request, or nothing | **New deck.** Follow *Building a new deck* in the skill. |
| a path to a `.html` deck | **Edit.** Confirm the `▓▓ AUTHOR ZONE` banners are present, run `listSlides()`, edit the named entries in place. |
| a path to an image (screenshot, diagram, whiteboard photo) | Read `reference/from-image.md` first — **redraw as SVG**, do not paste the picture in. |
| a path to a `.pptx` | **Import.** Read `reference/pptx.md`: convert to a first draft, then run the *Draft → premium* pass. |
| a deck plus "to pptx" / "PowerPoint" | **Export** with `scripts/html-to-pptx.py`. Say out loud that the result is a rendering, not editable text. |

If the argument is empty, ask one question — the deck's subject and audience —
rather than guessing a topic.

## Before you report it done

1. Open the deck in a browser and run `checkFit()`. It must return `[]`.
2. **Quote the returned array** in your reply. Never claim a deck fits without
   having run it; a deck that overflows is silently squashed, not clipped.
3. Click through every slide, toggle the theme with `T`, open the sorter with
   `G`. A deck you have not looked at is not finished.
4. Name the slide numbers you changed, so the user knows where to look.

## Output path

Write the deck next to the source material the user named, or to the current
directory as `<topic-slug>.html` when there is no source. One file, every image
a `data:` URI — a deck gets emailed around.
