/**
 * Every skill is an episode of one story (STORY.md, words in tools/story.py). It opens with what stands in the way, and closes when the skill is learned.
 * The place is painted, the friends hop in, the paper crane flies across, the words come line by line. A tap goes on, ✕ skips;
 * the first part can be seen again from the map of levels.
 */
import { type FilmId, type Lang, content, pack } from "./content";
import { hasFilm, playFilm } from "./film";
import { type GameId, progress, save } from "./store";
import { el } from "./games/common";
import { CHAPTERS, type WorldId, met, seasonOf } from "./path";
import { heroPic, worldScene } from "./worlds";
import { setTheme, sfx, type Theme } from "./audio";
import { standing } from "./learn";
import { enliven } from "./figure";

const key = (g: GameId, part: "start" | "end") => `ep:${g}:${part}`;
const story = (g: GameId, lang: Lang) => pack(lang).story[g];
export const hasStory = (g: GameId, lang: Lang) => !!story(g, lang);
/** Parts of the story that are a real film. */
const FILMED: Partial<Record<string, FilmId>> = { "count:start": "story-1-open", "keys:start": "story-2-open", "abc:start": "story-3-open", "math:start": "story-4-open", "read:start": "story-5-open", "mul:start": "story-6-open" };
/** Not told yet; a part that has become a film since is told once more. */
export const isNew = (g: GameId, part: "start" | "end", lang: Lang) => {
  const film = FILMED[`${g}:${part}`];
  return hasStory(g, lang) && (!progress.shown[key(g, part)] || (!!film && hasFilm(film) && navigator.onLine && !progress.shown[`film:${film}`]));
};
/** The episode is over when the goal of its season is reached. */
export function isOver(g: GameId, lang: Lang): boolean {
  const goal = CHAPTERS[seasonOf(g)]?.goals.find((x) => x.g === g);
  const S = standing(g, lang);
  return goal ? met(goal, lang) : !!S && S.now >= S.total;
}
/** The line for a passed level: they are spread evenly over the levels of the season. */
export function memoryAt(g: GameId, level: number, lang: Lang): string {
  const mid = story(g, lang)?.mid ?? [];
  const goal = CHAPTERS[seasonOf(g)]?.goals.find((x) => x.g === g)?.lv ?? standing(g, lang)?.total ?? mid.length;
  const step = Math.max(1, Math.floor(goal / mid.length));
  return level % step === 0 ? (mid[level / step - 1] ?? "") : "";
}

let live: ((code: string) => void) | null = null;
export const episodeKey = (code: string) => (live ? (live(code), true) : false);

/** Who is on the way already: the hero of the season first, then the friends who have joined, the nearest last. */
function company(g: GameId, part: "start" | "end"): WorldId[] {
  const s = Math.max(0, seasonOf(g));
  const before = CHAPTERS.slice(0, s).map((c) => c.id);
  const own = CHAPTERS[s].id;
  const list = part === "end" || s === 0 ? [...before, own] : [...before.slice(-1), own];
  return [...new Set<WorldId>(["sky", ...list])].slice(0, 1).concat([...new Set(list)].filter((w) => w !== "sky").slice(-2)).filter((w) => content.art.heroes.includes(w));
}

export async function playEpisode(g: GameId, part: "start" | "end", lang: Lang, after: Theme): Promise<void> {
  const film = FILMED[`${g}:${part}`];
  if (film && hasFilm(film) && navigator.onLine) {
    progress.shown[key(g, part)] = progress.shown[`film:${film}`] = 1;
    save();
    let broken = false;
    await playFilm(film, lang, after, () => (broken = true));
    if (!broken) return;
  }
  return painted(g, part, lang, after);
}

/** The film at the end of a season, once. */
export async function playFinale(season: number, lang: Lang): Promise<void> {
  const film: FilmId = `story-${season + 1}-end`;
  if (!hasFilm(film) || !navigator.onLine || progress.shown[`film:${film}`]) return;
  progress.shown[`film:${film}`] = 1;
  save();
  await playFilm(film, lang, "path");
}

/** The same told with the painted place and the friends: for all other parts, and where the film cannot come. */
function painted(g: GameId, part: "start" | "end", lang: Lang, after: Theme): Promise<void> {
  const lines = story(g, lang)?.[part] ?? [];
  if (!lines.length) return Promise.resolve();
  progress.shown[key(g, part)] = 1;
  save();
  const s = Math.max(0, seasonOf(g));
  const o = el("div", `overlay episode e-${part}`);
  const place = el("div", "episode-place");
  place.style.backgroundImage = `url(${worldScene(CHAPTERS[s].id)})`;
  const cast = el("div", "episode-cast");
  company(g, part).forEach((w, i) => {
    const h = el("img", "pic episode-hero");
    h.src = heroPic(part === "end" ? "cheer" : i ? "calm" : "think", w);
    h.alt = "";
    h.style.setProperty("--i", String(i));
    cast.append(h);
  });
  const crane = el("div", "episode-crane");
  crane.append(...[1, 2, 3, 4].map((n) => {
    const f = el("img", "pic");
    f.src = `./assets/crane/0${n}.webp`;
    f.alt = "";
    return f;
  }));
  const words = el("div", "paper episode-words");
  const next = el("button", "episode-next", "▶");
  const skip = el("button", "paper episode-skip", "✕");
  o.append(place, crane, cast, words, skip);
  document.body.append(o);
  cast.querySelectorAll("img").forEach((h) => void enliven(h));
  void setTheme("film");
  return new Promise((resolve) => {
    let k = -1;
    let timer = 0;
    const done = () => {
      if (!o.isConnected) return;
      clearTimeout(timer);
      live = null;
      o.classList.add("away");
      setTimeout(() => o.remove(), 350);
      void setTheme(after);
      resolve();
    };
    const turn = () => {
      clearTimeout(timer);
      if (++k >= lines.length) return done();
      const p = el("p", "", lines[k]);
      words.replaceChildren(p, next);
      // everything takes a small step nearer with every line
      place.style.setProperty("--k", String(k));
      const heroes = [...cast.querySelectorAll<HTMLElement>("img")];
      heroes.forEach((h, i) => [h, h.nextElementSibling as HTMLElement | null].forEach((x) => {
        if (!x || (x !== h && !x.classList.contains("life"))) return;
        x.classList.remove("steps-in");
        void x.offsetWidth;
        if (k ? i === k % heroes.length : true) x.classList.add("steps-in");
      }));
      if (k) sfx.pop();
      timer = window.setTimeout(turn, 4500 + lines[k].length * 60);
    };
    o.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if ((e.target as Element).closest(".episode-skip")) done();
      else turn();
    });
    live = (code) => (code === "Escape" ? done() : /^(Enter|NumpadEnter|Space|ArrowRight)$/.test(code) && turn());
    turn();
  });
}
