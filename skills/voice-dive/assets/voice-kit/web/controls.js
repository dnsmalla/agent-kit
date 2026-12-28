// The buttons, tabs, switches and fields the user sees, by the names they see: voice mode presses them as a click would.
// How far a voice may go is decided here, from the control itself: what only shows something happens at once,
// what cannot be undone or leaves this computer needs the hand, and everything else is asked first.
import { plainWords } from "./words.js";
const PRESSABLE = 'button, a[href], summary, [role="tab"], [role="button"], [role^="menuitem"], [role="option"], [role="switch"], [role="checkbox"], [role="radio"], [role="treeitem"], input[type="checkbox"], input[type="radio"]';
const FIELD = 'textarea, select, input:not([type]), input[type="text"], input[type="search"], input[type="number"], input[type="url"], input[type="email"]';
/** Not for a voice: its own circle, and what is typed into a shell or an editor. */
const NEVER = ".vm-float, .xterm, .monaco-editor, .cm-editor";
const SECRET = /\b(?:key|token|secret|password|passphrase|pin|code)\b/i;
/** What cannot be undone, leaves this computer or grants a right. Add your app's own words; `data-voice="click"` around a part does the same. */
const NEEDS_HAND = /\b(?:delete|remove|erase|bin|trash|discard|drop|reset|revert|replace|overwrite|clear|forget|revoke|install|uninstall|sign (?:in|out|up)|log ?(?:in|out)|disconnect|push|ship|publish|merge|deploy|release|send|share|invite|upload|submit|apply|approve|allow|trust|bypass|accept|confirm|deny|reject|quit|restart|leave|anyway|buy|pay|order|checkout|subscribe|transfer|post|roll back|restore|rotate)\b|削除|消去|破棄|リセット|送信|送る|公開|共有|招待|アップロード|投稿|承認|許可|同意|確定|購入|支払|注文|ログアウト|サインアウト|ログイン|サインイン|インストール|終了/i;
const ONLY_SHOWS = /^(?:reload|refresh|close|close tab|cancel|back|previous|next|up|down|fit|collapse|expand|home|help|history|dismiss|skip|copy|preview|result|raw|done|stop|mute|zoom (?:in|out)|jump to .*|(?:open|show|hide|view|browse|edit|search|filter|find)\b.*)$/i;
const visible = (el) => !el.closest('[hidden], [inert], [aria-hidden="true"]') && !el.closest(NEVER) && !el.matches(':disabled, [aria-disabled="true"]')
  && (el.checkVisibility ? el.checkVisibility({ visibilityProperty: true }) : el.getClientRects().length > 0);
function labelOf(el) {
  const by = el.getAttribute("aria-labelledby")?.split(/\s+/).map((id) => document.getElementById(id)?.textContent ?? "").join(" ");
  const own = "labels" in el ? el.labels?.[0]?.textContent : null;
  const text = el.matches("input, textarea, select") ? el.getAttribute("placeholder") : el.innerText ?? el.textContent;
  const name = [el.getAttribute("aria-label"), by, own, text, el.title].find((s) => /[\p{L}\p{N}]/u.test(s ?? "")) ?? ""; // "✕" is no name, its title is
  return name.trim().split("\n")[0].replace(/\s+/g, " ").replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N})?!.]+$/gu, "").slice(0, 60);
}
function isOn(el) {
  if (el instanceof HTMLInputElement)
    return el.checked;
  const v = el.matches('[role="switch"], [role="checkbox"], [role="radio"]') ? el.getAttribute("aria-checked") : null;
  return v === null ? null : v === "true";
}
function howFar(el, label) {
  if (el.closest('[data-voice="click"]'))
    return "click";
  if (el.matches('[role="tab"], [role="treeitem"], summary'))
    return "now";
  if (NEEDS_HAND.test(label))
    return "click"; // also when it has a menu: "Delete" with an arrow deletes
  if (el.matches("[aria-expanded], [aria-haspopup]"))
    return "now";
  return isOn(el) === null && !el.matches('a[href^="http"]') && ONLY_SHOWS.test(label) ? "now" : "ask";
}
/** An open dialog is all there is while it is open. */
function root() {
  const open = [...document.querySelectorAll('[aria-modal="true"], dialog[open]')].filter(visible);
  return open.at(-1) ?? document;
}
const all = (selector) => [...root().querySelectorAll(selector)].filter(visible).map((el) => ({ el, label: labelOf(el) })).filter((c) => /[\p{L}\p{N}]{2}/u.test(c.label));
const bare = (s) => plainWords(s).replace(/[\s_-]+/g, "");
/** The one control with that name; "many" when several have it. Part of a name is enough when only one fits. */
export function findControl(want) {
  const name = bare(want.name);
  if (!name)
    return null;
  const list = want.kind === "press" ? all(PRESSABLE) : all(FIELD).filter((c) => !SECRET.test(c.label));
  const same = list.filter((c) => bare(c.label) === name);
  const tabs = same.filter((c) => c.el.matches('[role="tab"]'));
  const part = name.length < 3 ? [] : list.filter((c) => bare(c.label).startsWith(name));
  const inside = name.length < 3 ? [] : list.filter((c) => bare(c.label).includes(name));
  const hits = [tabs, same, part, inside].find((c) => c.length > 0) ?? [];
  if (hits.length > 1)
    return "many";
  const hit = hits[0];
  if (!hit)
    return null;
  const { el, label } = hit;
  const on = want.kind === "press" ? isOn(el) : null;
  return {
    label: on === null ? label : `${label}, which is ${on ? "on" : "off"}`,
    how: want.kind === "press" ? howFar(el, label) : el.closest('[data-voice="click"]') ? "click" : el instanceof HTMLSelectElement ? "ask" : "now",
    exact: same.length > 0,
    run() {
      if (!el.isConnected || !visible(el) || labelOf(el) !== label)
        return false;
      if (want.kind === "press") {
        el.click();
        return true;
      }
      return fill(el, want.text);
    },
  };
}
/** Sets a value so that React hears it. Nothing is submitted. */
function fill(el, text) {
  let value = text;
  if (el instanceof HTMLSelectElement) {
    const option = [...el.options].find((o) => bare(o.text) === bare(text)) ?? [...el.options].find((o) => bare(o.text).includes(bare(text)));
    if (!option || option.disabled)
      return false;
    value = option.value;
  }
  Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value")?.set?.call(el, value);
  el.dispatchEvent(new Event(el instanceof HTMLSelectElement ? "change" : "input", { bubbles: true }));
  return true;
}
const MAX_NAMES = 80;
/** What the agent is told is on the screen: names only, never what a field holds. One that several controls share is left out. */
export function screenNames() {
  const press = all(PRESSABLE).filter((c) => !c.el.closest("header, nav, footer") || c.el.matches('[role="tab"]'));
  const count = new Map();
  for (const c of press)
    count.set(c.label, (count.get(c.label) ?? 0) + 1);
  const tabs = press.filter((c) => c.el.matches('[role="tab"]'));
  const names = [...tabs, ...press.filter((c) => !tabs.includes(c) && count.get(c.label) === 1)].map((c) => {
    const on = isOn(c.el);
    return c.el.matches('[role="tab"]') ? `${c.label} (tab)` : on === null ? c.label : `${c.label} (${on ? "on" : "off"})`;
  });
  const fields = all(FIELD).filter((c) => !SECRET.test(c.label)).map((c) => `${c.label} (field)`);
  return [...new Set([...names.slice(0, MAX_NAMES - Math.min(fields.length, 15)), ...fields.slice(0, 15)])];
}
