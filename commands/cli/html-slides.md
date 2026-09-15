---
name: html-slides
description: >
  Build, change, or extend a slide deck, presentation, talk, pitch, or design
  review as one self-contained HTML page; also converts to and from .pptx.
  Manual only — run /html-slides instead of relying on model auto-invocation.
argument-hint: "[subject, source doc, or existing deck path]"
disable-model-invocation: true
---

The brief, if the user gave one: **$ARGUMENTS**

# HTML Slides

Decks are produced by filling in a fixed template, not by writing CSS. The
stylesheet in `assets/deck-template.html` is a finished design system — a
1280×720 stage that scales to any screen, a light and a dark palette that were
each designed rather than inverted, one type scale, one spacing scale. It is
**frozen**. All the craft goes into what you put on the slides.

## Three entry points

- **New deck** — the workflow below.
- **Change an existing deck** — jump to *Editing an existing deck*.
- **PowerPoint, either direction** — read `reference/pptx.md`. Export is a
  faithful rendering with the text in the speaker notes, not an editable
  rebuild. Import is a two-stage job: convert to a first draft, then run the
  **Draft → premium** pass in that file. An imported deck is not finished until
  its titles are claims and its diagrams are SVG.
- **A slide from an image** (screenshot, diagram, mockup, whiteboard photo) —
  read `reference/from-image.md` first. The short version: **redraw it as SVG,
  do not paste the picture in**. A pasted screenshot keeps the source's colours,
  so it is a white hole in the dark theme, and it goes soft when the stage
  scales. `shot()` exists for the images that genuinely cannot be redrawn — a
  photo, a screenshot shown as evidence, a rendered artefact.

## Step 0 — get the brief

If the request already names a subject and an output path, skip this. Otherwise
open the setup form, which is the only surface with a blank text box:

> **Where the deck goes.** When the brief names a source folder and no output
> path, write the deck **into that folder**, beside the documents it was built
> from — not to the Desktop. The form derives its default output name from the
> brief text, which produces things like `include-all-files-in-deck.html`;
> replace it with a name that matches the source (`<subject>_deck.html`) and say
> so when you hand the deck over.

```bash
# Bash tool: pass timeout 660000. The default is 120000 ms and would kill the
# form at two minutes, while the user is still typing.
TEMPLATE=$(find ~/.claude/skills ~/.claude/plugins ~/.cursor/skills \
  ~/.codex/skills ~/.agents/skills ~/.gemini/skills \
  ./.claude ./.cursor ./.codex ./.agents ./.gemini -follow \
  -path '*/html-slides/assets/deck-template.html' -print0 2>/dev/null \
  | xargs -0r ls -t 2>/dev/null | head -1)
[ -f "$TEMPLATE" ] || { echo "html-slides is not installed"; exit 1; }
SKILL=$(dirname "$(dirname "$TEMPLATE")")
python3 "$SKILL/scripts/setup-wizard.py" --out "$TMPDIR/deck-config.json" --timeout 600
```

**Two things break this if you skip them**, and both have happened:

1. **`timeout: 660000` on the Bash call.** The tool's 120 s default kills the
   form while the user is filling it in, and it looks like they cancelled.
2. **Exit `5` on the first run is expected**, not a failure — the sandbox
   refuses the local port. Run the *identical* command again with the Bash
   tool's **`dangerouslyDisableSandbox: true`**. Say one line first so the
   approval prompt makes sense.
3. **Nothing opens a browser on its own.** The wizard prints
   `wizard: http://127.0.0.1:<port>/` on stderr and waits there. Quote that URL
   to the user — on a machine with no way to auto-launch a browser, it is the
   only way into the form.

**Judge the run by its exit code, never by stderr chatter.** A line beginning
`file-picker` is about the Browse dialog *inside* the form — the user opened it
and closed it again — and says nothing about the form, which is still open. Only
`FORM CANCELLED` means the user cancelled. Reading a dismissed file picker as a
cancelled form, and asking for the brief in chat on a run whose JSON was
complete, has already happened.

| Exit | Do |
|---|---|
| `0` | read the JSON at `--out` and build |
| `2` | cancelled — ask **one short line**, never a numbered list of questions |
| `3` | timed out — **reopen the form once**; do not move the questions into chat |
| `5` | expected first result — retry with `dangerouslyDisableSandbox: true` |
| other | fall back to one `AskUserQuestion` — see `reference/setup-form.md` |

