# Block reference

Every builder below is already defined in the template and emits classes the
frozen stylesheet owns. Compose slides from these and nothing else.

## Slide shapes

```js
{ cover:true, eyebrow, title, lead, body }            // opener / closer
{ section:true, num:'01', eyebrow, title, lead, toc:[] }  // chapter divider
{ eyebrow, title, lead, body }                        // content slide
{ id:'anchor', … }                                    // makes it a jump target
```

`body` is an HTML string. The header budget is 124px and it is tight: with an
eyebrow you get a **one-line title (≤52 chars) and a one-line lead (≤105 chars)**
and nothing more. Drop the eyebrow to afford a two-line title. See SKILL.md for
the full table.

## Layout

| Builder | Notes |
|---|---|
| `grid(n, html, mod)` | `n` = 2…5. `mod:'grid--tight'` drops the gap to 12px. |
| `split(left, right, mod)` | Two columns. `'split--wide-left'` = 1.15fr/.85fr, `'split--wide-right'` = the reverse. Each half ≈ 568px wide. |
| `col(...parts)` | Vertical stack, 14px gap. `split()` already wraps each half in one — only use `col()` for a *nested* sub-stack. |
| `group(title, html, tone)` | Titled block; tone `'ok'｜'warn'｜'accent'`. |
| `subhead(text)` | Small mono uppercase label above a block. |

## Content blocks

