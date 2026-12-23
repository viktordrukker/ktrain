/**
 * The learning plan. Four simple, well-tested ideas:
 *  1. a short daily walk, mostly the same few skills, with a page of the encyclopedia in the middle;
 *  2. small even steps: many tasks of one kind before the next kind;
 *  3. spaced repetition: what was learned comes back after 1, 3, 7, 14 and 30 days (srs.ts);
 *  4. nothing is known until it was right on another day.
 */
import type { Lang } from "./content";
import { type GameId, progress, save, settings } from "./store";
import { pickLearning } from "./games/common";
import { CHAPTERS, KNOWS, SKILLS, chapterNo, isOpen, met } from "./path";
import { box, dayNo, isDue, review } from "./srs";
export { box, dayNo, review };

// ------------------------------------------------------------------ days

const pad = (n: number) => String(n).padStart(2, "0");
export function today(d = new Date()): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

// ------------------------------------------------------------------ the daily walk

export const ROUNDS: Record<GameId, number> = { count: 10, digit: 5, order: 2, farm: 4, forest: 4, sea: 4, africa: 4, food: 4, film: 1, keys: 5, abc: 3, read: 6, type: 4, math: 7, mul: 6, eqn: 5, phys: 4, car: 5, space: 5, body: 5, house: 5, money: 5, clock: 5, comic: 1, tale: 1, sudoku: 1, trace: 3, robot: 2, blueprint: 2, logic: 5, memory: 1 };

/**
 * Six stops: mostly the skills of the present season, the same ones again and again; one page of the encyclopedia in the middle;
 * and something learned in earlier seasons, so that it is not forgotten.
 */
function plan(lang: Lang): GameId[] {
  const c = CHAPTERS[chapterNo()];
  const when = (g: GameId) => (progress.last[`${lang}:${g}`] ?? -1) - (c.goals.some((x) => x.g === g && !met(x, lang)) ? 1.5 : 0);
  const oldest = (l: GameId[]) => l.slice().sort((a, b) => when(a) - when(b));
  const goals = c.goals.map((x) => x.g);
  const now = oldest(SKILLS.filter((g) => isOpen(g) && (c.games.includes(g) || goals.includes(g))));
  const before = oldest(SKILLS.filter((g) => isOpen(g) && !now.includes(g)));
  const know = oldest(KNOWS.filter(isOpen))[0];
  if (chapterNo() === 0 && isOpen("count")) {
    const shape: GameId = isOpen("digit") ? "digit" : "count";
    return ["count", shape, "count", know ?? "count", isOpen("order") && dayNo() % 2 ? "order" : "count", shape];
  }
  const main = now.length ? now : before.length ? before : know ? [know] : (["count"] as GameId[]);
  // the numbers stay with every season
  const back = isOpen("count") && !main.includes("count") ? (["count", ...before.filter((g) => g !== "count")] as GameId[]) : before;
  const m = (i: number) => main[i % main.length];
  return [m(0), m(1), back[0] ?? m(2), know ?? m(2), m(back[0] ? 2 : 3), back[1] ?? m(3)];
}

export function walk(lang: Lang) {
  let day = progress.days[lang];
  // a parent may have closed something since the morning
  if (!day || day.date !== today() || day.steps.slice(day.done).some((g) => !isOpen(g) && g !== "count")) {
    day = { date: today(), done: day?.date === today() ? day.done : 0, planted: day?.date === today() ? day.planted : false, finds: day?.date === today() ? day.finds : [], steps: day?.date === today() ? [...day.steps.slice(0, day.done), ...plan(lang).slice(day.done)] : plan(lang) };
    progress.days[lang] = day;
    save();
  }
  return day;
}

// ------------------------------------------------------------------ level

const VERSION = 7;
/** Where the hardest tasks of an activity begin, plus a little: higher numbers would only delay a step back. */
const TOP: Partial<Record<string, number>> = { read: 46, type: 50, math: 42, logic: 30, money: 30, clock: 24, keys: 36, mul: 40, eqn: 24, sudoku: 6, memory: 12 };

