import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createVoiceSession } from '../web/session.js';
import { FRAME } from '../web/segmenter.js';

const tick = () => new Promise((r) => setTimeout(r, 0));
const settle = async () => { for (let i = 0; i < 8; i++) await tick(); };
const frame = (level) => Float32Array.from({ length: FRAME }, (_, i) => (i % 2 ? level : -level));

/** A session with a room made of frames, a listener that hears what it is told, and a voice that talks until `finish()`. */
async function room(over = {}) {
  const r = { said: [], next: [], open: 0, clock: 0, texts: [], talking: null, auto: true };
  const session = createVoiceSession({
    openMic: async (on) => { r.mic = on; r.open += 1; return () => { r.open -= 1; }; },
    hear: async (_sound, language) => { r.language = language; return r.next.shift() ?? ''; },
    voice: {
      unlock() {},
      speak: (text) => { r.said.push(text); return r.auto ? Promise.resolve(r.speaks ? r.speaks() : true) : new Promise((done) => { r.talking = done; }); },
      cancel() { const done = r.talking; r.talking = null; done?.(); },
    },
    onText: (text, info) => { r.texts.push(text); r.signal = info.signal; return 'All right.'; },
    now: () => r.clock,
    ...over,
  });
  r.session = session;
  r.push = (level, count) => { for (let i = 0; i < count; i++) { r.clock += 32; r.mic.onFrame(frame(level)); } };
  r.finish = async () => { const done = r.talking; r.talking = null; done?.(); await settle(); };
  r.user = async (text) => { r.clock += 1000; r.next.push(text); r.push(0.001, 15); r.push(0.2, 40); r.push(0.001, 40); await settle(); };
  r.next.push('');
  await session.start();
  await settle();
  r.said.length = 0;
  return r;
}

test('the words go to the agent, its answer is read, and every way out closes the microphone', async () => {
  const r = await room();
  assert.equal(r.open, 1);
  await r.user('Where is the login?');
  assert.deepEqual(r.texts, ['Where is the login?']);
  assert.deepEqual(r.said, ['All right.']);
  await r.session.mute(true);
  assert.equal(r.open, 0);
  await r.session.mute(false);
  assert.equal(r.open, 1);
  await r.user('Voice off.');
  assert.deepEqual([r.open, r.session.get().phase], [0, 'off']);
});

test('a microphone that opens after voice mode was turned off is closed at once', async () => {
  let give; let closed = 0;
  const session = createVoiceSession({ openMic: () => new Promise((done) => { give = () => done(() => { closed += 1; }); }), hear: async () => '', voice: { unlock() {}, speak: async () => {}, cancel() {} }, onText: () => '' });
  void session.start();
  session.stop();
  give();
  await settle();
  assert.equal(closed, 1);
});

test('talking stops the voice; a cough lets it go on', async () => {
  const r = await room();
  r.auto = false;
  await r.user('Tell me about it.');
  assert.equal(r.said.length, 1);
  await r.user('');
  assert.deepEqual(r.said, ['All right.', 'All right.']); // held, and said after all
  await r.user('Something else.');
  assert.deepEqual(r.texts, ['Tell me about it.', 'Something else.']);
  r.session.stop();
});

test('"stop" ends the agent, and its late words are not read', async () => {
  let more;
  const r = await room({ async *onText() { yield 'First part. '; await new Promise((d) => { more = d; }); yield 'Second part. '; } });
  await r.user('Explain it.');
  await r.user('Stop.');
  more();
  await settle();
  assert.deepEqual(r.said, ['First part.', 'Stopped.']);
  r.session.stop();
});

test('an own command runs, and one that asks waits for the yes', async () => {
  const ran = [];
  const r = await room({ command: (t) => (t === 'Add milk.' ? { say: 'Milk is on the list.', run: () => { ran.push('add'); } } : t === 'Clear it.' ? { ask: 'All of it goes. Shall I?', run: () => { ran.push('clear'); } } : null) });
  await r.user('Add milk.');
  await r.user('Clear it.');
  assert.deepEqual(ran, ['add']);
  await r.user('No.');
  await r.user('Clear it.');
  await r.user('Yes.');
  assert.deepEqual(ran, ['add', 'clear']);
  await r.user('Clear it.');
  r.clock += 61_000; // the question is old by now
  await r.user('Yes.');
  assert.deepEqual(ran, ['add', 'clear']);
  r.session.stop();
});

test('a yes begun before the question was heard to its end does not count', async () => {
  const r = await room();
  r.auto = false;
  let answer;
  void r.session.ask('The app wants to write a file. Shall it?').then((a) => { answer = a; });
  await settle();
  await r.user('Yes.');
  assert.equal(answer, undefined);
  assert.equal(r.said.length, 2); // asked again
  await r.finish();
  await r.user('Yes.');
  assert.equal(answer, true);
  r.session.stop();
});

