/**
 * The learning plan. Three simple, well-tested ideas:
 *  1. a short daily walk: reading, arithmetic, typing, how things work, planning, people;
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
  ["read"],
  ["math"],
  ["type"],
  ["house", "car", "space", "body"], // how things work
  ["clock", "money", "robot", "blueprint", "logic", "trace", "memory"], // time and money, planning, patterns, writing
  ["comic"], // other people, safety
];

export const ROUNDS: Record<GameId, number> = { read: 6, math: 7, type: 4, car: 5, space: 5, body: 5, house: 5, money: 5, clock: 5, comic: 1, find: 6, trace: 3, robot: 2, blueprint: 2, logic: 4, memory: 1 };

export function walk(lang: Lang) {
  let day = progress.days[lang];
  if (!day || day.date !== today()) {
    const last = (g: GameId) => progress.last[`${lang}:${g}`] ?? -1;
    day = { date: today(), done: 0, planted: false, steps: WALK.map((area) => area.reduce((a, b) => (last(b) < last(a) ? b : a))) };
    // letters first while they are still being learned
    if (progress.levels[`letters:${lang}`]) day.steps[0] = "find";
    progress.days[lang] = day;
    save();
  }
  return day;
}

// ------------------------------------------------------------------ level

const VERSION = 3;
/** Start: reads syllables, adds within ten, plans the robot's way. Parents can move every start in their panel. */
const START: [string, number][] = [["read", 4], ["type", 2], ["math", 5], ["logic", 4], ["car", 0], ["space", 0], ["body", 0], ["house", 0], ["money", 0], ["clock", 0]];
const START_ANY: [string, number][] = [["robot", 2], ["blueprint", 2], ["memory", 0]];

export function ensureLevels(lang: Lang) {
  if (progress.v < VERSION) {
    // plans and levels of the earlier, much easier curriculum
    progress.days = {};
    progress.v = VERSION;
    for (const [g, v] of START_ANY) progress.levels[g] = Math.max(progress.levels[g] ?? 0, v);
    for (const l of ["ru", "en", "uz"]) delete progress.levels[`logic:${l}`];
  }
  for (const [g, v] of START) progress.levels[`${g}:${lang}`] ??= v;
  save();
}

/** Steps shown to parents. A step can be chosen as the starting point. */
export const STAGES: Partial<Record<GameId, [number, string][]>> = {
  read: [[0, "слоги"], [6, "короткие слова"], [14, "слова и правописание"], [26, "предложения"], [40, "читает и выполняет"]],
  type: [[0, "короткие слова"], [8, "слова на слух"], [18, "строчки с пробелом"], [32, "предложения"]],
  math: [[0, "до 10"], [8, "примеры до 10, десяток"], [20, "до 20"], [34, "до 100"]],
  money: [[0, "монеты до 10"], [10, "покупки до 20, сдача"]],
  clock: [[0, "целые часы"], [8, "половина часа"], [18, "сколько будет потом"]],
};
export function stage(g: GameId, lang: Lang): string {
  const lv = progress.levels[levelKey(g, lang)] ?? 0;
  return STAGES[g]?.filter(([min]) => lv >= min).at(-1)?.[1] ?? "";
}
export function setStage(g: GameId, lang: Lang, min: number) {
  progress.levels[levelKey(g, lang)] = min;
  save();
}

/** Up by one for a clean answer, faster when it is clearly too easy. */
const streak: Record<string, number> = {};
export function levelUpKey(key: string, right: boolean) {
  streak[key] = right ? (streak[key] ?? 0) + 1 : 0;
  if (right) progress.levels[key] = (progress.levels[key] ?? 0) + (streak[key] >= 6 ? 3 : streak[key] >= 3 ? 2 : 1);
}
export const levelUp = (g: GameId, lang: Lang, right: boolean) => levelUpKey(levelKey(g, lang), right);

const levelKey = (g: GameId, lang: Lang) => (["memory", "robot", "blueprint"].includes(g) ? g : `${g}:${lang}`);
const STEP_BACK: Partial<Record<GameId, number>> = { robot: 1, blueprint: 1, memory: 1 };

/** After an activity: write it down; if it was too hard, step back so the next time goes well. */
export function record(g: GameId, lang: Lang, ok: number, miss: number) {
  if (ok + miss === 0) return;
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
