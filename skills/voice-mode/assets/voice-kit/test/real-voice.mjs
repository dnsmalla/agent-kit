// The real models on this Mac, offline: the kit's voices say things, the listening model hears them. It needs the voices
// (VOICE_DIR) and about 5 GB of free memory. It cannot tell how a person, a room or a loudspeaker sounds.
//   node test/real-voice.mjs            the commands, in English and Japanese
//   node test/real-voice.mjs --chrome   the example app in a real, muted Chrome window without a screen, used by voice only
//   node test/real-voice.mjs --app http://127.0.0.1:4100/ '#voice' "How many are there? => three" "Press delete. => by hand"
//       your own running app: its address, its voice button, then what to say; after "=>" what must be said back or shown in
//       the panel. It prints both for every phrase, turns voice mode off by voice, and looks whether the microphone closed.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createVoice } from '../server/voice.mjs';
import { pcmOf } from '../web/mic.js';
import { parseCommand } from '../web/words.js';

const kit = fileURLToPath(new URL('..', import.meta.url));
const dir = process.env.VOICE_DIR || join(kit, '.voice');
const voice = createVoice({ dir, fetchFile: () => { throw new Error('this check downloads nothing'); } });
if (voice.status().state !== 'ready') { console.error(`The voices are not installed in ${dir}. Start the example once and press Download, or set VOICE_DIR.`); process.exit(2); }

