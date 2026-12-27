// The microphone, open only while voice mode is on and not muted. The sound goes to the server on this computer and is
// kept nowhere.
import { RATE } from "./segmenter.js";
export async function openMic(on) {
  if (!globalThis.navigator?.mediaDevices)
    throw new Error("This window has no microphone.");
  // Echo cancellation takes the app's own voice out, so the user can talk over it.
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } });
  let audio = null;
  const close = () => {
    for (const t of stream.getTracks()) {
      t.onended = null;
      t.stop();
    }
    void audio?.close().catch(() => undefined);
  };
  try {
    audio = new AudioContext({ sampleRate: RATE });
    await audio.audioWorklet.addModule(new URL("./mic-worklet.js", import.meta.url));
    const node = new AudioWorkletNode(audio, "frames", { numberOfOutputs: 0 });
    node.port.onmessage = (e) => on.onFrame(e.data);
    audio.createMediaStreamSource(stream).connect(node);
    if (audio.state !== "running")
      await audio.resume();
    for (const t of stream.getTracks())
      t.onended = () => { close(); on.onLost(); };
    return close;
  }
  catch (e) {
    close();
    throw e;
  }
}
/** 16-bit little-endian, base64: what POST /voice/hear takes. */
export function pcmOf(samples) {
  const bytes = new Uint8Array(Int16Array.from(samples, (s) => Math.max(-1, Math.min(1, s)) * 32767).buffer);
  let out = "";
  for (let i = 0; i < bytes.length; i += 0x8000)
    out += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(out);
}
