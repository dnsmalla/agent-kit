// The words voice mode knows itself, in English and Japanese. A command is the WHOLE utterance, never a part of a longer
// sentence, and it is recognised here and not by a model: it works at once, and nothing a model reads can drive the app.

/** Lower case, no punctuation, one space: "Yes, please." and "yes please" are the same words. */
export const plainWords = (text) =>
  text.normalize("NFKC").toLowerCase().replace(/[.,!?;:"“”。、！？「」…]/g, " ").replace(/\s+/g, " ").trim();

const EXACT = {
  stop: ["stop", "stop it", "stop that", "cancel", "cancel that", "ストップ", "止めて", "とめて", "停止", "停止して", "キャンセル"],
  quiet: ["quiet", "be quiet", "stop talking", "静かに", "静かにして"],
  off: ["voice off", "turn off voice mode", "turn voice mode off", "stop listening", "goodbye", "音声モードを終了", "音声モードを終了して", "音声モードをオフにして"],
  repeat: ["repeat", "repeat that", "say that again", "say it again", "もう一度", "もう一度言って"],
  yes: ["yes", "yes please", "yes do it", "do it", "ok", "okay", "sure", "yeah", "allow it", "approve it", "go ahead", "はい", "許可", "許可して", "許可します", "承認", "承認します"],
  no: ["no", "no thanks", "nope", "deny it", "reject it", "don't", "do not", "いいえ", "だめ", "ダメ", "拒否", "拒否して", "許可しない", "やめて"],
};
const BY_PHRASE = new Map(Object.entries(EXACT).flatMap(([kind, phrases]) => phrases.map((p) => [p, kind])));

// People ask as they would ask a person: "Can you press reload for me?"
const ASKING = /^(?:(?:so|and|well|um|uh|ok|okay|hey|please|now) )*(?:(?:can|could|would|will) you |(?:i want|i need|i would like|i'd like) (?:you )?to |let's )?(?:please |just )?/;
const ASKED = /(?: (?:please|for me|now))+$|(?:ください|下さい|くれますか|もらえますか|ほしい|欲しい)$/;
const LANGUAGE = /^(?:(?:switch|change|go)(?: back)?(?: the)?(?: language)?(?: back)? to|speak(?: in)?|use) (english|japanese)$|^(?:言語を ?)?(英語|日本語)に ?(?:切り替えて|変えて|変更して|戻して|して)$/;
const PRESS_EN = /^(?:press|click|tap|hit|select|choose|open|go to|show me|show)(?: on)? (?:the |my )?(.+?)(?: (?:button|tab|link|switch|checkbox|option|page))?$/;
const PRESS_JA = /^(.+?) ?の?(?:ボタン|タブ|スイッチ|ページ|画面)?を ?(?:押して|クリックして|タップして|選んで|選択して|開いて|見せて)$/;
const TYPE_EN = /^(?:please |can you |could you )?(?:type|enter|write|put) (.+?) (?:in|into|in to) (?:the |my )?(.+?)(?: (?:box|field))?[.!?\s]*$/is;

/** The model puts quotes around what sounds quoted: Type "blue shoes" into the search box. */
const unquoted = (s) => s.trim().replace(/^["“「'](.+)["”」'][.,]?$/s, "$1");

/** What the user can tell voice mode in every app; else null: your own commands and your agent come next. */
export function parseCommand(heard, language) {
  const strict = plainWords(heard).replace(/^(?:ok|okay|hey|please|now) (?=\S)/, "").replace(/(\S) please$/, "$1");
  const exact = BY_PHRASE.get(strict);
  if (exact) return { kind: exact };
  const text = strict.replace(ASKING, "").replace(ASKED, "");
  const asked = BY_PHRASE.get(text);
  if (asked && asked !== "yes" && asked !== "no") return { kind: asked }; // these two count only in their own words
  const to = LANGUAGE.exec(text);
  if (to) return { kind: "language", language: ["japanese", "日本語"].includes(to[1] ?? to[2]) ? "ja" : "en" };
  const press = PRESS_EN.exec(text) ?? (language === "ja" ? PRESS_JA.exec(text) : null);
  if (press) return { kind: "press", name: press[1].trim() };
  const type = TYPE_EN.exec(heard.trim());
  return type ? { kind: "type", text: unquoted(type[1]), name: unquoted(type[2]) } : null;
}

/**
 * What was said to voice mode by its name, without the name: "Vive, stop." is "stop.". `names[0]` is its own spelling, the
 * others are how the model may write it: those count only before a command, so "Five tests fail" stays what it is.
 */
export function withoutName(heard, names) {
  if (names.length === 0 || parseCommand(heard)) return heard;
  const all = names.map((n) => n.replace(/[^\p{L}\p{N} ]/gu, "")).join("|");
  if (new RegExp(`^\\s*(?:please )?(?:turn|switch) (?:off (?:${all})|(?:${all}) off)[\\s.!]*$|^\\s*(?:${all})を(?:終了|停止|オフに)して[\\s。]*$`, "i").test(heard)) return "voice off";
  const [, hey, name = "", mark = "", rest = ""] = new RegExp(`^\\s*((?:hey|hi|ok|okay)[\\s,]+)?(${all})(?=[\\s,.!?、。！？]|$)([\\s,.!?、。！？]*)(.*)$`, "is").exec(heard) ?? [];
  if (!name) return heard;
  if (rest && parseCommand(rest)) return rest;
  // Called by its own name: alone, after "hey", or with a pause behind it. "Voice messages fail" is a sentence.
  return name.toLowerCase() === names[0].toLowerCase() && (hey || !rest || /\S/.test(mark)) ? rest : heard;
}

const FILLER = new Set(["um", "uh", "hmm", "hm", "mm", "mhm", "ah", "oh", "er", "えっと", "えーと", "ええと", "あの", "うーん", "うん", "んー"]);
/** Sounds of thinking, and one lone character, which is how a cough or a hum is heard: no message. */
export const isFiller = (heard) => {
  const words = plainWords(heard);
  return words.length <= 1 || words.split(" ").every((w) => FILLER.has(w));
};
/** "Why?": as short as a scrap of an echo, but what a person says who interrupts. */
export const isShortQuestion = (heard) => /^(?:why|why not|what|what's that|how|how come|who|when|where|which|which one|really|なぜ|なんで|どうして|なに|誰|いつ|どこ|どれ|本当)$/.test(plainWords(heard));

// What voice mode says. A prompt never contains a word that answers it, or the microphone hearing the app would answer.
const en = {
  listening: "I'm listening.", understands: "From now on I understand English.", working: "Working on it.", still: "Still working.",
  done: "Finished.", shown: "Done.", rest: "The rest is on the screen.", stopped: "Stopped.", cancelled: "All right, I won't.", refused: "Refused.",
  failed: "That did not work. Please look at the screen.", gone: "That is not on the screen any more.",
  many: (name) => `There are several called ${name}. Please click the one you mean.`,
  byHand: (label) => `${label} is one to press by hand. Please click it.`,
  pressIt: (label) => `I'm about to press ${label}. Shall I?`,
  setIt: (label, value) => `I'm about to set ${label} to ${value}. Shall I?`,
  needsClick: "Please check this one on the screen and click there. By voice you can only refuse it.",
};
const ja = {
  listening: "聞いています。", understands: "これからは日本語がわかります。", working: "作業しています。", still: "まだ作業中です。",
  done: "終わりました。", shown: "できました。", rest: "続きは画面にあります。", stopped: "止めました。", cancelled: "わかりました。何もしません。", refused: "断りました。",
  failed: "うまくいきませんでした。画面を見てください。", gone: "それはもう画面にありません。",
  many: (name) => `${name}がいくつもあります。どれかをクリックしてください。`,
  byHand: (label) => `${label}は手で押すボタンです。クリックしてください。`,
  pressIt: (label) => `${label}を押します。よろしいですか。`,
  setIt: (label, value) => `${label}に「${value}」を入れます。よろしいですか。`,
  needsClick: "これは画面で確かめて、クリックしてください。声では断ることだけできます。",
};
export const MESSAGES = { en, ja };
