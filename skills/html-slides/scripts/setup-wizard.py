#!/usr/bin/env python3
"""Browser setup wizard for the html-slides skill.

Opens a real browser window on 127.0.0.1, waits for the user to fill in the
deck settings, writes them as JSON, and exits. The caller (Claude) reads the
JSON and proceeds with generation.

    python3 setup-wizard.py --out /tmp/deck-config.json [--timeout 300]

Stale wizards from earlier runs are killed on every start, and their browser
tabs closed; `--kill` does only that and exits.

Exit codes:
    0  form submitted   -> JSON written to --out, path echoed on stdout
    2  user cancelled   -> {"skipped": true} written to --out
    3  timed out        -> nothing written
    4  chooser fault    -> reason on stderr\n    5  sandboxed        -> no port; re-run with the sandbox disabled
"""

import argparse
import base64
import json
import os
import signal
import socket
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

RESULT: dict = {}
DONE = threading.Event()

FORM = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Deck setup</title>
<style>
:root{
  --bg:#f4f5f7; --card:#fff; --fg:#16181d; --fg2:#5b6270; --line:#dfe2e8;
  --accent:#3b5bdb; --accent-ink:#fff; --field:#fff;
}
@media (prefers-color-scheme:dark){:root{
  --bg:#0f1115; --card:#181b22; --fg:#e8eaf0; --fg2:#9aa2b1; --line:#2a2f3a;
  --accent:#6b8afd; --accent-ink:#0f1115; --field:#11141a;
}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:var(--bg);color:var(--fg);
  font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  display:flex;align-items:flex-start;justify-content:center;padding:34px 20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;
  width:100%;max-width:600px;padding:32px 34px;box-shadow:0 10px 40px rgba(0,0,0,.10)}
h1{margin:0 0 4px;font-size:21px;letter-spacing:-.01em}
.sub{color:var(--fg2);margin:0 0 26px;font-size:13px}
label{display:block;font-weight:550;margin-bottom:5px;font-size:13px}
input[type=text],input[type=number],textarea,select{width:100%;padding:9px 11px;
  border:1px solid var(--line);border-radius:8px;background:var(--field);
  color:var(--fg);font:inherit}
textarea{min-height:132px;resize:vertical;line-height:1.6}
input:focus,textarea:focus,select:focus{outline:0;border-color:var(--accent);
  box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 22%,transparent)}
.row{display:flex;gap:8px}
.row input{flex:1;min-width:0}
.two{display:flex;gap:14px}
.two>div{flex:1}
.field{margin-bottom:18px}
.hint{color:var(--fg2);font-size:12px;margin-top:4px}
.browse{padding:9px 14px;border:1px solid var(--line);border-radius:8px;
  background:transparent;color:var(--fg);font:inherit;cursor:pointer;white-space:nowrap}
.browse:hover{border-color:var(--accent);color:var(--accent)}
details{margin:4px 0 6px;border-top:1px solid var(--line);padding-top:16px}
summary{cursor:pointer;font-size:11px;font-weight:700;letter-spacing:.08em;
  text-transform:uppercase;color:var(--accent);margin-bottom:14px}
.check{display:flex;align-items:center;gap:9px;margin-top:14px}
.check input{width:auto;cursor:pointer}
.check label{margin:0;font-weight:400;cursor:pointer}
.actions{display:flex;gap:10px;margin-top:24px;padding-top:20px;border-top:1px solid var(--line)}
button.go{flex:1;padding:12px;border:0;border-radius:9px;background:var(--accent);
  color:var(--accent-ink);font:inherit;font-weight:650;cursor:pointer;font-size:14px}
button.go:hover{filter:brightness(1.08)}
button.skip{padding:12px 20px;border:1px solid var(--line);border-radius:9px;
  background:transparent;color:var(--fg2);font:inherit;cursor:pointer}
