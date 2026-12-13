/**
 * Adventure map: chapters of 6 short levels (stations) + a present at the end.
 * A station is one game played for a few rounds at a minimum difficulty ("floors": progress.levels keys).
 * Finishing gives 1-3 stars (by mistakes) and opens the next station. The map never ends: later chapters
 * are generated with growing difficulty.
 */
import type { Lang } from "./content";
import { progress, save } from "./store";

export type GameId = "find" | "words" | "count" | "vocab" | "logic" | "memory" | "digits" | "robot" | "blueprint";

export interface Station {
  game: GameId;
  floors: Record<string, number>;
  rounds: number;
}

export const STATIONS_PER_CHAPTER = 6;

const ROUNDS: Partial<Record<GameId, number>> = { memory: 2, words: 3, robot: 3, blueprint: 3 };

function floorKey(game: GameId, lang: Lang): string {
  switch (game) {
    case "find": return `find:${lang}:letters`;
    case "digits": return `find:${lang}:digits`;
    case "memory": return "memory";
    case "robot": return "robot";
    case "blueprint": return "blueprint";
    default: return `${game}:${lang}`;
  }
}

function st(lang: Lang, game: GameId, floor: number): Station {
  return { game, floors: { [floorKey(game, lang)]: floor }, rounds: ROUNDS[game] ?? 5 };
}

const LATER: GameId[] = ["robot", "blueprint", "words", "logic", "find", "count", "memory", "vocab", "digits"];

export function chapter(c: number, lang: Lang): Station[] {
  const s = (g: GameId, f: number) => st(lang, g, f);
  if (c === 0) return [s("find", 6), s("vocab", 8), s("robot", 0), s("count", 6), s("logic", 4), s("blueprint", 0)];
  if (c === 1) return [s("words", 0), s("robot", 1), s("logic", 10), s("blueprint", 1), s("digits", 6), s("memory", 0)];
  if (c === 2) return [s("find", 10), s("words", 1), s("count", 16), s("robot", 2), s("blueprint", 2), s("logic", 16)];
  const k = c - 3;
  const floor: Record<GameId, number> = {
    robot: Math.min(3 + k, 6), blueprint: Math.min(2 + Math.ceil(k / 2), 5), words: Math.min(1 + k, 2),
    logic: 16 + 4 * k, find: 12 + 3 * k, count: 16 + 3 * k, memory: 3 + k, vocab: 25 + 3 * k, digits: 10,
  };
  return Array.from({ length: STATIONS_PER_CHAPTER }, (_, i) => {
    const g = LATER[(c * 4 + i) % LATER.length];
    return s(g, floor[g]);
  });
}

// ------------------------------------------------------------------ progress (per language)

type MapProgress = Record<string, number>; // "c.s" -> stars (1..3); "c.6" -> 1 when the present is opened

function mp(lang: Lang): MapProgress {
  progress.map ??= {};
  return (progress.map[lang] ??= {});
}

export const starsAt = (lang: Lang, c: number, s: number) => mp(lang)[`${c}.${s}`] ?? 0;

/** The first station not done yet: [chapter, station]; station 6 = the present. */
export function current(lang: Lang): [number, number] {
  const m = mp(lang);
  for (let c = 0; ; c++)
    for (let s = 0; s <= STATIONS_PER_CHAPTER; s++) if (!m[`${c}.${s}`]) return [c, s];
}

export function isOpen(lang: Lang, c: number, s: number): boolean {
  const [cc, cs] = current(lang);
  return c < cc || (c === cc && s <= cs);
}

export function complete(lang: Lang, c: number, s: number, stars: number) {
  const k = `${c}.${s}`;
  mp(lang)[k] = Math.max(mp(lang)[k] ?? 0, stars);
  save();
}

export function applyFloors(stn: Station) {
  for (const [k, v] of Object.entries(stn.floors)) progress.levels[k] = Math.max(progress.levels[k] ?? 0, v);
  save();
}

export const starsFor = (misses: number, rounds: number) => (misses <= Math.max(1, rounds / 4) ? 3 : misses <= rounds ? 2 : 1);
