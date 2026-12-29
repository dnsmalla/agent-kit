// Behaviour tests for skills/meeting-intelligence/scripts/check-quotes.mjs.
// The script is a CLI that reads its inputs from paths, so each test writes its
// transcript and record into a temp folder outside the repo and removes it afterwards.
// Run: node --test skills/meeting-intelligence/tests/

import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT = fileURLToPath(new URL('../scripts/check-quotes.mjs', import.meta.url));

let dir;
let counter = 0;

before(() => { dir = mkdtempSync(join(tmpdir(), 'check-quotes-test-')); });
after(() => { rmSync(dir, { recursive: true, force: true }); });

// Writes the transcript (skipped when undefined, so the path does not exist) and the
// record (objects are JSON-encoded, strings are written as-is), then runs the CLI.
function run({ transcript, record }) {
  const n = ++counter;
  const transcriptPath = join(dir, `transcript-${n}.txt`);
  const recordPath = join(dir, `record-${n}.json`);
  if (transcript !== undefined) writeFileSync(transcriptPath, transcript);
  writeFileSync(recordPath, typeof record === 'string' ? record : JSON.stringify(record));
  return spawnSync(process.execPath, [SCRIPT, transcriptPath, recordPath], { encoding: 'utf8' });
}

test('passes when a quote matches despite case, whitespace and curly apostrophes', () => {
  const r = run({
    transcript: 'Priya: We agreed.\nShip it on   Monday, we’re done.',
    record: [{ id: 'D1', quote: "ship it on monday, we're done." }],
  });
  assert.equal(r.status, 0);
  assert.equal(r.stdout.trim(), 'quote check passed (1/1)');
});

test('exits 1 and names only the id of a quote that is missing from the transcript', () => {
  const r = run({
    transcript: 'We agreed to ship it on Monday.',
    record: [
      { id: 'D1', quote: 'We agreed to ship it on Monday' },
      { id: 'D2', quote: 'The budget was approved in March' },
    ],
  });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /D2: not found in transcript/);
  assert.match(r.stderr, /quote check failed \(1\/2\)/);
  assert.doesNotMatch(r.stderr, /D1:/);
});

test('treats an empty item list as a pass with zero items', () => {
  const r = run({ transcript: 'Any text.', record: [] });
  assert.equal(r.status, 0);
  assert.equal(r.stdout.trim(), 'quote check passed (0/0)');
});

test('reads the { items } form and labels a missing item by its text field', () => {
  const transcript = 'Budget approved for Q3.';
  const found = run({ transcript, record: { items: [{ text: 'Q1', quote: 'budget approved' }] } });
  assert.equal(found.status, 0);
  assert.equal(found.stdout.trim(), 'quote check passed (1/1)');

  const missing = run({ transcript, record: { items: [{ text: 'Q2', quote: 'budget rejected' }] } });
  assert.equal(missing.status, 1);
  assert.match(missing.stderr, /Q2: not found in transcript/);
});

test('exits 1 and names the id when a quote is only whitespace', () => {
  const r = run({
    transcript: 'Some agreed text.',
    record: [{ id: 'D3', quote: '   ' }],
  });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /D3: empty quote/);
});

test('exits 2 with "cannot read transcript" when the transcript path does not exist', () => {
  const r = run({ transcript: undefined, record: [{ id: 'D1', quote: 'anything' }] });
  assert.equal(r.status, 2);
  assert.match(r.stderr, /cannot read transcript/);
});

test('exits 2 with "record must be an array" when the record is a bare number', () => {
  const r = run({ transcript: 'Some text.', record: 5 });
  assert.equal(r.status, 2);
  assert.match(r.stderr, /record must be an array/);
});
