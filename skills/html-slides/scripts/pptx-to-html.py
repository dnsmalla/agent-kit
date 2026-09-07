#!/usr/bin/env python3
"""Turn a .pptx into a starting point for a deck built from this template.

    pptx-to-html.py deck.pptx                    # -> deck.html
    pptx-to-html.py deck.pptx -o out.html --assets out-assets
    pptx-to-html.py deck.pptx --dump             # just print what is in there
    pptx-to-html.py --setup                      # install the dependency

WHAT THIS IS, AND IS NOT

It carries the CONTENT across — titles, bullets, tables, speaker notes, and the
pictures — and writes them into the template as a SLIDES array. It does not try
to reproduce the original's layout, theme or colours, because the whole point of
the template is that the deck looks like one system rather than like whatever
the source file looked like.

Treat the output as a first draft: the titles will still be labels, the bullets
will still be bullets, and any diagram will have come across as a flat picture.
Rewriting those into claims, and redrawing the pictures as SVG, is the job the
skill describes — see reference/from-image.md.

Needs python-pptx (see --setup).
"""
import argparse, os, pathlib, re, subprocess, sys

VENV = pathlib.Path(os.path.expanduser("~/.cache/claude-html-slides/venv"))
TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "deck-template.html"


def log(msg):
    print(f"pptx-to-html: {msg}", file=sys.stderr)


def setup():
    log(f"creating {VENV}")
    VENV.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    subprocess.run([str(VENV / "bin" / "pip"), "install", "--quiet", "python-pptx"], check=True)
    log("done — re-run without --setup")
    return 0


def reexec_in_venv():
    if os.environ.get("PPTX_TO_HTML_REEXEC"):
        return
    try:
        import pptx  # noqa: F401
        return
    except ImportError:
        pass
    py = VENV / "bin" / "python"
    if py.exists():
        env = dict(os.environ, PPTX_TO_HTML_REEXEC="1")
        os.execve(str(py), [str(py), os.path.abspath(__file__)] + sys.argv[1:], env)


def js(s):
    """Escape for a JS single-quoted string inside a template literal."""
    return (str(s).replace("\\", "\\\\").replace("'", "\\'")
            .replace("`", "\\`").replace("${", "\\${")
            .replace("\r", "").replace("\n", " ").strip())


def slug(s, n=40):
    out = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return (out[:n] or "slide").strip("-")


EMU_IN = 914400


def useful_pictures(slide, slide_w, slide_h, keep_all=False):
    """Drop the decoration a generated deck is full of.

    Templates put a full-bleed background image on every slide and scatter
    12px icons around it. Inlining those produces a slide of noise, so keep
    only pictures big enough to be content, and treat the first full-bleed
    picture as the background it almost certainly is.
    """
    pics = [s for s in slide.shapes if s.__class__.__name__ == "Picture"]
    if keep_all:
        return pics, []
    slide_area = float((slide_w or 0) * (slide_h or 0)) or 1.0
    kept, dropped = [], []
    for i, pic in enumerate(pics):
        w_in = (pic.width or 0) / EMU_IN
        h_in = (pic.height or 0) / EMU_IN
        covers = ((pic.width or 0) * (pic.height or 0)) / slide_area
        if w_in < 1.0 or h_in < 1.0:
            dropped.append((pic, "icon-sized"))
        elif i == 0 and covers >= 0.92:
            dropped.append((pic, "full-bleed background"))
        else:
            kept.append(pic)
    return kept, dropped


def reading_order(shapes):
    """Sort text shapes so a two-column layout does not interleave.

    A generated deck loves side-by-side columns. Sorting purely by `top`
    zips the two columns together into nonsense; grouping by horizontal band
    first keeps each column whole.
    """
    if len(shapes) < 3:
        return sorted(shapes, key=lambda c: (int(c[0]), int(c[3])))
    lefts = sorted(int(c[3]) for c in shapes)
    gaps = [(lefts[i+1] - lefts[i], i) for i in range(len(lefts) - 1)]
    widest, at = max(gaps) if gaps else (0, 0)
    # a gap of more than an inch between left edges means real columns
    if widest > EMU_IN:
        split = (lefts[at] + lefts[at+1]) / 2
        return sorted(shapes, key=lambda c: (0 if int(c[3]) < split else 1, int(c[0])))
    return sorted(shapes, key=lambda c: (int(c[0]), int(c[3])))


