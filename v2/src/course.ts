/**
 * Counting to ten: fifteen levels of ten tasks. Each level brings one thing: a new number, or a new thing to do with the known ones.
 *  - many:   how many are here? find the digit                find: here is the digit, where are so many?
 *  - ladder: count aloud from one up, step after step         gap:  1 2 _ 4, which one is missing?
 *  - Things, colours and arrangements always change, only the number stays. Weak and due numbers come more often.
 *  - Seven of ten right open the next level (one press beside the answer is allowed: it may be a wish to hear it). Otherwise the level comes again
 *    with other things, and nothing is said about it.
 *  - A number is known when it was right on several different days (srs.ts), not when it was right once.
 * A passed level can be played again from the map for pleasure; that does not move the course.
 */
import { progress, save } from "./store";
import { box, isDue, review } from "./srs";

export type CountTask = "many" | "find" | "ladder" | "gap";
interface Level {
  fresh: number; // the new number, 0 = none
  from: number;
  to: number;
  tasks: CountTask[];
}
const NEW: CountTask[] = ["many", "many", "ladder", "many", "find", "many", "many", "find", "ladder", "many"];
const MIX: CountTask[] = ["many", "find", "gap", "many", "ladder", "many", "find", "gap", "many", "ladder"];
const ROW: CountTask[] = ["ladder", "gap", "many", "gap", "find", "ladder", "gap", "many", "gap", "ladder"];
const L = (fresh: number, from: number, to: number, tasks: CountTask[]): Level => ({ fresh, from, to, tasks });
const LEVELS: Level[] = [
  L(3, 1, 3, NEW), L(4, 1, 4, NEW), L(5, 1, 5, NEW), L(0, 1, 5, MIX), L(6, 2, 6, NEW),
  L(7, 3, 7, NEW), L(0, 1, 7, MIX), L(8, 4, 8, NEW), L(9, 5, 9, NEW), L(10, 6, 10, NEW),
  L(0, 1, 10, MIX), L(0, 1, 10, ROW), L(0, 5, 10, MIX), L(0, 1, 10, ROW), L(0, 1, 10, MIX),
];
export const LESSON_COUNT = LEVELS.length;
export const PER_LESSON = 10;
const PASS = 7;

/** A passed level played once more: its number and how many tasks are done in it. */
let again: { lesson: number; at: number } | null = null;
export const playAgain = (lesson: number | null) => (again = lesson === null ? null : { lesson, at: 0 });
export const isAgain = () => !!again;

export const numKey = (n: number) => `num:${n}`;
export const finished = () => progress.course.lesson >= LEVELS.length;
export const lessonNo = () => again?.lesson ?? Math.min(LEVELS.length - 1, progress.course.lesson);
const at = () => (again ? again.at : progress.course.at) % PER_LESSON;
export const current = () => LEVELS[lessonNo()];
export const task = () => current().tasks[at()];
export const firstTask = () => at() === 0;
/** Numbers met so far. */
export const met = (): number[] => Array.from({ length: Math.max(...LEVELS.slice(0, Math.min(LEVELS.length, progress.course.lesson + 1)).map((x) => x.to)) }, (_, i) => i + 1);
/** Right on at least two different days. */
export const knows = (n: number) => box(numKey(n)) >= 2;
export const known = () => [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].filter(knows);

/** The next number to ask: the new one often, then those that are due or weak, never twice in a row. */
export function nextNumber(last: number): number {
  const { fresh, from, to } = current();
  if (fresh && last !== fresh && [0, 3, 5, 7, 9].includes(at())) return fresh;
  const list = Array.from({ length: to - from + 1 }, (_, i) => from + i).filter((n) => n !== last && n !== fresh);
  const w = list.map((n) => 1 + (knows(n) ? 0 : 1) + (isDue(numKey(n)) ? 2 : 0) + (progress.course.weak[n] ?? 0));
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < list.length; i++) if ((r -= w[i]) <= 0) return list[i];
  return list[list.length - 1];
}

/** One task is done. n = 0: a ladder, where all the numbers took part. A slip only makes the number come back more often. */
export function answered(n: number, right: boolean) {
  const c = progress.course;
  c.total++;
  if (n) {
    c.weak[n] = Math.max(0, Math.min(3, (c.weak[n] ?? 0) + (right ? -1 : 1.5)));
    review(numKey(n), right);
  }
  if (again) again.at++;
  else {
    c.at++;
    if (right) c.ok++;
    if (c.at >= PER_LESSON) {
      const up = c.ok >= PASS && !finished();
      c.at = c.ok = 0;
      if (up) {
        c.lesson++;
        dispatchEvent(new CustomEvent("levelup", { detail: { g: "count", level: c.lesson } }));
      }
    }
  }
  save();
}
