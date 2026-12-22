/** Spaced repetition: what was learned comes back after 1, 3, 7, 14 and 30 days. */
import { progress } from "./store";

const GAP = [0, 1, 3, 7, 14, 30]; // days until the next review, by box

/** Local day number, for "due in 3 days" arithmetic. */
export function dayNo(d = new Date()): number {
  return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000);
}

export function review(key: string, right: boolean) {
  const s = (progress.srs[key] ??= { b: 0, d: dayNo() });
  // one step up a day at most: five right answers in a row today are not five weeks of memory
  if (right) {
    if (s.d <= dayNo()) s.b = Math.min(GAP.length - 1, s.b + 1);
  } else s.b = Math.max(0, s.b - 1);
  s.d = dayNo() + GAP[s.b];
}
export const box = (key: string) => progress.srs[key]?.b ?? 0;
export const isDue = (key: string) => box(key) > 0 && progress.srs[key].d <= dayNo();
