// The button that turns voice mode on, and the circle the user drags off whatever it covers. A click on the circle opens
// what voice mode hears and waits for, with its settings; another click closes it.
import { createSpeech, createVoiceClient } from "./client.js";
import { findControl } from "./controls.js";
import { openMic } from "./mic.js";
import { createVoiceSession } from "./session.js";

const CIRCLE = 44, EDGE = 12;
/** A hand that shakes while it clicks does not drag. */
const DRAG_FROM = 5;
const KEY_STEP = 24;
const PHASE = { off: "Off", starting: "Starting…", listening: "Listening", hearing: "Hearing you…", understanding: "Understanding…", working: "Working…", speaking: "Speaking", muted: "Microphone off" };
const WAITS = { "yes-no": "Say yes or no", click: "Needs your click on the screen. Say no to refuse it" };
const LANGUAGE_NAMES = { en: "English", ja: "日本語" };
const ARROWS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
const share = (v) => Math.min(1, Math.max(0, v));
const gb = (bytes) => (bytes / 1e9).toFixed(1);

function stored(key) { try { return JSON.parse(localStorage.getItem(key) ?? "null"); } catch { return null; } }
function store(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* it is only not remembered */ } }

function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) { if (k in node) node[k] = v; else node.setAttribute(k, v); }
  node.append(...children);
  return node;
}

/**
 * Puts voice mode into the page. `button`: your own on/off button. `name`: what your app calls it. `names`: how else the
 * model may write that name. `voice`: the voice that speaks. `onText` and `command`: see createVoiceSession.
 * Returns { session, toggle, destroy }; `session.ask()` asks the user, `session.say()` tells them something.
 */