| Builder | Signature |
|---|---|
| `card(icon, title, text, mod)` | `mod:'card--accent'` = gradient fill, white text. |
| `cardRow(icon, title, text)` | Icon beside text — use when a grid needs 3+ rows. |
| `stat(value, label)` | Big number + caption. |
| `pill(icon, text, mod, jumpAttr)` | `mod:'pill--accent'`. Wrap several in `meta(...)` for a cover. |
| `bullets(items, tight)` | `<strong>` inside an item promotes it to primary text. |
| `checks(items)` | Tick-marked list. |
| `stack(items)` | Chip list; pass `['text', true]` to highlight one. |
| `steps(items)` | Numbered workflow, compact — fits beside a diagram. |
| `spec(pairs)` | `[label, value]` pairs for "under the hood" slides. |
| `table(head, rows, caption)` | 6 rows max. The caption renders **above** the table, not as a footnote. |
| `timeline(items)` | `[num, text]` — **exactly 5**; the rail maths assumes it. |
| `chipflow(labels)` | Horizontal numbered sequence. |
| `callout(html)` | One boxed sentence under a block. |
| `codeBlock(src)` | Dark terminal island — stays dark in both themes. Escapes `<`/`&` for you, and is deliberately **not** translated. It does **not** save you from a `` ` `` or `${` in the source: those end the surrounding template literal and break the whole deck. |
| `revealBlock(items, cols)` | `[[icon｜null, label, detailHTML], …]`, cols 3–5. |
| `agendaTiles(rows, cols)` | `[[icon, name, tag, jumpAttr], …]` |
| `storyAgenda(stages)` | `[[stageLabel, [[icon, name, jumpAttr], …]], …]`. Tuned for 3–5 tiles per stage; one tile per stage reads sparse. |
| `diagram(svg, caption, mod)` | `'diagram--bare'` drops the card; `'diagram--fill'` stretches. |
| `shot(src, alt, caption, windowTitle, mod)` | A raster image. `src` **must** be a `data:` URI. `windowTitle` adds application chrome; `mod:'shot--bleed'` drops the frame. A full-width shot is capped at 454px tall and centred, so it cannot blow the body budget. Last resort only — see `from-image.md`. |

`revealBlock` is the answer to a slide with 4–6 details: a tile grid plus a
detail strip reserved at 68px — **two lines**, so the common one-and-two-line
mix never moves the slide. Past two lines it grows and the centred body shifts
on click; `checkFit()` reports that. Two lines is about 300 characters at full
width, fewer in a `split`. Author details as `<strong>Label.</strong> the rest…`, keep them to
one line, and keep them all about the same length: the strip grows past the
reserve, and the body is centred, so an uneven set makes the tiles jump when the
presenter clicks. `checkFit()` reports both the overflow and the jitter.

Do not put a `callout()` on the same slide as a `revealBlock()`: both render as
a bordered box with the same info glyph, and the audience cannot tell which one
is interactive.

## SVG generators

- `wireframe({tabs, active, bar, panes, links})` — an app shell. `panes` are
  `{w: <fraction>, label, items?, kind?:'text'|'canvas', note?}`. `links` maps a
  tab name to a jump attribute. Natural size 700×420.
- `flowSteps(items)` — `[title, desc]` rows on a vertical rail. Tall: put it in
  a `split` half, not full width.
- `skRect / skCircle / skLine / skArrow(…, seed, cls)` — hand-drawn strokes with
  seeded jitter, so they look drawn but never change between renders. Label with
  `.sk-label` / `.sk-sub` / `.sk-tiny` (Caveat, and Yomogi for Japanese).
- `sigRule()` — handwritten underline for a signature block.

### SVG token classes

Use these instead of literal colours so diagrams follow the palette into dark mode.

```
boxes    .d-box  .d-box-accent  .d-box-solid  .d-chip  .d-region
text     .d-label  .d-sub  .d-label-on  .d-sub-on  .d-label-lg
         .d-chip-label  .d-region-label
flows    .d-flow  .d-flow-soft          (marker-end="url(#ah)" after ${svgDefs})
rules    .d-mark                        a solid line that is NOT a flow
warn     .d-box-warn  .d-label-warn  .d-flow-warn     the illegal case
mono     .d-code  .d-code-dim         source text inside a diagram
wire     .wire-chrome .wire-pane .wire-fill .wire-row .wire-tab .wire-tab-on
         .wire-label .wire-text .wire-muted .wire-tab-text .wire-tab-text-on
steps    .step-rail .step-dot .step-num .step-title .step-desc
sketch   .sk  .sk--faint  .sk--accent  .sk--soft  .sk-wash
         .sk-label  .sk-sub  .sk-tiny   + .sk-label-accent  .sk-sub-accent
```

## Measured capacity — body budget is 494px

| Block | Height |
|---|---|
| `grid(3, card ×3)` — one row | 172 |
| `grid(3, card ×6)` — two rows | 365 |
| `grid(3, card ×9)` — three rows | **550 · does not fit** |
| `grid(3, cardRow ×3)` | 105 |
| `grid(2, cardRow ×6, 'grid--tight')` | 274 |
| `grid(4, stat ×4, 'grid--tight')` | 96 |
| `bullets ×5` / `×6` | 186 / 226 |
| `steps ×6` / `×8` | 157 / 211 |
| `spec ×6` | 167 |
| `table` 6 rows / 7 rows | 348 / 401 |
| `revealBlock` (any column count) | 150 |
| `timeline ×5` | 83 |
| `split(wireframe, subhead+steps ×5)` | 341 |
| `split(flowSteps ×6, bullets ×4)` | 408 |
| full-width `diagram--fill`, viewBox 1120×430 | 448 |
| a `diagram__caption` under any diagram | +24 |
| `codeBlock`, 12 lines | ~250 |

Inline `<code>` works in any prose block — bullets, cards, table cells, callouts,
spec values — and is styled as a mono chip everywhere (bare mono inside `spec`).
The chip carries its own padding and border, so keep a comma or full stop off
its heels: write `use <code>asyncio</code>, or threads` as ``asyncio`` followed
by the comma *outside* the tag, and reword rather than butting punctuation
against it.

`checkFit()` measures height only, with two exceptions: it flags a `pre.code`
line that runs past the block, and uneven `revealBlock` details. It is blind to
everything **inside** an SVG.

Full-width SVG gets **1168×494** — author the viewBox at that ratio. A `split`
half gets ≈568px wide (≈626 for the wide side of `split--wide-left`).

## Icons

`icon.<name>`, 24px stroke, inherits `currentColor`:

```
monitor globe phone server db search mail chat box git plug mic doc chart
shield lock bolt clock cycle layers users building puzzle info check send branch
```

Add one with `I('<path d="…"/>')` — same 24-box, stroke-only, no fills.

## PowerPoint

`scripts/html-to-pptx.py` exports the deck as a faithful .pptx rendering with
the text in the speaker notes; `scripts/pptx-to-html.py` turns a .pptx into a
first draft in this template. Both need one `--setup`. See
[`pptx.md`](pptx.md).

## Console helpers

- `checkFit()` → `[]` when every slide fits: the 494px body, the 124px header,
  the 720px stage on covers and dividers, reveal jitter, over-wide code lines,
  and images that are not `data:` URIs. On a multilingual deck it walks every
  locale and tags each finding, `[de] slide 4 …`, then restores the language
  and slide you were on.
- `listSlides()` → `[{n, kind, id, title}]`, the map from a rendered slide
  number to its entry in `SLIDES`. Run it before editing a deck.
- `gotoSlide(n)` → jumps to slide `n` and returns its title. **1-based**, to
  agree with `listSlides()` and the footer. (`show(n)` is the internal 0-based
  one — do not use it from the console.)
- `missingStrings('ja')` → strings that locale has no entry for. With no
  argument it uses the first non-English locale. It walks **rendered text
  nodes**, so a string containing `<strong>` or `<b>` is reported as several
  fragments even when its single dictionary key is present and working —
  verify by switching language, not by adding keys for the fragments.
- `LANGS` → the locales this deck ships, English first.

## Images

Redraw them as SVG; `shot()` is for photos, evidence screenshots, and rendered
artefacts only. The full procedure and a worked redraw are in
[`from-image.md`](from-image.md). To embed one that really is a raster:

```bash
python3 "$SKILL/scripts/inline-image.py" pic.png --width 1200 --out uri.txt
```

`$SKILL` is this skill's own folder. Resolve it with the snippet in
`SKILL.md` → *Building a new deck*, step 1 — never assume
`~/.claude/skills/html-slides`, which does not exist on a plugin install.