Falling back to a numbered list in chat is the failure this whole step exists to
prevent. `reference/setup-form.md` has the JSON keys and the fallback table.

### The answers go into `DECK` — every one of them

The JSON is not just the brief. Copy each key onto its `DECK` field in author
zone 1; skipping this is why decks have shipped with no confidential mark and
no logo:

| JSON key | `DECK` field | Note |
|---|---|---|
| `confidential` | `confidential` | `true` shows the red corner mark |
| `logoSrc` | `logoSrc` | already a `data:` URI — paste it verbatim |
| `copyright` | `copyright` | `''` hides it |
| `org` | `label` | the title-bar text |
| `badge` | `badge` | `null` hides the chip |
| `tagline` | `tagline` | title slide only |
| `taglineAccent` | `taglineAccent` | the one accented word |

**The form ships two defaults on**: the confidential mark is checked, and the
footer logo is `assets/grid-logo.png` — the GRID wordmark, navy, which the
template's `--logo-filter` inverts for the dark theme. Both are the user's to
turn off in the form; do not re-add them if they cleared them.

`logoSrc` is absent when the user cleared the logo field — leave `logoSrc: ''`
then, and never point it at a file path: `<img src="./logo.png">` breaks the
moment the deck is emailed.

> **Step 0 hands you a brief and nothing else. No file exists yet.**
> Resolving `$TEMPLATE` here is *not* step 1 — the form creates no deck. Go to
> step 1 below and copy the template. A `source` PDF is read with PyMuPDF; see
> *Reading the source*.

## Building a new deck

1. **Copy the template** to the output path. Never author a deck from scratch.
   **This step is mandatory even when Step 0 already resolved `$SKILL`** — that
   only found the folder; the deck still has to be copied. If you are about to
   type `<!doctype html>`, a `<style>` block, or a `<div class="slide">`, stop:
   you have skipped this step and the result will have none of the stage,
   theme, sorter, language switch or `checkFit()` that make this a deck.
   It is `assets/deck-template.html` inside this skill's own folder. That folder
   moves with the install route — a plugin install puts it under
   `~/.claude/plugins/`, a personal install under `~/.claude/skills/`, a project
   or Cursor/Codex install under `<project>/.claude/skills/` (or `.cursor`,
   `.codex`, `.agents`), often as a symlink — so locate it by its own template
   rather than assuming a path:
   ```bash
   TEMPLATE=$(find ~/.claude/skills ~/.claude/plugins ~/.cursor/skills \
                   ~/.codex/skills ~/.agents/skills ~/.gemini/skills \
                   ./.claude ./.cursor ./.codex ./.agents ./.gemini -follow \
                   -path '*/html-slides/assets/deck-template.html' \
                   -print0 2>/dev/null | xargs -0r ls -t 2>/dev/null | head -1)
   [ -f "$TEMPLATE" ] || { echo "html-slides is not installed"; exit 1; }
   SKILL=$(dirname "$(dirname "$TEMPLATE")")   # scripts/ below and in reference/
   cp "$TEMPLATE" <output>.html
   ```
   `ls -t` picks the **newest** match on purpose: a plugin cache keeps every
   version it has ever fetched side by side, and an older `deck-template.html`
   paired with this version's `reference/blocks.md` fails in ways nothing
   reports. `-r` and `[ -f ]` are both load-bearing: GNU `xargs` runs `ls` even
   on empty input, so without them a miss lists the *current directory* and the
   newest unrelated file there is copied as the template. Never skip the
   guard — authoring a deck by hand because the copy failed is the one thing
   this skill forbids.
2. **Set `<title>` and `DECK`** (author zone 1) — title-bar label, badge,
   confidential mark, copyright, logo, company tagline. Empty string hides a
   piece of furniture.
3. **Write `SLIDES`** (author zone 2), composing only from the builders in
   `reference/blocks.md`. Read that file before writing the first slide.
4. **Confirm the deck is what you were asked for** before measuring anything:

   ```bash
   D=<output>.html
   grep -c 'AUTHOR ZONE' "$D"                          # 2 — came from the template
   grep -n "confidential:" "$D"                        # true when it was asked for
   grep -c "logoSrc:   'data:image" "$D"               # 1 when a logo was given
   grep -n "copyright:\|tagline:\|label:" "$D"        # not the template placeholders
   ```

   `AUTHOR ZONE` at zero means the file was hand-written and no amount of
   editing will fix it — go back to step 1, copy the template, move the content
   across. The rest are the furniture: each one silently stays off when the
   `DECK` field was never set, and `checkFit()` cannot see any of them because
   it measures the stage, not the chrome. Check them here or they ship missing.
