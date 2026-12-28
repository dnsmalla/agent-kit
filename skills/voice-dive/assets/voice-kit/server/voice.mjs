// The natural voice: Qwen3-TTS speaks and Qwen3-ASR listens (both Apache-2.0) on this Mac, offline. An optional download
// of about 4.1 GB, kept in `dir`: uv, its own Python, the locked packages (requirements.txt) and the
// two models. Every download is pinned and checked against its SHA-256. speak.py does the work; each voice is copied from
// one sample in cast/, so a speaker sounds the same in every line. What is heard is never written to the disk.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import readline from 'node:readline';
import { createHash } from 'node:crypto';
import { execFile, spawn } from 'node:child_process';
import { Readable, Transform } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CAST = path.join(HERE, 'cast');

/** `status` is the HTTP status routes.mjs answers with. */
export class VoiceError extends Error {
  constructor(code, message, status) { super(message); this.code = code; this.status = status; }
}
// The children get no secret of the app's: only what a tool needs to run.
const childEnv = (extra) => ({ ...Object.fromEntries(['PATH', 'HOME', 'USER', 'LANG', 'TMPDIR', 'HTTPS_PROXY', 'HTTP_PROXY', 'NO_PROXY'].flatMap((k) => (process.env[k] ? [[k, process.env[k]]] : []))), ...extra });
const runCommand = (command, args, { cwd, env, signal }) => new Promise((resolve) => {
  execFile(command, args, { cwd, env, signal, maxBuffer: 16e6 }, (err, _out, stderr) => resolve({ code: err ? 1 : 0, stderr: stderr || err?.message || '' }));
});
/** Follows the hosts' own redirects, over https only. What arrives is checked against its SHA-256. */
async function fetchHttps(url, { signal }) {
  let at = new URL(url);
  for (let hop = 0; hop < 6; hop++) {
    if (at.protocol !== 'https:') throw new Error('the download was sent on to an address that is not https');
    const res = await fetch(at, { signal, redirect: 'manual' });
    const next = res.status >= 300 && res.status < 400 ? res.headers.get('location') : null;
    if (!next) return res;
    await res.body?.cancel();
    at = new URL(next, at);
  }
  throw new Error('the download was sent on too many times');
}

export const CAST_VOICES = Object.freeze([
  ['claire', 'Claire', 'en-US'], ['daniel', 'Daniel', 'en-US'], ['leo', 'Leo', 'en-US'], ['maya', 'Maya', 'en-US'],
  ['grace', 'Grace', 'en-US'], ['oliver', 'Oliver', 'en-GB'], ['nina', 'Nina', 'en-US'], ['victor', 'Victor', 'en-US'],
  ['emma', 'Emma', 'en-GB'], ['sam', 'Sam', 'en-US'], ['ruth', 'Ruth', 'en-US'], ['marcus', 'Marcus', 'en-US'],
].map(([id, name, lang]) => Object.freeze({ id, name, lang })));
export const MAX_TEXT = 4000;
export const MAX_HEAR_BYTES = 60 * 16_000 * 2; // a minute of 16 kHz mono 16-bit sound
/** What is understood: the model's names for it, and the letters that show the words are in another language. Japanese speakers mix in English. */
export const LANGUAGES = Object.freeze({
  en: { names: ['English'], other: /[\u0370-\u1dff\u2e80-\uffff]/ },
  ja: { names: ['Japanese', 'English'], other: /[\u0370-\u1dff\ua000-\uabff\uac00-\ud7ff]/ },
});

