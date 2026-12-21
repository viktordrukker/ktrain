import type { Lang } from "./content";

export type Place = "valley" | "forest" | "sea" | "snow";
export const PLACES: Place[] = ["valley", "forest", "sea", "snow"];

export type GameId =
  | "find" | "trace" | "words" | "sounds" | "vocab" | "count" | "digits"
  | "logic" | "memory" | "order" | "feelings" | "robot" | "blueprint" | "free";

export interface Settings {
  lang: Lang;
  sfx: number; // 0..1
  voice: boolean;
  lowercase: boolean; // also show small letters next to capitals
  music: boolean;
  place: Place | "auto"; // auto: another place every day
  limit: number; // minutes of play a day, 0 = no limit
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
  finds: Record<string, number>; // "ru:А" -> times found
  words: Record<string, number>; // "ru:КОТ" -> times built
  seen: Record<string, number>; // vocabulary / thinking items answered right
  levels: Record<string, number>; // per game difficulty
  presses: number;
  srs: Record<string, { b: number; d: number }>; // spaced repetition: box and the day number when it is due
  last: Record<string, number>; // "ru:count" -> day number of the last practice
  log: LogEntry[];
  time: Record<string, number>; // "2026-12-21" -> seconds played
  bonus: Record<string, number>; // extra seconds allowed by a parent that day
  days: Partial<Record<Lang, { date: string; steps: GameId[]; done: number; planted: boolean }>>;
  garden: string[]; // plants, one for every finished walk
}

const SKEY = "ktrain2.settings";
const PKEY = "ktrain2.progress";

const defaults: Settings = { lang: "ru", sfx: 0.5, voice: true, lowercase: false, music: false, place: "auto", limit: 20 };
const emptyProgress = (): Progress => ({
  finds: {}, words: {}, seen: {}, levels: {}, presses: 0, srs: {}, last: {}, log: [], time: {}, bonus: {}, days: {}, garden: [],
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

if (!["ru", "en", "uz"].includes(settings.lang)) settings.lang = "ru";
if (settings.place !== "auto" && !PLACES.includes(settings.place)) settings.place = "auto";

let saveTimer = 0;
export function save() {
  clearTimeout(saveTimer);
  saveTimer = window.setTimeout(() => {
    try {
      localStorage.setItem(SKEY, JSON.stringify(settings));
      localStorage.setItem(PKEY, JSON.stringify(progress));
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
