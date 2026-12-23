import type { Lang } from "./content";

export type Place = "valley" | "forest" | "sea" | "snow";
export const PLACES: Place[] = ["valley", "forest", "sea", "snow"];

export type GameId =
  | "count" | "digit" | "farm" | "forest" | "sea" | "africa" | "food" | "film" | "order" | "keys" | "abc" | "read" | "type" | "math" | "mul" | "eqn" | "phys" | "car" | "space" | "body" | "house" | "money" | "clock" | "comic" | "tale" | "sudoku" | "numword" | "pen" | "trace" | "robot" | "blueprint" | "logic" | "memory";

export interface Settings {
  lang: Lang;
  sfx: number; // 0..1
  voice: boolean;
  speech: boolean; // the generated voice reads whole phrases; off until its stress and intonation are good. Names are always said
  lowercase: boolean; // also show small letters next to capitals
  tune: boolean; // quiet music
  place: Place | "auto"; // auto: another place every day
  limit: number; // minutes of play a day, 0 = no limit
  name: string; // the child's name, for typing it
  names: boolean; // digits and letters say their names when the mouse rests on them; off: it distracted
  auto: boolean; // the next season opens by itself when this one is learned
  open: Partial<Record<GameId, boolean>>; // opened or closed by a parent; the rest follows the seasons
}

/** One finished activity: how many answers were right and how many tries missed. */
export interface LogEntry {
  d: string;
  l: Lang;
  g: GameId;
  ok: number;
  miss: number;
}

export interface Progress {
  v: number; // version of the curriculum these levels belong to
  finds: Record<string, number>; // "ru:А" -> times found
  seen: Record<string, number>; // tasks solved without a miss
  levels: Record<string, number>; // per game difficulty
  work: Record<string, { n: number; ok: number }>; // tasks done on the present step of a skill
  course: { lesson: number; at: number; ok: number; total: number; weak: Record<number, number> }; // the numbers from 1 to 9 (course.ts)
  srs: Record<string, { b: number; d: number }>; // spaced repetition: box and the day number when it is due
  last: Record<string, number>; // "ru:count" -> day number of the last practice
  log: LogEntry[];
  time: Record<string, number>; // "2026-12-21" -> seconds played
  bonus: Record<string, number>; // extra seconds allowed by a parent that day
  days: Partial<Record<Lang, { date: string; steps: GameId[]; done: number; planted: boolean; finds?: string[] }>>;
  garden: string[]; // plants of the earlier version, moved into the valley
  valley: { p: string; x: number; y: number }[]; // her own place: piece and where it stands, in %
  bag: string[]; // found, not placed yet
  walks: number; // finished walks
  chapter: number; // of the way to school (path.ts)
  steps: number; // stops finished in this chapter
  shown: Record<string, number>; // how many times the hand or a lesson has shown something
  world: string; // the hero she goes with today
  skin: Record<string, number>; // what each hero wears: 0 = the usual clothes
}

const SKEY = "ktrain2.settings";
const PKEY = "ktrain2.progress";

const defaults: Settings = { lang: "ru", sfx: 0.5, voice: true, speech: false, lowercase: false, tune: true, place: "auto", limit: 20, name: "", names: false, auto: true, open: {} };
const emptyProgress = (): Progress => ({
  v: 0, finds: {}, seen: {}, levels: {}, work: {}, course: { lesson: 0, at: 0, ok: 0, total: 0, weak: {} }, srs: {}, last: {}, log: [], time: {}, bonus: {}, days: {}, garden: [], valley: [], bag: [], walks: 0, chapter: 0, steps: 0, shown: {}, world: "sky", skin: {},
});

function load<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key);
    return v ? { ...fallback, ...JSON.parse(v) } : fallback;
  } catch {
    return fallback;
  }
}

export const settings: Settings = load(SKEY, defaults);
export const progress: Progress = load(PKEY, emptyProgress());

if (progress.garden.length) {
  progress.walks = progress.garden.length;
  progress.valley.push(...progress.garden.slice(-28).map((p, i) => ({ p, x: 14 + (i % 7) * 11, y: 56 + Math.floor(i / 7) * 11 })));
  progress.garden = [];
}
if (!["ru", "en", "uz"].includes(settings.lang)) settings.lang = "ru";
if (settings.place !== "auto" && !PLACES.includes(settings.place)) settings.place = "auto";

/**
 * Free play: an activity whose turn on the way has not come yet can be tried, but it leaves no trace: no levels, no rewards, no heroes.
 * Only the time spent is kept.
 */
let frozen: string | null = null;
const kept = () => ({ time: progress.time, bonus: progress.bonus, shown: progress.shown });
export function freeze() {
  frozen ??= JSON.stringify(progress);
}
export function thaw() {
  if (!frozen) return;
  Object.assign(progress, JSON.parse(frozen), kept());
  frozen = null;
  save();
}
export const isFree = () => !!frozen;

let saveTimer = 0;
export function save() {
  clearTimeout(saveTimer);
  saveTimer = window.setTimeout(() => {
    try {
      localStorage.setItem(SKEY, JSON.stringify(settings));
      localStorage.setItem(PKEY, frozen ? JSON.stringify({ ...JSON.parse(frozen), ...kept() }) : JSON.stringify(progress));
    } catch {
      /* storage full or disabled: the game still works */
    }
  }, 300);
}

export function resetProgress() {
  Object.assign(progress, emptyProgress());
  save();
}

export const findKey = (lang: Lang, id: string) => `${lang}:${id}`;