export function mountVoice({ button, name = "Voice", names = [], onText, command, voice = "claire", key = "voice-mode", bottom = 12, client = createVoiceClient(), mic = openMic }) {
  const speech = createSpeech({ client, voice: () => voice });
  const saved = stored(`${key}.language`);
  const session = createVoiceSession({
    openMic: mic, hear: client.hear, voice: speech, onText, command, control: findControl, names: [name, ...names],
    language: Object.hasOwn(LANGUAGE_NAMES, saved ?? "") ? saved : "en", saveLanguage: (l) => store(`${key}.language`, l),
  });

  // ---- the circle and its panel ------------------------------------------------------------------------------------------
  const slash = '<path class="vm-slash" d="M4 4l16 16"/>';
  const circle = el("button", { type: "button", className: "vm-circle", innerHTML: `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>${slash}</svg>` });
  const stateLine = el("span", { className: "vm-state" });
  const heardLine = el("span", { className: "vm-heard" });
  const problemLine = el("span", { className: "vm-problem", role: "alert" });
  const bar = el("progress", { "aria-label": "Voices download" });
  const language = el("select", { className: "vm-btn", "aria-label": "Language you speak", title: "Language you speak" }, ...Object.entries(LANGUAGE_NAMES).map(([id, text]) => new Option(text, id)));
  const btn = (text, onclick) => el("button", { type: "button", className: "vm-btn", textContent: text, onclick });
  const mute = btn("Mute", () => void session.mute(!session.get().muted));
  const off = btn("Turn off", () => session.stop());
  const get = btn("Download", () => void install());
  const go = btn(`Start ${name}`, () => { step = null; void toggle(); });
  const close = btn("Close", () => { step = null; notice = null; show(false); });
  const panel = el("div", { className: "vm-panel" }, el("div", { className: "vm-text" }, stateLine, bar, problemLine, heardLine), el("div", { className: "vm-row" }, language, mute, off, get, go, close));
  const float = el("div", { className: "vm-float", role: "group", "aria-label": name }, circle, panel);
  language.onchange = () => session.setLanguage(language.value);

  let open = false;
  /** It opened by itself, so it closes by itself. */
  let byItself = false;
  let needed = null;
  /** The download, while the voices are not on this computer: the server's status. */
  let step = null;
  let notice = null;
  let wasOn = false;
  let gone = false;
  const show = (next) => { byItself = false; open = next; render(); };

  function render() {
    const s = session.get();
    const on = s.phase !== "off";
    if (wasOn && !on) { open = false; byItself = false; }
    wasOn = on;
    const problem = s.error ?? notice ?? step?.error ?? null;
    const needs = problem ?? s.waits ?? (step ? "download" : null);
    if (needs !== needed) {
      // What needs the user is never hidden behind the circle.
      if (needs !== null) { if (!open) byItself = true; open = true; } else if (byItself) { byItself = false; open = false; }
      needed = needs;
    }
    const text = [PHASE[s.phase], s.waits && WAITS[s.waits], s.muted && s.phase !== "muted" && PHASE.muted].filter(Boolean).join(" · ");
    button.setAttribute("aria-pressed", String(on));
    float.hidden = !on && !(open && needs !== null);
    circle.dataset.phase = s.phase;
    circle.toggleAttribute("data-open", on && !s.muted);
    circle.toggleAttribute("data-muted", s.muted);
    circle.setAttribute("aria-expanded", String(open));
    circle.setAttribute("aria-label", `${name} settings. ${text}`);
    circle.title = `${name}: ${text}. Click for the settings, drag to move`;
    panel.hidden = !open;
    const loads = step?.state === "installing", ready = step?.state === "ready", can = step?.state === "off" || step?.state === "failed";
    stateLine.textContent = on ? text : loads ? `Downloading the voices: ${gb(step.doneBytes)} of ${gb(step.totalBytes)} GB` : ready ? "The voices are ready."
      : can ? `${name} needs a free ${gb(step.totalBytes)} GB download to hear you and to speak. It needs 6 GB of disk space and runs on this Mac.`
      : step ? `${name} needs a Mac with Apple silicon and macOS 14 or newer.` : "";
    bar.hidden = !loads;
    if (loads) { bar.max = step.totalBytes; bar.value = step.doneBytes; }
    if (problemLine.textContent !== (problem ?? "")) problemLine.textContent = problem ?? "";
    heardLine.textContent = !problem && s.heard ? `“${s.heard}”` : "";
    language.value = s.language;
    language.hidden = mute.hidden = off.hidden = !on;
    language.disabled = mute.disabled = s.phase === "starting";
    mute.textContent = s.muted ? "Unmute" : "Mute";
    get.hidden = !can;
    get.textContent = step?.state === "failed" ? "Try again" : "Download";
    go.hidden = !ready;
    close.hidden = on;
    close.textContent = loads ? "Hide" : "Close";
  }

  // ---- on, off and the download --------------------------------------------------------------------------------------------
  let loading = false;
  async function toggle() {
    if (session.get().phase !== "off") { session.stop(); return; }
    if (loading) return;
    loading = true;
    notice = null;
    step = null;
    if (byItself) { byItself = false; open = false; }
    needed = null; // the same trouble again opens the panel again
    speech.unlock(); // in the click itself: the window may start sound only there
    try {
      const status = await client.status();
      if (gone) return;
      if (status.state === "ready") void session.start();
      else { step = status; void follow(); }
    } catch (e) { notice = e.message; } finally { loading = false; render(); }
  }
  async function install() {
    try { step = await client.install(); void follow(); } catch (e) { notice = e.message; }
    render();
  }
  let timer;
  function follow() {
    clearTimeout(timer);
    if (step?.state !== "installing") return;
    timer = setTimeout(async () => {
      const next = await client.status().catch(() => step);
      if (gone || !step) return;
      step = next;
      render();
      follow();
    }, 1500);
  }

  // ---- its place ---------------------------------------------------------------------------------------------------------
  // A share (0..1) of the window the circle can be in, so it stays inside when the window changes size. It starts at the
  // middle of the right edge: bars, message boxes and buttons are at the bottom of most pages.
  const was = stored(`${key}.place`);
  let place = was && Number.isFinite(was.x) && Number.isFinite(was.y) ? { x: share(was.x), y: share(was.y) } : { x: 1, y: 0.5 };
  const put = (next) => {
    place = next;
    float.style.left = `calc(${EDGE}px + ${place.x} * (100vw - ${CIRCLE + 2 * EDGE}px))`;
    float.style.top = `calc(${EDGE}px + ${place.y} * (100vh - ${CIRCLE + EDGE + bottom}px))`;
    float.dataset.x = place.x > 0.5 ? "right" : "left";
    float.dataset.y = place.y > 0.5 ? "bottom" : "top";
  };
  const moved = (from, dx, dy) => ({ x: share(from.x + dx / Math.max(1, innerWidth - CIRCLE - 2 * EDGE)), y: share(from.y + dy / Math.max(1, innerHeight - CIRCLE - EDGE - bottom)) });
  let drag = null;
  let dragged = false;
  circle.onpointerdown = (e) => {
    if (e.button !== 0 || drag) return;
    dragged = false;
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, from: place };
    circle.setPointerCapture?.(e.pointerId);
  };
  circle.onpointermove = (e) => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!dragged && Math.hypot(dx, dy) < DRAG_FROM) return;
    dragged = true;
    put(moved(drag.from, dx, dy));
  };
  circle.onpointerup = circle.onpointercancel = (e) => {
    if (drag?.id !== e.pointerId) return;
    drag = null;
    if (dragged) store(`${key}.place`, place);
  };
  // The end of a drag is a click too: that one opens nothing.
  circle.onclick = () => { if (dragged) dragged = false; else show(!open); };
  circle.onkeydown = (e) => {
    dragged = false;
    const way = ARROWS[e.key];
    if (!way || e.metaKey || e.altKey || e.ctrlKey) return;
    e.preventDefault();
    put(moved(place, way[0] * KEY_STEP, way[1] * KEY_STEP));
    store(`${key}.place`, place);
  };
  float.onkeydown = (e) => { if (e.key === "Escape" && open) { e.stopPropagation(); show(false); circle.focus(); } };

  const onButton = () => void toggle();
  button.addEventListener("click", onButton);
  const unsubscribe = session.subscribe(render);
  put(place);
  document.body.append(float);
  render();
  return {
    session, toggle,
    /** The microphone does not stay open behind a page that is gone. */
    destroy() { gone = true; clearTimeout(timer); session.stop(); unsubscribe(); button.removeEventListener("click", onButton); float.remove(); },
  };
}
