/**
 * The learning plan. Three simple, well-tested ideas:
 *  1. a short daily walk of six activities, one from every area, the least practised first;
 *  2. spaced repetition: what was learned comes back after 1, 3, 7, 14 and 30 days;
 *  3. difficulty follows the child: about four answers out of five should be right.
 */
import type { Lang } from "./content";
import { type GameId, type Place, PLACES, progress, save, settings } from "./store";
import { pickLearning } from "./games/common";

// ------------------------------------------------------------------ days

const pad = (n: number) => String(n).padStart(2, "0");
export function today(d = new Date()): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}
/** Local day number, for "due in 3 days" arithmetic. */
export function dayNo(d = new Date()): number {
  return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000);
}
export const placeToday = (): Place => (settings.place === "auto" ? PLACES[dayNo() % PLACES.length] : settings.place);

// ------------------------------------------------------------------ the daily walk

/** One stop per area. Inside an area the activity practised longest ago comes first. */
const WALK: GameId[][] = [
  ["sounds"], // hearing sounds and syllables
  ["find"], // knowing letters
  ["trace", "words"], // writing
  ["count", "digits"], // number
  ["logic", "robot", "blueprint", "memory"], // thinking and building
  ["feelings", "order", "vocab"], // the world and other people
];

export const ROUNDS: Record<GameId, number> = {
  sounds: 4, find: 5, trace: 3, words: 3, count: 4, digits: 4, logic: 4, robot: 2, blueprint: 2, memory: 1, feelings: 3, order: 3, vocab: 4, free: 0,
};

export function walk(lang: Lang) {
  let day = progress.days[lang];
  if (!day || day.date !== today()) {
    const last = (g: GameId) => progress.last[`${lang}:${g}`] ?? -1;
    day = { date: today(), done: 0, planted: false, steps: WALK.map((area) => area.reduce((a, b) => (last(b) < last(a) ? b : a))) };
    progress.days[lang] = day;
    save();
  }
  return day;
}

// ------------------------------------------------------------------ level

/** Where a talkative four-year-old who builds with blocks starts. */
const START: [string, number][] = [["vocab", 8], ["logic", 4], ["count", 6], ["sounds", 0]];

export function ensureLevels(lang: Lang) {
  for (const [g, v] of START) progress.levels[`${g}:${lang}`] ??= v;
  save();
}

const levelKey = (g: GameId, lang: Lang) => (["memory", "robot", "blueprint"].includes(g) ? g : `${g}:${lang}`);
const STEP_BACK: Partial<Record<GameId, number>> = { robot: 1, blueprint: 1, memory: 1, words: 1 };

/** After an activity: write it down; if it was too hard, step back so the next time goes well. */
export function record(g: GameId, lang: Lang, ok: number, miss: number) {
  if (ok + miss === 0 || g === "free") return;
  progress.log.push({ d: today(), l: lang, g, ok, miss });
  if (progress.log.length > 500) progress.log.splice(0, progress.log.length - 500);
  progress.last[`${lang}:${g}`] = dayNo();
  const k = levelKey(g, lang);
  if (ok >= 2 && ok / (ok + miss) < 0.55 && progress.levels[k]) progress.levels[k] = Math.max(0, progress.levels[k] - (STEP_BACK[g] ?? 4));
  save();
}

/** Share of right tries over the last few sessions, or null when there is too little to tell. */
export function accuracy(g: GameId, lang: Lang): number | null {
  const e = progress.log.filter((x) => x.g === g && x.l === lang).slice(-5);
  const ok = e.reduce((a, x) => a + x.ok, 0);
  const all = e.reduce((a, x) => a + x.ok + x.miss, 0);
  return all >= 4 ? ok / all : null;
}

// ------------------------------------------------------------------ spaced repetition

const GAP = [0, 1, 3, 7, 14, 30]; // days until the next review, by box

export function review(key: string, right: boolean) {
  const s = (progress.srs[key] ??= { b: 0, d: dayNo() });
  // one step up a day at most: five right answers in a row today are not five weeks of memory
  if (right) {
    if (s.d <= dayNo()) s.b = Math.min(GAP.length - 1, s.b + 1);
  } else s.b = Math.max(0, s.b - 1);
  s.d = dayNo() + GAP[s.b];
}
export const box = (key: string) => progress.srs[key]?.b ?? 0;

/** Next item to practise: half the time something due for review, otherwise the least practised. */
export function pickNext<T>(items: T[], key: (t: T) => string, score: (t: T) => number, avoid?: T): T {
  const due = items.filter((t) => t !== avoid && progress.srs[key(t)] && box(key(t)) > 0 && progress.srs[key(t)].d <= dayNo());
  if (due.length && Math.random() < 0.5) return due[Math.floor(Math.random() * due.length)];
  return pickLearning(items, score, avoid);
}

// ------------------------------------------------------------------ time

export function addTime(sec: number) {
  progress.time[today()] = (progress.time[today()] ?? 0) + sec;
  save();
}
export const minutesOn = (date: string) => Math.round((progress.time[date] ?? 0) / 60);
/** Seconds left today; Infinity when parents switched the limit off. */
export function timeLeft(): number {
  if (!settings.limit) return Infinity;
  return settings.limit * 60 + (progress.bonus[today()] ?? 0) - (progress.time[today()] ?? 0);
}
export function moreTime(min: number) {
  const t = today();
  progress.bonus[t] = (progress.bonus[t] ?? 0) + Math.max(0, -timeLeft()) + min * 60;
  save();
}
