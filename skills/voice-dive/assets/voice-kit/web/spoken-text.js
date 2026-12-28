// A chat reply as something to listen to: cut into sentences while it is still being written, without its Markdown.
/** The sentences that are complete in `text` from `from` on, and where the next call goes on. `final`: no more text comes. */
export function takeSentences(text, from, final) {
  const sentences = [];
  let at = from;
  const push = (end, next = end) => {
    const s = text.slice(at, end).trim();
    if (s)
      sentences.push(s);
    at = next;
  };
  let i = at;
  while (i < text.length) {
    // A code block is one piece and waits until it is closed.
    if (text.startsWith("```", i)) {
      push(i);
      const close = text.indexOf("```", i + 3);
      if (close < 0)
        break;
      push(close + 3);
      i = at;
      continue;
    }
    const c = text[i];
    if (c === "\n")
      push(i, i + 1);
    else if ("。！？".includes(c))
      push(i + 1);
    // "1. " at the start of a line is a list number, not the end of a sentence.
    else if (".!?".includes(c) && /\s/.test(text[i + 1] ?? "") && !/^\s*\d+$/.test(text.slice(at, i)))
      push(i + 1);
    i += 1;
  }
  if (final)
    push(text.length);
  return { sentences, next: at };
}
/** One sentence without Markdown; "" when there is nothing to say (code, a table row, a rule). */
export function spokenText(markdown) {
  const line = markdown.trim();
  if (line.startsWith("```") || line.startsWith("|") || /^[-*_\s|:]+$/.test(line))
    return "";
  return line
    .replace(/^#{1,6}\s+|^>\s?/, "")
    .replace(/^(?:[-*+]|\d+[.)])\s+/, "")
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/https?:\/\/\S*[^\s.,;:!?)\]'"]/g, "link")
    .replace(/`([^`]*)`/g, "$1")
    .replaceAll("~~", "")
    // Marks at the edge of a word only, so snake_case survives.
    .replace(/(^|[^\p{L}\p{N}*_])[*_]+|[*_]+(?![\p{L}\p{N}])/gu, "$1")
    .trim();
}
export const isJapanese = (text) => /[\u3040-\u30ff\u4e00-\u9fff]/.test(text);
