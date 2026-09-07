# Building a slide from an image

First, work out which of two things is being asked, because they have opposite
answers:

| The request | What it means |
|---|---|
| "here is our architecture diagram, make a slide about it" | **source material** — redraw it |
| "here is a photo of the whiteboard, turn it into a slide" | **source material** — redraw it |
| "put this photo on slide 3" · "use this image for the cover" · "add this screenshot after the pricing slide" | **an asset to show** — place that image |
| "this chart, but on brand" | source material — redraw it |
| "show the actual error screen" | an asset to show — place it |

**The tell is a destination for a particular picture** — "on slide 3", "for the
cover", "after the pricing slide", "use this one". That is a request to place
that image, and a redrawing instead is not what was asked.

It is *not* a tell when the sentence is about how long the deck is or how it is
organised. "One slide per image", "a slide for each of these", "cover both
diagrams" describe structure, and each of those slides still gets whatever the
routing table says its image deserves. When both readings survive, the
description of the image decides: "a diagram from our design doc" is source
material; "the actual error screen" is an asset.

Everything below is the first case — source material.

## Source material: redraw it

Someone hands you a screenshot, a photo of a whiteboard, a diagram from a PDF,
a mockup. **Redraw it as SVG. Do not paste it in.**

A pasted screenshot is a rectangle of somebody else's design dropped into
yours. It keeps the source's colours, so on the dark theme it is a white hole
in the slide; it goes soft when the stage scales past 1×; its text is not
selectable, searchable or translatable; and it carries every irrelevant detail
of the original — a browser toolbar, a cursor, a colleague's name in a tab.

A redrawn diagram uses the deck's tokens, so it follows the palette into dark
mode, stays sharp at any scale, and shows only what the slide is arguing.

## Procedure

1. **Look at the image.** Read it with the Read tool — it renders visually.
2. **Say what it is** (the routing table below) and **what the slide is arguing
   with it**. A diagram that carries every box of the original but none of the
   point is a worse slide than no diagram.
3. **Redraw** on the matching route.
4. **Compare.** Screenshot the rendered slide, put it beside the source, and
   check nothing load-bearing was dropped or invented. Then check dark mode.

## Routing table

| What the image is | Redraw it as |
|---|---|
| App UI, screen, mockup, wireframe | `wireframe({tabs, active, bar, panes})` — the pane layout, not the pixels |
| Boxes and arrows: architecture, data flow, pipeline | inline SVG with `.d-box` / `.d-box-accent` / `.d-box-solid` + `.d-flow` |
| Whiteboard photo, napkin sketch, hand drawing | the sketch helpers — `skRect` `skCircle` `skArrow` + `.sk-label` |
| Numbered process, swimlane, ordered steps | `flowSteps()`, `steps()`, or `chipflow()` |
| Table, spreadsheet region | `table()` |
| Chart, graph, plot | redraw as SVG with the tokens — never screenshot a chart |
| Org chart, tree, hierarchy | inline SVG with `.d-chip` + `.d-flow-soft` |
| Layers, stack, tiers | stacked `.d-box` rects, one per tier |
| **A photo of people, hardware, a place** | `shot()` — cannot be redrawn |
| **A screenshot shown *as evidence*** ("this is the actual error") | `shot()` — the point is that it is real |
| **A rendered output** the deck is about (a generated image, a design comp) | `shot()` — it *is* the artefact |

The last three are the only cases for `shot()`. "It would take a while to
redraw" is not one of them.

## Worked example — a box-and-arrow diagram

Source: three clients on the left, one server in the middle, three backends on
the right, arrows both ways, a caption over the server.

```js
/* Redrawn from a diagram image — structure and labels kept, the source's
   own colours dropped so it follows the deck palette into dark mode. */
const dgSystem = () => {
  const L = [['Chrome Ext',''],['macOS App',''],['iPhone','']];
  const R = [['Claude CLI','model'],['SQLite','WAL + FTS5'],['GitHub · GitLab','dispatch']];
  const BW = 208, BH = 84, YS = [26, 172, 318];
  const LX = 6, RX = 954, CX = 466, CW = 236, CY = 148, CH = 132;
  const box = (x,y,cls,a,b) =>
    `<rect class="${cls}" x="${x}" y="${y}" width="${BW}" height="${BH}" rx="9"/>` +
    `<text class="d-label" x="${x+BW/2}" y="${b?y+BH/2-2:y+BH/2+5}" text-anchor="middle">${t(a)}</text>` +
    (b?`<text class="d-sub" x="${x+BW/2}" y="${y+BH/2+16}" text-anchor="middle">${t(b)}</text>`:'');
  return `<svg viewBox="0 0 1168 428" role="img" aria-label="Three clients reach one local server, which reaches the model, the database and the trackers">
    ${svgDefs}
    ${L.map(([a,b],i)=>box(LX, YS[i], 'd-box', a, b)).join('')}
    ${R.map(([a,b],i)=>box(RX, YS[i], 'd-box-accent', a, b)).join('')}
    <rect class="d-box-solid" x="${CX}" y="${CY}" width="${CW}" height="${CH}" rx="11"/>
    <text class="d-label-lg" x="${CX+CW/2}" y="${CY+58}" text-anchor="middle">${t('Node Server')}</text>
    <text class="d-sub-on"   x="${CX+CW/2}" y="${CY+82}" text-anchor="middle">127.0.0.1:3456</text>
    ${YS.map(y=>`<path class="d-flow" d="M${LX+BW} ${y+BH/2} C ${LX+BW+90} ${y+BH/2} ${CX-90} ${CY+CH/2} ${CX} ${CY+CH/2}" marker-end="url(#ah)"/>`).join('')}
    ${YS.map(y=>`<path class="d-flow" d="M${CX+CW} ${CY+CH/2} C ${CX+CW+90} ${CY+CH/2} ${RX-90} ${y+BH/2} ${RX} ${y+BH/2}" marker-end="url(#ah)"/>`).join('')}
    <text class="d-region-label" x="${CX+CW/2}" y="${CY-18}" text-anchor="middle">ALL TRAFFIC IS LOCAL</text>
  </svg>`;
};
```