export function ensureLevels(_lang: Lang) {
  if (progress.v >= VERSION) return;
  // the earlier plans jumped from step to step; now everybody starts at the beginning and goes evenly. The valley and the finds stay
  progress.days = {};
  progress.levels = {};
  progress.work = {};
  progress.chapter = progress.steps = 0;
  progress.world = "sky";
  for (const k of ["digit:", "abc:", "order:"]) for (const s of Object.keys(progress.seen)) if (s.startsWith(k)) delete progress.seen[s];
  progress.v = VERSION;
  save();
}

/** Steps shown to parents. A step can be chosen as the starting point. */
export const STAGES: Partial<Record<GameId, [number, string][]>> = {
  read: [[0, "слоги"], [6, "короткие слова"], [14, "слова и правописание"], [26, "предложения"], [40, "читает и выполняет"]],
  type: [[0, "короткие слова"], [8, "слова на слух"], [18, "строчки с пробелом"], [32, "предложения"]],
  keys: [[0, "средний ряд"], [10, "верхний ряд"], [20, "нижний ряд"], [30, "вся клавиатура"]],
  mul: [[0, "на 2 и 10"], [8, "на 5 и 3"], [16, "на 4, 6 и 9"], [28, "вся таблица"]],
  eqn: [[0, "весы"], [6, "две неизвестные"], [16, "до 20"]],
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
  delete progress.work[levelKey(g, lang)];
  delete turn[levelKey(g, lang)];
  save();
}

/**
 * Even steps. A step is a lesson of ten tasks (fewer where one task is long): seven right at the first try open the next step,
 * less than four take one step back, anything between stays. Every fourth task comes from the steps already passed.
 */
const LESSON: Partial<Record<string, number>> = { keys: 5, type: 6, mul: 8, eqn: 8, money: 8, clock: 8, logic: 8, sudoku: 3, memory: 3 };
export const lessonOf = (key: string) => LESSON[key.split(":")[0]] ?? 10;
const turn: Record<string, number> = {};
/** The step for the next task; it stays the same until the task is done. */
export function level(key: string): number {
  if (!(key in turn)) {
    const now = progress.levels[key] ?? 0;
    turn[key] = now >= 4 && Math.random() < 0.25 ? Math.floor(Math.random() * now) : now;
  }
  return turn[key];
}
export function levelUpKey(key: string, right: boolean) {
  delete turn[key];
  const w = (progress.work[key] ??= { n: 0, ok: 0 });
  w.n++;
  if (right) w.ok++;
  const n = lessonOf(key);
  if (w.n < n) return;
  const now = progress.levels[key] ?? 0;
  progress.levels[key] = Math.max(0, Math.min(TOP[key.split(":")[0]] ?? 20, now + (w.ok >= n * 0.7 ? 1 : w.ok < n * 0.4 ? -1 : 0)));
  progress.work[key] = { n: 0, ok: 0 };
}
export const levelUp = (g: GameId, lang: Lang, right: boolean) => levelUpKey(levelKey(g, lang), right);

export const levelKey = (g: GameId, lang: Lang) => (["memory", "robot", "blueprint", "sudoku"].includes(g) ? g : `${g}:${lang}`);

/** After an activity: write it down. */
export function record(g: GameId, lang: Lang, ok: number, miss: number) {
  if (ok + miss === 0) return;
  progress.log.push({ d: today(), l: lang, g, ok, miss });
  if (progress.log.length > 500) progress.log.splice(0, progress.log.length - 500);
  progress.last[`${lang}:${g}`] = dayNo();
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

/** Next item to practise: half the time something due for review, otherwise the least practised. */
export function pickNext<T>(items: T[], key: (t: T) => string, score: (t: T) => number, avoid?: T): T {
  const due = items.filter((t) => t !== avoid && isDue(key(t)));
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
