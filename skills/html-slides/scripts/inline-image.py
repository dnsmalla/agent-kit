#!/usr/bin/env python3
"""Turn a local image into a data: URI for embedding in a deck.

A deck is one self-contained file that gets emailed around, so an <img src>
pointing at a path on your disk is a broken image for everyone else. This
downscales to slide resolution first: a 4000px phone photo pasted in at full
size adds megabytes for no visible gain.

    inline-image.py photo.jpg                  # 1400px wide, JPEG q80
    inline-image.py shot.png --width 1200
    inline-image.py logo.png --png             # keep PNG (transparency, flat art)
    inline-image.py x.png --out uri.txt        # write to a file, not stdout

Keeping the picture beside the deck as well as inside it:

    inline-image.py team.jpg --assets mydeck-assets --name 03-team

writes the processed image to mydeck-assets/03-team.jpg AND prints its data:
URI. The deck stays one self-contained file; the folder is what you edit from
next time. Add --keep-original to copy the untouched source next to it.

Resizes with Pillow when it is importable, otherwise sips, otherwise embeds the
file as-is and says so. Transparency always forces PNG.
"""
import argparse, base64, io, os, pathlib, shutil, subprocess, sys, tempfile


def log(msg):
    print(f"inline-image: {msg}", file=sys.stderr)


def with_pillow(src, width, want_png, quality):
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(src)
    png = want_png or im.mode in ("RGBA", "LA", "P")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if png:
        im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB").save(buf, "PNG", optimize=True)
        return buf.getvalue(), "image/png", im.size
    im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue(), "image/jpeg", im.size


def with_sips(src, width, want_png, quality):
    """sips writes through the system temp dir, so it fails under a sandbox."""
    if not shutil.which("sips"):
        return None
    try:
        probe = subprocess.run(["sips", "-g", "hasAlpha", "-g", "pixelWidth", src],
                               capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    png = want_png or "hasAlpha: yes" in probe
    src_w = next((int(l.split()[-1]) for l in probe.splitlines() if "pixelWidth" in l), 0)
    fmt, mime = ("png", "image/png") if png else ("jpeg", "image/jpeg")
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or ".") as tmp:
            out = os.path.join(tmp, "out." + fmt)
            cmd = ["sips", "-s", "format", fmt, "-s", "formatOptions", str(quality)]
            if src_w > width:
                cmd += ["--resampleWidth", str(width)]
            subprocess.run(cmd + [src, "--out", out], capture_output=True, check=True)
            return pathlib.Path(out).read_bytes(), mime, None
    except (subprocess.CalledProcessError, OSError):
        return None


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("image", nargs="?")
    ap.add_argument("--width", type=int, default=1400)
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--assets", help="directory to also save the processed image into")
    ap.add_argument("--name", help="basename for the saved file (extension is added)")
    ap.add_argument("--keep-original", action="store_true",
                    help="also copy the untouched source next to it")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()
    if a.help or not a.image:
        print(__doc__)
        return 0 if a.help else 2
    src = a.image
    if not os.path.isfile(src):
        log(f"no such file: {src}")
        return 2

    result = with_pillow(src, a.width, a.png, a.quality) or with_sips(src, a.width, a.png, a.quality)
    if result is None:
        ext = pathlib.Path(src).suffix.lower().lstrip(".")
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                "gif": "image/gif", "webp": "image/webp", "svg": "image/svg+xml"}.get(ext)
        if not mime:
            log(f"cannot resize and do not know the type of .{ext} — convert it first")
            return 1
        data, size = pathlib.Path(src).read_bytes(), None
        log("NOT RESIZED — no Pillow and sips unavailable; embedding the original")
    else:
        data, mime, size = result

    # keep a copy beside the deck: the HTML is self-contained, but the next
    # edit needs the picture as a file, not as 40 KB of base64 on one line
    saved = None
    if a.assets:
        ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif",
               "image/webp": ".webp", "image/svg+xml": ".svg"}.get(mime, ".bin")
        stem = a.name or pathlib.Path(src).stem
        d = pathlib.Path(a.assets)
        d.mkdir(parents=True, exist_ok=True)
        saved = d / (stem + ext)
        saved.write_bytes(data)
        if a.keep_original:
            orig = d / (stem + "-original" + pathlib.Path(src).suffix.lower())
            if orig.resolve() != pathlib.Path(src).resolve():
                shutil.copyfile(src, orig)

    uri = f"data:{mime};base64," + base64.b64encode(data).decode()
    if a.out:
        pathlib.Path(a.out).write_text(uri)
    else:
        sys.stdout.write(uri + "\n")

    kb = len(uri) // 1024
    dims = f"{size[0]}x{size[1]}px " if size else ""
    log(f"{dims}{mime.split('/')[1]}, {len(data)//1024} KB raw -> {kb} KB as base64"
        + (f", uri in {a.out}" if a.out else ""))
    if saved:
        log(f"saved {saved} — reference it in the slide as /* asset: {saved} */")
    if kb > 1200:
        log("WARNING large for one slide — try --width 1000, or --quality 65")
    return 0


if __name__ == "__main__":
    sys.exit(main())