Used as `diagram(dgSystem(), '', 'diagram--bare diagram--fill')`.

What makes it work, and what to copy:

- **Named constants for the grid.** `BW/BH/YS/LX/RX/CX` — a diagram written with
  literal coordinates everywhere cannot be nudged without breaking alignment.
- **Rows come from an array.** Adding a fourth client is one line, and the
  arrows follow automatically.
- **Emphasis carries meaning.** `d-box-solid` for the one thing everything goes
  through, `d-box-accent` for what it reaches, plain `d-box` for the callers.
  Three weights, not seven colours.
- **`${svgDefs}` once, before any arrow**, or `marker-end="url(#ah)"` draws no
  arrowhead.
- **Every label through `t()`**, so a bilingual deck translates the diagram too.
  Leave literals like `127.0.0.1:3456` outside it.
- **A real `aria-label`** saying what the diagram shows, not "diagram".

## Sizing a diagram

| Slot | viewBox to author |
|---|---|
| Full width, `diagram--fill` | `0 0 1168 <=490` — 428 leaves room to breathe |
| Half of a `split` | `0 0 568 <=490` |
| Wide half of `split--wide-left` | `0 0 626 <=490` |

Text inside an SVG does not scale with the deck's type scale — it scales with
the viewBox. At a 1168-wide viewBox the tokens are already sized to match the
slide (`.d-label` 13px, `.d-sub` 11px). **Halve the viewBox width and the text
renders twice as large.** For a `split` half, keep the viewBox around 568 wide
and the tokens still look right.

## Sizing a sketch

The sketch lettering does not scale with the viewBox the way the `.d-*` tokens
do — `.sk-label` is 30px, `.sk-sub` 22px, `.sk-tiny` 18px, absolute. At a
1168-wide full-width viewBox those are correct; author the drawing around them:

| | Full width, 1168 viewBox |
|---|---|
| viewBox | `0 0 1168 <=490` |
| a labelled box | about 300 x 150, `.sk-label` centred |
| gap between boxes | 120–150, enough for `skArrow` to bow |
| a circle | r 40–120 — `skCircle` scales its own smoothness with radius |
| `.sk-label` line | roughly 16 characters per 300px of box |

`.sk-label-accent` and `.sk-sub-accent` colour the lettering that belongs to an
accent stroke — the one call-out on the drawing, not every label.

## Fidelity rules

- **Keep** the structure, the relationships, the labels, the direction of every
  arrow, and anything numeric.
- **Drop** the source's colours, fonts, shadows, screenshot chrome, watermarks,
  and any decoration that carries no information.
- **Never invent.** If a label in the photo is unreadable, say so and ask —
  do not guess a plausible word onto a slide someone will present.
- **Simplify deliberately, and say you did.** Twelve boxes where the argument
  needs five is the image's problem, not the slide's; tell the user what you
  left out.
- **The deck has one accent.** A source using red *and* blue to mean two
  different things cannot keep both. Carry the more important distinction on
  the accent and the other on weight, dashes, or `.d-box-warn` — and say in one
  line that you flattened it, so nobody assumes the colour was meaningless.

## Placing an actual image

For the second column of that first table — the user named a slide, or the
picture is the point — the image goes in as itself.

**Two places at once.** The `data:` URI goes inside the HTML so the deck stays
one self-contained file that survives being emailed; a copy of the same image
goes in a folder beside the deck, because the next edit needs a file, not 40 KB
of base64 on one line.

`$SKILL` is this skill's own folder. Resolve it with the snippet in
`SKILL.md` → *Building a new deck*, step 1 — never assume
`~/.claude/skills/html-slides`, which does not exist on a plugin install.

```bash
python3 "$SKILL/scripts/inline-image.py" photo.jpg \
  --width 1200 --assets mydeck-assets --name 03-team --out uri.txt
```

That writes `mydeck-assets/03-team.jpg` and puts the URI in `uri.txt`.

**The convention**, for a deck at `mydeck.html`:

```
mydeck.html
mydeck-assets/
  01-cover-office.jpg        NN = the slide it appears on, then a slug
  03-team.jpg
  07-library-pane.png
```

Use the folder the user names if they name one; otherwise `<deck>-assets/`
beside the deck. Renumber nothing when slides move — the number records where
it first went, and the comment below is the real link.

**Leave the trail in the slide**, so a later edit can find the file without
decoding base64:

```js
{ eyebrow:'The team', title:'Who built it',
  /* asset: mydeck-assets/03-team.jpg */
  body: shot('data:image/jpeg;base64,…', 'The team outside the office') },
```

Add `--keep-original` when the source is worth keeping at full resolution; it
saves `03-team-original.png` alongside.

**Never `<img src="./photo.jpg">`.** A relative path is a broken image for
everyone you send the deck to, and `checkFit()` fails any slide whose image is
not a `data:` URI.

```js
shot(uri, 'Alt text describing the picture')                       // framed
shot(uri, 'The Library pane', '', 'LLM-IDE — Library')             // + window chrome
shot(uri, 'Render output', 'Frame 240, 12 s in')                   // + caption
shot(uri, 'Logo lockup', '', '', 'shot--bleed')                     // no frame
```

Keep the frame on a screenshot: on the dark theme a bare light image has no
edge and reads as a hole punched in the slide. Two `shot()` blocks side by side
in a `grid(2, …)` is usually the most a slide can carry.