.req{color:var(--accent)}
.err{color:#e03131;font-size:12px;margin-top:6px;display:none}
.err.on{display:block}
#done{display:none;text-align:center;padding:44px 0}
#done h2{margin:0 0 8px;font-size:19px}
#done p{color:var(--fg2);margin:0}
</style></head><body>
<div class="card">
 <form id="f">
  <h1>Create HTML slides</h1>
  <p class="sub">Fill this in and generation starts in Claude Code.</p>

  <div class="field">
   <label for="brief">What should the deck explain? <span class="req">*</span></label>
   <textarea id="brief" autofocus placeholder="What it is about, who it is for, and what the audience should conclude."></textarea>
   <div class="err" id="e-brief">Describe the deck before starting.</div>
  </div>

  <div class="field">
   <label for="source">Source file or folder <span class="hint" style="display:inline">&mdash; optional</span></label>
   <div class="row">
    <input type="text" id="source" placeholder="a PDF, document, or a folder of them">
    <button type="button" class="browse" data-pick="input" data-target="source">Browse&hellip;</button>
   </div>
   <div class="hint">Read in full and used as material for the brief above.</div>
  </div>

  <div class="two">
   <div class="field">
    <label for="slides">Roughly how many slides?</label>
    <input type="number" id="slides" value="12" min="3" max="60" step="1">
   </div>
   <div class="field">
    <label for="lang">Language</label>
    <select id="lang">
     <option value="en">English</option>
     <option value="ja">日本語</option>
     <option value="en,ja">Both</option>
    </select>
   </div>
  </div>

  <div class="field">
   <label for="output">Save the deck to</label>
   <div class="row">
    <input type="text" id="output" placeholder="auto &mdash; Desktop">
    <button type="button" class="browse" data-pick="folder" data-target="output">Folder&hellip;</button>
   </div>
  </div>

  <details>
   <summary>Branding</summary>
   <div class="two">
    <div class="field">
     <label for="org">Organisation</label>
     <input type="text" id="org" value="GRID">
    </div>
    <div class="field">
     <label for="badge">Badge</label>
     <input type="text" id="badge" placeholder="Execution Report">
    </div>
   </div>
   <div class="two">
    <div class="field">
     <label for="tagline">Tagline</label>
     <input type="text" id="tagline" value="Power + Efficiency + Optimization">
    </div>
    <div class="field">
     <label for="accent">Accent word</label>
     <input type="text" id="accent" value="Efficiency">
    </div>
   </div>
   <div class="field">
    <label for="logo">Footer logo <span class="hint" style="display:inline">&mdash; GRID by default; clear it for none</span></label>
    <div class="row">
     <input type="text" id="logo" value="__DEFAULT_LOGO__" placeholder="shown bottom-right on every slide">
     <button type="button" class="browse" data-pick="file" data-target="logo">Browse&hellip;</button>
    </div>
   </div>
   <div class="field">
    <label for="copyright">Copyright</label>
    <input type="text" id="copyright" value="&copy; 2026 GRID">
   </div>
   <div class="check">
    <input type="checkbox" id="confidential" checked>
    <label for="confidential">Mark CONFIDENTIAL (red, top right)</label>
   </div>
  </details>

  <div class="actions">
   <button type="submit" class="go">Start generating</button>
   <button type="button" class="skip" id="skip">Cancel</button>
  </div>
 </form>

 <div id="done"><h2>Sent to Claude Code &check;</h2><p>Returning you to Claude&hellip;</p></div>
</div>
<script>
const $ = id => document.getElementById(id);
const DESKTOP = __DESKTOP__;

function stem(){
  const s = $('source').value.trim();
  if(s) return s.replace(/\/$/,'').split('/').pop().replace(/\.[^.]+$/, '') || 'deck';
  const w = $('brief').value.trim().toLowerCase().replace(/[^a-z0-9\s-]/g,'')
              .split(/\s+/).filter(Boolean).slice(0,4).join('-');
  return w || 'deck';
}
// Only an output the user typed themselves is protected; an auto-filled one is
// recomputed, so picking a source after writing the brief renames the deck.
let outputTouched = false;
$('output').addEventListener('input', () => { outputTouched = true; });

function suggest(){
  if(outputTouched && $('output').value.trim()) return;
  $('output').value = DESKTOP + '/' + stem() + '-deck.html';
}
$('source').addEventListener('blur', suggest);
$('source').addEventListener('change', suggest);
$('brief').addEventListener('blur', suggest);

document.querySelectorAll('.browse').forEach(b => b.addEventListener('click', async () => {
  const old = b.textContent; b.textContent = '...'; b.disabled = true;
  try{
    const r = await fetch('/pick?kind=' + b.dataset.pick);
    const j = await r.json();
    if(j.path){
      const t = $(b.dataset.target);
      if(b.dataset.target === 'output'){
        outputTouched = true;
        t.value = j.path.replace(/\/$/,'') + '/' + stem() + '-deck.html';
      } else {
        t.value = j.path;
        suggest();
      }
    }
  }catch(e){}
  b.textContent = old; b.disabled = false;
}));

function send(payload){
  fetch('/submit', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify(payload)}).then(() => {
      $('f').style.display = 'none'; $('done').style.display = 'block';
      // Only script-opened windows may close themselves; the server closes the
      // tab as a fallback and hands focus back to whatever was in front.
      setTimeout(() => { try { window.close(); } catch (e) {} }, 400);
    });
}

