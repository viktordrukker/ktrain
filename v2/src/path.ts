/**
 * The way to school: seven chapters, each with its own hero, place and five goals.
 * The day's walk takes what the chapter needs, so new things come one by one. A chapter ends when its goals are met,
 * or after enough stops: nobody gets stuck, what is not firm yet simply keeps coming back.
 */
import type { Lang } from "./content";
import { type GameId, progress, save } from "./store";

export type WorldId = "sky" | "snow" | "sound" | "spark" | "cubs" | "swift" | "steppe";
/** An activity and the level that means "she can do it"; the text is for parents. */
export interface Goal {
  g: GameId;
  lv: number;
  text: string;
}
export interface Chapter {
  id: WorldId;
  title: string;
  goals: Goal[];
}

export const CHAPTERS: Chapter[] = [
  { id: "sky", title: "Сколько? Цифры и первые клавиши", goals: [
    { g: "count", lv: 10, text: "видит, где столько же, больше и меньше, до 10" }, { g: "digit", lv: 12, text: "узнаёт и пишет все цифры, знает, сколько это" }, { g: "keys", lv: 6, text: "нажимает буквы среднего ряда двумя руками" },
    { g: "abc", lv: 6, text: "знает 6 букв: звук, знак и клавишу" }, { g: "order", lv: 3, text: "видит, что сначала, а что потом" } ] },
  { id: "snow", title: "Слоги и десяток", goals: [
    { g: "keys", lv: 14, text: "находит большинство букв на клавиатуре" }, { g: "read", lv: 8, text: "читает слоги и первые слова" }, { g: "math", lv: 14, text: "знает состав числа 10" },
    { g: "clock", lv: 5, text: "узнаёт целые часы" }, { g: "sudoku", lv: 1, text: "держит в уме два правила сразу" } ] },
  { id: "sound", title: "Слова и меры", goals: [
    { g: "read", lv: 14, text: "читает короткие слова" }, { g: "type", lv: 8, text: "набирает слова" }, { g: "eqn", lv: 4, text: "находит неизвестное на весах" },
    { g: "money", lv: 8, text: "платит без сдачи до 10" }, { g: "logic", lv: 14, text: "продолжает сложный узор" } ] },
  { id: "spark", title: "Как всё устроено", goals: [
    { g: "phys", lv: 8, text: "объясняет рычаг, шестерёнки, цепь" }, { g: "house", lv: 8, text: "рассказывает, как строят дом" }, { g: "car", lv: 8, text: "рассказывает, как едет машина" },
    { g: "mul", lv: 4, text: "понимает умножение как равные ряды" }, { g: "robot", lv: 4, text: "составляет план из шагов" } ] },
  { id: "cubs", title: "Предложения и второй десяток", goals: [
    { g: "read", lv: 26, text: "читает слова без ошибок" }, { g: "math", lv: 24, text: "считает до 20" }, { g: "type", lv: 18, text: "пишет слова на слух" },
    { g: "clock", lv: 9, text: "узнаёт половину часа" }, { g: "body", lv: 8, text: "знает, как работает тело" } ] },
  { id: "swift", title: "Умножение и уравнения", goals: [
    { g: "mul", lv: 14, text: "умножает на 2, 3, 5 и 10" }, { g: "eqn", lv: 12, text: "решает простые уравнения" }, { g: "math", lv: 34, text: "работает с десятками" },
    { g: "read", lv: 32, text: "понимает прочитанное предложение" }, { g: "space", lv: 8, text: "знает планеты и почему бывает ночь" } ] },
  { id: "steppe", title: "Готова к школе", goals: [
    { g: "read", lv: 40, text: "читает задание и выполняет его" }, { g: "type", lv: 32, text: "набирает строчку с пробелами" }, { g: "math", lv: 40, text: "считает до 100" },
    { g: "money", lv: 14, text: "считает сдачу" }, { g: "comic", lv: 7, text: "решает споры словами" } ] },
];
/** Enough stops for any chapter: two walks. */
export const ENOUGH = 12;

/** When an activity joins the daily walk: chapter numbers from 0. In the book everything is open from the start. */
export const FROM: Partial<Record<GameId, number>> = { type: 1, sudoku: 1, blueprint: 1, clock: 1, memory: 1, tale: 2, car: 1, eqn: 2, money: 2, space: 2, body: 2, mul: 3 };

const ANY = new Set<GameId>(["robot", "blueprint", "memory", "sudoku"]);

/** How far she is in an activity: its level, or the number of letters and stories for those that have no level. */
export function skill(g: GameId, lang: Lang): number {
  const count = (p: string) => Object.keys(progress.seen).filter((k) => k.startsWith(p) && progress.seen[k] > 0).length;
  if (g === "abc") return count(`abc:${lang}:`);
  if (g === "comic") return count("cm:");
  if (g === "tale") return count("tale:");
  if (g === "order") return count("order:");
  // a starting level is a guess, not a result: it counts only after she has played
  if (!Object.keys(progress.last).some((k) => k.endsWith(`:${g}`))) return 0;
  return progress.levels[ANY.has(g) ? g : `${g}:${lang}`] ?? 0;
}
export const met = (x: Goal, lang: Lang) => skill(x.g, lang) >= x.lv;

export const chapterNo = () => Math.min(CHAPTERS.length - 1, progress.chapter);
export const unlocked = (i: number) => i <= progress.chapter;

/** After every stop. Returns the chapter that has just opened, if any. */
export function advance(lang: Lang): Chapter | null {
  progress.steps++;
  const c = CHAPTERS[chapterNo()];
  const done = c.goals.every((g) => met(g, lang)) || progress.steps >= ENOUGH;
  save();
  // at least one whole walk with every hero
  if (!done || progress.steps < 6 || progress.chapter >= CHAPTERS.length - 1) return null;
  progress.chapter++;
  progress.steps = 0;
  progress.world = CHAPTERS[progress.chapter].id;
  save();
  return CHAPTERS[progress.chapter];
}
/** For the ring around the hero: how much of the chapter is behind, 0..1. */
export function share(lang: Lang) {
  const c = CHAPTERS[chapterNo()];
  return Math.min(1, Math.max(c.goals.filter((g) => met(g, lang)).length / c.goals.length, progress.steps / ENOUGH));
}
