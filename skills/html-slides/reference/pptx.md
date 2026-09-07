# PowerPoint, both directions

`$SKILL` is this skill's own folder. Resolve it with the snippet in
`SKILL.md` → *Building a new deck*, step 1 — never assume
`~/.claude/skills/html-slides`, which does not exist on a plugin install.
A `.pptx` job is an entry point of its own, so resolve it here before the
first command below.

Two scripts in `scripts/`. Both need a one-time `--setup`, which builds a venv
at `~/.cache/claude-html-slides/venv` — deliberately outside the skill folder so
a 60 MB virtualenv never lands in the skill package or anybody's git history.

```bash
python3 "$SKILL/scripts/html-to-pptx.py" --setup     # python-pptx + pymupdf
python3 "$SKILL/scripts/pptx-to-html.py" --setup     # python-pptx
```

## Export — deck → .pptx

```bash
python3 "$SKILL/scripts/html-to-pptx.py" deck.html            # -> deck.pptx
python3 "$SKILL/scripts/html-to-pptx.py" deck.html --lang ja  # the Japanese rendering
python3 "$SKILL/scripts/html-to-pptx.py" deck.html --scale 3 --keep-pdf
```

The deck's print stylesheet already lays out one slide per **960×540pt** page,
which is exactly PowerPoint's 16:9 slide. Chrome renders that PDF, each page
becomes a full-bleed image, and the page's text goes into that slide's speaker
notes. A 53-slide deck takes about ten seconds.

**What you get is a faithful rendering, not an editable rebuild.** Every
gradient, SVG diagram and webfont survives exactly; nothing is editable as text
in PowerPoint. That is the deliberate trade — the design cannot be expressed in
PowerPoint shapes, so rebuilding it as shapes would look worse, not better. The
speaker notes keep the words searchable and copyable. Say this plainly when you
hand someone the file; do not let them discover it in front of an audience.

If they need to *edit* in PowerPoint, they do not want this export — they want
a deck authored in PowerPoint from the start.

| Flag | |
|---|---|
| `--scale N` | raster multiple of 960×540pt. Default 2 → 1920×1080. 3 for print. |
| `--lang ja` | export a specific locale instead of the default |
| `--no-notes` | skip the speaker-notes text layer |
| `--keep-pdf` | also keep the intermediate PDF, which is often what people wanted |
| `--timeout N` | seconds to allow Chrome (default 300) |

### Three things about headless Chrome, all learned the hard way

- **It writes the PDF and then does not exit.** Waiting on the process means
  waiting for your timeout. The script waits for the *file* to appear and stop
  growing, then terminates Chrome — 300s becomes 5s.
- **Never give it a pipe.** Helper processes inherit the handle and hold it
  open, so `capture_output=True` deadlocks after the PDF is already written.
- **Its profile must not live in `TMPDIR`.** Under a sandboxed shell it cannot
  create its socket directory there and hangs rather than failing. The script
  puts the profile beside the output. If Chrome still fails, re-run with the
  shell sandbox disabled.

## Import — .pptx → deck

```bash
python3 "$SKILL/scripts/pptx-to-html.py" deck.pptx --dump      # see what is in there first
python3 "$SKILL/scripts/pptx-to-html.py" deck.pptx -o out.html --assets out-assets
```

It carries the **content** across and writes it into the template as a `SLIDES`
array: titles, bullets, tables, speaker notes, and the pictures — saved to the
assets folder and inlined as `data:` URIs.

It does **not** reproduce the source's layout, theme or colours. That is the
point: the template exists so a deck reads as one system rather than as whatever
the source file happened to look like.

It also throws away what a generated deck is padded with. Templates put a
full-bleed background image on every slide and scatter icon-sized decorations
around it; inlining those gives you a slide of noise. Pictures under an inch, and
the first full-bleed picture on a slide, are dropped — `--dump` says how many and
`--all-pictures` keeps them. Text shapes are read column by column rather than
purely top-down, because a side-by-side layout otherwise zips the two columns
together into nonsense.

| Source | Becomes |
|---|---|
| Slide 1 | a `cover:true` slide |
| Title + bullets | `title` + `bullets([…])`, capped at `--max-bullets` (6) |
| Title + one line | `title` + `lead` — one line reads better as a lead |
| Table | `table(head, rows)`, first 6 rows |
| Picture | `shot(data:…)` **plus a TODO to redraw it** |
| Speaker notes | reported, not placed |

**The output is a first draft, not a deck.** Titles will still be labels,
bullets will still be bullets, and diagrams will have arrived as flat pictures.
Every lossy step is marked with a `/* TODO: … */` in the file. Finishing it is
the ordinary job this skill describes: turn labels into claims, redraw the
pictures as SVG (`from-image.md`), and run `checkFit()`.

Charts, SmartArt, animations, transitions and speaker-view timings do not come
across at all. `--dump` first if you want to know what you are losing.

## Draft → premium

The import is stage one. The deck is not finished until it has been through the
upgrade pass, and the order matters — fixing the words first tells you which
slides need to change shape.

1. **`--dump` before you convert.** It lists what will be dropped. If something
   load-bearing is about to go, that is the moment to notice.
2. **Import, then read every `/* TODO: … */`.** Each one marks a lossy step.
3. **Titles: label → claim.** "The Challenge: Tool Fragmentation" is a label.
   "Half the day is not engineering" is a claim. Every imported title will be a
   label, because PowerPoint decks are written that way.
4. **Leads: one line, and an argument.** The imported lead is usually the
   source's first bullet. Replace it with the sentence the slide is actually
   making, at 105 characters or fewer.
5. **Un-bullet.** A bulleted list is almost never the right block here:
   - three things with a name and a sentence → `grid(3, card(…))`
   - five ordered steps → `timeline()` — it takes exactly five
   - a sequence → `chipflow()`; a pipeline → `steps()`
   - label-and-value pairs → `spec()`
   - four-plus details you want on one slide → `revealBlock()`
   - two columns of contrast → `split(group(…), group(…))`
6. **Redraw the pictures.** Diagrams arrive as flat rasters that will not follow
   the palette into dark mode. `from-image.md` has the routing table and a
   worked redraw. Simplify to the argument the slide is making, and say so.
7. **Split and merge.** A source slide holding two columns is usually two ideas;
   a slide holding one line is usually not a slide.
8. **`checkFit()` until it returns `[]`**, then look at every slide in both
   themes. Rewriting the words changes the geometry.