$('f').addEventListener('submit', e => {
  e.preventDefault();
  const brief = $('brief').value.trim();
  if(!brief){ $('e-brief').classList.add('on'); $('brief').focus(); return; }
  $('e-brief').classList.remove('on');
  suggest();
  send({
    brief: brief,
    source: $('source').value.trim(),
    slides: parseInt($('slides').value, 10) || 12,
    language: $('lang').value,
    output: $('output').value.trim(),
    org: $('org').value.trim(),
    badge: $('badge').value.trim(),
    tagline: $('tagline').value.trim(),
    taglineAccent: $('accent').value.trim(),
    logo: $('logo').value.trim(),
    copyright: $('copyright').value.trim(),
    confidential: $('confidential').checked
  });
});

$('skip').addEventListener('click', () => send({skipped:true}));
</script></body></html>
"""


DONE_PAGE = b"<!doctype html><meta charset=utf-8><title>ok</title><p>Done. You can close this tab."


# AppleScript's `choose file` / `choose folder` are each fixed to one kind, so the
# input picker uses NSOpenPanel through JavaScript-for-Automation instead — one
# dialog that accepts either. Cancel is thrown as -128 so the caller's cancel
# detection is shared with the AppleScript path.
OPEN_PANEL_JXA = r"""
ObjC.import('Cocoa');
var app = $.NSApplication.sharedApplication;
app.setActivationPolicy(1);               // accessory: may show windows, no Dock icon
app.activateIgnoringOtherApps(true);
var panel = $.NSOpenPanel.openPanel;
panel.canChooseFiles = true;
panel.canChooseDirectories = true;
panel.allowsMultipleSelection = false;
panel.canCreateDirectories = false;
panel.message = 'Select the source for the slides — a file or a folder';
panel.prompt = 'Use this';
panel.directoryURL = $.NSURL.fileURLWithPath(
  $.NSHomeDirectory().stringByAppendingPathComponent('Desktop'));
