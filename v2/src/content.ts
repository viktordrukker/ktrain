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
export interface ReadWord {
  w: string;
  syl: string[];
  emoji: string;
}
/** Pictures placed in a square: [picture, x %, y %, width %]. */
export type Scene = [string, number, number, number][];
export type TopicId = "car" | "space" | "body" | "house";
/** Answers to a "why" question; "a" is the right one. */
export type WhyKey = "a" | "b" | "c";
export interface LangPack {
  name: string;
  flag: string;
  voice: string;
  script: "cyrillic" | "latin";
  keyboard: { rows: string[][] };
  units: Unit[];
  order: string[];
  words: Word[];
  phrases: { praise: string[] } & Record<string, unknown>;
  missions: string[];
  game: Record<string, string>;
  cons: string; // consonants and vowels for the first syllables ("" in English)
  vows: string;
  read: ReadWord[]; // every word that has a picture, short ones first
  sentences: string[][]; // by group; same order as content.scenes
  doIt: Record<"digit" | "letter" | "word" | "sum" | "space", string>;
  typePhrases: string[];
  topics: Record<TopicId, { parts: Record<string, { name: string; label: string; does: string; ask: string }>; chains: { ask: string; end: string }[]; why: Record<WhyKey | "q" | "hint" | "because", string>[]; early: Record<string, string>; fix: string[] }>;
  clock: { hour: string[]; half: string[]; later: string[]; yes: [string, string] };
  numbers: string[]; // zero to twenty in words
  titles: Record<string, string>;
  story: Record<string, { start: string[]; mid: string[]; end: string[] }>; // every skill is an episode (STORY.md)
  films: Record<FilmId, { title: string; shots: string[] }>;
  pages: Record<PageId, Record<string, { name: string; fact: string; q: string; a: string }>>;
  ui: { level: string; skin: string; hello: string; skill: string; know: string; sink: string; float: string };
  worlds: Record<string, { name: string; hello: string }>;
  comics: { frames: string[]; options: { do: string; then: string }[] }[];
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
export type PageId = "farm" | "forest" | "sea" | "food" | "africa";
export interface PageThing {
  id: string; // its picture
  x: number;
  y: number;
  w: number;
  chain: string[]; // where it comes from and what comes of it, in pictures
}
export type FilmId = "house" | "daynight" | "number" | "car" | "food" | "lever" | "gears" | "lamp" | "ship" | "winter" | `story-${number}-${"open" | "end"}`;
interface Content {
  films: Partial<Record<FilmId, number[]>> & Record<FilmId, number[]>; // where every shot begins, in seconds; only the films that are here
  pages: Record<PageId, { bg: string; night: string[]; still: string[]; things: PageThing[] }>;
  vocab: VocabItem[];
  colors: ColorItem[];
  shapes: ShapeItem[];
  languages: Record<Lang, LangPack>;
  plants: string[];
  scenes: Scene[][];
  stories: ({ pic: string; n: number } & Record<Lang, string>)[];
  topics: Record<TopicId, { parts: string[]; chains: string[][]; assemble: boolean; fix: string[]; why: string[] }>;
  shop: [string, number][]; // picture, price
  comics: { id: string; frames: { bg: string; s: Scene }[]; options: { icon: Scene[number]; good: boolean; s: Scene }[] }[];
  ui: { home: string; point: string };
  art: { heroes: string[]; worlds: string[]; primer: string[]; music: string[]; skins: string[]; hop: string[]; run: string[]; living: Record<string, Record<string, import("./living").Place>>; hopPoints: Record<string, { tall: number; lids?: boolean; frames: Record<string, { knot: number[]; body: number[]; foot: number[]; air?: number }> }>; mama: string[]; wind: string[]; blink: string[]; scarf: string[]; stages: Record<string, string[]>; paths: Record<string, [number, number][]> };
}

export const content = raw as unknown as Content;

export const pack = (lang: Lang): LangPack => content.languages[lang];

export const img = (cp: string) => `./assets/img/${cp}.webp`;

/** Stable ASCII file id for any label ("Oʻ" -> "4f-2bb"). Must match tools/build_voice.py. */
export const fid = (s: string) => [...s].map((c) => c.codePointAt(0)!.toString(16)).join("-");

export type GamePhrase =
  | "next" | "missing" | "pairs" | "pairsNum" | "robotGo" | "robotPlan" | "robotBump" | "robotStars" | "robotFix" | "bpCopy" | "bpMirror" | "bpAlmost"
  | "walkStart" | "walkNext" | "found" | "valley" | "tooMany" | "tooFew" | "tipNext" | "tipTable" | "evening" | "slow" | "trace" | "again"
  | "readFind" | "readPic" | "readWord" | "readSent" | "readDo" | "typeCopy" | "typeEar" | "typePhrase" | "typeName"
  | "line" | "ten" | "scale" | "build" | "which" | "seq" | "cmp" | "solve" | "plus" | "minus" | "equals" | "partHere"
  | "countHow" | "countDown" | "countBoth" | "helper" | "penWrite" | "numRead" | "numWrite" | "numType" | "countFind" | "countUp" | "digitMeet" | "digitHear" | "order" | "taleWatch" | "lesson"
  | "tale" | "taleNo" | "taleTell" | "abcSyl" | "startName" | "startWord" | "keysNew" | "keysRow" | "keysEar" | "keysPic" | "keysWord" | "abcKey" | "abcStart" | "abcAll" | "abcSmall" | "times" | "mulArray" | "mulRect" | "mulSkip" | "eqnBag" | "eqnTwins" | "eqnShapes" | "eqnX" | "physLever" | "physLeverB" | "physGears" | "physGearsB" | "physCircuit" | "physCircuitB" | "physCircuitNo" | "physFloat" | "physFloatB" | "physSinkB" | "physShipB" | "physMirror" | "physMirrorB" | "sudoku" | "sudokuNo" | "weighMax" | "weighMin" | "odd" | "weighTip" | "oddTip" | "newWorld" | "chooseWorld"
  | "pay" | "coins" | "enough" | "change" | "both" | "clockRead" | "clockSet" | "clockHelp";

/** Names of the voice clips. Must match clips() in tools/build_voice.py. */
export const voice = {
  letter: (u: Unit) => `l_${fid(u.id)}`,
  letterWord: (u: Unit) => `lw_${fid(u.id)}`,
  num: (n: number) => `n_${n}`,
  word: (w: string) => `rw_${fid(w)}`,
  syl: (s: string) => `sl_${fid(s)}`,
  sentence: (g: number, i: number) => `st_${g}_${i}`,
  phrase: (i: number) => `tp_${i}`,
  story: (i: number) => `sm_${i}`,
  /** the bare name of a thing in the encyclopedia */
  thing: (t: TopicId | PageId, id: string) => `pn_${t}_${id}`,
  part: (t: TopicId, id: string) => `ca_${t}_${id}`,
  chainEnd: (t: TopicId, i: number) => `ce_${t}${i ? `_${i}` : ""}`,
  why: (t: TopicId, i: number) => `wq_${t}_${i}`,
  because: (t: TopicId, i: number) => `wb_${t}_${i}`,
  /** full hour, half past, "what time in n hours" */
  hour: (h: number) => `ck_${h}`,
  half: (h: number) => `ch_${h}`,
  later: (n: number) => `cl_${n}`,
  frame: (c: number, i: number) => `cm_${c}_${i}`,
  option: (c: number, i: number) => `co_${c}_${i}`,
  outcome: (c: number, i: number) => `cr_${c}_${i}`,
  colorName: (c: ColorItem) => `c_${c.id}`,
  shapeName: (s: ShapeItem) => `s_${s.id}`,
  game: (k: GamePhrase) => `g_${k}`,
  title: (id: string) => `t_${id}`,
  world: (id: string) => `wo_${id}`,
  mission: (i: number) => `ms_${i}`,
  praise: (i: number) => `p_${i}`,
  hello: "hello",
  tryAgain: "try",
};

/** The word for a picture, for places that show the picture alone. */
export const wordFor = (lang: Lang, cp: string) => pack(lang).read.find((w) => w.emoji === cp);

/** Physical key for a character: letters by the layout of the language, space; null for marks that need no key. */
export function codeFor(lang: Lang, ch: string): string | null {
  if (ch === " ") return "Space";
  for (const row of pack(lang).keyboard.rows)
    for (const cell of row) {
      const [code, label] = cell.split(":");
      if (label === ch) return label === "ʻ" ? null : code;
    }
  return null;
}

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

/** Russian primers print vowels red and consonants blue; the colour tells the child something, so we keep it everywhere. */
const VOWELS = new Set(["А", "Е", "Ё", "И", "О", "У", "Ы", "Э", "Ю", "Я", "A", "E", "I", "O", "U", "Oʻ"]);
export function letterKind(label: string): "vow" | "con" | "sign" {
  if (VOWELS.has(label)) return "vow";
  return label === "Ь" || label === "Ъ" || !/\p{L}/u.test(label) ? "sign" : "con";
}
