// Runs in the audio thread: hands the microphone's sound over in frames of 512 samples (FRAME in segmenter.ts).
class Frames extends AudioWorkletProcessor {
  constructor() { super(); this.frame = new Float32Array(512); this.at = 0; }
  process(inputs) {
    const input = inputs[0]?.[0];
    if (input) for (const s of input) {
      this.frame[this.at++] = s;
      if (this.at === 512) { this.port.postMessage(this.frame, [this.frame.buffer]); this.frame = new Float32Array(512); this.at = 0; }
    }
    return true;
  }
}
registerProcessor("frames", Frames);
