// The page's side of the voice server (server/routes.mjs): its state, the words in a sound, and speaking.
import { pcmOf } from "./mic.js";
import { isJapanese } from "./spoken-text.js";

const RATE = 24_000;
/** Without any sound for this long a line is given up. The first one also loads the model. */
const STALL_MS = 45_000;
/** The first recognition loads the model. */
const HEAR_MS = 60_000;

export function createVoiceClient({ base = "/voice", fetch = globalThis.fetch.bind(globalThis) } = {}) {
  const call = async (path, method = "GET", body, signal) => {
    let res;
    try { res = await fetch(base + path, { method, signal, headers: body ? { "content-type": "application/json" } : {}, body: body && JSON.stringify(body) }); }
    catch (e) { throw signal?.aborted && signal.reason?.name !== "TimeoutError" ? e : new Error("The voice server did not answer."); }
    if (!res.ok) throw new Error((await res.json().catch(() => null))?.error ?? `The voice server answered ${res.status}.`);
    return res;
  };
  const json = async (...args) => (await call(...args)).json();
  return {
    /** { state: "unsupported" | "off" | "installing" | "ready" | "failed", error, doneBytes, totalBytes, voices } */
    status: () => json(""),
    install: () => json("/install", "POST"),
    remove: () => json("", "DELETE"),
    hear: async (sound, language, signal) => (await json("/hear", "POST", { pcm: pcmOf(sound), language }, AbortSignal.any([AbortSignal.timeout(HEAR_MS), ...(signal ? [signal] : [])]))).text,
    /** The sound of `text`, piece by piece, in base64. */
    async *speak(text, voice, signal) {
      const reader = (await call("/speak", "POST", { text, voice }, signal)).body.pipeThrough(new TextDecoderStream()).getReader();
      let rest = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) throw new Error("The voice stopped in the middle.");
        const lines = (rest + value).split("\n");
        rest = lines.pop();
        for (const line of lines) {
          const said = JSON.parse(line);
          if (said.done) return;
          if (said.error) throw new Error(said.error);
          yield said.pcm;
        }
      }
    },
  };
}

const samplesOf = (pcm) => {
  const bytes = Uint8Array.from(atob(pcm), (c) => c.charCodeAt(0));
  return Float32Array.from(new Int16Array(bytes.buffer, 0, bytes.length >> 1), (s) => s / 32768);
};

/** Web Audio at the model's own rate, so the pieces join without a click. */
export function webSpeaker() {
  let ctx = null;
  const wake = () => {
    ctx ??= new AudioContext({ sampleRate: RATE });
    if (ctx.state !== "running") void ctx.resume().catch(() => undefined);
    return ctx;
  };
  return {
    unlock() { try { wake(); } catch { /* no Web Audio: the system voice speaks */ } },
    open() {
      const audio = wake();
      const out = audio.createGain();
      out.connect(audio.destination);
      let next = 0;
      // After a gap the next piece waits a little: a few longer pauses, not one after every piece.
      let lead = 0.05;
      return {
        add(samples) {
          if (audio.state !== "running") throw new Error("This window may not play sound yet.");
          const buffer = audio.createBuffer(1, samples.length, RATE);
          buffer.copyToChannel(samples, 0);
          const source = audio.createBufferSource();
          source.buffer = buffer;
          source.connect(out);
          if (next > 0 && next < audio.currentTime) lead = 1;
          if (next < audio.currentTime) next = audio.currentTime + lead;
          source.start(next);
          next += buffer.duration;
        },
        left: () => Math.max(0, (next - audio.currentTime) * 1000),
        stop: () => out.disconnect(),
      };
    },
  };
}

/** The computer's own voice, for a line the natural one cannot say. Only a voice that runs on this computer. */
const systemVoice = {
  say: (text) => new Promise((resolve) => {
    const synth = globalThis.speechSynthesis;
    const lang = isJapanese(text) ? "ja" : "en";
    const voice = synth?.getVoices().find((v) => v.localService && v.lang.startsWith(lang));
    if (!voice) { resolve(false); return; }
    const line = new SpeechSynthesisUtterance(text);
    line.voice = voice;
    line.lang = voice.lang;
    line.onend = () => resolve(true);
    line.onerror = () => resolve(false);
    synth.speak(line);
  }),
  cancel: () => globalThis.speechSynthesis?.cancel(),
};

/** What createVoiceSession speaks with. `voice()` is the id of the chosen voice; one of GET /voice. */
export function createSpeech({ client, voice, speaker = webSpeaker(), system = systemVoice, stallMs = STALL_MS }) {
  let stopLine = null;
  return {
    unlock: () => speaker.unlock(),
    cancel() { stopLine?.(); system.cancel(); },
    /** Resolves at the line's end: true when all of it was heard. Never rejects. */
    speak: (text) => new Promise((resolve) => {
      const ctl = new AbortController();
      let sound = null, timer, ended = false;
      const end = (all) => {
        if (ended) return;
        ended = true;
        clearTimeout(timer);
        if (stopLine === cut) stopLine = null;
        ctl.abort();
        sound?.stop();
        resolve(all);
      };
      const cut = () => end(false);
      stopLine = cut;
      const watch = () => { clearTimeout(timer); timer = setTimeout(() => ctl.abort(), stallMs); };
      void (async () => {
        let heard = false, whole = false;
        try {
          sound = speaker.open();
          watch();
          for await (const pcm of client.speak(text, voice(), ctl.signal)) {
            if (ended) return;
            watch();
            sound.add(samplesOf(pcm));
            heard = true;
          }
          whole = heard;
        } catch { /* what was already heard is not said twice */ }
        clearTimeout(timer);
        if (ended) return;
        if (heard) timer = setTimeout(() => end(whole), sound.left());
        else void system.say(text).then(end);
      })();
    }),
  };
}
