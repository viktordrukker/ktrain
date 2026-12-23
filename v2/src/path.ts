/**
 * The way to school: seven seasons, each with its own hero, place, activities and goals.
 *  - A season opens when the one before it is learned, or when a parent opens it. Nothing is hurried: a season may take weeks.
 *  - An activity is open when its season is, unless a parent has opened or closed it by hand.
 *  - Skills are practised in small even steps; knowledge is a book to look through, open from the season it first appears in.
 */
import type { Lang } from "./content";
import { type GameId, progress, save, settings } from "./store";
import { finished, known } from "./course";
import { box } from "./srs";
import { films } from "./film";

export type WorldId = "sky" | "snow" | "sound" | "spark" | "cubs" | "swift" | "steppe";
/** An activity and the step that means "can do it"; the text is for parents. */
export interface Goal {
  g: GameId;
  lv: number;
  text: string;
}
export interface Chapter {
  id: WorldId;
  title: string;
  games: GameId[];
  goals: Goal[];
}

export const CHAPTERS: Chapter[] = [
  { id: "sky", title: "Числа от 1 до 9", games: ["count", "digit", "order", "farm", "forest", ...(films().length ? (["film"] as const) : [])], goals: [
    { g: "count", lv: 15, text: "видит, сколько предметов, и находит цифру: 15 уроков, 150 задач" }, { g: "digit", lv: 9, text: "узнаёт все девять цифр через день и позже" }, { g: "order", lv: 4, text: "видит, что сначала, а что потом" } ] },
  { id: "snow", title: "Клавиатура", games: ["keys", "memory", "sea"], goals: [
    { g: "keys", lv: 16, text: "находит буквы среднего и верхнего ряда двумя руками" }, { g: "memory", lv: 3, text: "запоминает, где что лежало" } ] },
  { id: "sound", title: "Букварь", games: ["abc", "trace", "food", "comic"], goals: [
    { g: "abc", lv: 24, text: "помнит 24 буквы: звук, знак и клавишу" }, { g: "trace", lv: 12, text: "обвела 12 букв" }, { g: "comic", lv: 4, text: "решает споры словами" } ] },
  { id: "spark", title: "Счёт до десяти. Как всё устроено", games: ["math", "logic", "robot", "blueprint", "phys", "house", "car"], goals: [
    { g: "math", lv: 14, text: "складывает и вычитает до 10, знает состав числа 10" }, { g: "logic", lv: 8, text: "продолжает узор" }, { g: "robot", lv: 3, text: "составляет план из шагов" }, { g: "blueprint", lv: 3, text: "строит по схеме" } ] },
  { id: "cubs", title: "Слоги и слова", games: ["read", "type", "money", "clock", "tale", "africa", "body"], goals: [
    { g: "read", lv: 14, text: "читает слоги и короткие слова" }, { g: "type", lv: 8, text: "набирает слова" }, { g: "money", lv: 6, text: "платит без сдачи до 10" }, { g: "clock", lv: 8, text: "узнаёт целые часы" } ] },
  { id: "swift", title: "Второй десяток и умножение", games: ["mul", "eqn", "sudoku", "space"], goals: [
    { g: "math", lv: 24, text: "считает до 20" }, { g: "read", lv: 26, text: "читает слова без ошибок" }, { g: "mul", lv: 12, text: "умножает на 2, 3, 5 и 10" }, { g: "eqn", lv: 8, text: "решает простые уравнения" }, { g: "sudoku", lv: 2, text: "держит в уме два правила сразу" } ] },
  { id: "steppe", title: "Готовность к школе", games: [], goals: [
    { g: "read", lv: 38, text: "читает задание и выполняет его" }, { g: "type", lv: 28, text: "набирает строчку с пробелами" }, { g: "math", lv: 38, text: "считает до 100" }, { g: "money", lv: 14, text: "считает сдачу" }, { g: "clock", lv: 16, text: "узнаёт половину часа" } ] },
];

/** The book has two shelves: what one learns to do (practice), and what one finds out (an encyclopedia to touch). */
export const SKILLS: GameId[] = ["count", "digit", "order", "keys", "memory", "abc", "trace", "math", "logic", "robot", "blueprint", "read", "type", "money", "clock", "mul", "eqn", "sudoku"];
export const KNOWS: GameId[] = ["farm", ...(films().length ? (["film"] as const) : []), "forest", "sea", "food", "africa", "phys", "house", "car", "body", "space", "comic", "tale"];

/** Nobody stays in one place for ever: after ten full walks the next season opens and the rest is learned along the way. */
export const ENOUGH = 60;

export const chapterNo = () => Math.min(CHAPTERS.length - 1, progress.chapter);
export const seasonOf = (g: GameId) => CHAPTERS.findIndex((c) => c.games.includes(g));
export const isOpen = (g: GameId) => settings.open[g] ?? seasonOf(g) <= chapterNo();
/** A place can be visited when anything in it is open. */
export const unlocked = (i: number) => i <= chapterNo() || CHAPTERS[i].games.some(isOpen);

const ANY = new Set<GameId>(["robot", "blueprint", "memory", "sudoku"]);

/** How far an activity has come: its step, or the number of letters, digits and stories for those that have no steps. */
export function skill(g: GameId, lang: Lang): number {
  const seen = (p: string) => Object.keys(progress.seen).filter((k) => k.startsWith(p) && progress.seen[k] > 0).length;
  if (g === "count") return finished() ? 15 : progress.course.lesson;
  if (g === "digit") return known().length;
  // a letter counts when it came back on another day and was still there
  if (g === "abc") return Object.keys(progress.srs).filter((k) => k.startsWith(`${lang}:abc:`) && box(k) >= 2).length;
  if (g === "trace") return progress.log.filter((x) => x.g === "trace" && x.l === lang).reduce((n, x) => n + x.ok, 0);
  if (g === "comic") return seen("cm:");
  if (g === "tale") return seen("tale:");
  if (g === "order") return seen("order:");
  return progress.levels[ANY.has(g) ? g : `${g}:${lang}`] ?? 0;
}
export const met = (x: Goal, lang: Lang) => skill(x.g, lang) >= x.lv;
/** All goals of the season are reached: a parent can see it even when the next one is opened by hand. */
export const learned = (lang: Lang) => CHAPTERS[chapterNo()].goals.every((g) => !isOpen(g.g) || met(g, lang));

/** After every stop. Returns the season that has just opened, if any. */
export function advance(lang: Lang): Chapter | null {
  progress.steps++;
  save();
  // at least one whole walk with every hero
  if (!settings.auto || progress.steps < 6 || progress.chapter >= CHAPTERS.length - 1) return null;
  if (!learned(lang) && progress.steps < ENOUGH) return null;
  goTo(progress.chapter + 1);
  return CHAPTERS[progress.chapter];
}
/** The season the daily walk is taken from. */
export function goTo(i: number) {
  progress.chapter = i;
  progress.steps = 0;
  progress.world = CHAPTERS[i].id;
  progress.days = {};
  save();
}
/** For the ring around the hero: how much of the season is behind, 0..1. */
export function share(lang: Lang) {
  const { goals } = CHAPTERS[chapterNo()];
  return goals.reduce((a, g) => a + Math.min(1, skill(g.g, lang) / g.lv), 0) / goals.length;
}
