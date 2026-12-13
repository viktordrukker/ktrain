import raw from "./data/content.json";

export type Lang = "ru" | "en" | "uz";
export const LANGS: Lang[] = ["ru", "en", "uz"];

export interface Unit {
  id: string;
  label: string;
  keys: string[]; // KeyboardEvent.code, pressed in order
  name: string;
  word: string | null;
  emoji: string | null;
}
export interface Word {
  id: string;
  text: string;
  parts: string[]; // unit labels, upper-case
  emoji: string;
}
export interface LangPack {
  name: string;
  flag: string;
  voice: string;
  script: "cyrillic" | "latin";
  keyboard: { rows: string[][] };
  units: Unit[];
  order: string[];
  digits: string[];
  words: Word[];
  phrases: { praise: string[] } & Record<string, unknown>;
}
export interface VocabItem {
  emoji: string;
  cat: string;
  ru: string;
  en: string;
  uz: string;
}
export interface ColorItem {
  id: string;
  hex: string;
  ru: string;
  en: string;
  uz: string;
}
export interface ShapeItem {
  id: string;
  ru: string;
  en: string;
  uz: string;
}
export interface Theme {
  mascot: string;
  icon: string;
  burst: string[];
}
export type ThemeId = "meadow" | "ice" | "stage" | "heroes";
interface Content {
  vocab: VocabItem[];
  colors: ColorItem[];
  shapes: ShapeItem[];
  themes: Record<ThemeId, Theme>;
  languages: Record<Lang, LangPack>;
  countItems: string[];
  stickers: string[];
  ui: Record<string, string> & { mascots: string[] };
}

export const content = raw as unknown as Content;

export const pack = (lang: Lang): LangPack => content.languages[lang];

export const img = (cp: string) => `./assets/img/${cp}.webp`;

/** Stable ASCII file id for any label ("Oʻ" -> "4f-2bb"). Must match tools/build_voice.py. */
export const fid = (s: string) => [...s].map((c) => c.codePointAt(0)!.toString(16)).join("-");

export type GamePhrase =
  | "odd" | "next" | "big" | "small" | "howMany" | "count" | "more" | "shadow" | "pairs" | "introFree" | "pickGame"
  | "levelDone" | "chest" | "chapterDone" | "robotGo" | "robotPlan" | "robotBump" | "robotStars" | "robotFix"
  | "bpCopy" | "bpMirror" | "bpAlmost" | "total" | "missing";

export const voice = {
  letter: (u: Unit) => `l_${fid(u.id)}`,
  letterWord: (u: Unit) => `lw_${fid(u.id)}`,
  find: (u: Unit) => `f_${fid(u.id)}`,
  digit: (n: number) => `d_${n}`,
  findDigit: (n: number) => `fd_${n}`,
  buildWord: (w: Word) => `bw_${fid(w.id)}`,
  wordDone: (w: Word) => `wd_${fid(w.id)}`,
  praise: (i: number) => `p_${i}`,
  hello: "hello",
  vocabName: (v: VocabItem) => `v_${v.emoji}`,
  vocabWhere: (v: VocabItem) => `vw_${v.emoji}`,
  colorName: (c: ColorItem) => `c_${c.id}`,
  colorWhere: (c: ColorItem) => `cw_${c.id}`,
  shapeName: (s: ShapeItem) => `s_${s.id}`,
  shapeWhere: (s: ShapeItem) => `sw_${s.id}`,
  game: (k: GamePhrase) => `g_${k}`,
  firstLetter: (u: Unit) => `fl_${fid(u.id)}`,
  title: (id: string) => `t_${id}`,
  tryAgain: "try",
  sticker: "sticker",
};

/** Label printed on an on-screen key for this language, keyed by event.code. */
export function keyLabels(lang: Lang): Map<string, string> {
  const m = new Map<string, string>();
  for (const row of pack(lang).keyboard.rows)
    for (const cell of row) {
      const [code, label] = cell.split(":");
      m.set(code, label);
    }
  return m;
}

export function unitByLabel(lang: Lang, label: string): Unit | undefined {
  const up = label.toUpperCase();
  return pack(lang).units.find((u) => u.label.toUpperCase() === up);
}

/** For free play: the single-key unit that a physical key produces. */
export function unitForCode(lang: Lang, code: string): Unit | undefined {
  return pack(lang).units.find((u) => u.keys.length === 1 && u.keys[0] === code && u.label.length === 1);
}

export function digitForCode(code: string): number | null {
  const m = /^(?:Digit|Numpad)(\d)$/.exec(code);
  return m ? Number(m[1]) : null;
}

/** Characters a key should type in each script; used for the "wrong keyboard layout" hint. */
export function scriptOf(ch: string): "cyrillic" | "latin" | null {
  if (ch.length !== 1) return null;
  if (/[Ѐ-ӿ]/.test(ch)) return "cyrillic";
  if (/[A-Za-z]/.test(ch)) return "latin";
  return null;
}