5. **Serve it over HTTP, then run `checkFit()` in the console.** It must return
   `[]`. It reports, per slide: body overflow, a title/lead that breaks the
   header, reveal details that will make the tiles jump, and a code line that
   runs off the block — each with the exact pixel figure. On a multilingual
   deck it walks every locale, tagging each finding: `[de] slide 4 …`.

   **No GUI browser available?** `scripts/check-fit.js` serves the deck, drives
   a headless Chromium via puppeteer (`npm install` once in `scripts/`), and
   exits non-zero if anything fails:

   ```bash
   node "$SKILL/scripts/check-fit.js" <deck>.html
   node "$SKILL/scripts/check-fit.js" <deck>.html --shots 1,4,10,26   # PNGs to look at
   ```

   It prints `listSlides()`, `LANGS` and `checkFit()`, and `--shots` writes PNGs
   of those 1-based slide numbers — read them with the Read tool, since step 6
   below is not optional and `checkFit()` is blind to everything inside an SVG,
   to colour, and to overlap.

   **A `file://` URL is not good enough.** A preview pane renders a local file
   outside the project as a *static snapshot* — the script never runs, so
   `checkFit()`, `listSlides()` and the language toggle do not exist and the
   console is unreachable. Point a static server at the deck's own folder and
   open it from there. With a preview tool, add the folder to
   `.claude/launch.json` as its own configuration:

   ```json
   { "name": "deck", "runtimeExecutable": "python3",
     "runtimeArgs": ["-m", "http.server", "54355", "--directory", "<deck folder>"],
     "port": 54355 }
   ```

   Then open `http://localhost:54355/<deck>.html`. Confirm the script is alive
   before trusting anything — `listSlides().length` should equal the number of
   entries in `SLIDES`. Remove the configuration again when you are done.
6. **Look at it** — click through every slide, toggle the theme with `T`, open
   the sorter with `G`. A deck you have not opened is not finished.
7. **Check `document.title`.** The template ships `REPLACE — Deck Title`, and
   nothing fails when it survives — `checkFit()` measures the stage, not the
   `<head>`. It is what the browser tab, a bookmark and a PDF export are named,
   so a shipped placeholder is visible to everyone but you.

Three things about driving it in a preview pane, which cost people time:
the keyboard shortcuts need the document focused, so click `#next` / `#prev`
instead; slides **crossfade over 340ms**, so a screenshot taken straight after a
click catches two slides at once and looks like a broken layout — wait a second;
and the red error screen names the deck it belongs to, so check that before
believing it is yours.

## Reading the source

A deck built from a document needs that document's text first. `pdftoppm` is
usually **not** installed, so the Read tool cannot render a PDF — do not stop
there. The PowerPoint scripts' own virtualenv already carries PyMuPDF, and it
extracts text far better than the alternatives:

```bash
~/.cache/claude-html-slides/venv/bin/python3 - <<'PY'
import pymupdf
d = pymupdf.open("source.pdf")
for i, page in enumerate(d, 1):
    print(f"--- page {i} ---"); print(page.get_text())
PY
```

If that venv does not exist yet, one `python3 "$SKILL/scripts/html-to-pptx.py"
--setup` creates it. Failing both, macOS system Python usually has PyPDF2
(`/usr/bin/python3`), whose extraction is poorer but workable.

## Non-negotiables

- **Never write a deck by hand.** No `<!doctype html>`, no `<style>` block, no
  `<div class="slide">` of your own. Every deck is `assets/deck-template.html`
  copied to the output path and then filled in. A file without two
  `AUTHOR ZONE` banners did not come from this skill.
- **Never edit the `<style>` block, and never write a `style=` attribute or a
  new class in slide data.** If a block does not exist in `reference/blocks.md`,
  the slide needs a different shape, not new CSS. The one exception is the
  `--i` custom property the `timeline()` builder already sets.
