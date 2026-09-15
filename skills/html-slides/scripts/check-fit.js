#!/usr/bin/env node
/*
 * check-fit.js — run the deck's own console checks without a GUI browser.
 *
 *     node check-fit.js <deck.html> [--shots <n,n,n>] [--out <dir>] [--port 54355]
 *
 * A deck must be served over HTTP: opened as file:// the script never runs, so
 * checkFit(), listSlides() and the language toggle do not exist. This starts a
 * static server on the deck's own folder, drives it with the headless Chromium
 * that puppeteer manages, and prints:
 *
 *     listSlides().length   — confirms the deck's script is alive
 *     LANGS                 — the locales it ships
 *     checkFit()            — [] when every slide fits, in EVERY locale
 *
 * Exits non-zero when checkFit() is non-empty or the page throws, so it can
 * gate a build. --shots writes PNGs of those 1-based slide numbers so you can
 * actually look at the deck, which checkFit() cannot do for you.
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer');

const argv = process.argv.slice(2);
const flag = (name, dflt) => {
  const i = argv.indexOf(name);
  return i === -1 ? dflt : argv[i + 1];
};
const deck = argv.find(a => !a.startsWith('--') && argv[argv.indexOf(a) - 1]?.startsWith('--') !== true);
if (!deck) {
  console.error('usage: node check-fit.js <deck.html> [--shots 1,4,10] [--out dir] [--port 54355]');
  process.exit(2);
}
const deckPath = path.resolve(deck);
if (!fs.existsSync(deckPath)) { console.error('no such file: ' + deckPath); process.exit(2); }

const dir = path.dirname(deckPath);
const file = path.basename(deckPath);
const port = Number(flag('--port', 54355));
const outDir = path.resolve(flag('--out', dir));
const shots = (flag('--shots', '') || '').split(',').filter(Boolean).map(Number);

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
               '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };

const server = http.createServer((req, res) => {
  // The browser asks for this unprompted; answering it keeps a 404 out of the
  // console, where it would otherwise look like a fault in the deck.
  if (req.url === '/favicon.ico') { res.writeHead(204); return res.end(); }
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '') || file;
  const f = path.join(dir, rel);
  if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) {
    res.writeHead(404); return res.end('not found');
  }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(port, '127.0.0.1', r));
  const browser = await puppeteer.launch({
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--font-render-hinting=none'],
    defaultViewport: { width: 1360, height: 820 },
  });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => {
    const s = m.text();
    if (m.type() === 'error' && !s.includes('favicon')) errors.push('console: ' + s);
  });

  await page.goto(`http://127.0.0.1:${port}/${file}`, { waitUntil: 'networkidle0' });
  await new Promise(r => setTimeout(r, 1500));

  const r = await page.evaluate(() => ({
    title: document.title,
    slides: typeof listSlides === 'function' ? listSlides().length : null,
    langs: typeof LANGS !== 'undefined' ? LANGS : null,
    fit: typeof checkFit === 'function' ? checkFit() : null,
  }));

  console.log('deck        :', file);
  console.log('title       :', r.title);
  console.log('listSlides():', r.slides ?? 'MISSING — the script did not run');
  console.log('LANGS       :', r.langs ? JSON.stringify(r.langs) : 'none');
  console.log('checkFit()  :', r.fit === null ? 'MISSING' : JSON.stringify(r.fit, null, 1));

  if (/REPLACE|Deck Title/.test(r.title)) {
    console.log('\nWARNING: <title> is still the template placeholder.');
  }

  for (const n of shots) {
    await page.evaluate(n => gotoSlide(n), n);
    await new Promise(res => setTimeout(res, 800));   // crossfade is 340ms
    const p = path.join(outDir, `slide-${String(n).padStart(2, '0')}.png`);
    await page.screenshot({ path: p });
    console.log('shot        :', p);
  }

  if (errors.length) console.log('\nJS errors:\n  ' + errors.join('\n  '));

  await browser.close();
  server.close();
  const ok = Array.isArray(r.fit) && r.fit.length === 0 && errors.length === 0;
  process.exit(ok ? 0 : 1);
})().catch(e => { console.error(e); server.close(); process.exit(1); });
