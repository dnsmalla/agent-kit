"""The natural voice's worker: Qwen3-TTS speaks and Qwen3-ASR listens, on this Mac, offline. Started and fed by voice.mjs.

speak.py <speaking model folder> <cast folder> <listening model folder>
stdin, one JSON per line:   {"id": 1, "text": "...", "voice": "claire"}, {"id": 2, "hear": "<base64, 16 kHz mono 16-bit>", "language": "English"}  or  {"cancel": 1}
stdout, one JSON per line:  {"id": 1, "pcm": "<base64, 24 kHz mono 16-bit>"} ..., then {"id": 1, "done": true};
                            {"id": 2, "heard": "...", "language": "English", "done": true}; or {"id": 1, "error": "..."}
"""
import base64
import json
import os
import queue
import re
import sys
import threading

# The answers go to the real stdout; whatever a library prints goes to stderr, never between them.
answers = os.fdopen(os.dup(1), "w", encoding="utf-8")
os.dup2(2, 1)

MODEL, CAST, LISTEN = sys.argv[1:4]
# What every cast sample says. The model copies a voice from the sample and its words.
SAMPLE_TEXT = "Thanks, everyone. Let me go through what I found today, and then we can decide together what to do next."
jobs = queue.Queue()
cancelled = set()


def answer(message):
    answers.write(json.dumps(message) + "\n")
    answers.flush()


def read_jobs():
    for line in sys.stdin:
        job = json.loads(line)
        if "cancel" in job:
            cancelled.add(job["cancel"])
        else:
            jobs.put(job)
    os._exit(0)  # the server is gone: so is this process, even in the middle of a line


threading.Thread(target=read_jobs, daemon=True).start()

import mlx.core as mx  # noqa: E402
import numpy as np  # noqa: E402

models = {}


def model(kind):
    """Each model is loaded when it is first needed: an app may only speak."""
    if kind not in models:
        if kind == "speak":
            from mlx_audio.tts.utils import load_model
            models[kind] = load_model(MODEL)
        else:
            from mlx_audio.stt import load
            models[kind] = load(LISTEN)
    return models[kind]


def speak(n, job):
    mx.random.seed(1)
    # About one token per spoken character: the limit only stops a voice that does not find its end.
    parts = model("speak").generate(
        text=" ".join(job["text"].split()), ref_audio=os.path.join(CAST, job["voice"] + ".flac"), ref_text=SAMPLE_TEXT,
        # The cast speaks English: without this it reads Japanese with an English mouth.
        lang_code="japanese" if re.search("[\u3041-\u30ff]", job["text"]) else "auto", max_tokens=100 + 3 * len(job["text"]), stream=True, streaming_interval=0.6)
    for part in parts:
        if n in cancelled:
            break
        sound = np.clip(np.array(part.audio).reshape(-1), -1, 1)
        answer({"id": n, "pcm": base64.b64encode((sound * 32767).astype("<i2").tobytes()).decode()})
    answer({"id": n, "done": True})


def hear(n, job):
    sound = np.frombuffer(base64.b64decode(job["hear"]), dtype="<i2").astype(np.float32) / 32768
    # Without a language the model finds it itself. A minute of talking is about 200 words; the limit stops a model that repeats itself.
    said = model("hear").generate(sound, max_tokens=512, language=job.get("language"))
    found = said.language if isinstance(said.language, list) else [said.language]
    answer({"id": n, "heard": said.text.strip(), "language": found[0] if len(found) == 1 else None, "done": True})


while True:
    job = jobs.get()
    n = job["id"]
    try:
        if n in cancelled:
            answer({"id": n, "done": True})
        elif "hear" in job:
            hear(n, job)
        else:
            speak(n, job)
    except Exception as error:  # one bad line must not end the voice
        answer({"id": n, "error": f"{type(error).__name__}: {error}"[:300]})
    cancelled.discard(n)