// runModal comes back as a bridged NSInteger, not a JS number: `=== 1` is false
// even on OK, so coerce before comparing.
var result = Number(panel.runModal);
if (result !== 1) { throw new Error('User canceled. (-128)'); }
panel.URLs.objectAtIndex(0).path.js;
"""


def native_pick(kind: str) -> str:
    """macOS native chooser. Returns '' when cancelled or unsupported.

    kind: "input" (file OR folder, one dialog) · "file" · "folder".
    """
    if sys.platform != "darwin":
        return ""
    if kind in ("input", "any"):
        return _run_osascript(["osascript", "-l", "JavaScript", "-e", OPEN_PANEL_JXA])
    verb = "choose folder" if kind == "folder" else "choose file"
    prompt = "Select the output folder" if kind == "folder" else "Select the source file"
    script = (
        'tell application "System Events"\n'
        "  activate\n"
        f'  set p to POSIX path of ({verb} with prompt "{prompt}")\n'
        "end tell\n"
        "return p"
    )
    return _run_osascript(["osascript", "-e", script])


def _run_osascript(cmd: list, quiet: bool = False) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except (subprocess.TimeoutExpired, OSError) as exc:
        print(f"chooser: could not run osascript — {exc}", file=sys.stderr)
        return ""
    if out.returncode == 0:
        return out.stdout.strip()
    err = (out.stderr or "").strip()
    if quiet:
        return ""
    # -128 is the AppleScript "user cancelled" code; anything else is a real fault
    if "-128" in err or "User canceled" in err or "User cancelled" in err:
        print("file-picker dismissed, nothing selected — the FORM is still open, "
              "this is not a cancelled form", file=sys.stderr)
    else:
        print(f"file-picker failed (exit {out.returncode}) — {err}; "
              "the FORM is still open", file=sys.stderr)
    return ""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep stdout clean for the caller
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/pick":
            kind = (parse_qs(url.query).get("kind") or ["input"])[0]
            if kind not in ("input", "file", "folder"):
                kind = "input"
            payload = json.dumps({"path": native_pick(kind)}).encode()
            self._send(200, payload, "application/json")
        elif url.path in ("/", "/index.html"):
            page = (FORM
                    .replace("__DESKTOP__", json.dumps(os.path.expanduser("~/Desktop")))
                    .replace("__DEFAULT_LOGO__",
                             DEFAULT_LOGO if os.path.exists(DEFAULT_LOGO) else ""))
            self._send(200, page.encode("utf-8"))
        else:
            self._send(404, b"not found")

    def do_POST(self):
        if urlparse(self.path).path != "/submit":
            self._send(404, b"not found")
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            RESULT.update(json.loads(self.rfile.read(length) or b"{}"))
        except json.JSONDecodeError:
            RESULT["skipped"] = True
        self._send(200, DONE_PAGE)
        DONE.set()


SANDBOX_HINT = (
    "setup-wizard: cannot open a local port — the command sandbox blocks it.\n"
    "  Re-run this exact command with the sandbox disabled; the same block also\n"
    "  stops osascript loading Standard Additions, so native dialogs are out too.\n"
    "  If that is refused, fall back to AskUserQuestion (see SKILL.md Step 0)."
)


# One JSON file per live wizard: {"pid": …, "port": …}. A cancelled or timed-out
# run can leave the process holding a port and an orphaned browser tab, so every
# start reaps the ones before it.
STATE_DIR = os.path.expanduser("~/.cache/claude-html-slides/wizards")


def _state_path(pid: int) -> str:
    return os.path.join(STATE_DIR, f"{pid}.json")


def _is_wizard(pid: int) -> bool:
    """True only for a live process of *this* script, so nothing else is killed."""
    out = subprocess.run(["ps", "-o", "command=", "-p", str(pid)],
                         capture_output=True, text=True)
    return out.returncode == 0 and "setup-wizard.py" in out.stdout


def reap_stale(verbose: bool = False) -> int:
    """Terminate earlier wizards and close the tabs they left behind."""
    killed = 0
    try:
        entries = os.listdir(STATE_DIR)
    except OSError:
        return 0
    for name in entries:
        if not name.endswith(".json"):
            continue
        path = os.path.join(STATE_DIR, name)
        try:
            with open(path, encoding="utf-8") as fh:
                rec = json.load(fh)
            pid, port = int(rec["pid"]), int(rec["port"])
        except (OSError, ValueError, KeyError):
            _unlink(path)
            continue
        if pid == os.getpid():
            continue
        if _is_wizard(pid):
            try:
                os.kill(pid, signal.SIGTERM)
                killed += 1
                if verbose:
                    print(f"killed stale wizard pid {pid} on port {port}", file=sys.stderr)
            except OSError:
                pass
            close_tab_and_refocus(f"127.0.0.1:{port}", "")
        _unlink(path)
    return killed


def _unlink(path: str) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass


def frontmost_app() -> str:
    """Name of the frontmost app, so focus can be handed back after submit."""
    if sys.platform != "darwin":
        return ""
    return _run_osascript([
        "osascript", "-e",
        'tell application "System Events" to get name of first application process '
        "whose frontmost is true",
    ], quiet=True)


# Tab scripting only; no Standard Additions, so this still works where dialogs do not.
# Firefox has no usable tab API — its tab keeps the "you can close this" page.
CLOSE_TAB_TEMPLATE = """
set theURL to "{needle}"
tell application "System Events" to set runningApps to name of every process
repeat with b in {{"Google Chrome", "Brave Browser", "Microsoft Edge", "Arc", "Vivaldi", "Safari"}}
  if runningApps contains (b as text) then
    try
      tell application (b as text)
        repeat with w in windows
          repeat with t in (tabs of w)
            if (URL of t) contains theURL then close t
          end repeat
        end repeat
      end tell
    end try
  end if
end repeat
"""


def close_tab_and_refocus(needle: str, app_name: str) -> None:
    """Close the form's browser tab, then bring the original app back to front."""
    if sys.platform != "darwin":
        return
    _run_osascript(["osascript", "-e", CLOSE_TAB_TEMPLATE.format(needle=needle)], quiet=True)
    if app_name:
        _run_osascript(["osascript", "-e", f'tell application "{app_name}" to activate'], quiet=True)


