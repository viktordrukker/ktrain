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
  { id: "sky", title: "Счёт до 10", games: ["count", "digit", "pen", "order", "farm", "forest", ...(films().length ? (["film"] as const) : [])], goals: [
    { g: "count", lv: 12, text: "считает до 10, видит количество и находит цифру: уровней пройдено" }, { g: "digit", lv: 10, text: "пишет цифры и помнит их на другой день" }, { g: "pen", lv: 11, text: "пишет пером палочки, крючки, овалы и цифры (на планшете)" }, { g: "order", lv: 4, text: "видит, что сначала, а что потом" } ] },
  { id: "snow", title: "Клавиатура", games: ["keys", "memory", "sea"], goals: [
    { g: "keys", lv: 16, text: "находит буквы среднего и верхнего ряда двумя руками" }, { g: "memory", lv: 3, text: "запоминает, где что лежало" } ] },
  { id: "sound", title: "Букварь", games: ["abc", "trace", "food", "comic"], goals: [
    { g: "abc", lv: 24, text: "помнит 24 буквы: звук, знак и клавишу" }, { g: "trace", lv: 12, text: "обведено 12 букв" }, { g: "pen", lv: 20, text: "пишет пером печатные буквы (на планшете)" }, { g: "comic", lv: 4, text: "решает споры словами" } ] },
  { id: "spark", title: "Счёт до десяти. Как всё устроено", games: ["math", "logic", "robot", "blueprint", "phys", "house", "car"], goals: [
    { g: "math", lv: 14, text: "складывает и вычитает до 10, знает состав числа 10" }, { g: "logic", lv: 8, text: "продолжает узор" }, { g: "robot", lv: 3, text: "составляет план из шагов" }, { g: "blueprint", lv: 3, text: "строит по схеме" } ] },
  { id: "cubs", title: "Слоги и слова", games: ["read", "numword", "type", "money", "clock", "tale", "africa", "body"], goals: [
    { g: "read", lv: 14, text: "читает слоги и короткие слова" }, { g: "numword", lv: 8, text: "читает и пишет числа словами: пять, семь" }, { g: "type", lv: 8, text: "набирает слова" }, { g: "money", lv: 6, text: "платит без сдачи до 10" }, { g: "clock", lv: 8, text: "узнаёт целые часы" } ] },
  { id: "swift", title: "Второй десяток и умножение", games: ["mul", "eqn", "sudoku", "space"], goals: [
    { g: "math", lv: 24, text: "считает до 20" }, { g: "read", lv: 26, text: "читает слова без ошибок" }, { g: "mul", lv: 12, text: "умножает на 2, 3, 5 и 10" }, { g: "eqn", lv: 8, text: "решает простые уравнения" }, { g: "sudoku", lv: 2, text: "держит в уме два правила сразу" } ] },
  { id: "steppe", title: "Готовность к школе", games: [], goals: [
    { g: "read", lv: 38, text: "читает задание и выполняет его" }, { g: "type", lv: 28, text: "набирает строчку с пробелами" }, { g: "math", lv: 38, text: "считает до 100" }, { g: "money", lv: 14, text: "считает сдачу" }, { g: "clock", lv: 16, text: "узнаёт половину часа" } ] },
];

/** The book has two shelves: what one learns to do (practice), and what one finds out (an encyclopedia to touch). */
export const SKILLS: GameId[] = ["count", "digit", "pen", "order", "keys", "memory", "abc", "trace", "math", "logic", "robot", "blueprint", "read", "numword", "type", "money", "clock", "mul", "eqn", "sudoku"];
export const KNOWS: GameId[] = ["farm", ...(films().length ? (["film"] as const) : []), "forest", "sea", "food", "africa", "phys", "house", "car", "body", "space", "comic", "tale"];

/** Nobody stays in one place for ever: after ten full walks the next season opens and the rest is learned along the way. */
export const ENOUGH = 60;

export const chapterNo = () => Math.min(CHAPTERS.length - 1, progress.chapter);
export const seasonOf = (g: GameId) => CHAPTERS.findIndex((c) => c.games.includes(g));
/** Handwriting needs a glass to write on: with a mouse alone it is left out of the way, though a parent can open it. */
export const canWrite = () => matchMedia("(any-pointer: coarse)").matches;
export const isOpen = (g: GameId) => settings.open[g] ?? (seasonOf(g) <= chapterNo() && (g !== "pen" || canWrite()));
/** A place can be visited when anything in it is open. */
export const unlocked = (i: number) => i <= chapterNo() || CHAPTERS[i].games.some(isOpen);

const ANY = new Set<GameId>(["robot", "blueprint", "memory", "sudoku"]);

/** How far an activity has come: its step, or the number of letters, digits and stories for those that have no steps. */
export function skill(g: GameId, lang: Lang): number {
  const seen = (p: string) => Object.keys(progress.seen).filter((k) => k.startsWith(p) && progress.seen[k] > 0).length;
  if (g === "count") return finished() ? 12 : progress.course.lesson;
  // written, and still remembered on another day
  if (g === "digit") return Math.min(progress.levels[`digit:${lang}`] ?? 0, known().length);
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

/**
 * The way is walked in order. A skill counts when everything before it in its season is learned: first counting to ten, only then writing the digits.
 * In the book anything open can be played, but before its turn it is only a game: no levels, no rewards, no heroes.
 */
export function inTurn(g: GameId, lang: Lang): boolean {
  const s = seasonOf(g);
  if (s !== chapterNo()) return s < chapterNo();
  const goals = CHAPTERS[s].goals;
  const i = goals.findIndex((x) => x.g === g);
  return (i < 0 ? goals : goals.slice(0, i)).every((x) => !isOpen(x.g) || met(x, lang));
}
/** The skill to work on now; when the whole season is learned, its last one. */
export function mainNow(lang: Lang): GameId | null {
  const goals = CHAPTERS[chapterNo()].goals.filter((x) => isOpen(x.g));
  return (goals.find((x) => !met(x, lang)) ?? goals.at(-1))?.g ?? null;
}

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