- **Every slide is a fixed 1280×720 box.** Content slides get a **494px** body
  and a **124px** header; a cover or divider centres in the whole 720px stage
  instead. There is no scrolling: content that does not fit is silently
  squashed, not clipped, so it is easy to miss by eye. This is why step 4 is
  not optional.

  The header is the tighter of the two, and only these combinations fit:

  | eyebrow | title | lead | |
  |---|---|---|---|
  | yes | 1 line, **≤52 chars** | 1 line, **≤105 chars** | exactly 124px — the normal slide |
  | yes | 1 line | none | ✓ |
  | no | 2 lines, ≤105 chars | none | ✓ — drop the eyebrow to buy a long title |
  | no | 1 line | 2 lines | ✓ |
  | yes | 2 lines | anything | ✗ |

  A 53-character title or a 110-character lead wraps and breaks the slide. Write
  to the limit rather than trimming after `checkFit()` complains.

  Cover and divider slides have no fixed header — they centre in the whole
  636px content area, so a long title is fine there.
- **Deliver the deck, then say you ran `checkFit()` and quote its return
  value** — the array, not the console line. Never claim a deck fits without it.

## Writing the slides

| Do | Not |
|---|---|
| A title that makes a claim — "One answers once. The other keeps going." | A label — "Model vs agent" |
| One idea per slide; the lead is the argument in one sentence | A title plus six bullets that each need their own slide |
| `revealBlock()` when a slide has 4–6 details | A wall of label-and-prose |
| Keep every reveal detail to ~150 chars, all roughly equal | One short detail and one that runs to five lines |
| `callout()` **or** `revealBlock()` on a slide | Both — they render as near-identical boxes, one of which silently changes on click |
| A diagram when the layout *is* the argument | A diagram that restates the bullets |
| `card()` text of 1–2 sentences | Paragraphs inside a card |
| `section:true` dividers between acts | A divider before every slide |

Structure that works: opener → contents (`storyAgenda`, tiles jump to chapters)
→ divider → 2–4 content slides per act → closer. Give jump targets an
`id:` and link with `data-goto-id="…"`; the Back button then returns the
presenter to where they jumped from.

Custom SVG diagrams go in author zone 2, as `const` declarations directly above
`SLIDES` — that is the normal case for any deck with a diagram of its own, and
it keeps the slide objects readable.

## Languages

Language works like the theme: a runtime switch on the finished deck, not a
separate file per locale. One deck carries all of them, the button cycles
through them in the order you author them, and the `L` key does the same.

English is always the source and never appears in the dictionary. Add a locale
by adding a key:

```js
const I18N = {
  ja: { 'Three acts, one arc': '三幕、一つの筋', … },
  ko: { 'Three acts, one arc': '3막, 하나의 흐름', … },
  de: { 'Three acts, one arc': 'Drei Akte, ein Bogen', … },
};
```

- Keys are the **exact English string** as it appears in `SLIDES`. A miss falls
  back to English rather than breaking.
- Leave `I18N` empty for a monolingual deck and the button hides itself.
- Build a dictionary with `missingStrings('de')` in the console — it lists
  every string that locale still needs. Run it again after filling it in.
- **It scans rendered text nodes, so inline markup splits a string.** A bullet
  written as `'The average is <strong>a·(P₁+P₂)+b</strong>, so …'` is one
  dictionary key but three text nodes, and all three are reported as missing
  even when the translation is present and working. The same goes for a label
  assembled inside an SVG as `` `× 10 — ${t('…')}` ``. Confirm by switching the
  language and reading the slide; do not add keys for the fragments.
- `LANG_NAMES` sets what the button shows; an unlisted locale falls back to its
  code in capitals.
- Japanese, Korean and Chinese get their own font stacks and tighter leading
  automatically, keyed off the locale. Right-to-left scripts are **not**
  supported — the layout has no RTL mode.

**`checkFit()` checks every language**, and tags each finding with the locale:
`[de] slide 4 … overflows the 124px header by 36px`. Expect this — German runs
about 30% longer than English and Japanese runs taller. Fix it by shortening
that language's string, not by loosening the layout.

Match the language of the source material for the English source itself: a deck
built from Japanese notes should read naturally, not like a translation.

## Editing an existing deck

A change request names a slide the way the audience sees it — "slide 4", "the
pricing one". That is a *rendered* position, and dividers and covers make it
easy to miscount in the source.

1. **Confirm it is a template deck.** Look for the `▓▓ AUTHOR ZONE` banners. If
   they are absent this skill does not apply — say so rather than editing blind.
2. **Open it and run `listSlides()`.** It returns `n`, `kind`, `id` and `title`
   for every slide. That is the mapping from "slide 4" to an entry in `SLIDES`.