# Shipped with the skill: the GRID wordmark, navy, as the template's
# --logo-filter expects (it inverts for the dark theme).
DEFAULT_LOGO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "grid-logo.png")

LOGO_MIME = {".png": "image/png", ".svg": "image/svg+xml", ".jpg": "image/jpeg",
             ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp"}
LOGO_MAX_BYTES = 2 * 1024 * 1024


def inline_image(path: str) -> str:
    """A data: URI for the footer logo. A deck is one file that gets emailed."""
    ext = os.path.splitext(path)[1].lower()
    if ext not in LOGO_MIME:
        print(f"logo: unsupported type {ext or '(none)'}", file=sys.stderr)
        return ""
    try:
        if os.path.getsize(path) > LOGO_MAX_BYTES:
            print("logo: over 2 MB, skipped", file=sys.stderr)
            return ""
        with open(path, "rb") as fh:
            blob = base64.b64encode(fh.read()).decode("ascii")
    except OSError as exc:
        print(f"logo: {exc}", file=sys.stderr)
        return ""
    return f"data:{LOGO_MIME[ext]};base64,{blob}"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="where to write the config JSON (required unless --pick)")
    # 100 s fits inside the Bash tool's 120 s default, so a caller that forgets to
    # raise it still gets a usable form instead of one killed mid-typing.
    ap.add_argument("--timeout", type=int, default=100, help="seconds to wait")
    ap.add_argument("--no-open", action="store_true",
                    help="accepted for compatibility; no browser is ever launched")
    ap.add_argument("--no-focus", action="store_true",
                    help="do not close the tab or restore app focus after submit")
    ap.add_argument("--kill", action="store_true",
                    help="terminate stale wizards, close their tabs, and exit")
    ap.add_argument("--pick", choices=("input", "file", "folder"),
                    help="show only the native chooser, print the path, exit")
    args = ap.parse_args()

    if args.kill:
        n = reap_stale(verbose=True)
        print(f"reaped {n} stale wizard(s)")
        return 0

    reap_stale()

    if args.pick:
        path = native_pick(args.pick)
        if not path:
            return 2
        if not os.path.exists(path):
            print(f"chooser: returned a path that is not there — {path}", file=sys.stderr)
            return 4
        print(path)
        return 0

    if not args.out:
        ap.error("--out is required unless --pick is given")

    server = None
    for attempt in range(5):
        try:
            port = free_port()
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except PermissionError as exc:
            print(f"{SANDBOX_HINT}\n  ({exc})", file=sys.stderr)
            return 5
        except OSError as exc:  # raced with something taking the port
            if attempt == 4:
                print(f"setup-wizard: no free port after 5 tries ({exc})", file=sys.stderr)
                return 5
    threading.Thread(target=server.serve_forever, daemon=True).start()

    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(_state_path(os.getpid()), "w", encoding="utf-8") as fh:
            json.dump({"pid": os.getpid(), "port": port}, fh)
    except OSError:
        pass  # cleanup is a convenience; never block the form on it

    url = f"http://127.0.0.1:{port}/"
    # No browser is launched: this runs on headless machines, where
    # webbrowser.open() either does nothing or blocks. The URL is the way in —
    # open it yourself, or let the editor forward the port.
    print(f"wizard: {url}", file=sys.stderr)
    caller = "" if args.no_focus else frontmost_app()

    try:
        submitted = DONE.wait(timeout=args.timeout)
    except KeyboardInterrupt:
        submitted = False
    finally:
        server.shutdown()
        _unlink(_state_path(os.getpid()))

    if submitted and not args.no_focus:
        # The response is already flushed, so the tab has rendered its done page.
        close_tab_and_refocus(f"127.0.0.1:{port}", caller)

    if not submitted:
        print(f"setup-wizard: no submission within {args.timeout}s — reopen it with a "
              "longer --timeout, and raise the Bash tool timeout to match",
              file=sys.stderr)
        return 3

    logo_path = (RESULT.get("logo") or "").strip()
    if logo_path:
        RESULT["logoSrc"] = inline_image(os.path.expanduser(logo_path))

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(RESULT, fh, indent=2, ensure_ascii=False)

    if RESULT.get("skipped"):
        print("FORM CANCELLED — no brief was captured", file=sys.stderr)
        print(args.out)
        return 2
    print(f"FORM SUBMITTED — brief captured, read the JSON at {args.out}",
          file=sys.stderr)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
