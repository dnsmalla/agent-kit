#!/usr/bin/env node
// Mechanical quality audit for one agent-kit skill.
//
// Usage:
//   node audit-skill.mjs <id|path> [--strict]
//
// Checks the rules a script can check: frontmatter, trigger-only description,
// size, links to references/scripts, pressure tests, and the registry entry.
// Judgement checks (evidence, cross-references, pressure-test quality) are in
// ../references/quality-rubric.md.
//
// Exit 0 when there is no FAIL (and no WARN with --strict); 1 otherwise.

import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, isAbsolute, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const KIT = resolve(HERE, '../../..');
const strict = process.argv.includes('--strict');
const target = process.argv.slice(2).find((a) => a !== '--strict');
if (!target) {
  console.error('usage: node audit-skill.mjs <id|path> [--strict]');
  process.exit(2);
}

const dir = isAbsolute(target) || target.includes('/') ? resolve(target) : join(KIT, 'skills', target);
const id = dir.split('/').pop();
const fails = [];
const warns = [];
const fail = (m) => fails.push(m);
const warn = (m) => warns.push(m);

if (!existsSync(dir) || !statSync(dir).isDirectory()) {
  console.error(`not a skill directory: ${dir}`);
  process.exit(2);
}
const skillPath = join(dir, 'SKILL.md');
if (!existsSync(skillPath)) {
  console.error('FAIL no SKILL.md');
  process.exit(1);
}
const text = readFileSync(skillPath, 'utf8');

// --- frontmatter ---------------------------------------------------------
const fmMatch = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
if (!fmMatch) fail('no YAML frontmatter');
const body = fmMatch ? text.slice(fmMatch[0].length) : text;
const fm = fmMatch ? fmMatch[1] : '';

function field(name) {
  const re = new RegExp(`^${name}:\\s*(.*)$`, 'm');
  const m = fm.match(re);
  if (!m) return null;
  const inline = m[1].trim();
  if (inline && !/^[|>][-+]?\d*$/.test(inline)) return inline.replace(/^["']|["']$/g, '');
  // Block scalar: collect the following indented lines.
  const after = fm.slice(fm.indexOf(m[0]) + m[0].length).split(/\r?\n/);
  const out = [];
  for (const line of after) {
    if (!line.trim()) continue;
    if (!/^\s+/.test(line)) break;
    out.push(line.trim());
  }
  return out.join(' ').trim();
}

const name = field('name');
const description = field('description');

if (!name) fail('frontmatter: missing name');
else if (name !== id) warn(`frontmatter name "${name}" differs from folder "${id}"`);
if (!description) fail('frontmatter: missing description');
else {
  if (!/^use when\b/i.test(description)) warn('description should start with "Use when" (trigger, not summary)');
  if (description.length > 500) warn(`description is ${description.length} chars (target < 500)`);
  if (/\b(then|first|step \d|dispatch|write|run)\b/i.test(description) && /^use when\b/i.test(description)) {
    // Heuristic only: a trigger may legitimately name an action ("Use when adding a stage").
    if (description.split(/[.!?]/).filter(Boolean).length > 1) warn('description may summarize the workflow; keep only the trigger');
  }
}

// --- size and placeholders ----------------------------------------------
const words = body.split(/\s+/).filter(Boolean).length;
if (words > 1500) warn(`${words} words in SKILL.md (target < 1200; move detail to references/)`);
if (/\bTODO\b|\bFIXME\b/.test(text)) warn('contains TODO/FIXME');

// --- linked references and scripts --------------------------------------
const links = [...text.matchAll(/(?:^|[\s(`])((?:references|scripts)\/[A-Za-z0-9._/-]+)/g)].map((m) => m[1]);
for (const rel of new Set(links)) {
  if (existsSync(join(dir, rel))) continue;
  // `scripts/...` in a skill often names a kit/consumer command, not a skill-local file.
  if (rel.startsWith('scripts/') && (existsSync(join(KIT, rel)) || existsSync(join(KIT, '..', rel)))) continue;
  if (rel.startsWith('references/')) fail(`linked reference is missing: ${rel}`);
  else warn(`named script is not in this skill or the kit: ${rel}`);
}
if (existsSync(join(dir, 'references')) && !existsSync(join(dir, 'references/pressure-tests.md'))) {
  warn('references/ has no pressure-tests.md (3+ scenarios)');
}
if (existsSync(join(dir, 'scripts'))) {
  for (const name of readdirSync(join(dir, 'scripts'))) {
    const p = join(dir, 'scripts', name);
    if (!statSync(p).isFile()) continue;
    if (!(statSync(p).mode & 0o111)) warn(`script is not executable: scripts/${name}`);
  }
}

// --- registry ------------------------------------------------------------
const registryPath = join(KIT, 'registry.yaml');
if (!existsSync(registryPath)) fail('registry.yaml is missing');
else {
  const registry = readFileSync(registryPath, 'utf8');
  const block = registry.split(/\n(?=  - id: )/).find((b) => b.startsWith(`  - id: ${id}\n`));
  if (!block) fail(`registry.yaml has no entry for "${id}"`);
  else {
    const path = (block.match(/^\s+path:\s*(.+)$/m) || [])[1]?.trim();
    if (path !== `skills/${id}`) warn(`registry path is "${path ?? ''}", expected "skills/${id}"`);
    const tools = (block.match(/^\s+tools:\s*\[(.*?)\]/m) || [])[1]?.trim();
    if (tools === '') warn('registry tools is empty: install.sh will not link this skill');
  }
}

// --- report --------------------------------------------------------------
for (const m of fails) console.log(`FAIL ${id}: ${m}`);
for (const m of warns) console.log(`WARN ${id}: ${m}`);
const ok = fails.length === 0 && (!strict || warns.length === 0);
console.log(`${ok ? 'PASS' : 'FAIL'} ${id}: ${fails.length} fail, ${warns.length} warn, ${words} words`);
process.exit(ok ? 0 : 1);
