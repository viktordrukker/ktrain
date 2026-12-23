/**
 * The map of levels of one skill, and the moment when a new level opens.
 *  - Passed levels show the piece they brought and can be played again; the present one glows and fills up; the rest wait as shadows.
 *  - At some levels the hero of the season gets new clothes. They are listed here and worn from the page of the heroes.
 */
import { type Lang, content, pack } from "./content";
import type { GameId } from "./store";
import { el, picture } from "./games/common";
import { heroPic, wear } from "./worlds";
import { pieceEl, pieceOf } from "./valley";
import { standing } from "./learn";
import { skill, type WorldId } from "./path";
import { sfx } from "./audio";
import { memoryAt } from "./episode";

/** Which skill dresses which hero, and at what levels. */
const DRESS: Record<WorldId, [GameId, number[]]> = {
  sky: ["count", [5, 10, 15]], snow: ["keys", [6, 11, 16]], sound: ["abc", [8, 16, 24]], spark: ["math", [5, 10, 14]],
  cubs: ["read", [5, 10, 14]], swift: ["mul", [4, 8, 12]], steppe: ["read", [26, 32, 38]],
};
const has = (w: string, k: number) => content.art.skins.includes(`${w}-${k}`);
/** The clothes a level brings, if they have been painted: [hero, number]. */
export function dressAt(g: GameId, level: number): [WorldId, number] | null {
  for (const [w, [game, at]] of Object.entries(DRESS) as [WorldId, [GameId, number[]]][]) {
    const k = at.indexOf(level) + 1;
    if (game === g && k && has(w, k)) return [w, k];
  }
  return null;
}
/** All the clothes of a hero: number and whether they have been earned. */
export const wardrobe = (w: WorldId, lang: Lang) => [1, 2, 3].filter((k) => has(w, k)).map((k) => ({ k, own: skill(DRESS[w][0], lang) >= DRESS[w][1][k - 1] }));

/** What a level brings, as a picture. */
function prize(g: GameId, level: number): HTMLElement {
  const d = dressAt(g, level);
  if (!d) return pieceEl(pieceOf(g, level));
  const i = el("img", "pic lv-dress");
  i.src = `./assets/skins/${d[0]}-${d[1]}-happy.webp`;
  i.alt = "";
  return i;
}

const PAGE = 15;

export function renderLevels(host: HTMLElement, g: GameId, lang: Lang, icon: HTMLElement, play: (again: number | null) => void, tell: (() => void) | null): { key(code: string): void } {
  const S = standing(g, lang)!;
  const wrap = el("div", "lv");
  const head = el("div", "paper lv-head");
  head.append(icon, el("b", "", `${Math.min(S.now, S.total)} / ${S.total}`));
  const map = el("div", "lv-map");
  if (tell) {
    // the beginning of this episode once more
    const b = el("button", "paper lv-story");
    b.append(picture("1f4d6"));
    b.addEventListener("click", tell);
    wrap.append(b);
  }
  wrap.append(head, map);
  host.append(wrap);
  const pages = Math.ceil(S.total / PAGE);
  let page = Math.min(pages - 1, Math.floor(Math.min(S.now, S.total - 1) / PAGE));

  const draw = () => {
    const from = page * PAGE;
    const n = Math.min(PAGE, S.total - from);
    const cols = innerHeight > innerWidth ? 3 : 5;
    map.style.setProperty("--cols", String(cols));
    const spots = Array.from({ length: n }, (_, i) => {
      const lv = from + i + 1;
      const state = lv <= S.now ? "past" : lv === S.now + 1 ? "now" : "later";
      const b = el("button", `lv-spot ${state}`);
      b.dataset.lv = String(lv);
      // the way winds: every other row runs back
      const [r, c] = [Math.floor(i / cols), i % cols];
      b.style.gridRow = String(r + 1);
      b.style.gridColumn = String((r % 2 ? cols - 1 - c : c) + 1);
      if (state === "now") {
        b.style.setProperty("--p", String(S.need ? S.done / S.need : 0));
        const h = el("img", "pic lv-hero");
        h.src = heroPic("happy");
        h.alt = "";
        b.append(h);
      }
      if (state === "past") b.append(prize(g, lv));
      else if (dressAt(g, lv)) {
        const p = prize(g, lv);
        p.classList.add("shadow");
        b.append(p);
      }
      b.append(el("b", "", String(lv)));
      b.addEventListener("click", () => {
        if (state === "later") return;
        sfx.pop();
        play(state === "past" ? lv - 1 : null);
      });
      return b;
    });
    const NS = "http://www.w3.org/2000/svg";
    const line = document.createElementNS(NS, "svg");
    line.setAttribute("class", "lv-line");
    map.replaceChildren(line as unknown as HTMLElement, ...spots);
    // a thread through all the levels, brighter where she has been
    const m = map.getBoundingClientRect();
    const P = spots.map((b) => {
      const r = b.getBoundingClientRect();
      return [r.left - m.left + r.width / 2, r.top - m.top + r.height / 2];
    });
    const d = (k: number) => P.slice(0, k).map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(0)} ${y.toFixed(0)}`).join(" ");
    line.innerHTML = `<path d="${d(P.length)}"/><path class="gone" d="${d(Math.max(0, Math.min(P.length, S.now + 1 - from)))}"/>`;
  };
  draw();
  if (pages > 1) {
    const turn = (d: number) => {
      page = (page + d + pages) % pages;
      sfx.pop();
      draw();
    };
    for (const [t, d] of [["◀", -1], ["▶", 1]] as const) {
      const b = el("button", "paper lv-turn", t);
      b.addEventListener("click", () => turn(d));
      if (d < 0) head.prepend(b);
      else head.append(b);
    }
  }
  return { key: (code) => /^(Enter|NumpadEnter|Space)$/.test(code) && play(null) };
}

/** A new level is open: its number, what the last one has brought, and how many are still ahead. */
export function levelCard(g: GameId, level: number, lang: Lang): HTMLElement {
  const o = el("div", "overlay level-up");
  const card = el("div", "paper level-card");
  const d = dressAt(g, level);
  if (d) wear(d[0], d[1]);
  const S = standing(g, lang);
  const dots = el("div", "level-dots");
  const total = Math.min(PAGE, S?.total ?? PAGE);
  const base = Math.floor((level - 1) / PAGE) * PAGE;
  for (let i = 1; i <= total; i++) dots.append(el("i", base + i < level ? "on" : base + i === level ? "on new" : ""));
  const won = prize(g, level);
  won.classList.add("level-prize");
  card.append(el("span", "level-word", d ? pack(lang).ui.skin : pack(lang).ui.level), el("b", "level-no", String(level)), won);
  // the story goes on: one more thing comes back to her about her home
  const told = memoryAt(g, level, lang);
  if (told) card.append(el("p", "level-memory", told));
  card.append(dots);
  const hero = el("img", "pic level-hero");
  hero.src = heroPic("cheer");
  hero.alt = "";
  o.append(hero, card);
  return o;
}

/** A thin bar on the cards of the book: how much of the skill is behind. */
export function bar(g: GameId, lang: Lang): HTMLElement | null {
  const S = standing(g, lang);
  if (!S) return null;
  const b = el("i", "card-bar");
  b.style.setProperty("--p", String(S.now / S.total));
  return b;
}
