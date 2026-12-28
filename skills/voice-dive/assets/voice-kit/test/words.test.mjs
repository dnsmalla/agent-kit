import assert from 'node:assert/strict';
import { test } from 'node:test';
import { isFiller, MESSAGES, parseCommand, withoutName } from '../web/words.js';

test('a command is the whole utterance', () => {
  for (const [said, kind] of [['Stop.', 'stop'], ['Yes, please.', 'yes'], ['No.', 'no'], ['Be quiet.', 'quiet'], ['Say that again.', 'repeat'], ['Voice off.', 'off'], ['はい。', 'yes'], ['止めて。', 'stop'], ['Can you stop?', 'stop']]) assert.equal(parseCommand(said, 'en')?.kind, kind, said);
  for (const said of ['Stop the server when the tests fail.', 'Yes, but only the first one.', 'Can you do it?', 'What does stop mean?']) assert.equal(parseCommand(said, 'en'), null, said);
});

test('buttons, fields and the language', () => {
  assert.deepEqual(parseCommand('Can you press reload for me?', 'en'), { kind: 'press', name: 'reload' });
  assert.deepEqual(parseCommand('Open the Settings page.', 'en'), { kind: 'press', name: 'settings' });
  assert.deepEqual(parseCommand('Type Blue Shoes into the search box.', 'en'), { kind: 'type', text: 'Blue Shoes', name: 'search' });
  assert.deepEqual(parseCommand('Type "blue shoes" into the search box.', 'en'), { kind: 'type', text: 'blue shoes', name: 'search' }); // as the model writes it
  assert.deepEqual(parseCommand('設定を開いて。', 'ja'), { kind: 'press', name: '設定' });
  assert.equal(parseCommand('設定を開いて。', 'en'), null);
  assert.deepEqual(parseCommand('Switch to Japanese.', 'en'), { kind: 'language', language: 'ja' });
  assert.deepEqual(parseCommand('英語に切り替えて。', 'ja'), { kind: 'language', language: 'en' });
});

test('the name is taken off only when voice mode is called by it', () => {
  const names = ['Vive', 'Five', 'ヴァイブ'];
  for (const [said, left] of [['Vive, stop.', 'stop.'], ['Hey Vive, where is the bug?', 'where is the bug?'], ['Five, stop.', 'stop.'], ['Five tests fail.', 'Five tests fail.'], ['Vive is broken.', 'Vive is broken.'], ['Vive.', ''], ['Turn off Vive.', 'voice off'], ['ヴァイブを終了して。', 'voice off'], ['ヴァイブ、止めて。', '止めて。']]) assert.equal(withoutName(said, names), left, said);
  assert.equal(withoutName('Voice messages are lost.', ['Voice']), 'Voice messages are lost.');
});

test('sounds of thinking are no message, and no prompt has its own answer in it', () => {
  assert.ok(isFiller('Hmm.') && isFiller('えっと') && isFiller('あ') && !isFiller('hm wait'));
  for (const messages of Object.values(MESSAGES)) for (const m of Object.values(messages)) {
    const text = typeof m === 'function' ? m('X', 'Y') : m;
    assert.doesNotMatch(text, /\b(?:yes|no)\b|はい|いいえ/i, text);
  }
});
