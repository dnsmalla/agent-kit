// The smallest app with voice mode: `node example/server.mjs`, then open the address it prints.
// VOICE_DIR is where the voices are kept (default: .voice beside this kit); PORT is the port (default: any free one).
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createVoiceRoutes } from '../server/routes.mjs';
import { createVoice } from '../server/voice.mjs';

const kit = fileURLToPath(new URL('..', import.meta.url));
const voice = createVoice({ dir: process.env.VOICE_DIR || join(kit, '.voice') });
const handleVoice = createVoiceRoutes(voice);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };

const server = createServer(async (req, res) => {
  if (await handleVoice(req, res)) return;
  const path = req.url === '/' ? '/example/index.html' : req.url.split('?')[0];
  if (!/^\/(?:web|example)\/[\w-]+\.(?:html|js|css)$/.test(path)) { res.writeHead(404).end(); return; }
  try { res.writeHead(200, { 'Content-Type': TYPES[extname(path)] }).end(await readFile(join(kit, path))); }
  catch { res.writeHead(404).end(); }
});
// Only this computer.
server.listen(Number(process.env.PORT) || 0, '127.0.0.1', () => console.log(`http://127.0.0.1:${server.address().port}/`));
const end = () => { voice.stop(); process.exit(0); };
process.on('SIGINT', end);
process.on('SIGTERM', end);