test('what needs a click can only be refused; questions come one after the other', async () => {
  const r = await room();
  const answers = [];
  void r.session.ask('Delete the project?', { needsClick: true }).then((a) => answers.push(['first', a]));
  void r.session.ask('Save the file?').then((a) => answers.push(['second', a]));
  await settle();
  await r.user('Yes.');
  assert.deepEqual(answers, []);
  assert.equal(r.session.get().waits, 'click');
  await r.user('No.');
  await r.user('Yes.');
  assert.deepEqual(answers, [['first', false], ['second', true]]);
  const click = new AbortController();
  const clicked = r.session.ask('Send it?', { signal: click.signal });
  click.abort();
  assert.equal(await clicked, null);
  r.session.stop();
});

test('buttons: what only shows is pressed, others are asked, the risky ones stay with the hand', async () => {
  const pressed = [];
  const how = { sort: 'now', theme: 'ask', delete: 'click' };
  const r = await room({ control: ({ name }) => (how[name] ? { label: name, how: how[name], run: () => { pressed.push(name); return true; } } : null) });
  await r.user('Press sort.');
  await r.user('Press theme.');
  assert.deepEqual(pressed, ['sort']);
  await r.user('Yes.');
  await r.user('Press delete.');
  await r.user('Yes.');
  assert.deepEqual(pressed, ['sort', 'theme']);
  assert.match(r.said.at(-1), /All right|by hand/);
  await r.user('Open the door.'); // nothing has that name: the agent's
  assert.equal(r.texts.at(-1), 'Open the door.');
  r.session.stop();
});

test('its own voice in the microphone is no message', async () => {
  const r = await room({ onText: (t) => { r.texts.push(t); return 'The login is checked in the server file.'; } });
  r.auto = false;
  await r.user('Where is the login?');
  await r.user('login is checked in the server');
  assert.equal(r.texts.length, 1);
  r.session.stop();
});

test('Japanese is understood only after the change, and the choice is kept', async () => {
  const kept = [];
  const r = await room({ saveLanguage: (l) => kept.push(l) });
  await r.user('Switch to Japanese.');
  assert.deepEqual([kept, r.said], [['ja'], ['これからは日本語がわかります。']]);
  await r.user('こんにちは、元気ですか。');
  assert.equal(r.language, 'ja');
  r.session.stop();
});

test('without a listener it says why and closes the microphone', async () => {
  let open = 0;
  const session = createVoiceSession({ openMic: async () => { open += 1; return () => { open -= 1; }; }, hear: async () => { throw new Error('The voice is not installed.'); }, voice: { unlock() {}, speak: async () => {}, cancel() {} }, onText: () => '' });
  await session.start();
  await settle();
  assert.deepEqual([session.get().phase, session.get().error, open], ['off', 'The voice is not installed.', 0]);
});

test('a question that could not be read aloud cannot be approved', async () => {
  const r = await room();
  let works = false;
  const session = r.session;
  let answer;
  r.speaks = () => works;
  void session.ask('Shall it write the file?').then((a) => { answer = a; });
  await settle();
  await r.user('Yes.');
  assert.equal(answer, undefined);
  assert.match(session.get().error, /read aloud/);
  works = true;
  await r.user('Hello there my friend.'); // any words: it is read again
  await r.user('Yes.');
  assert.equal(answer, true);
  session.stop();
});

test('the echo of its own question is no yes', async () => {
  const r = await room();
  let answer;
  void r.session.ask('Shall I wait, or go ahead?').then((a) => { answer = a; });
  await settle();
  r.next.push('Go ahead.');
  r.push(0.2, 8); // at once, the tail of the voice in the room
  r.push(0.2, 30);
  r.push(0.001, 40);
  await settle();
  assert.equal(answer, undefined);
  await r.user('Yes.');
  assert.equal(answer, true);
  r.session.stop();
});

test('"stop" refuses what waits; a later okay means nothing', async () => {
  const r = await room();
  let answer;
  void r.session.ask('Delete all of it?').then((a) => { answer = a; });
  await settle();
  await r.user('Cancel.');
  assert.equal(answer, false);
  r.session.stop();
});

test('"repeat" reads the question again and keeps it', async () => {
  const ran = [];
  const r = await room({ command: (t) => (t === 'Clear it.' ? { ask: 'All goes. Shall I?', run: () => { ran.push('clear'); } } : null) });
  await r.user('Clear it.');
  await r.user('Repeat.');
  assert.deepEqual(r.said, ['All goes. Shall I?', 'All goes. Shall I?']);
  await r.user('Yes.');
  assert.deepEqual(ran, ['clear']);
  r.session.stop();
});

test('nothing runs any more after voice mode was turned off', async () => {
  const ran = [];
  let give;
  const r = await room({ command: () => new Promise((done) => { give = done; }) });
  await r.user('Add milk.');
  r.session.stop();
  give({ run: () => { ran.push('add'); } });
  await settle();
  assert.deepEqual([ran, r.texts], [[], []]);
});

test('a microphone that fails late does not end the next session', async () => {
  const opens = [];
  const r = await room({ openMic: () => new Promise((done, fail) => { opens.push({ done: () => done(() => {}), fail }); if (opens.length !== 2) opens.at(-1).done(); }) });
  await r.session.mute(true);
  void r.session.mute(false);
  r.session.stop();
  void r.session.start();
  await settle();
  opens[1].fail(new Error('gone'));
  await settle();
  assert.deepEqual([r.session.get().phase, r.session.get().error], ['listening', null]);
  r.session.stop();
});
