/**
 * Seven heroes of our own and their places. The one she goes with changes the background, the accent colour and the guide.
 * Pictures come from tools/art-import.py; until a hero has been painted, the fox cub stands in.
 */
import { content, pack, voice, type Lang } from "./content";
import { progress, save, settings } from "./store";
import { CHAPTERS, isOpen, met, share, unlocked, type WorldId } from "./path";
import { foxPic, moodPic, scene, type FoxMood } from "./art";
import { el, type Mood } from "./games/common";
import { say, sfx } from "./audio";
import type { GameId } from "./store";

/** The painted place to use while the hero's own one is not there yet. */
const STAND_IN: Record<WorldId, string> = { sky: "valley", snow: "snow", sound: "sea", spark: "room", cubs: "forest", swift: "garden", steppe: "yard" };
const HAS: Partial<Record<FoxMood, string>> = { calm: "calm", happy: "happy", cheer: "cheer", think: "think", oops: "think", wow: "happy" };

export const world = () => (CHAPTERS.some((c, i) => c.id === progress.world && unlocked(i)) ? progress.world : "sky") as WorldId;
const painted = (w: string) => content.art.heroes.includes(w);
export function heroPic(m: FoxMood, w: string = world()): string {
  if (!painted(w) || !HAS[m]) return foxPic(m);
  const k = progress.skin[w] ?? 0;
  return k && content.art.skins.includes(`${w}-${k}`) ? `./assets/skins/${w}-${k}-${HAS[m]}.webp` : `./assets/heroes/${w}-${HAS[m]}.webp`;
}
export function wear(w: string, k: number) {
  progress.skin[w] = k;
  save();
}
export const heroMood = (m: Mood) => heroPic((/fox-(\w+)\.webp/.exec(moodPic(m))![1]) as FoxMood);
export const isPainted = () => painted(world());
export function worldScene(w: WorldId = world()): string {
  return content.art.worlds.includes(w) ? `./assets/worlds/${w}-${innerHeight > innerWidth ? "port" : "land"}.webp` : scene(STAND_IN[w]);
}

/** The same place with the way painted into it, and where its seven stops are (in % of the picture). Only for the first screen. */
export function worldPath(): { src: string; points: [number, number][] } | null {
  const shape = innerHeight > innerWidth ? "port" : "land";
  const points = content.art.paths[`${world()}-${shape}`];
  return points && isPainted() ? { src: `./assets/worlds/${world()}-path-${shape}.webp`, points } : null;
}

const pic = (src: string, cls: string) => {
  const i = el("img", `pic ${cls}`);
  i.src = src;
  i.alt = "";
  i.draggable = false;
  return i;
};

/** The hero in a ring that fills up as the chapter goes on. */
export function heroBadge(lang: Lang) {
  const b = el("button", "hero-btn");
  b.style.setProperty("--p", String(share(lang)));
  const inner = el("span", "hero-in");
  inner.append(isPainted() ? pic(`./assets/heroes/${world()}-face.webp`, "hero-round") : pic(heroPic("calm"), "hero-face"));
  b.append(inner);
  return b;
}

/** All seven: the open ones can be chosen, the rest are shadows on the way. */
export function renderWorlds(host: HTMLElement, icon: (g: GameId) => HTMLElement, chosen: () => void, clothes: (w: WorldId) => { k: number; own: boolean }[]): { key(code: string): void } {
  const { lang } = settings;
  const names = pack(lang).worlds;
  const wrap = el("div", "worlds");
  const row = el("div", "worlds-row");
  const info = el("div", "paper worlds-goals");
  let at = Math.max(0, CHAPTERS.findIndex((c) => c.id === world()));
  const cards = CHAPTERS.map((c, i) => {
    const b = el("button", "paper world-card" + (unlocked(i) ? "" : " shut"));
    b.style.backgroundImage = `url(${worldScene(c.id)})`;
    // a hero who has not been painted yet is not shown under a wrong face
    if (painted(c.id)) b.append(pic(heroPic("calm", c.id), "world-hero"));
    b.append(el("span", "world-name", unlocked(i) && painted(c.id) ? names[c.id].name : String(i + 1)));
    b.addEventListener("click", () => tap(i));
    row.append(b);
    return b;
  });
  const show = (i: number) => {
    at = i;
    cards.forEach((b, k) => b.classList.toggle("on", k === i));
    info.replaceChildren(
      ...(CHAPTERS[i].games.length ? CHAPTERS[i].games : CHAPTERS[i].goals.map((g) => g.g)).map((g) => {
        const goal = CHAPTERS[i].goals.find((x) => x.g === g);
        const d = el("div", "goal" + (goal && met(goal, lang) ? " met" : "") + (isOpen(g) ? "" : " shut"));
        d.append(icon(g));
        return d;
      }),
    );
    // what this hero can wear: earned clothes in colour, the rest as shadows
    const w = CHAPTERS[i].id;
    const list = clothes(w);
    if (!list.length || !unlocked(i)) return;
    const rail = el("div", "clothes");
    for (const { k, own } of [{ k: 0, own: true }, ...list]) {
      const b = el("button", "dress" + (own ? "" : " shut") + ((progress.skin[w] ?? 0) === k ? " on" : ""));
      b.append(pic(k ? `./assets/skins/${w}-${k}-calm.webp` : `./assets/heroes/${w}-calm.webp`, ""));
      b.addEventListener("click", () => {
        if (!own) return;
        sfx.pop();
        wear(w, k);
        const h = cards[i].querySelector<HTMLImageElement>(".world-hero");
        if (h) h.src = heroPic("calm", w);
        show(i);
        dispatchEvent(new Event("world"));
      });
      rail.append(b);
    }
    info.append(rail);
  };
  const tap = (i: number) => {
    if (!unlocked(i)) {
      return show(i); // what is needed for it can be seen
    }
    sfx.pop();
    if (at === i && progress.world === CHAPTERS[i].id) return chosen();
    progress.world = CHAPTERS[i].id;
    save();
    show(i);
    if (painted(CHAPTERS[i].id)) void say(lang, [voice.world(CHAPTERS[i].id)]);
    dispatchEvent(new Event("world"));
  };
  wrap.append(row, info);
  host.append(wrap);
  show(at);
  cards[at].scrollIntoView({ block: "nearest", inline: "center" });
  return {
    key: (code) => {
      const n = /^(?:Digit|Numpad)([1-7])$/.exec(code);
      if (n) tap(Number(n[1]) - 1);
      else if (code === "ArrowRight") show(Math.min(CHAPTERS.length - 1, at + 1));
      else if (code === "ArrowLeft") show(Math.max(0, at - 1));
      else if (/^(Enter|NumpadEnter|Space)$/.test(code)) tap(at);
    },
  };
}