3. **Edit that entry in place, with Edit.** Never rewrite the file, never
   re-order or re-word slides the request did not name, and never "tidy" the
   deck along the way — the author chose that wording.
4. **Re-run `checkFit()` on a clean load.** An edit that adds two words to a
   title is exactly what breaks the 124px header.
5. **Say which slide numbers changed**, so the user can look at those.

Adding, removing and re-ordering are array operations on `SLIDES`. Two things
survive a re-order and one does not: `id:` anchors and `data-goto-id` links are
resolved by name and stay correct, but any `data-goto="<index>"` does not —
convert those to ids rather than renumbering them. Never number the `/* ── … */`
slide comments: a number goes stale the moment a slide is inserted above it, and
a stale one is worse than none because the next editor believes it.

**A change carries its dependencies.** "Never re-word what was not named" is
about the author's prose, not about things the named change invalidates: if a
card's subject changes from "Unowned" to "Duplicated", its `users` icon is now
wrong and changing it is part of the edit, not scope creep. Say what you
changed and why.

## PowerPoint

```bash
python3 "$SKILL/scripts/html-to-pptx.py" deck.html      # deck -> deck.pptx
python3 "$SKILL/scripts/pptx-to-html.py" deck.pptx      # .pptx -> a first draft
```

Both need one `--setup` first. Details, flags and the Chrome gotchas are in
`reference/pptx.md`. Two things to say out loud rather than let someone find
out later:

- **The export is a rendering.** It looks exactly like the deck and is not
  editable as text in PowerPoint. Say so when you hand the file over.
- **The import is a first draft.** Titles arrive as labels, diagrams arrive as
  flat pictures, and every lossy step is marked `/* TODO: … */` in the file.
  Finishing it is the normal job above.

## Company tagline

A house phrase — "Infrastructure + Life + Innovation" — goes on the **title
slide only**, set from `DECK`:

```js
tagline:       'Infrastructure + Life + Innovation',
taglineAccent: 'Life',      // the one part in the brand accent
```

Split the parts with `+`. It is typeset, not pasted: `--brand-ink` carries the
words and inverts to a light grey on the dark ground, `--brand-accent` carries
the named part. A PNG of the same lockup would stay dark navy and disappear.
Both tokens are in the palette blocks at the top of the stylesheet — change the
hex there if the brand's differs.

## What the template already does

Keyboard `←/→ Home End`, `T` theme, `L` language, `G` slide sorter, `Esc`/
`Backspace` back. Wall clock, progress bar, jump history, live-clone thumbnails,
per-viewer theme persistence, and a print stylesheet — print at 1280×720
landscape, margins None, background graphics on, for a PDF.

## Common mistakes

- **Six cards in a `grid(3, …)`.** Two rows of cards is 365px; three is 550px
  and will not fit. Use `cardRow()` or `revealBlock()` instead.
- **A tall SVG.** A full-width `diagram--fill` is 1168px wide and gets 494px of
  height, so author the viewBox at **`0 0 1168 490` or wider-and-shorter** — a
  square one will be scaled down to a stripe. Subtract 24px if you add a caption.
- **Reaching for a colour.** Use the token classes — `.d-box`, `.d-flow`,
  `.wire-pane` — so diagrams follow the palette into dark mode. A hard-coded
  `fill="#333"` disappears on the dark ground.
- **Deleting the language machinery** because the deck is monolingual. Leave
  `I18N.ja` empty; the toggle hides itself.
- **A backtick or `${` inside a `codeBlock()` string.** `codeBlock()` escapes
  `<` and `&`, but the slide data is one big template literal — a stray
  `` ` `` ends it and the whole script fails to parse. The deck then shows a red
  error screen saying exactly that; escape them as ``\` `` and `\${`.
- **Trusting a green `checkFit()` on a deck you changed since.** It measures the
  live DOM. Re-run it on a clean load of the final file.
- **Assuming `checkFit()` sees inside an SVG.** It cannot: an SVG always
  "fits" because it scales. Overlapping labels in a custom diagram are caught
  only by looking at it.
- **Pasting a screenshot because redrawing it looks like work.** See
  `reference/from-image.md`; `shot()` is for photos and evidence, not for
  diagrams you did not feel like redrawing.
- **An `<img src="./thing.png">`.** A deck is one file that gets emailed around.
  Every image must be a `data:` URI from `scripts/inline-image.py`; `checkFit()`
  fails the slide otherwise.
