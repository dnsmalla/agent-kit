# The setup form

`scripts/setup-wizard.py` collects the brief in a real browser window. It is the
only surface with a blank text box: `AskUserQuestion` caps at four questions and
requires at least two options on each, so a written brief can only arrive there
through an *Other* field under choices nobody wants.

**It does not launch a browser.** The script prints its URL on stderr
(`wizard: http://127.0.0.1:<port>/`) and waits — open that yourself, or let the
editor forward the port. The old `webbrowser.open()` call was removed: on a
headless machine it either does nothing or blocks. `--no-open` is still accepted
and now does nothing.

```bash
python3 "$SKILL/scripts/setup-wizard.py" --out "$TMPDIR/deck-config.json" --timeout 600
```

**Give the Bash call a longer timeout than the wizard's — `timeout: 660000`
against `--timeout 600`.** The tool's 120 s default kills the form mid-typing
and the wizard reports it as a cancel, which is indistinguishable from the user
closing it. The wizard's own default is 100 s precisely so that a caller who
forgets still gets a form that outlives the Bash default. Say one short line
first, and quote the URL, since nothing opens on its own:
*"The setup form is at http://127.0.0.1:<port>/ — fill it in and I'll build."*

The form carries a **text box** for what the deck should explain, a **Browse…**
button on the native file-or-folder chooser, a slide count, the output path
(Desktop by default), a language menu, and a collapsed Branding section
pre-filled with the GRID house style.

On submit it tries to close its own browser tab and reactivate whichever app was
frontmost when it opened. That is macOS-only — both helpers return immediately on
any other platform, so on Linux the done page simply stays open. `--no-focus`
turns it off.

## Stale runs

A cancelled or timed-out form leaves a process holding a port and an orphaned
browser tab. Every start reaps the ones before it: each live wizard records
`{pid, port}` under `~/.cache/claude-html-slides/wizards/`, and a new run
terminates those processes and closes their tabs first. Only a PID whose command
contains `setup-wizard.py` is ever signalled, so nothing else on the machine is
touched.

To clean up without opening a form:

```bash
python3 "$SKILL/scripts/setup-wizard.py" --kill
```

The port itself is picked fresh each time (`bind` on port 0), and a race for it
is retried five times before giving up.

## Reading the output

The **exit code** decides, never the stderr text. The last stderr line is
`FORM SUBMITTED` or `FORM CANCELLED`. Anything starting `file-picker` refers to
the Browse dialog inside the form and means only that the user opened and closed
it; the form is still open and may still be submitted normally.

## Exit codes

| Exit | Meaning | Do |
|---|---|---|
| `0` | submitted | read the JSON at `--out` and build |
| `2` | cancelled | ask **one** short line: what should the deck argue? |
| `3` | timed out | say so, offer to reopen it |
| `5` | sandboxed | re-run the same command with the sandbox disabled |
| other | could not start | fall back to `AskUserQuestion` |

**Exit 5 is the expected first result, not a failure.** The form needs a local
port and the default command sandbox refuses one. Re-run the *identical* command
with the Bash tool's **`dangerouslyDisableSandbox: true`**. Say one line first so
the approval prompt makes sense, then retry. Never report this as "a permission
issue" and silently switch to questions.

### Removing the approval permanently

The retry is only needed because the sandbox refuses the port. Excluding this one
script from the sandbox removes the exit `5` step entirely — add to
`~/.claude/settings.json`:

```json
{
  "sandbox": {
    "excludedCommands": ["python3 *html-slides/scripts/setup-wizard.py*"]
  }
}
```

It takes effect immediately, no restart. Verified narrow: the wizard binds a
port, while any other `python3` command — including a `setup-wizard.py` at a
different path — is still refused one. Keep the exit `5` handling anyway; the
skill runs on machines without this setting.

There is no design that avoids the approval. Measured on macOS under the default
sandbox:

| | Result |
|---|---|
| `socket.bind(("127.0.0.1", 0))` | `PermissionError [Errno 1]` |
| `open <file>.html` (launch a browser) | `procNotFound`, blocked |
| `display dialog` / `choose file` | will not compile — Standard Additions unavailable |
| NSOpenPanel via `osascript -l JavaScript` | blocked, same reason |
| `AskUserQuestion` | works |

So a local server, a browser launch, and every native dialog are all out. Either
the user approves the sandbox escape once, or the brief comes from
`AskUserQuestion` with its two-option minimum.

## The JSON

`brief`, `source`, `slides`, `language` (`en` · `ja` · `en,ja`), `output`, and
`org` `badge` `tagline` `taglineAccent` `copyright` `confidential` `logo`.

When a logo was chosen the wizard also emits **`logoSrc`**, already encoded as a
`data:` URI — the wizard inlines it so the step cannot be forgotten downstream.
PNG, SVG, JPEG, GIF and WebP up to 2 MB; anything else is skipped with a note on
stderr. The field is pre-filled with `assets/grid-logo.png` (the GRID wordmark,
extracted from the house PowerPoint template) and the confidential checkbox
ships ticked — clearing either is the user's call. Paste `logoSrc` into `DECK.logoSrc` verbatim; never a file path.
`{"skipped": true}` is a cancel.

`brief` is the deck's argument and is never empty on a successful submit — the
form requires it. `source` is optional and is **material for the brief, not a
substitute for it**: check it with `test -e`, a folder means every document
inside, each read in full. Name a missing path in one line rather than guessing
a neighbour. `slides` is a target, not a quota — land within a slide or two.
`output` is a full path; never overwrite silently, use `<stem>-deck-2.html` and
say which you wrote.

## Fallback — one `AskUserQuestion`, once

| # | Header | Options |
|---|---|---|
| 1 | `Deck` | 2–3 seeds from the conversation — the brief is typed into *Other* |
| 2 | `Slides` | `~8` · `~12` · `~18` |
| 3 | `Output` | `Desktop` · `Beside the source` |
| 4 | `Language` | `English` · `日本語` · `Both` |

Branding then defaults to the GRID house style. Say in one line that the brief
goes in *Other*. Never offer `from scratch`, `blank deck`, or a
`Choose a file…` option: the first captures nothing, the last records its own
label as the answer and opens no dialog.

## Asking twice is the failure

One surface, once. After a successful submit: no second form, no question
window, no restating the answers back, no numbered list of follow-ups in chat.
A thin brief is not a reason to re-ask — build from it and state the assumption
in one line on delivery.
