// Voice mode itself: what was heard goes to a command, to the question that waits for an answer, or to your app; answers
// are read aloud as they are written and stop as soon as the user talks. No microphone, model or screen is known here:
// they are given, so all of it is tested with fakes.
import { createSegmenter } from "./segmenter.js";
import { isJapanese, spokenText, takeSentences } from "./spoken-text.js";
import { isFiller, isShortQuestion, MESSAGES, parseCommand, plainWords, withoutName } from "./words.js";

/** Enough of one answer to follow by ear. */
const MAX_SPOKEN = 900;
/** Sentences joined into one request: fewer gaps, and still quick to stop. */
const JOIN = 300;
const WORKING_AFTER_MS = 4_000;
const STILL_AFTER_MS = 45_000;
/** A "yes" to "shall I?" counts for this long. */
const CONFIRM_MS = 60_000;
/** The room still carries the app's own last word for a moment. */
const ECHO_TAIL_MS = 300;
/** Once the app's voice is cut, its echo ends within this time; a person who interrupts talks on. */
const ECHO_ENDS_MS = 450;

/**
 * @typedef {{ say?: string, ask?: string, byHand?: string, run?: () => void | string | Promise<void | string> }} Action
 *   `ask`: asked first, and run on a "yes". `byHand`: only named, the user must click it. A string from `run` is said.
 * @param {{
 *   openMic: (on: { onFrame(f: Float32Array): void, onLost(): void }) => Promise<() => void>,
 *   hear: (sound: Float32Array, language: string, signal: AbortSignal) => Promise<string>,
 *   voice: { unlock(): void, speak(text: string): Promise<boolean | void>, cancel(): void },
 *   onText: (text: string, info: { language: string, signal: AbortSignal }) => string | AsyncIterable<string> | Promise<string | AsyncIterable<string>>,
 *   command?: (text: string, info: { language: string }) => Action | null | Promise<Action | null>,
 *   control?: (want: { kind: "press" | "type", name: string, text?: string }) => any,
 *   names?: string[], language?: string, saveLanguage?: (language: string) => void, now?: () => number,
 * }} d `voice.speak` answers false when the line was not heard to its end. `onText` is your agent: everything that is no command. `command` has your app's own commands; it goes before pressing
 *   buttons. `control` is findControl of controls.js.
 */
