/**
 * "The book of discoveries": what she has read, found out and lived through, and what is still ahead.
 * A discovery is in colour and can be heard again; the rest are shadows, and a tap on a shadow leads to where it can be found.
 */
import type { GameId } from "./store";
import { progress, settings } from "./store";
import { content, pack, voice, letterKind, type PageId, type TopicId } from "./content";
import { box } from "./learn";
import { el, picture } from "./games/common";
import { wordEl } from "./games/read";
import { partIcon } from "./topics";
import { draw } from "./games/comic";
import { mulKey } from "./games/mul";
import { isOpen } from "./path";
import { sayNum } from "./games/answer";
import { say, sfx } from "./audio";

interface Item {
  known: boolean;
  firm?: boolean; // remembered for a week and longer
  view: (HTMLElement | SVGElement)[];
  clips: string[];
  wide?: boolean;
}
type Page = [GameId, () => Item[]];

const met = (k: string) => k in progress.srs || (progress.seen[k.slice(3)] ?? 0) > 0;

function pages(): Page[] {
  const { lang } = settings;
  const L = pack(lang);
  const words = (): Item[] =>
    L.read.map((w) => {
      const keys = ["rd", "wr", "tw"].map((k) => `${lang}:${k}:${w.w}`);
      return { known: keys.some(met), firm: keys.some((k) => box(k) >= 3), view: [picture(w.emoji), wordEl(w)], clips: [voice.word(w.w)] };
    });
  const letters = (): Item[] =>
    L.order.map((id) => {
      const u = L.units.find((x) => x.id === id)!;
      const b = el("b", `album-letter ${letterKind(u.label)}`, u.label);
      return { known: (progress.finds[`${lang}:${id}`] ?? 0) > 0 || (progress.seen[`abc:${lang}:${id}`] ?? 0) > 0, firm: box(`${lang}:${id}`) >= 3, view: [b], clips: [voice.letterWord(u)] };
    });
  const topic = (t: TopicId) => (): Item[] => [
    ...content.topics[t].parts.map((id) => ({
      known: (progress.seen[`pt:${t}:${id}`] ?? 0) > 0 || met(`${lang}:kn:${t}:${id}`), firm: box(`${lang}:kn:${t}:${id}`) >= 3,
      view: [partIcon(t, id), el("span", "", L.topics[t].parts[id].name)], clips: [voice.part(t, id)],
    })),
    ...L.topics[t].why.map((w, i) => ({ known: met(`${lang}:why:${t}:${i}`), firm: box(`${lang}:why:${t}:${i}`) >= 3, view: [el("span", "album-q", w.q)], clips: [voice.why(t, i), voice.because(t, i)], wide: true })),
  ];
  const place = (p: PageId) => (): Item[] => content.pages[p].things.map((t) => ({
    known: (progress.seen[`pt:${p}:${t.id}`] ?? 0) > 0, firm: (progress.seen[`pt:${p}:${t.id}`] ?? 0) >= 3,
    view: [picture(t.id), el("span", "", L.pages[p][t.id].name)], clips: [voice.thing(p, t.id)],
  }));
  // the times table as a map: a square is filled when its product has been solved
  const table = (): Item[] =>
    Array.from({ length: 81 }, (_, i) => {
      const [a, b] = [Math.floor(i / 9) + 2, (i % 9) + 2];
      const n = progress.seen[mulKey(a, b)] ?? 0;
      return { known: n > 0, firm: n >= 3, view: [el("b", "mul-n", n ? String(a * b) : ""), el("span", "mul-q", `${a}×${b}`)], clips: [...sayNum(a), voice.game("times"), ...sayNum(b), voice.game("equals"), ...sayNum(a * b)] };
    });
  const stories = (): Item[] =>
    content.comics.map((c, i) => ({
      known: (progress.seen[`cm:${c.id}`] ?? 0) + (progress.seen[`tale:${c.id}`] ?? 0) > 0, view: [draw(c.frames[0].s, c.frames[0].bg)], wide: true,
      clips: [...c.frames.map((_, k) => voice.frame(i, k)), ...c.options.flatMap((o, k) => (o.good ? [voice.option(i, k), voice.outcome(i, k)] : []))],
    }));
  const all: Page[] = [["farm", place("farm")], ["forest", place("forest")], ["sea", place("sea")], ["food", place("food")], ["africa", place("africa")], ["read", words], ["abc", letters], ["house", topic("house")], ["car", topic("car")], ["space", topic("space")], ["body", topic("body")], ["mul", table], ["comic", stories]];
  const open = all.filter(([g]) => isOpen(g));
  return open.length ? open : all.slice(0, 1);
}

let last = 0;

export function renderAlbum(host: HTMLElement, icon: (g: GameId) => HTMLElement, open: (g: GameId) => void): { key(code: string): void } {
  const P = pages();
  const wrap = el("div", "album");
  const tabs = el("div", "album-tabs");
  const sheet = el("div", "paper album-sheet");
  wrap.append(tabs, sheet);
  host.append(wrap);
  const show = (n: number) => {
    last = (n + P.length) % P.length;
    const [g, make] = P[last];
    [...tabs.children].forEach((t, i) => t.classList.toggle("on", i === last));
    const items = make();
    const grid = el("div", `album-grid g-${g}`);
    for (const it of items) {
      const b = el("button", `album-item${it.known ? " known" : ""}${it.firm ? " firm" : ""}${it.wide ? " wide" : ""}`);
      b.append(...it.view);
      // a tap, not a touch: the page can be scrolled with a finger
      b.addEventListener("click", () => {
        if (it.known) return void (sfx.pop(), say(settings.lang, it.clips, { gap: 300 }));
        sfx.pop();
        open(g);
      });
      grid.append(b);
    }
    const n_ = items.filter((x) => x.known).length;
    const count = el("div", "album-count");
    count.append(el("b", "", String(n_)), ` / ${items.length}`);
    sheet.replaceChildren(count, grid);
    sheet.scrollTop = 0;
  };
  P.forEach(([g], i) => {
    const t = el("button", "album-tab");
    t.append(icon(g));
    t.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      sfx.pop();
      show(i);
    });
    tabs.append(t);
  });
  show(last);
  return { key: (code) => (code === "ArrowRight" ? show(last + 1) : code === "ArrowLeft" ? show(last - 1) : code === "ArrowDown" ? sheet.scrollBy(0, 200) : code === "ArrowUp" && sheet.scrollBy(0, -200)) };
}
