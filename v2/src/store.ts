import type { Lang, ThemeId } from "./content";

export interface Settings {
  lang: Lang;
  mascot: string;
  sfx: number; // 0..1
  voice: boolean;
  lowercase: boolean; // also show small letters next to capitals
  music: boolean;
  theme: ThemeId;
}

export interface Progress {
  finds: Record<string, number>; // "ru:А" -> times found
  words: Record<string, number>; // "ru:КОТ" -> times built
  stars: number; // stars toward the next sticker (0..4)
  stickers: string[];
  presses: number;
  seen: Record<string, number>; // vocabulary / thinking items answered right
  levels: Record<string, number>; // per game difficulty
  map?: Record<string, Record<string, number>>; // adventure map, per language: "chapter.station" -> stars
}

const SKEY = "ktrain2.settings";
const PKEY = "ktrain2.progress";

const defaults: Settings = { lang: "ru", mascot: "1f984", sfx: 0.7, voice: true, lowercase: false, music: false, theme: "meadow" };
const emptyProgress = (): Progress => ({ finds: {}, words: {}, stars: 0, stickers: [], presses: 0, seen: {}, levels: {} });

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
if (!["meadow", "ice", "stage", "heroes"].includes(settings.theme)) settings.theme = "meadow";
progress.seen ??= {};
progress.levels ??= {};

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