export function createVoiceSession(d) {
  const now = d.now ?? Date.now;
  const names = d.names ?? [];
  const listeners = new Set();
  let language = d.language ?? "en";
  let state = { phase: "off", heard: "", muted: false, error: null, waits: null, language };
  let on = false, ready = false, muted = false;
  /** One start..stop: whatever an older one still waits for is dropped. */
  let life = new AbortController();
  let closeMic = null;
  /** The latest request for the microphone: one that opens late, after another or a mute, is closed at once. */
  let micAsked = 0;
  let heard = "", error = null;

  /** Lines to say: { text, ask? }. */
  let queue = [];
  /** Cut off by the user's voice; said after all when that was no speech. */
  let held = [];
  let current = null;
  let pumping = false;
  let lastSpokeAt = -Infinity;
  /** The app's own last words, to know them again in the microphone. */
  let recent = "";
  let said = [];

  let talk = null;
  let lastEcho = 0;
  let understanding = 0;
  let chain = Promise.resolve();
  /** What waits for a yes or a no; the first one is asked. `armedAt`: when it had been heard to its end. */
  let asks = [];
  /** The answer of the agent that is being written: { stop, quiet, spoke }. */
  let reply = null;
  let replyTimer;

  const msg = () => MESSAGES[language];
  const errorText = (e) => (e instanceof Error ? e.message : String(e));

  function changed() {
    const phase = !on ? "off" : !ready ? "starting" : talk ? "hearing" : understanding ? "understanding" : current ? "speaking" : muted ? "muted" : reply && !asks[0] ? "working" : "listening";
    const waits = !on || !asks[0] ? null : asks[0].needsClick ? "click" : "yes-no";
    const next = { phase, heard, muted, error, waits, language };
    if (Object.keys(next).every((k) => next[k] === state[k])) return;
    state = next;
    for (const l of [...listeners]) l(state);
  }

  // ---- speaking ----------------------------------------------------------------------------------------------------
  function say(text, ask) {
    if (!on || !text) return;
    queue.push({ text, ask });
    void pump();
  }

  async function pump() {
    if (pumping) return;
    pumping = true;
    while (on && ready && !talk && understanding === 0 && queue.length > 0) {
      const line = queue.shift();
      while (!line.ask && queue[0] && !queue[0].ask && line.text.length + queue[0].text.length < JOIN) line.text += ` ${queue.shift().text}`;
      current = line;
      recent = `${recent} ${plainWords(line.text)}`.slice(-4000);
      said.push(line.text);
      changed();
      const heardAll = await d.voice.speak(line.text) !== false;
      lastSpokeAt = now();
      if (current !== line) continue; // cut off
      current = null;
      if (!line.ask) continue;
      line.ask.queued = false;
      // A question nobody heard is not answered by voice; the next words bring it up again.
      if (heardAll) line.ask.armedAt = now();
      else error = "The question could not be read aloud. Please answer it on the screen.";
    }
    pumping = false;
    changed();
  }

  /** Stops talking and forgets the rest. */
  function hush() {
    held = [];
    queue = [];
    current = null;
    if (asks[0]) asks[0].queued = false;
    d.voice.cancel();
  }

  // ---- what waits for an answer --------------------------------------------------------------------------------------
  /** Reads the waiting question unless it was heard already or is about to be. */
  function askAloud() {
    const a = asks[0];
    if (!a || a.queued || a.armedAt !== null) return;
    a.queued = true;
    say(a.needsClick ? `${a.question} ${msg().needsClick}` : a.question, a);
  }

  function settle(a, answer) {
    if (!asks.includes(a)) return;
    asks = asks.filter((x) => x !== a);
    queue = queue.filter((l) => l.ask !== a);
    held = held.filter((l) => l.ask !== a);
    if (current?.ask === a) { current = null; d.voice.cancel(); }
    a.done(answer);
    askAloud();
    changed();
  }

  /**
   * Asks the user, one question after the other. Resolves to true or false, and to null when `signal` ends it (they
   * clicked on the screen) or voice mode is turned off. With `needsClick` voice can only refuse.
   */
  function ask(question, { needsClick = false, signal } = {}) {
    if (!on || signal?.aborted) return Promise.resolve(null);
    return new Promise((resolve) => {
      const a = { question, needsClick, own: false, armedAt: null, queued: false, done: resolve };
      asks.push(a);
      signal?.addEventListener("abort", () => settle(a, null), { once: true });
      askAloud();
      changed();
    });
  }

  /** The words as an answer to what waits. False = they were not one. */
  function answered(cmd, startedAt) {
    const a = asks[0];
    if (!a) return false;
    // An answer begun before the question had been heard to its end is not one.
    const heardFirst = a.armedAt !== null && startedAt >= a.armedAt;
    if (cmd === "repeat") { a.armedAt = null; return true; } // read again
    if (cmd === "stop" && !a.own) { settle(a, false); return false; } // and it ends the answer
    if (cmd !== "yes" && cmd !== "no") {
      if (a.own) { settle(a, null); return false; } // moved on
      if (cmd) return false;
      a.armedAt = null; // read again
      return true;
    }
    if (a.own && heardFirst && now() - a.armedAt > CONFIRM_MS) { settle(a, null); return false; }
    if (!heardFirst || (cmd === "yes" && a.needsClick)) { a.armedAt = null; return true; }
    settle(a, cmd === "yes");
    if (cmd === "no") say(a.own ? msg().cancelled : msg().refused);
    return true;
  }

  // ---- what was said -------------------------------------------------------------------------------------------------
  function act(action) {
    const { signal } = life;
    if (action.byHand) { say(msg().byHand(action.byHand)); return; }
    // Not waited for: "stop" must be understood while it runs.
    const run = async () => {
      try {
        const out = await action.run?.();
        if (!signal.aborted) say(typeof out === "string" ? out : action.say ?? msg().shown);
      } catch (e) { if (!signal.aborted) say(errorText(e)); }
    };
    if (!action.ask) { void run(); return; }
    // A question of the app's that waits goes first: it is read again, and this one is not asked.
    if (asks[0]) { asks[0].armedAt = null; askAloud(); return; }
    asks.push({ question: action.ask, needsClick: false, own: true, armedAt: null, queued: false, done: (yes) => { if (yes) void run(); } });
    askAloud();
  }

  /** Null = nothing on the screen has that name. */
  function press(cmd) {
    const hit = d.control?.(cmd) ?? null;
    if (hit === null) return null;
    if (hit === "many") return { say: msg().many(cmd.name) };
    if (hit.how === "click") return { byHand: hit.label };
    const run = () => (hit.run() ? undefined : msg().gone);
    return hit.how === "now" ? { run } : { ask: cmd.kind === "type" ? msg().setIt(hit.label, cmd.text) : msg().pressIt(hit.label), run };
  }

  async function understood(text, startedAt) {
    const { signal } = life;
    heard = text;
    const cmd = parseCommand(text, language);
    if (cmd?.kind === "off") { stop(); return; }
    hush();
    if (cmd?.kind !== "repeat") said = [];
    changed();
    if (answered(cmd?.kind ?? null, startedAt)) return;
    switch (cmd?.kind) {
      case "stop": if (reply) { endReply(); say(msg().stopped); } return;
      case "quiet": if (reply) reply.quiet = true; return;
      case "repeat": { const again = said; said = []; for (const line of again) say(line); return; }
      case "language": setLanguage(cmd.language); return;
    }
    const own = await d.command?.(text, { language });
    if (signal.aborted) return;
    const action = own ?? (cmd?.kind === "press" || cmd?.kind === "type" ? press(cmd) : null);
    if (action) act(action); else void toAgent(text);
  }

  function endReply() {
    reply?.stop.abort();
    reply = null;
    clearTimeout(replyTimer);
  }

  /** A new message ends the answer to the last one. */
  async function toAgent(text) {
    endReply();
    const mine = { stop: new AbortController(), quiet: false, spoke: false };
    const { signal } = mine.stop;
    reply = mine;
    changed();
    nudge(mine, WORKING_AFTER_MS);
    let whole = "", next = 0, chars = 0;
    const read = (final) => {
      const got = takeSentences(whole, next, final);
      next = got.next;
      for (const s of got.sentences) {
        const line = spokenText(s);
        if (!line || mine.quiet || chars > MAX_SPOKEN) continue;
        chars += line.length;
        mine.spoke = true;
        say(line);
        if (chars > MAX_SPOKEN) say(msg().rest);
      }
    };
    try {
      const out = await d.onText(text, { language, signal });
      if (typeof out === "string") whole = out;
      else if (out) for await (const piece of out) { if (signal.aborted) return; whole += piece; read(false); }
      if (signal.aborted) return;
      read(true);
      if (!mine.spoke && !mine.quiet) say(whole.trim() ? msg().rest : msg().done);
    } catch (e) {
      if (!signal.aborted) say(errorText(e));
    } finally {
      if (reply === mine) endReply();
      changed();
    }
  }

  /** A long silence is news too: the user may not be looking. */
  function nudge(mine, after) {
    replyTimer = setTimeout(() => {
      if (!asks[0] && !current && !talk && queue.length === 0 && !mine.quiet && (after === WORKING_AFTER_MS ? !mine.spoke : now() - lastSpokeAt > STILL_AFTER_MS / 2)) say(after === WORKING_AFTER_MS ? msg().working : msg().still);
      nudge(mine, STILL_AFTER_MS);
    }, after);
  }

  // ---- the microphone's sound -------------------------------------------------------------------------------------------
  function onTalk() {
    talk = { at: now(), cut: current?.text ?? null, over: current !== null || now() - lastSpokeAt < ECHO_TAIL_MS };
    held = [...held, ...(current ? [current] : []), ...queue];
    queue = [];
    if (current) { current = null; d.voice.cancel(); }
    changed();
  }

  const isShort = (words) => (isJapanese(words) ? words.length < 6 : words.split(" ").length < 3);
  /** The app's own voice, back through the microphone. Two words are too few to tell, and could be a "stop". */
  const isEcho = (text) => { const words = plainWords(text); return !isShort(words) && recent.includes(words); };

  /** What is left of the app's voice when its echo cut it: a scrap ("Dot." of "Docs agent"), over at once, and no command. */
  function isScrap(text, cut, after, level) {
    const words = plainWords(text), line = plainWords(cut);
    const inLine = isJapanese(words) ? line.includes(words) : ` ${line} `.includes(` ${words} `);
    if (isShortQuestion(text) && !inLine) return false;
    if (after > ECHO_ENDS_MS || !isShort(words) || (text && parseCommand(text, language))) return false;
    // Once can be a cough. The second time in a row the quieter of the two no longer interrupts.
    if (lastEcho) segments.learnEcho(Math.min(lastEcho, level));
    lastEcho = level;
    return true;
  }

  function onUtterance(sound, { after, level }) {
    const { at, over, cut } = talk ?? { at: now(), over: false, cut: null };
    const { signal } = life;
    talk = null;
    understanding += 1;
    changed();
    // One after the other, in the order they were said.
    chain = chain.then(async () => {
      let text = "";
      try {
        text = signal.aborted ? "" : withoutName((await d.hear(sound, language, signal)).trim(), names).trim();
        if (!signal.aborted) error = null;
      } catch (e) { if (!signal.aborted) error = errorText(e); }
      if (signal.aborted) return;
      try {
        if ((cut !== null && isScrap(text, cut, after, level)) || !text || isFiller(text) || (over && isEcho(text))) { queue = [...held, ...queue]; held = []; }
        else { lastEcho = 0; await understood(text, over ? -Infinity : at); } // over its own voice: that may be the echo, so no answer to a question
      } catch (e) { if (!signal.aborted) say(errorText(e)); }
      if (signal.aborted) return;
      understanding -= 1;
      askAloud();
      changed();
      void pump();
    });
  }

  const segments = createSegmenter({ onStart: onTalk, onEnd: onUtterance }, () => current !== null);

  // ---- on and off ------------------------------------------------------------------------------------------------------
  async function listen(signal) {
    const mine = ++micAsked;
    const close = await d.openMic({
      onFrame: (frame) => { if (ready && !signal.aborted && mine === micAsked) segments.push(frame); },
      onLost: () => { if (!signal.aborted && mine === micAsked) fail(new Error("The microphone was disconnected.")); },
    });
    if (signal.aborted || muted || mine !== micAsked) close();
    else closeMic = close;
  }

  function fail(e) {
    stop();
    error = errorText(e);
    changed();
  }

  /** Call it inside the user's click: a browser lets a page play sound only then. */
  async function start() {
    if (on) return;
    on = true;
    muted = false;
    error = null;
    heard = "";
    life = new AbortController();
    const { signal } = life;
    d.voice.unlock();
    changed();
    try {
      // The first recognition loads the model (some seconds), so it is done on silence before the user is asked to talk.
      await Promise.all([listen(signal), d.hear(new Float32Array(16_000), language, signal)]);
      if (signal.aborted) return;
      // So does the first line. The server does one job at a time: whoever talked before its end would wait for that load.
      await d.voice.speak(msg().listening);
      if (signal.aborted) return;
      ready = true;
      askAloud();
      changed();
      void pump();
    } catch (e) { if (!signal.aborted) fail(e); }
  }

  function setLanguage(next) {
    language = next;
    d.saveLanguage?.(next);
    say(msg().understands);
    changed();
  }

  function stop() {
    if (!on) return;
    on = false;
    ready = false;
    life.abort();
    closeMic?.();
    closeMic = null;
    endReply();
    segments.reset();
    segments.learnEcho(0);
    hush();
    const open = asks;
    asks = [];
    for (const a of open) a.done(null);
    talk = null; understanding = 0; said = []; recent = ""; lastEcho = 0;
    chain = Promise.resolve();
    changed();
  }

  /** Closes the microphone and keeps voice mode on: answers are still read. */
  async function mute(next) {
    if (!on || !ready || next === muted) return;
    muted = next;
    if (next) {
      closeMic?.();
      closeMic = null;
      segments.reset();
      if (talk) { talk = null; queue = [...held, ...queue]; held = []; void pump(); }
    } else {
      const { signal } = life;
      try { await listen(signal); } catch (e) { if (!signal.aborted && !muted) fail(e); }
    }
    changed();
  }

  return {
    get: () => state,
    subscribe(l) { listeners.add(l); return () => { listeners.delete(l); }; },
    start, stop, mute, setLanguage, ask,
    /** Says something of the app's own, such as "The export is finished." */
    say: (text) => say(spokenText(text)),
  };
}