let bad = 0;
const report = (ok, said, got) => { if (!ok) bad += 1; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${said}  ->  ${got || '(nothing)'}`); };

/** The voice's 24 kHz as the microphone's 16 kHz, with a moment of silence around it. */
async function spoken(text, speaker) {
  const pieces = [];
  await voice.speak({ text, voice: speaker, onAudio: (p) => pieces.push(Buffer.from(p, 'base64')) });
  const pcm = Buffer.concat(pieces);
  const at = (i) => (i * 2 + 1 < pcm.length ? pcm.readInt16LE(i * 2) / 32768 : 0);
  const length = Math.floor(pcm.length / 3);
  const out = new Float32Array(length + 12_800);
  for (let i = 0; i < length; i++) { const x = i * 1.5, n = Math.floor(x); out[i + 6400] = at(n) + (at(n + 1) - at(n)) * (x - n); }
  return pcmOf(out);
}

async function models() {
  const phrases = {
    en: ['Stop.', 'Be quiet.', 'Say that again.', 'Yes.', 'Yes, please.', 'No.', 'Stop listening.', 'Turn off voice mode.', 'Press reload.', 'Open the settings page.', 'Switch to Japanese.', 'Can you open the graph page?'],
    ja: ['ストップ。', '静かにして。', 'もう一度言って。', 'はい。', 'いいえ。', '設定を開いて。', '英語に切り替えて。'],
  };
  for (const [language, list] of Object.entries(phrases)) for (const [i, text] of list.entries()) {
    const heard = await voice.hear({ pcm: await spoken(text, language === 'ja' ? 'maya' : ['claire', 'daniel'][i % 2]), language });
    report(JSON.stringify(parseCommand(heard, language)) === JSON.stringify(parseCommand(text, language)), text, heard);
  }
  for (const [name, level] of [['silence', 0], ['the hiss of a room', 0.004]]) {
    const heard = await voice.hear({ pcm: pcmOf(Float32Array.from({ length: 32_000 }, () => (Math.random() - 0.5) * level)), language: 'en' });
    report(heard === '', `(${name})`, heard);
  }
}

/** `own`: { url, button, phrases } of a running app; else the kit's example is started and used. */
async function chrome(own) {
  const sounds = {};
  for (const [text, speaker] of own ? [...own.phrases.map((p, i) => [p.text, /[\u3040-\u30ff\u4e00-\u9fff]/.test(p.text) ? 'maya' : ['claire', 'daniel'][i % 2]]), ['Voice off.', 'claire']] : [['Add milk.', 'claire'], ['Press sort.', 'daniel'], ['Clear the list.', 'claire'], ['No.', 'daniel'], ['Yes.', 'claire'], ['Type blue shoes into the search box.', 'daniel'], ['What is on the list?', 'claire'], ['Press delete everything.', 'claire'], ['Switch to Japanese.', 'daniel'], ['音声モードを終了して。', 'maya']]) sounds[text] = await spoken(text, speaker);
  voice.stop(); // the app runs its own
  const profile = mkdtempSync(join(tmpdir(), 'voice-chrome-'));
  const app = own ? null : spawn(process.execPath, [join(kit, 'example/server.mjs')], { env: { ...process.env, VOICE_DIR: dir }, stdio: ['ignore', 'pipe', 'inherit'] });
  let browser, ws;
  const interrupted = () => { browser?.kill(); app?.kill(); process.exit(1); };
  process.once('SIGINT', interrupted).once('SIGTERM', interrupted);
  try {
    const url = own?.url ?? await new Promise((done, fail) => { app.stdout.once('data', (d) => done(String(d).trim())); app.once('exit', () => fail(new Error('the example did not start'))); });
    // The page's microphone is a sound source this check fills; the fake device proves that the real call is made and ended.
    browser = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--mute-audio', '--no-first-run', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
    const wait = async (what, look, ms = 90_000) => { for (const end = Date.now() + ms; ;) { const v = await look(); if (v) return v; if (Date.now() > end) throw new Error(`waited in vain for: ${what}`); await new Promise((r) => setTimeout(r, 100)); } };
    const port = await wait('Chrome', () => existsSync(join(profile, 'DevToolsActivePort')) && readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0], 30_000);
    const page = await wait('a page', async () => (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'), 10_000);
    ws = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((done, fail) => { ws.onopen = done; ws.onerror = fail; });
    let id = 0;
    const waiting = new Map();
    ws.onmessage = (e) => {
      const m = JSON.parse(e.data);
      if (m.id) { waiting.get(m.id)?.(m); waiting.delete(m.id); }
      if (m.method === 'Runtime.exceptionThrown') report(false, 'no error in the page', m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    };
    const send = (method, params = {}) => new Promise((done, fail) => {
      const mine = ++id;
      const timer = setTimeout(() => { waiting.delete(mine); fail(new Error(`Chrome did not answer: ${method} ${params.expression?.slice(0, 80) ?? ''}`)); }, 15_000);
      waiting.set(mine, (m) => { clearTimeout(timer); done(m); });
      ws.send(JSON.stringify({ id: mine, method, params }));
    });
    const js = async (expression) => { const { result } = (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })); if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description); return result.result.value; };
    const clickOn = async (selector) => {
      const { x, y } = await js(`(() => { const r = document.querySelector('${selector}').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
      for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
      return { x, y };
    };
    await send('Runtime.enable');
    await send('Page.enable');
    await send('Page.addScriptToEvaluateOnNewDocument', { source: `
      const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
      window.mics = [];
      window.said = [];
      const send = window.fetch.bind(window);
      window.fetch = (to, init) => { if (window.pretend && /\\/voice$/.test(String(to))) return Promise.resolve(Response.json(window.pretend)); if (/\\/speak$/.test(String(to?.url ?? to)) && typeof init?.body === 'string') { try { said.push(JSON.parse(init.body).text); } catch {} } return send(to, init); };
      navigator.mediaDevices.getUserMedia = async (want) => {
        const device = await real(want); window.mics.push(device.getTracks()[0]);
        const ctx = window.room ??= new AudioContext(); await ctx.resume();
        window.out = ctx.createMediaStreamDestination();
        const [track] = window.out.stream.getTracks(); const stop = track.stop.bind(track);
        track.stop = () => { stop(); device.getTracks()[0].stop(); };
        return window.out.stream;
      };
      window.talk = async (pcm) => {
        const bytes = Uint8Array.from(atob(pcm), (c) => c.charCodeAt(0)), s = Float32Array.from(new Int16Array(bytes.buffer), (v) => v / 32768);
        const b = room.createBuffer(1, s.length, 16000); b.copyToChannel(s, 0);
        const n = room.createBufferSource(); n.buffer = b; n.connect(out); n.start();
        await new Promise((r) => { n.onended = r; });
      };` });
    await send('Page.navigate', { url });
    if (!own) await wait('the example', () => js('!!window.app'), 10_000);
    const state = () => js('app.session.get()');
    const quiet = () => wait('voice mode to listen', async () => { const s = await state(); if (s.error) throw new Error(s.error); return s.phase === 'listening'; });
    const list = () => js(`[...document.querySelectorAll('#tasks li')].map((l) => l.textContent).join(',')`);
    const say = async (text) => { await js(`talk('${sounds[text]}')`); };
    const step = async (text, what, look) => {
      const from = Date.now();
      await say(text);
      let ok = true;
      try { await wait(what, look, 30_000); } catch { ok = false; }
      report(ok, text, `${what} (${((Date.now() - from) / 1000).toFixed(1)} s, heard "${(await state()).heard}")`);
      if ((await state()).phase !== 'off') await quiet();
    };

    async function ownApp() {
      const phase = () => js(`document.querySelector('.vm-circle')?.dataset.phase`);
      const shown = () => js(`['.vm-heard', '.vm-state'].map((c) => document.querySelector(c)?.textContent).filter(Boolean).join(' ')`);
      const rest = () => wait('voice mode to listen', async () => { if (await js(`/Download/.test(document.querySelector('.vm-panel:not([hidden])')?.innerText ?? '')`)) throw new Error('This app has no voices yet: press Download in it, or start it with the folder that has them'); const p = await js(`document.querySelector('.vm-problem')?.textContent`); if (p) throw new Error(p); return await phase() === 'listening'; });
      await clickOn(own.button);
      await rest().catch(async (e) => { throw new Error(`${e.message}. The page shows: ${await js(`document.querySelector('.vm-float')?.outerHTML.replace(/<svg.*?<\\/svg>/s, '').slice(0, 600) ?? 'no circle'`)}`); });
      report(await js('mics.at(-1)?.readyState === "live"'), `a click on ${own.button}`, 'the microphone is open');
      for (const { text, want } of own.phrases) {
        await js('said.length = 0');
        await say(text);
        await new Promise((r) => setTimeout(r, 1200)); // the silence that ends an utterance
        await wait('an answer', async () => await phase() === 'listening' && (await js('said.length') > 0 || !/Understanding|Hearing/.test(await shown())), 45_000);
        await rest();
        const got = `${(await js('said')).join(' ')} [${await shown()}]`;
        report(!want || got.toLowerCase().includes(want.toLowerCase()), text, got);
      }
      await say('Voice off.');
      await wait('voice mode to end', async () => await phase() === 'off', 30_000);
      report(await js('mics.every((m) => m.readyState === "ended")'), 'Voice off.', 'the microphone is closed');
    }

    if (own) { await wait(`the button ${own.button} and voice mode in the page (mountVoice)`, () => js(`!!document.querySelector('.vm-float') && !!document.querySelector(${JSON.stringify(own.button)})`), 10_000); await ownApp(); return; }

    // Without the voices: the panel offers them, also after Escape, and is gone once voice mode starts.
    const panelText = () => js(`document.querySelector('.vm-float').hidden || document.querySelector('.vm-panel').hidden ? '' : document.querySelector('.vm-panel').innerText`);
    await js(`window.pretend = { state: 'off', error: null, doneBytes: 0, totalBytes: 4.1e9, voices: [] }`);
    await clickOn('#voice');
    const offered = await wait('the offer', panelText, 5_000);
    await js(`document.querySelector('.vm-panel').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
    const closed = await panelText();
    await clickOn('#voice');
    report(/4\.1 GB/.test(offered) && closed === '' && /4\.1 GB/.test(await wait('the offer again', panelText, 5_000)), 'without the voices', 'the panel offers the download, and again after Escape');
    await js('window.pretend = null');

    await clickOn('#voice');
    await quiet();
    report(await panelText() === '', 'voice mode starts', 'the panel is closed');
    report(await js('mics.length === 1 && mics[0].readyState === "live"'), 'a click on the button', 'the microphone is open');
    await step('Add milk.', 'milk is on the list', async () => (await list()) === 'bread,apples,milk');
    await step('Press sort.', 'it asks first', async () => (await state()).waits === 'yes-no' && (await list()) === 'bread,apples,milk');
    await step('Yes.', 'the list is sorted', async () => (await list()) === 'apples,bread,milk');
    await step('Type blue shoes into the search box.', 'the search has the words', () => js(`/^blue shoes$/i.test(document.getElementById('search').value)`));
    await step('What is on the list?', 'the agent got the question', () => js(`/what is on the list/i.test(document.getElementById('log').textContent)`));
    await step('Press delete everything.', 'it is only named', async () => /delete everything is one to press by hand/i.test(await js('said.at(-1)')) && (await list()) === 'apples,bread,milk');
    await step('Clear the list.', 'it asks first', async () => (await state()).waits === 'yes-no' && (await list()) !== '');
    await step('No.', 'nothing was cleared', async () => (await state()).waits === null && (await list()) === 'apples,bread,milk');
    await step('Clear the list.', 'it asks again', async () => (await state()).waits === 'yes-no');
    await step('Yes.', 'the list is empty', async () => (await list()) === '');

    // The circle: a drag moves it, a click opens the settings, the place is kept.
    const at = () => js(`(() => { const r = document.querySelector('.vm-circle').getBoundingClientRect(); return { x: r.x, y: r.y, open: !document.querySelector('.vm-panel').hidden }; })()`);
    const was = await at();
    const grab = { x: was.x + 22, y: was.y + 22 };
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...grab, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: grab.x - 300, y: grab.y - 100, button: 'left', buttons: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: grab.x - 300, y: grab.y - 100, button: 'left', clickCount: 1 });
    const now = await at();
    report(Math.abs(was.x - 300 - now.x) < 2 && Math.abs(was.y - 100 - now.y) < 2 && !now.open, 'drag the circle', `it moved by ${Math.round(now.x - was.x)}, ${Math.round(now.y - was.y)}`);
    await clickOn('.vm-circle');
    report((await at()).open, 'click the circle', 'the settings are open');
    if (process.env.SHOT) { const { writeFileSync } = await import('node:fs'); writeFileSync(process.env.SHOT, Buffer.from((await send('Page.captureScreenshot')).result.data, 'base64')); }
    await clickOn('.vm-panel button.vm-btn'); // Mute
    report(await js('app.session.get().phase === "muted" && mics.at(-1).readyState === "ended"'), 'Mute', 'the microphone is closed');
    await clickOn('.vm-panel button.vm-btn');
    await quiet();
    report(await js('mics.length === 2 && mics[1].readyState === "live"'), 'Unmute', 'it is open again');
    await step('Switch to Japanese.', 'the language is Japanese', async () => (await state()).language === 'ja');
    await step('音声モードを終了して。', 'voice mode is off', async () => (await state()).phase === 'off');
    report(await js('mics.every((m) => m.readyState === "ended") && document.querySelector(".vm-float").hidden'), 'after that', 'the microphone is closed and the circle is gone');
  } finally {
    ws?.close();
    for (const p of [browser, app]) if (p && p.exitCode === null) { const over = new Promise((r) => { p.once('exit', r); }); p.kill(); await Promise.race([over, new Promise((r) => setTimeout(r, 5000))]); }
    rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}

const at = process.argv.indexOf('--app');
const [url, button, ...phrases] = at < 0 ? [] : process.argv.slice(at + 1);
if (at >= 0 && (!URL.canParse(url) || !button)) { console.error('--app needs the address, the button (a CSS selector) and what to say.'); process.exit(2); }
try {
  if (url) await chrome({ url, button, phrases: phrases.map((p) => { const [text, want] = p.split('=>').map((s) => s.trim()); return { text, want }; }) });
  else await (process.argv.includes('--chrome') ? chrome() : models());
}
catch (e) { report(false, 'the check itself', e.message); }
finally { voice.stop(); }
console.log(bad === 0 ? '\nEverything was understood.' : `\n${bad} went wrong.`);
process.exitCode = bad === 0 ? 0 : 1;
