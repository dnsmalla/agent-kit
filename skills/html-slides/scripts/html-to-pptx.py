#!/usr/bin/env python3
"""Export a deck built from this skill's template to a .pptx file.

    html-to-pptx.py deck.html                  # -> deck.pptx
    html-to-pptx.py deck.html -o out.pptx --scale 2
    html-to-pptx.py deck.html --lang ja        # export the Japanese rendering
    html-to-pptx.py --setup                    # install the two dependencies

HOW IT WORKS, AND WHAT YOU GET

The deck prints one slide per 960x540pt page, which is exactly PowerPoint's
16:9 slide. Chrome renders that PDF, each page becomes a full-bleed image on a
slide, and the page's text is written into that slide's speaker notes.

So the .pptx is a FAITHFUL RENDERING, not an editable rebuild. Every gradient,
SVG diagram and web font survives exactly; nothing is editable as text in
PowerPoint. That is the honest trade: the deck's design cannot be expressed in
PowerPoint shapes, so reproducing it as shapes would look worse, not better.
The speaker notes keep the words searchable and copyable.

Needs Google Chrome, plus python-pptx and pymupdf (see --setup).
"""
import argparse, os, pathlib, re, shutil, subprocess, sys, tempfile, time

# Outside the skill folder on purpose: a ~60 MB venv must not end up in the
# skill package, the central kit, or anybody's git history.
VENV = pathlib.Path(os.path.expanduser("~/.cache/claude-html-slides/venv"))
CHROMES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def log(msg):
    print(f"html-to-pptx: {msg}", file=sys.stderr)


def setup():
    """Create the conversion venv and install what it needs."""
    log(f"creating {VENV}")
    VENV.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    pip = VENV / "bin" / "pip"
    subprocess.run([str(pip), "install", "--quiet", "python-pptx", "pymupdf"], check=True)
    log("done — re-run without --setup")
    return 0


def reexec_in_venv():
    """Hand over to the conversion venv when this interpreter lacks the deps.

    Comparing sys.executable against the venv python is useless — the venv's
    bin/python is a symlink that resolves to the same base binary. Use an env
    flag instead, which also guarantees we cannot loop.
    """
    if os.environ.get("HTML_TO_PPTX_REEXEC"):
        return
    try:
        import pymupdf, pptx           # noqa: F401
        return                          # this interpreter is already fine
    except ImportError:
        pass
    py = VENV / "bin" / "python"
    if py.exists():
        env = dict(os.environ, HTML_TO_PPTX_REEXEC="1")
        os.execve(str(py), [str(py), os.path.abspath(__file__)] + sys.argv[1:], env)


def find_chrome(explicit):
    if explicit:
        return explicit
    for c in CHROMES:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "chromium", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def render_pdf(html, chrome, pdf_path, wait_ms, timeout, workdir):
    """Render the deck to a one-slide-per-page PDF.

    Two things about headless Chrome on macOS that cost an afternoon:

    1. It often finishes the PDF and then never exits, so waiting on the
       process means waiting for the timeout. Wait for the FILE to appear and
       stop growing, then terminate Chrome yourself. This turns a 300s hang
       into about five seconds.
    2. Never hand it a pipe. Helper processes inherit the handle and hold it
       open, so capture_output=True deadlocks even after the PDF is written.
    3. Keep its profile beside the output, not in TMPDIR — under a sandboxed
       shell it cannot create its socket directory there and hangs.
    """
    profile = os.path.join(workdir, "chrome-profile")
    os.makedirs(profile, exist_ok=True)
    errlog = os.path.join(workdir, "chrome.log")
    cmd = [chrome, "--headless", "--disable-gpu", "--no-first-run",
           f"--user-data-dir={profile}", "--no-pdf-header-footer",
           "--disable-background-networking", "--disable-extensions",
           "--disable-sync", "--mute-audio",
           f"--virtual-time-budget={wait_ms}",
           "--run-all-compositor-stages-before-draw",
           f"--print-to-pdf={pdf_path}", pathlib.Path(html).resolve().as_uri()]

    with open(errlog, "w") as fh:
        proc = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT)
        t0, last, stable = time.time(), -1, 0
        try:
            while time.time() - t0 < timeout:
                if os.path.exists(pdf_path):
                    size = os.path.getsize(pdf_path)
                    stable = stable + 1 if size and size == last else 0
                    last = size
                    if stable >= 2:           # unchanged across ~1s — it is done
                        break
                if proc.poll() is not None:
                    break
                time.sleep(0.4)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

    if not os.path.exists(pdf_path) or not os.path.getsize(pdf_path):
        raw = pathlib.Path(errlog).read_text(errors="replace") if os.path.exists(errlog) else ""
        noise = "\n".join(l for l in raw.splitlines()
                          if not re.search(r"crashpad|DEPRECATED|Fontconfig|task_policy_set", l, re.I))
        log("Chrome produced no PDF." + (f"\n{noise[-600:]}" if noise.strip() else ""))
        log("If it complained about the profile or socket directory, the shell "
            "sandbox is blocking Chrome — re-run with the sandbox disabled.")
        return False
    return True