def read_deck(path, keep_all_pictures=False):
    """Pull the content out, slide by slide, in reading order."""
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation(path)
    sw, sh_ = prs.slide_width, prs.slide_height
    out = []
    for idx, slide in enumerate(prs.slides, 1):
        title, blocks, pics, tables = None, [], [], []
        pics, dropped = useful_pictures(slide, sw, sh_, keep_all_pictures)
        # the title placeholder if there is one, else the topmost text shape
        try:
            if slide.shapes.title and slide.shapes.title.has_text_frame:
                title = slide.shapes.title.text_frame.text.strip() or None
        except Exception:
            pass
        candidates = []
        for sh in slide.shapes:
            if sh.__class__.__name__ == "Picture":
                continue                              # already selected above
            if getattr(sh, "has_table", False) and sh.has_table:
                tables.append(sh.table)
                continue
            if not getattr(sh, "has_text_frame", False) or not sh.has_text_frame:
                continue
            txt = sh.text_frame.text.strip()
            if not txt:
                continue
            candidates.append((sh.top if sh.top is not None else Emu(0), sh, txt,
                               sh.left if sh.left is not None else Emu(0)))
        candidates = reading_order(candidates)
        for _, _shape, txt, _left in candidates:
            if title and txt.strip() == title.strip():
                continue
            lines = [l.strip() for l in txt.splitlines() if l.strip()]
            blocks.extend(lines)
        if title is None and candidates:
            title = candidates[0][2].splitlines()[0].strip()
            if blocks and blocks[0] == title:
                blocks.pop(0)
        notes = ""
        try:
            if slide.has_notes_slide:
                notes = slide.notes_slide.notes_text_frame.text.strip()
        except Exception:
            pass
        out.append(dict(n=idx, title=title or f"Slide {idx}", blocks=blocks,
                        pics=pics, tables=tables, notes=notes, dropped=dropped))
    return prs, out


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("pptx", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--assets")
    ap.add_argument("--max-bullets", type=int, default=6)
    ap.add_argument("--all-pictures", action="store_true",
                    help="keep backgrounds and icons too (default drops them)")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()
    if a.help:
        print(__doc__); return 0
    if a.setup:
        return setup()
    if not a.pptx:
        print(__doc__); return 2
    if not os.path.isfile(a.pptx):
        log(f"no such file: {a.pptx}"); return 2

    reexec_in_venv()
    try:
        import pptx  # noqa: F401
    except ImportError:
        log("missing python-pptx — run:  pptx-to-html.py --setup"); return 1

    prs, slides = read_deck(a.pptx, a.all_pictures)
    log(f"read {len(slides)} slides from {os.path.basename(a.pptx)}")

    if a.dump:
        for s in slides:
            print(f"\n--- slide {s['n']}: {s['title']}")
            for b in s["blocks"]:
                print(f"    • {b}")
            if s["pics"]:
                print(f"    [{len(s['pics'])} picture(s) worth keeping]")
            if s.get("dropped"):
                why = {}
                for _, reason in s["dropped"]:
                    why[reason] = why.get(reason, 0) + 1
                print("    [dropped: " + ", ".join(f"{v} {k}" for k, v in why.items()) + "]")
            if s["tables"]:
                print(f"    [{len(s['tables'])} table(s)]")
        return 0

    if not TEMPLATE.exists():
        log(f"template not found at {TEMPLATE}"); return 1

    out_html = a.out or str(pathlib.Path(a.pptx).with_suffix(".html"))
    assets = pathlib.Path(a.assets or (pathlib.Path(out_html).stem + "-assets"))

    # ---- pull the pictures out, so they can be inlined or redrawn later ----
    saved, inline = [], {}
    if any(s["pics"] for s in slides):
        assets.mkdir(parents=True, exist_ok=True)
        import base64
        for s in slides:
            for j, pic in enumerate(s["pics"]):
                try:
                    img = pic.image
                except Exception:
                    continue
                name = f"{s['n']:02d}-{slug(s['title'], 24)}{'' if j == 0 else f'-{j+1}'}.{img.ext}"
                (assets / name).write_bytes(img.blob)
                saved.append(assets / name)
                mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                        "gif": "image/gif"}.get(img.ext.lower())
                if mime and len(img.blob) < 1_500_000:
                    inline.setdefault(s["n"], []).append(
                        (name, f"data:{mime};base64," + base64.b64encode(img.blob).decode()))

    # ---- emit the SLIDES array -------------------------------------------
    parts, todo = [], []
    for s in slides:
        n, title, blocks = s["n"], s["title"], s["blocks"]
        body, notes = [], []
        if n in inline:
            for name, uri in inline[n]:
                body.append(f"shot('{uri}', '{js(title)}')")
                notes.append(f"picture {name} — consider redrawing it as SVG "
                             f"(reference/from-image.md)")
        elif s["pics"]:
            notes.append(f"{len(s['pics'])} picture(s) were too large to inline; "
                         f"they are in {assets}/")
        for tb in s["tables"]:
            rows = [[c.text.strip() for c in r.cells] for r in tb.rows]
            if len(rows) > 1:
                head = ", ".join(f"'{js(c)}'" for c in rows[0])
                trs = ",\n      ".join("[" + ", ".join(f"'{js(c)}'" for c in r) + "]"
                                       for r in rows[1:7])
                body.append(f"table([{head}], [\n      {trs}\n    ])")
                if len(rows) > 7:
                    notes.append(f"table truncated to 6 rows (source had {len(rows)-1})")
        if blocks:
            keep = blocks[:a.max_bullets]
            items = ",\n      ".join(f"'{js(b)}'" for b in keep)
            body.append(f"bullets([\n      {items}\n    ])")
            if len(blocks) > a.max_bullets:
                notes.append(f"{len(blocks)-a.max_bullets} more bullets dropped — "
                             f"split this slide or use revealBlock()")
        lead = ""
        if len(blocks) == 1 and not s["pics"] and not s["tables"]:
            lead, body = js(blocks[0]), []          # a single line reads better as the lead

        cover = (n == 1)
        fields = [f"title:'{js(title)}'"]
        if cover:
            fields.insert(0, "cover:true")
            fields.insert(1, "eyebrow:'Imported deck'")
        if lead:
            fields.append(f"lead:'{lead}'")
        inner = ("\n  body: " + " +\n         ".join(body)) if body else ""
        comment = "".join(f"\n  /* TODO: {t} */" for t in notes)
        parts.append(f"/* ── slide {n} ─ */{comment}\n{{ " + ", ".join(fields) + "," + inner + " },")
        todo.extend(f"slide {n}: {t}" for t in notes)

    tpl = TEMPLATE.read_text(encoding="utf-8")
    start = tpl.index("const SLIDES = () => [")
    end = tpl.index("\n];", start) + len("\n];")
    generated = ("const SLIDES = () => [\n\n"
                 + "\n\n".join(parts)
                 + "\n\n];")
    tpl = tpl[:start] + generated + tpl[end:]

    name = pathlib.Path(a.pptx).stem
    tpl = tpl.replace("<title>REPLACE — Deck Title</title>", f"<title>{name}</title>", 1)
    tpl = tpl.replace("  label:     'Deck subtitle · shown in the title bar',",
                      f"  label:     '{js(name)}',", 1)
    pathlib.Path(out_html).write_text(tpl, encoding="utf-8")

    log(f"wrote {out_html}")
    if saved:
        log(f"{len(saved)} picture(s) in {assets}/")
    log(f"{len(todo)} thing(s) marked TODO in the file" if todo else "no TODOs")
    log("this is a first draft: titles are still labels and pictures are still "
        "pictures — read SKILL.md before presenting it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
