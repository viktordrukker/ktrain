/**
 * The first season: numbers from 1 to 9. Fifteen lessons of ten tasks, a hundred and fifty in all, and more where it is needed.
 *  - One new number at a time; it is shown first, then met four times in its first lesson and in every lesson after that.
 *  - A lesson of review follows every new number or two. Things, colours and arrangements always change, only the number stays.
 *  - A lesson counts as done when seven of ten were right (one press beside the answer is allowed: she may only want to hear it); otherwise the same numbers come again with other things.
 *  - A number is known when it was right on several different days (learn.ts, review), not when it was right once.
 */
import { progress, save } from "./store";
import { box, isDue, review } from "./srs";

/** new number (0 = review) and the numbers in play */
const LESSONS: [number, number[]][] = [
  [1, [1, 2]], [3, [1, 2, 3]], [0, [1, 2, 3]], [4, [1, 2, 3, 4]], [0, [1, 2, 3, 4]],
  [5, [2, 3, 4, 5]], [0, [1, 2, 3, 4, 5]], [6, [3, 4, 5, 6]], [0, [2, 3, 4, 5, 6]], [7, [4, 5, 6, 7]],
  [0, [1, 2, 3, 4, 5, 6, 7]], [8, [5, 6, 7, 8]], [0, [3, 4, 5, 6, 7, 8]], [9, [6, 7, 8, 9]], [0, [1, 2, 3, 4, 5, 6, 7, 8, 9]],
];
export const LESSON_COUNT = LESSONS.length;
export const PER_LESSON = 10;
const PASS = 7;

export const numKey = (n: number) => `num:${n}`;
export const lessonNo = () => Math.min(LESSONS.length - 1, progress.course.lesson);
export const finished = () => progress.course.lesson >= LESSONS.length;
export const current = () => ({ fresh: finished() ? 0 : LESSONS[lessonNo()][0], pool: LESSONS[lessonNo()][1] });
/** Numbers she has already met. */
export const met = (): number[] => {
  const top = Math.max(2, ...LESSONS.slice(0, lessonNo() + 1).flatMap(([, p]) => p));
  return Array.from({ length: top }, (_, i) => i + 1);
};
/** Right on at least two different days. */
export const knows = (n: number) => box(numKey(n)) >= 2;
export const known = () => [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(knows);

/** The next number to ask: the new one often, then those that are due or weak, never twice in a row. */
export function nextNumber(last: number): number {
  const { fresh, pool } = current();
  const at = progress.course.at;
  // in the lesson of a new number: the 1st, 3rd, 6th and 9th task
  if (fresh && [0, 2, 5, 8].includes(at) && last !== fresh) return fresh;
  const list = pool.filter((n) => n !== last && (n !== fresh || pool.length < 3));
  const w = list.map((n) => 1 + (knows(n) ? 0 : 1.5) + (isDue(numKey(n)) ? 2 : 0) + (progress.course.weak[n] ?? 0));
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < list.length; i++) if ((r -= w[i]) <= 0) return list[i];
  return list[list.length - 1];
}

/** One task is done. A slip only makes the number come back more often. */
export function answered(n: number, first: boolean) {
  const c = progress.course;
  c.total++;
  c.at++;
  if (first) c.ok++;
  c.weak[n] = Math.max(0, Math.min(3, (c.weak[n] ?? 0) + (first ? -1 : 1.5)));
  review(numKey(n), first);
  if (c.at >= PER_LESSON) {
    if (c.ok >= PASS && !finished()) c.lesson++;
    c.at = c.ok = 0;
  }
  save();
}