const UV = {
  file: 'uv.tar.gz', size: 19554683, sha256: '437a7d498dd6564d5bf986074249ba1fc600e73da55ae04d7bd4c24d5f149b95',
  url: 'https://github.com/astral-sh/uv/releases/download/0.10.11/uv-aarch64-apple-darwin.tar.gz',
};
const MODEL_URL = 'https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit/resolve/e7dd0585652209fa0d7783659aad4e8a324de11c/';
const LISTEN_URL = 'https://huggingface.co/mlx-community/Qwen3-ASR-0.6B-8bit/resolve/89e96d92ba34aca20b3e29fb10cc284097d1219f/';
const pinned = (folder, base, files) => files.map(([file, size, sha256]) => ({ file: `${folder}/${file}`, size, sha256, url: base + file }));
const FILES = [...pinned('model', MODEL_URL, [
  ['config.json', 5522, 'b14fba6bfd391968876248b843b095696b0188187a3d774a3bddc32544d15627'],
  ['generation_config.json', 245, 'f1b90b4513f3b34c62851049e2492d7b4c5940daf1276f89c82b8ef04127f3aa'],
  ['merges.txt', 1671839, '599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3'],
  ['model.safetensors', 2417320525, 'b965c581ccf6aa852a4124feeb7a8a111542ee7b213139368b4cc7ba7fd4728b'],
  ['model.safetensors.index.json', 78070, '9592a7c0ac3261a6211978416ef1796d3841225ac0ff0f9d6bfb5d1a6b49e5e9'],
  ['preprocessor_config.json', 127, 'efdde1022ea9d76928bf7a9cd53139138f5ba2e466e837f08f6105ab1af1c119'],
  ['speech_tokenizer/config.json', 2336, 'ee65bb901c876664ab8707c487157aa1a6ee57c65969b28fb5ec9dc211e68167'],
  ['speech_tokenizer/configuration.json', 76, '6bc26d64eb5024b4d1dab5a52371958b429256d6c9d59787f1f5294a54e0cebd'],
  ['speech_tokenizer/model.safetensors', 682293092, '836b7b357f5ea43e889936a3709af68dfe3751881acefe4ecf0dbd30ba571258'],
  ['speech_tokenizer/preprocessor_config.json', 234, 'fcb3805e597e786d4067706e602f6688524640f8d3396790e2e09b5942fcbdfb'],
  ['tokenizer_config.json', 7344, 'dc3c31c3bdaedd5016382bb3cbe07323026775ad51f5a4fb564505992ae4a670'],
  ['vocab.json', 2776833, 'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910'],
]), ...pinned('listen', LISTEN_URL, [
  ['chat_template.json', 1161, '75a8cfca24f00de72d796fbfed6858fc9614ef3dabd8696684cc3bc03a9c58ff'],
  ['config.json', 7187, '5d104a945fed08728ab010f12bf3ce5ab4d0794bba276d81bff5bd83ae9d2be0'],
  ['generation_config.json', 142, '1da527824d81e07118facff437e03f2e24a23311e3bdeb2368973fe77e5f275c'],
  ['merges.txt', 1671853, '8831e4f1a044471340f7c0a83d7bd71306a5b867e95fd870f74d0c5308a904d5'],
  ['model.safetensors', 1006229426, 'b5bfe4abc1b4c6e58b633096682ec2b6297298add1527119936107d211adf0e8'],
  ['model.safetensors.index.json', 71815, 'caa32ece76c395ba241533eb4aceb0efbc72488ef3d8d2fd3c677ce068dad57d'],
  ['preprocessor_config.json', 330, '45e120a4eda2c20c5d7f2ea9354e63536bf35e27aa573fb7cdf78017b378770d'],
  ['tokenizer_config.json', 12487, '4942d005604266809309cabc9f4e9cb89ce855d59b14681fdc0e1cc62ea26c4c'],
  ['vocab.json', 2776833, 'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910'],
])];
// Written last, so a half-finished install is never used. Change it when the pins above or requirements.txt change.
const INSTALLED = 'qwen3-tts-1.7b-base-8bit-1+asr-0.6b-8bit-1';
const DOWNLOAD_BYTES = UV.size + FILES.reduce((sum, f) => sum + f.size, 0);
const NEEDED_BYTES = 6e9; // the models, Python and its packages, and room to unpack them
const IDLE_MS = 10 * 60_000; // the loaded models hold about 5 GB of memory

// mlx runs on Apple silicon with macOS 14 (Darwin 23) or newer.
const SUPPORTED = process.platform === 'darwin' && process.arch === 'arm64' && Number.parseInt(os.release(), 10) >= 23;

const freeBytes = (dir) => { const s = fs.statfsSync(dir); return Number(s.bavail) * Number(s.bsize); };

/**
 * One voice per server. `dir` is its folder; the rest is replaced in tests.
 * @param {{ dir: string, supported?: boolean, files?: object[], uv?: object, free?: (dir: string) => number, fetchFile?: typeof fetchHttps, run?: typeof runCommand, startWorker?: () => import('node:child_process').ChildProcess, idleMs?: number }} opts
 */
