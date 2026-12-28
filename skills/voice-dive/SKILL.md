---
name: voice-dive
description: >-
  Use when an app must be used by voice — "add voice-dive", "add voice mode", "add Vive", "talk to my app", "hands-free", "音声モード", a microphone
  button that listens and answers — or when an app built with this kit mishears, answers itself or leaves the microphone on. Mac
  with Apple silicon only. Not for meeting transcription, dictation into one field, or phones.
---

# Voice mode

LLM-IDE's voice mode ("Vive") as a kit for any app with a web page and a Node server on the user's own Mac: a button, a draggable circle,
listening and speaking in English and Japanese on the Mac, spoken commands, buttons pressed by name, questions answered by voice. **Copy the kit, do not write voice code from scratch**: its odd-looking lines are faults
that were found by use.

## When not to use it

- The server is not on the user's own computer (hub, VPS): sound would leave the Mac. Stop and say so.
- Intel Mac, Windows, Linux, phone: the models need Apple silicon and macOS 14. The kit shows "unsupported".
- No Node server: `server/voice.mjs` can be started as a small one beside the app.

## What the user must know first

**The licence.** The kit is free for a person's private use. An app of or for a company or any other organization needs a paid licence from
its owner (`LICENSE`): say so before you copy anything, unless the user owns the kit. Copy `LICENSE` along with the kit.

Tell them before you start: a 4.1 GB download (asked for in the app, never started by you), 6 GB of disk, about 5 GB of memory while in
use, and **one click (or Enter) on the button each time the page loads**: a browser opens the microphone only then. Ask only what you cannot find out: **what the app calls it** (default "Voice"; HTC owns the name VIVE, so "Vive" needs a check
before a public release), and **which actions must stay a click**.

## Procedure

1. **Find three places in the app**: the server's request handler, the page's entry with a place for a small button, and the function that
   sends the user's text to its agent (or answers it). No agent: `onText` returns a sentence that says what can be said.
2. **Copy** `assets/voice-kit/server` and `assets/voice-kit/web` into the app, whole. Plain ES modules with no dependencies. The
   `web` files must be served as files (the microphone's worklet loads by address); with a bundler, copy them to its public folder.
   They need `.mjs`, or `"type": "module"`, only where Node reads them. Not under `/voice/`: the routes own every path there (change
   it with `base`).
3. **Server**: before the app's own routes, on a server bound to `127.0.0.1`:
   ```js
   const voice = createVoice({ dir: join(dataDir, 'voice') });
   const handleVoice = createVoiceRoutes(voice, { origins: [] }); // the page's origin, when another server or a desktop shell serves it
   if (await handleVoice(req, res)) return;
   ```
   Call `voice.stop()` when the server ends. Keep the app's own sign-in in front of it if it has one. Give each app its own folder:
   sharing one saves the download, but "remove" in one app then removes it for both, so only when the user asks for it.
4. **Page**: load `circle.css`, set its `--vm-*` colours to the app's on `.vm-float` (it is a child of `body`, so a theme class on `body` or
   `html` reaches it), and mount it once:
   ```js
   const vive = mountVoice({ button, name: 'Voice', onText, command });
   ```
   - `onText(text, { signal, language })` → a string or an async iterable of pieces. Pass `signal` on: "stop" aborts it. Tell the
     agent that its answer is read aloud: short sentences, no tables, no code.
   - `command(text, { language })` → `null`, or `{ say, run }` (at once), `{ ask, run }` (after a "yes"), `{ byHand: label }` (named
     only). Whole utterances only; match exact words, never with a model.
     Only "press X" is looked for on the screen. "Delete the pancakes" goes to your agent: if that has a tool which deletes, sends or
     pays, catch those words here with `byHand`, or let the tool ask through `session.ask` with `needsClick`.
   - `await vive.session.ask(question, { needsClick, signal })` → `true`, `false` or `null` (no answer: treat it as **not allowed**).
     For the agent's own questions and approvals. Abort `signal` when the user clicks on the screen.
   - `vive.destroy()` when the page or the signed-in user goes away.
5. **Mark what is risky**: `data-voice="click"` on every control that deletes, sends, pays, publishes or grants a right and whose label does
   not say so. Read the list in `web/controls.js` (`NEEDS_HAND`) and add the app's own words. A control that shows only a sign (✕, 🗑)
   needs an `aria-label` or `title`: without a name voice cannot find it.
6. **Desktop shell** (Tauri, Electron): read `references/desktop-shell.md` first; without its entries macOS denies the microphone silently.
7. **Check** (below), then let the user try it with their own voice. Say that this part is theirs.

## Rules that are not negotiable

- The microphone is open only between "on" and "off" or "mute", and red means open. Every way out closes it.
- Sound goes to `127.0.0.1` only. It is never written, logged, cached or sent to a model provider.
- Only exact words are commands. No text from a model, a page or a file may press a button.
- What cannot be undone or leaves the computer needs a click. Voice may always refuse. Never offer "always allow" by voice.
- A "yes" counts only when it begins after the question was heard to its end.
- A prompt never contains a word that answers it.

Read `references/lessons.md` (what each fault looked like) before you change `session.js`, `segmenter.js` or `words.js`.

## Check

From a copy of the whole kit (`assets/voice-kit`):

| Command | Proves |
|---|---|
| `npm test` | words, turns, questions, routes; no download |
| `VOICE_DIR=<dir> node test/real-voice.mjs` | the models understand the commands |
| `VOICE_DIR=<dir> node test/real-voice.mjs --chrome` | the example app, by voice, in a real browser |
| `… node test/real-voice.mjs --app <address> '<button>' "<say> => <must come back>" …` | **your app**, the same way |

`VOICE_DIR` is the folder given to `createVoice`. A Mac with LLM-IDE's voices has it already:
`~/Library/Application Support/llm-ide-desktop/core/natural-voice` (use it for checks; never install or delete there). `EPERM` means that
a sandbox refuses local listening, not a fault. Use `--app` on the running app with one question, one command,
one harmless button and one risky one (`"Press delete pancakes. => by hand"`); it ends with "voice off" and looks whether the microphone
closed.

## Common mistakes

| Mistake | Instead |
|---|---|
| The browser's `SpeechRecognition` | It sends the sound away, and a desktop window has none |
| Waiting for the agent before listening again | `onText` returns at once or streams; "stop" must always be heard |

## Limits

English and Japanese only. A loud steady noise can look like talking (loudness decides, not a speech detector). One voice worker per server,
one job at a time. Taken from LLM-IDE, December 2026; a fix there does not arrive here by itself. Kit: free for private use only, see `LICENSE`. Models: Qwen3-TTS
and Qwen3-ASR, Apache-2.0, downloaded from pinned addresses and checked by hash.
