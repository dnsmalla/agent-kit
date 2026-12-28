// The routes on a real local server with a fake voice, and the voice's own process with a fake worker: nothing is downloaded.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { createServer, request } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, before, test } from 'node:test';
import { createVoiceRoutes } from '../server/routes.mjs';
import { createVoice, VoiceError } from '../server/voice.mjs';
import { createVoiceClient, createSpeech } from '../web/client.js';

const calls = [];
let speaks = async ({ onAudio }) => { onAudio('AAAA'); onAudio('AAEA'); };
const voice = {
  status: () => ({ state: 'ready' }), install: () => { calls.push('install'); }, remove: async () => { calls.push('remove'); },
  hear: async ({ pcm, language }) => { calls.push(['hear', pcm.length, language]); return 'hello'; }, speak: (job) => speaks(job),
};
let server, base, port;
before(async () => {
  const handle = createVoiceRoutes(voice, { origins: ['tauri://localhost'] });
  server = createServer(async (req, res) => { if (!await handle(req, res)) res.writeHead(418).end(); });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  port = server.address().port;
  base = `http://127.0.0.1:${port}/voice`;
});
after(() => { server.closeAllConnections(); server.close(); });
const status = (method, path, headers = {}, body) => new Promise((resolve, reject) => { request({ host: '127.0.0.1', port, method, path, headers }, (res) => { res.resume(); resolve(res.statusCode); }).on('error', reject).end(body); });

test('another site, or another name for this computer, may not use the voice', async () => {
  calls.length = 0;
  assert.equal(await status('POST', '/voice/install', { origin: 'https://evil.example' }), 403);
  assert.equal(await status('POST', '/voice/install', { host: 'evil.example' }), 403);
  assert.equal(await status('GET', '/voice', { 'sec-fetch-site': 'cross-site' }), 403);
  assert.deepEqual(calls, []);
  assert.equal(await status('POST', '/voice/install', { origin: `http://127.0.0.1:${port}` }), 202);
  assert.equal(await status('DELETE', '/voice', { origin: 'tauri://localhost' }), 200);
  assert.deepEqual(calls, ['install', 'remove']);
  assert.equal(await status('GET', '/voicemail'), 418); // the app's own route
  assert.equal(await status('GET', '/voice/x'), 404);
});

test('hearing: words back, and nothing that is not sound gets to the voice', async () => {
  calls.length = 0;
  const client = createVoiceClient({ base });
  assert.equal(await client.hear(new Float32Array(16), 'en'), 'hello');
  for (const body of [{ pcm: 'x y', language: 'en' }, { pcm: 'AAA=', language: 'toString' }, { pcm: 'AA==', language: 'en' }, { language: 'en' }, []]) assert.equal(await status('POST', '/voice/hear', {}, JSON.stringify(body)), 400, JSON.stringify(body));
  assert.equal(await status('POST', '/voice/hear', {}, 'x'.repeat(4_000_000)), 413);
  assert.equal(calls.length, 1);
});

test('speaking: the pieces arrive, and a failure is an error before the first sound and after it', async () => {
  const client = createVoiceClient({ base });
  const all = async () => { const got = []; for await (const p of client.speak('Hello.', 'claire')) got.push(p); return got; };
  assert.deepEqual(await all(), ['AAAA', 'AAEA']);
  speaks = async () => { throw new VoiceError('VOICE_FAILED', 'No voice today.', 502); };
  await assert.rejects(all(), /No voice today/);
  speaks = async ({ onAudio }) => { onAudio('AAAA'); throw new VoiceError('VOICE_FAILED', 'It broke.', 502); };
  await assert.rejects(all(), /It broke/);
  assert.equal(await status('POST', '/voice/speak', {}, JSON.stringify({ text: 'x', voice: 'nobody' })), 400);
});

test('a line the voice cannot say is said by the system; a cancelled one ends', async () => {
  const system = { said: [], say: async (t) => { system.said.push(t); return true; }, cancel() {} };
  const sound = { add() {}, left: () => 0, stop() {} };
  const speaker = { unlock() {}, open: () => sound };
  const broken = createSpeech({ client: { async *speak() { throw new Error('no'); } }, voice: () => 'claire', speaker, system });
  assert.equal(await broken.speak('One.'), true);
  assert.deepEqual(system.said, ['One.']);
  const endless = createSpeech({ client: { async *speak(_t, _v, signal) { yield 'AAAA'; await once(signal, 'abort'); } }, voice: () => 'claire', speaker, system });
  const line = endless.speak('Two.');
  endless.cancel();
  assert.equal(await line, false);
  const half = createSpeech({ client: { async *speak() { yield 'AAAA'; throw new Error('it broke'); } }, voice: () => 'claire', speaker, system });
  assert.equal(await half.speak('Three.'), false); // only a part was heard
  const whole = createSpeech({ client: { async *speak() { yield 'AAAA'; } }, voice: () => 'claire', speaker, system });
  assert.equal(await whole.speak('Four.'), true);
  assert.deepEqual(system.said, ['One.']);
});

test('a voice that is not installed says so and starts nothing', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'voice-'));
  try {
    const none = createVoice({ dir: join(dir, 'v'), supported: true, startWorker: () => spawn('false') });
    assert.equal(none.status().state, 'off');
    await assert.rejects(none.hear({ pcm: 'AAAA', language: 'en' }), { code: 'VOICE_NOT_INSTALLED' });
    assert.equal(createVoice({ dir, supported: false }).status().state, 'unsupported');
    assert.equal(existsSync(join(dir, 'v')), false);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