export function createVoice({
  dir, supported = SUPPORTED,
  files = FILES, uv = UV, free = freeBytes, fetchFile = fetchHttps, run = runCommand, startWorker, idleMs = IDLE_MS,
}) {
  const at = (...parts) => path.join(dir, ...parts);
  const python = at('env', 'bin', 'python');
  let installing = null; // { abort, promise, done }
  let failure = null;

  // Python is looked for too: its links break when the data folder is moved. Installing again then keeps the model.
  const ready = () => { try { return fs.readFileSync(at('installed'), 'utf8') === INSTALLED && fs.existsSync(python); } catch { return false; } };

  function status() {
    const state = !supported ? 'unsupported' : installing ? 'installing' : ready() ? 'ready' : failure ? 'failed' : 'off';
    return {
      state,
      error: state === 'failed' ? failure : null,
      doneBytes: installing ? installing.done : 0,
      totalBytes: DOWNLOAD_BYTES,
      voices: state === 'ready' ? CAST_VOICES.map((v) => ({ ...v })) : [],
    };
  }

  /** Downloads one pinned file; one already there from an earlier try is kept only if it is whole. */
  async function download({ file, size, sha256, url }, job) {
    const target = at(file);
    const before = job.done;
    fs.mkdirSync(path.dirname(target), { recursive: true });
    // Only a checked file gets its final name, so its presence is the proof.
    if (!fs.existsSync(target)) {
      const res = await fetchFile(url, { signal: job.abort.signal }).catch((err) => {
        throw new Error(`The download failed: ${err?.code ?? err?.cause?.message ?? err.message}. Check the internet connection and try again.`);
      });
      if (!res.ok || !res.body) throw new Error(`The download of ${path.basename(file)} was refused (${res.status}).`);
      const hash = createHash('sha256');
      const count = new Transform({
        transform(chunk, _enc, next) {
          hash.update(chunk);
          job.done += chunk.length;
          next(job.done - before > size ? new Error(`${path.basename(file)} is larger than expected.`) : null, chunk);
        },
      });
      await pipeline(Readable.fromWeb(res.body), count, fs.createWriteStream(`${target}.part`), { signal: job.abort.signal });
      if (hash.digest('hex') !== sha256) throw new Error(`${path.basename(file)} is not the expected file.`);
      fs.renameSync(`${target}.part`, target);
    }
    job.done = before + size;
  }

  async function runTool(command, args, job) {
    const env = childEnv({ UV_CACHE_DIR: at('cache'), UV_PYTHON_INSTALL_DIR: at('python'), UV_NO_CONFIG: '1' });
    const r = await run(command, args, { cwd: dir, env, signal: job.abort.signal });
    if (r.code !== 0) throw new Error(`${path.basename(command)} ${args[0]} failed: ${String(r.stderr || '').trim().slice(-300)}`);
  }

  async function installAll(job) {
    fs.mkdirSync(dir, { recursive: true });
    // An earlier try leaves its downloads, and these count as room: else a try that broke off late could never be repeated.
    for (const old of ['env', 'cache']) await fs.promises.rm(at(old), { recursive: true, force: true }); // made again below
    job.abort.signal.throwIfAborted();
    const sizeOf = (file) => fs.statSync(file, { throwIfNoEntry: false })?.size ?? 0;
    const kept = [uv, ...files].reduce((sum, { file }) => sum + sizeOf(at(file)) + sizeOf(`${at(file)}.part`), 0);
    if (free(dir) + kept < NEEDED_BYTES) throw new Error('The natural voice needs 6 GB of free disk space.');
    await download(uv, job);
    await runTool('/usr/bin/tar', ['-xzf', at(uv.file), '-C', dir, '--strip-components', '1'], job);
    await runTool(at('uv'), ['venv', '--clear', '--managed-python', '--python', '3.11', at('env')], job);
    await runTool(at('uv'), ['pip', 'install', '--python', python, '--require-hashes', '--only-binary', ':all:', '-r', path.join(HERE, 'requirements.txt')], job);
    fs.rmSync(at('cache'), { recursive: true, force: true });
    for (const file of files) await download(file, job);
    if (job.abort.signal.aborted) throw new Error('Cancelled.');
    fs.writeFileSync(at('installed'), INSTALLED);
  }

  /** Starts the install in the background; `status()` tells how it goes. A second call while one runs changes nothing. */
  function install() {
    if (!supported) throw new VoiceError('VOICE_UNSUPPORTED', 'The natural voice needs a Mac with Apple silicon and macOS 14 or newer.', 409);
    if (installing || ready()) return;
    failure = null;
    const job = { abort: new AbortController(), done: 0 };
    installing = job;
    job.promise = installAll(job).catch((err) => {
      if (!job.abort.signal.aborted) failure = String(err?.message || err).slice(0, 400);
    }).finally(() => { installing = null; });
  }

  /** Stops an install or the speaking and deletes the whole folder. */
  async function remove() {
    if (installing) { installing.abort.abort(); await installing.promise; }
    stop();
    failure = null;
    // First, so a delete that stops halfway leaves nothing that looks installed.
    fs.rmSync(at('installed'), { force: true });
    await fs.promises.rm(dir, { recursive: true, force: true });
  }

  // ---- speaking and listening -----------------------------------------------------------------------------------------------------
  let worker = null; // { child, jobs: Map<id, { onAudio?, resolve, reject }>, idle }
  let lastId = 0;

  const spawnSpeaker = startWorker ?? (() => spawn(python, ['-I', '-B', path.join(HERE, 'speak.py'), at('model'), CAST, at('listen')], {
    cwd: dir, env: childEnv({ HF_HUB_OFFLINE: '1' }), stdio: ['pipe', 'pipe', 'pipe'],
  }));

  function stop() {
    const w = worker;
    worker = null;
    if (!w) return;
    clearTimeout(w.idle);
    w.child.kill('SIGKILL'); // it holds nothing worth saving, and the model ignores SIGTERM while it computes
    for (const job of w.jobs.values()) job.reject(new VoiceError('VOICE_STOPPED', 'The natural voice stopped.', 503));
    w.jobs.clear();
  }

  function start() {
    const child = spawnSpeaker();
    const w = { child, jobs: new Map(), idle: undefined };
    let stderr = '';
    const gone = (why) => {
      if (worker === w) worker = null;
      clearTimeout(w.idle);
      for (const job of w.jobs.values()) job.reject(new VoiceError('VOICE_FAILED', `The natural voice stopped: ${why}`.slice(0, 400), 502));
      w.jobs.clear();
    };
    child.on('error', (err) => gone(err.message));
    child.on('close', (code) => gone(stderr.trim().split('\n').pop() || `exit ${code}`));
    child.stdin.on('error', () => {}); // the close above tells why
    child.stderr.on('data', (d) => { stderr = (stderr + d).slice(-2000); });
    readline.createInterface({ input: child.stdout }).on('line', (line) => {
      let m;
      try { m = JSON.parse(line); } catch { return; }
      const job = w.jobs.get(m.id);
      if (!job) return;
      if (typeof m.pcm === 'string') { job.onAudio?.(m.pcm); return; }
      w.jobs.delete(m.id);
      if (w.jobs.size === 0) { w.idle = setTimeout(stop, idleMs); w.idle.unref?.(); }
      if (m.error) job.reject(new VoiceError('VOICE_FAILED', String(m.error), 502));
      else job.resolve(m);
    });
    return w;
  }

  /** Gives the worker one job. Resolves at its end, or with nothing when `signal` stops it. */
  function ask(body, { onAudio, signal }) {
    if (installing || !supported || !ready()) return Promise.reject(new VoiceError('VOICE_NOT_INSTALLED', 'The natural voice is not installed.', 409));
    if (signal?.aborted) return Promise.resolve();
    worker ??= start();
    const w = worker;
    clearTimeout(w.idle);
    const id = ++lastId;
    return new Promise((resolve, reject) => {
      const cancel = () => {
        // Its job stays listed until the worker reports the end, so the idle clock starts at the right time.
        const job = w.jobs.get(id);
        if (!job) return;
        job.onAudio = undefined;
        w.child.stdin.write(`${JSON.stringify({ cancel: id })}\n`);
        resolve();
      };
      const settle = (fn) => (value) => { signal?.removeEventListener('abort', cancel); fn(value); };
      w.jobs.set(id, { onAudio, resolve: settle(resolve), reject: settle(reject) });
      signal?.addEventListener('abort', cancel, { once: true });
      w.child.stdin.write(`${JSON.stringify({ id, ...body })}\n`);
    });
  }

  /** Speaks one text. `onAudio(base64)` gets 24 kHz mono 16-bit sound as it is made. */
  const speak = async ({ text, voice, onAudio, signal }) => { await ask({ text, voice }, { onAudio, signal }); };
  /**
   * The words in `pcm` (base64, 16 kHz mono 16-bit) in one of LANGUAGES, "" when nobody speaks it. The model listens freely
   * first: told a language, it finds words in a cough or in silence. When it takes a short or accented word for another
   * language ("No." for "Não."), it listens again and is told which one.
   */
  async function hear({ pcm, language, signal }) {
    const { names, other } = LANGUAGES[language];
    let said = await ask({ hear: pcm }, { signal });
    if (said?.heard && !names.includes(said.language)) said = await ask({ hear: pcm, language: names[0] }, { signal });
    return said?.heard && !other.test(said.heard) ? said.heard : '';
  }

  return { status, install, remove, speak, hear, stop: () => { installing?.abort.abort(); stop(); }, installed: () => installing?.promise ?? Promise.resolve() };
}
