// The voice's HTTP routes, for any Node server: `if (await handleVoice(req, res)) return;` before your own routes.
//   GET /voice (state, download progress)   POST /voice/install   DELETE /voice
//   POST /voice/speak {text, voice} -> one JSON per line: {"pcm": "<base64>"} ..., {"done": true} or {"error": "..."}
//   POST /voice/hear {pcm, language} -> {"text": "..."}. The sound is neither stored nor logged.
// Only for a server on the user's own computer, bound to 127.0.0.1.
import { CAST_VOICES, LANGUAGES, MAX_HEAR_BYTES, MAX_TEXT, VoiceError } from './voice.mjs';

const LOOPBACK = /^(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?$/;

/** Another web page in the user's browser must not start a download or use the voice: only this server's own page, or an origin you name. */
function allowed(req, origins) {
  if (!LOOPBACK.test(req.headers.host ?? '')) return false;
  const { origin } = req.headers;
  return origin === undefined ? req.headers['sec-fetch-site'] !== 'cross-site' : origin === `http://${req.headers.host}` || origins.includes(origin);
}

function send(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(body));
}

async function readJson(req, max) {
  const parts = [];
  let size = 0;
  for await (const part of req) {
    size += part.length;
    if (size <= max) parts.push(part); // the rest is read and dropped, or the answer would be lost with the connection
  }
  if (size > max) throw new VoiceError('TOO_LARGE', 'The request is too large.', 413);
  let body;
  try { body = JSON.parse(Buffer.concat(parts).toString('utf8')); } catch { /* answered below */ }
  if (typeof body !== 'object' || body === null) throw new VoiceError('BAD_REQUEST', 'A JSON object is required.', 400);
  return body;
}

/** `origins`: the page's origin when another server or a desktop shell serves it, such as `tauri://localhost`. */
export function createVoiceRoutes(voice, { base = '/voice', origins = [] } = {}) {
  return async function handleVoice(req, res) {
    const path = String(req.url).split('?')[0];
    if (path !== base && !path.startsWith(`${base}/`)) return false;
    const { origin } = req.headers;
    if (origins.includes(origin)) {
      res.setHeader('Access-Control-Allow-Origin', origin);
      res.setHeader('Vary', 'Origin');
      if (req.method === 'OPTIONS') {
        res.writeHead(204, { 'Access-Control-Allow-Methods': 'GET, POST, DELETE', 'Access-Control-Allow-Headers': 'content-type' }).end();
        return true;
      }
    }
    const gone = new AbortController();
    res.on('close', () => gone.abort());
    try {
      if (!allowed(req, origins)) throw new VoiceError('FORBIDDEN', 'Only this app may use the voice.', 403);
      switch (`${req.method} ${path.slice(base.length)}`) {
        case 'GET ': send(res, 200, voice.status()); break;
        case 'DELETE ': await voice.remove(); send(res, 200, voice.status()); break;
        case 'POST /install': voice.install(); send(res, 202, voice.status()); break;
        case 'POST /hear': {
          const { pcm, language } = await readJson(req, Math.ceil(MAX_HEAR_BYTES / 3) * 4 + 1024);
          const bytes = typeof pcm === 'string' && /^[A-Za-z0-9+/]+={0,2}$/.test(pcm) ? Buffer.byteLength(pcm, 'base64') : 0;
          if (!bytes || bytes % 2 || bytes > MAX_HEAR_BYTES) throw new VoiceError('BAD_REQUEST', 'pcm (base64 of up to a minute of 16 kHz mono 16-bit sound) is required.', 400);
          if (typeof language !== 'string' || !Object.hasOwn(LANGUAGES, language)) throw new VoiceError('BAD_REQUEST', `language must be one of: ${Object.keys(LANGUAGES).join(', ')}.`, 400);
          const text = await voice.hear({ pcm, language, signal: gone.signal });
          if (!gone.signal.aborted) send(res, 200, { text });
          break;
        }
        case 'POST /speak': {
          const { text, voice: name } = await readJson(req, 64 * 1024);
          if (typeof text !== 'string' || !text.trim() || text.length > MAX_TEXT || !CAST_VOICES.some((v) => v.id === name)) throw new VoiceError('BAD_REQUEST', `text (1 to ${MAX_TEXT} characters) and a voice from GET ${base} are required.`, 400);
          const line = (body) => {
            if (!res.headersSent) res.writeHead(200, { 'Content-Type': 'application/x-ndjson', 'Cache-Control': 'no-store' });
            res.write(`${JSON.stringify(body)}\n`);
          };
          // The headers wait for the first sound, so a voice that cannot speak still answers with a plain error.
          await voice.speak({ text, voice: name, signal: gone.signal, onAudio: (pcm) => line({ pcm }) });
          if (!gone.signal.aborted) { line({ done: true }); res.end(); }
          break;
        }
        default: throw new VoiceError('NOT_FOUND', 'There is no such voice route.', 404);
      }
    } catch (err) {
      const message = err instanceof VoiceError ? err.message : 'The voice failed.';
      if (!(err instanceof VoiceError)) console.error('voice:', err);
      if (res.destroyed) return true;
      if (res.headersSent) res.end(`${JSON.stringify({ error: message })}\n`);
      else send(res, err.status ?? 500, { error: message, code: err.code });
    }
    return true;
  };
}
