#!/usr/bin/env node
// Check that every quote in a meeting record appears verbatim in the transcript.
//
// Usage:
//   node check-quotes.mjs <transcript.txt> <record.json>
//   node check-quotes.mjs --help
//
// record.json is either an array of items or { "items": [...] }, where each item is
// { "id": "D1", "quote": "the exact words" }. An item may use "text" instead of "id".
// Exit 0 when every quote matches; exit 1 with one line per missing quote.
//
// Matching follows the skill's evidence rule: trim, collapse whitespace, case-fold,
// and treat curly/straight quotes the same. Nothing is removed from the middle.

import { readFileSync } from 'node:fs';

const normalize = (s) => String(s ?? '')
  .replace(/[‘’‚‛]/g, "'")
  .replace(/[“”„‟]/g, '"')
  .replace(/\s+/g, ' ')
  .trim()
  .toLowerCase();

function usage(code = 0) {
  console.log('Usage: node check-quotes.mjs <transcript.txt> <record.json>');
  console.log('  record.json: [{ "id": "D1", "quote": "..." }] or { "items": [...] }');
  process.exit(code);
}

const [, , transcriptPath, recordPath] = process.argv;
if (!transcriptPath || transcriptPath === '--help' || transcriptPath === '-h') usage(transcriptPath ? 0 : 2);
if (!recordPath) usage(2);

let transcript;
let record;
try { transcript = readFileSync(transcriptPath, 'utf8'); }
catch (err) { console.error(`cannot read transcript: ${err.message}`); process.exit(2); }
try { record = JSON.parse(readFileSync(recordPath, 'utf8')); }
catch (err) { console.error(`cannot read record JSON: ${err.message}`); process.exit(2); }

const items = Array.isArray(record) ? record : record?.items;
if (!Array.isArray(items)) { console.error('record must be an array or { "items": [...] }'); process.exit(2); }

const haystack = normalize(transcript);
const missing = [];
for (const [i, item] of items.entries()) {
  const id = String(item?.id ?? item?.text ?? `#${i + 1}`);
  const quote = normalize(item?.quote);
  if (!quote) { missing.push(`${id}: empty quote`); continue; }
  if (!haystack.includes(quote)) missing.push(`${id}: not found in transcript`);
}

if (missing.length) {
  console.error(`quote check failed (${missing.length}/${items.length}):`);
  for (const line of missing) console.error(`  - ${line}`);
  process.exit(1);
}
console.log(`quote check passed (${items.length}/${items.length})`);