def force_lang(html, lang, workdir):
    """Write a copy that starts in `lang`, so the export is that rendering."""
    src = pathlib.Path(html).read_text(encoding="utf-8")
    marker = "paintLang();"
    if marker not in src:
        log(f"cannot force --lang {lang}: this file has no language runtime")
        return html
    patched = src.replace(marker, f"try{{ setLang('{lang}'); }}catch(e){{}}\n{marker}", 1)
    out = pathlib.Path(workdir) / ("lang-" + pathlib.Path(html).name)
    out.write_text(patched, encoding="utf-8")
    return str(out)


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("html", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--scale", type=float, default=2.0,
                    help="raster multiple of the 960x540pt page (default 2 = 1920x1080)")
    ap.add_argument("--lang", help="export a specific locale, e.g. ja")
    ap.add_argument("--wait", type=int, default=20000, help="ms of virtual time for the page")
    ap.add_argument("--timeout", type=int, default=300, help="seconds to allow Chrome (default 300)")
    ap.add_argument("--chrome")
    ap.add_argument("--keep-pdf", action="store_true")
    ap.add_argument("--no-notes", action="store_true", help="skip the speaker-notes text layer")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()

    if a.help:
        print(__doc__)
        return 0
    if a.setup:
        return setup()
    if not a.html:
        print(__doc__)
        return 2
    if not os.path.isfile(a.html):
        log(f"no such file: {a.html}")
        return 2

    reexec_in_venv()
    try:
        import pymupdf
        from pptx import Presentation
        from pptx.util import Inches, Emu
    except ImportError:
        log("missing python-pptx / pymupdf — run:  html-to-pptx.py --setup")
        return 1

    chrome = find_chrome(a.chrome)
    if not chrome:
        log("Google Chrome not found — pass --chrome /path/to/chrome")
        return 1

    out = a.out or str(pathlib.Path(a.html).with_suffix(".pptx"))

    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or None) as work:
        html = force_lang(a.html, a.lang, work) if a.lang else a.html
        pdf = os.path.join(work, "deck.pdf")
        log(f"rendering with {os.path.basename(chrome)} (up to {a.timeout}s)…")
        if not render_pdf(html, chrome, pdf, a.wait, a.timeout, work):
            return 1

        doc = pymupdf.open(pdf)
        if not doc.page_count:
            log("the PDF came back empty")
            return 1
        pw, ph = doc[0].rect.width, doc[0].rect.height
        log(f"{doc.page_count} slides at {pw:.0f}x{ph:.0f}pt (ratio {pw/ph:.3f})")

        prs = Presentation()
        prs.slide_width, prs.slide_height = Emu(int(pw * 12700)), Emu(int(ph * 12700))
        blank = prs.slide_layouts[6]           # 6 is the blank layout in the default template

        for i, page in enumerate(doc):
            if i and i % 20 == 0:
                log(f"  …{i}/{doc.page_count} slides")
            png = os.path.join(work, f"s{i:04d}.png")
            page.get_pixmap(matrix=pymupdf.Matrix(a.scale, a.scale)).save(png)
            slide = prs.slides.add_slide(blank)
            slide.shapes.add_picture(png, 0, 0, width=prs.slide_width, height=prs.slide_height)
            if not a.no_notes:
                text = re.sub(r"[ \t]*\n[ \t]*", "\n", page.get_text()).strip()
                # the deck tracks its small caps hard, which extracts as "L O C A L"
                text = re.sub(r"\b(?:[A-Z0-9] ){2,}[A-Z0-9]\b",
                              lambda m: m.group(0).replace(" ", ""), text)
                if text:
                    slide.notes_slide.notes_text_frame.text = text

        prs.save(out)
        if a.keep_pdf:
            shutil.copyfile(pdf, str(pathlib.Path(out).with_suffix(".pdf")))
            log(f"kept {pathlib.Path(out).with_suffix('.pdf')}")

    mb = os.path.getsize(out) / 1e6
    log(f"wrote {out} — {doc.page_count} slides, {mb:.1f} MB"
        + ("" if a.no_notes else ", text in the speaker notes"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
