/**
 * Counting to ten, in four stages of thirty tasks. One stage, one kind of work:
 *  1  from 1 to 5    up the steps counting, then down counting back, then there and back
 *  2  from 5 to 10   the same, higher
 *  3  from 1 to 10   the whole way, starting anywhere, some steps already numbered
 *  4  digit and things: how many are here, and where are so many
 * A stage has three levels of ten tasks. No two tasks in a row are alike: every next one is longer, turns back, starts elsewhere or has something given.
 * Seven of ten right open the next level. A number is known when it was right on several different days (srs.ts).
 * A passed level can be played again from the map for pleasure; that does not move the course.
 */
import { progress, save } from "./store";
import { box, isDue, review } from "./srs";

/** Climb from one number to another; back = and then return; given = steps that have their number already. */
export interface Climb {
  kind: "climb";
  from: number;
  to: number;
  back?: boolean;
  given: number[];
}
export interface Things {
  kind: "many" | "find";
  from: number;
  to: number;
}
export type CountTask = Climb | Things;

const up = (from: number, to: number, ...given: number[]): Climb => ({ kind: "climb", from, to, given });
const both = (from: number, to: number, ...given: number[]): Climb => ({ kind: "climb", from, to, back: true, given });
const many = (from: number, to: number): Things => ({ kind: "many", from, to });
const find = (from: number, to: number): Things => ({ kind: "find", from, to });

const LEVELS: CountTask[][] = [
  // from 1 to 5
  [up(1, 3), up(1, 4), up(1, 5), up(2, 5), up(1, 5, 2), up(3, 5), up(1, 4, 3), up(1, 5, 3, 4), up(2, 5, 4), up(1, 5)],
  [up(3, 1), up(4, 1), up(5, 1), up(4, 2), up(5, 1, 4), up(5, 3), up(4, 1, 2), up(5, 1, 3), up(5, 2), up(5, 1)],
  [up(1, 5), up(5, 1), both(1, 3), up(2, 5), up(4, 1), both(1, 4), up(1, 5, 3), up(5, 2), both(2, 5), both(1, 5)],
  // from 5 to 10
  [up(5, 7), up(5, 8), up(6, 9), up(5, 9), up(7, 10), up(5, 10, 7), up(6, 10), up(5, 10, 6, 9), up(8, 10), up(5, 10)],
  [up(7, 5), up(8, 5), up(9, 6), up(9, 5), up(10, 7), up(10, 5, 8), up(10, 6), up(9, 5, 7), up(10, 8), up(10, 5)],
  [up(5, 10), up(10, 5), both(5, 8), up(6, 10), up(9, 5), both(7, 10), up(5, 10, 8), up(10, 6), both(6, 10), both(5, 10)],
  // from 1 to 10
  [up(1, 6), up(1, 8), up(3, 9), up(1, 10, 4, 7), up(4, 10), up(1, 9), up(2, 10, 5, 6), up(6, 10), up(1, 10, 9), up(1, 10)],
  [up(6, 1), up(8, 1), up(10, 4), up(10, 1, 7, 4), up(7, 2), up(9, 1), up(10, 3, 6), up(5, 1), up(10, 1, 2), up(10, 1)],
  [up(1, 10), up(10, 1), both(1, 6), up(3, 10), up(8, 1), both(4, 10), up(1, 10, 5, 6), up(10, 2), both(2, 9), both(1, 10)],
  // digit and things
  [many(1, 3), many(2, 5), many(1, 5), many(3, 6), many(4, 7), many(1, 6), many(5, 8), many(6, 10), many(3, 9), many(7, 10)],
  [find(1, 4), find(2, 5), find(1, 6), find(3, 7), find(4, 8), find(2, 6), find(5, 9), find(6, 10), find(3, 8), find(7, 10)],
  [many(1, 10), find(1, 10), up(1, 10, 3, 8), many(5, 10), find(5, 10), up(10, 1, 5), many(1, 10), find(4, 10), many(6, 10), both(1, 10)],
];
export const LESSON_COUNT = LEVELS.length;
export const PER_LESSON = 10;
/** Levels in one stage: the map shows them as one stretch of the way. */
export const STAGE = 3;
const PASS = 7;

/** A passed level played once more: its number and how many tasks are done in it. */
let again: { lesson: number; at: number } | null = null;
export const playAgain = (lesson: number | null) => (again = lesson === null ? null : { lesson, at: 0 });

export const numKey = (n: number) => `num:${n}`;
export const finished = () => progress.course.lesson >= LEVELS.length;
export const lessonNo = () => again?.lesson ?? Math.min(LEVELS.length - 1, progress.course.lesson);
const at = () => (again ? again.at : progress.course.at) % PER_LESSON;
export const task = (): CountTask => LEVELS[lessonNo()][at()];
/** Numbers met so far: the first stage knows five of them. */
export const met = (): number[] => Array.from({ length: progress.course.lesson < STAGE ? 5 : 10 }, (_, i) => i + 1);
/** Right on at least two different days. */
export const knows = (n: number) => box(numKey(n)) >= 2;
export const known = () => [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].filter(knows);

/** The next number to ask, never the same twice in a row; those that are due or weak come more often. */
export function nextNumber(t: Things, last: number): number {
  const list = Array.from({ length: t.to - t.from + 1 }, (_, i) => t.from + i).filter((n) => n !== last);
  const w = list.map((n) => 1 + (knows(n) ? 0 : 1) + (isDue(numKey(n)) ? 2 : 0) + (progress.course.weak[n] ?? 0));
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < list.length; i++) if ((r -= w[i]) <= 0) return list[i];
  return list[list.length - 1];
}

/** One task is done: the numbers that took part, those among them that went wrong, and whether the whole counts as right. */
export function answered(numbers: number[], slips: Set<number>, right: boolean) {
  const c = progress.course;
  c.total++;
  for (const n of numbers) {
    c.weak[n] = Math.max(0, Math.min(3, (c.weak[n] ?? 0) + (slips.has(n) ? 1.5 : -1)));
    // one press beside it is not forgetting: the number only comes more often
    review(numKey(n), right || !slips.has(n));
  }
  if (again) again.at++;
  else {
    c.at++;
    if (right) c.ok++;
    if (c.at >= PER_LESSON) {
      const next = c.ok >= PASS && !finished();
      c.at = c.ok = 0;
      if (next) {
        c.lesson++;
        dispatchEvent(new CustomEvent("levelup", { detail: { g: "count", level: c.lesson } }));
      }
    }
  }
  save();
}
