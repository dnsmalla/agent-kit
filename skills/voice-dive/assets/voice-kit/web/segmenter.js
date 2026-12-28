// Finds where the user starts and stops talking, from loudness against the room's own noise. Pure: it is fed frames.
// shortcut: loudness cannot tell a voice from another steady sound; use a speech detector (mlx-audio has Silero) when
// loud rooms turn out to be a problem.
/** 32 ms at 16 kHz. */
export const FRAME = 512;
export const RATE = 16_000;
const frames = (ms) => Math.round((ms / 1000) * (RATE / FRAME));
/** Silence that ends an utterance. */
export const END_SILENCE_MS = 900;
/** Kept from before the start, so the first sound is not cut. */
const LEAD = frames(400);
const START = frames(160);
/** Over the app's own voice, talking must be louder and last a little longer before it interrupts. */
const START_OVER_VOICE = frames(190);
/** Loud frames in a row that make a syllable: a key or a click is shorter and never counts. */
const SYLLABLE = 3;
/** Syllables this close together are one word: "ストップ" is two short ones with a gap, "stop" hardly a third of a second. */
const WORD = frames(640);
const MAX = frames(55_000); // the server takes at most 60 s
const MIN_LEVEL = 0.008;
/** How often the echo is measured anew while the app speaks: two coughs taken for one must not keep the user out. */
const ECHO_CHECK = frames(3000);
export function createSegmenter(on, appSpeaks = () => false) {
  let kept = [];
  let noise = MIN_LEVEL / 2;
  let run = 0;
  let voiced = []; // the last frames: part of a syllable or not
  let quiet = 0;
  let talking = false;
  let level = 0;
  let since = 0;
  /** How loud the app's own voice comes back, and the loudest sound since that was last measured. */
  let echo = 0;
  let peak = 0;
  let measured = 0;
  const reset = () => { kept = []; run = 0; voiced = []; quiet = 0; talking = false; level = 0; };
  return {
    push(frame) {
      let sum = 0;
      for (const s of frame)
        sum += s * s;
      const now = Math.sqrt(sum / frame.length);
      kept.push(frame);
      if (!talking) {
        // The room: falls at once, rises slowly, so talking does not become the new silence.
        noise = now < noise ? now : noise + (Math.min(now, noise * 4) - noise) * 0.02;
        const over = appSpeaks();
        if (over && echo > 0) {
          peak = Math.max(peak, now);
          if (++measured === ECHO_CHECK) {
            echo = Math.min(echo, peak * 1.2);
            peak = 0;
            measured = 0;
          }
        }
        run = now > Math.max(Math.max(MIN_LEVEL, noise * 3) * (over ? 2 : 1), over ? echo : 0) ? run + 1 : 0;
        level = run ? Math.max(level, now) : level * 0.98;
        voiced.push(run >= SYLLABLE);
        if (run === SYLLABLE)
          voiced.fill(true, -SYLLABLE);
        if (voiced.length > WORD)
          voiced.shift();
        if (voiced.filter(Boolean).length < (over ? START_OVER_VOICE : START)) {
          if (kept.length > LEAD + WORD)
            kept.shift();
          return;
        }
        kept = kept.slice(-(LEAD + voiced.length - voiced.indexOf(true)));
        talking = true;
        quiet = 0;
        since = 0;
        on.onStart();
        return;
      }
      since += 1;
      quiet = now > Math.max(MIN_LEVEL * 0.7, noise * 2) ? 0 : quiet + 1;
      if (quiet < frames(END_SILENCE_MS) && kept.length < MAX)
        return;
      const all = new Float32Array(kept.length * FRAME);
      kept.forEach((f, i) => all.set(f, i * FRAME));
      const heard = { after: ((since - quiet) * FRAME * 1000) / RATE, level };
      reset();
      on.onEnd(all, heard);
    },
    reset,
    /** The app's own voice was this loud in the microphone: over it, only what is louder counts. */
    learnEcho(heard) { echo = heard === 0 ? 0 : Math.max(echo, heard * 1.2); peak = 0; measured = 0; },
  };
}
