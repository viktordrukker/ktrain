/**
 * The encyclopedia. Knowledge is not a test: there is nothing to answer here and nothing to get wrong.
 *  - A page is a place or a big picture. Whatever is touched comes nearer and tells about itself: its name, one fact, a "why" with an answer,
 *    and a chain of pictures that needs no reading: grass, cow, milk, cheese.
 *  - What has been opened keeps its colours in the row under the text; the rest wait there as shadows. She looks where she likes.
 *  - Pictures of how things work can be played: part after part, and then the whole thing moves.
 * On the daily walk an arrow appears after a few discoveries; she leaves when she has seen enough.
 */
import type { KeyHit } from "../input";
import { BaseGame, center, el, picture, sleep } from "./common";
import { content, pack, voice, type FilmId, type PageId, type TopicId } from "../content";
import { DRAWINGS, partIcon } from "../topics";
import { say, sfx, speaks, stopVoice } from "../audio";
import { firstTimes, hideHand, showHand } from "../hand";
import { progress, save } from "../store";
import { scene } from "../art";
import * as fx from "../fx";
import { FILMS_OF, filmButton, hasFilm, playFilm } from "../film";

interface Entry {
  id: string;
  name: string;
  text: string;
  clips: string[];
  whys: { q: string; a: string; ask: string[]; clips: string[] }[];
  chain: string[];
}

abstract class Encyclopedia extends BaseGame {
  kbdMode = null;
  protected scene = el("div", "enc-scene");
  protected card = el("div", "paper enc-card");
  protected index = el("div", "enc-index");
  protected entries: Entry[] = [];
  protected cur: Entry | null = null;
  private found = new Set<string>();
  private next = el("button", "m-btn paper enc-next", "▶");
  private idle = 0;
  protected abstract book: PageId | TopicId;

  protected abstract build(): void;
  /** Bring one thing forward; null = the whole picture again. */
  protected abstract focus(id: string | null): void;
  protected abstract at(id: string): Element | null;
  protected abstract icon(id: string): Element;

  protected seenKey = (id: string) => `pt:${this.book}:${id}`;

  protected begin() {
    const wrap = el("div", `enc enc-${this.book}`);
    const side = el("div", "enc-side");
    this.build();
    for (const e of this.entries) {
      const b = el("button", "enc-dot");
      b.dataset.id = e.id;
      b.dataset.say = voice.thing(this.book, e.id);
      b.classList.toggle("known", !!progress.seen[this.seenKey(e.id)]);
      b.append(this.icon(e.id));
      b.addEventListener("pointerdown", (ev) => {
        ev.preventDefault();
        this.open(e.id);
      });
      this.index.append(b);
    }
    this.next.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.leave();
    });
    this.card.append(el("b", "enc-title", pack(this.ctx.lang).titles[this.book]));
    // the film stays on the first card and in the corner of the picture
    const reel = (FILMS_OF[this.book] ?? []).filter(hasFilm);
    if (reel.length) {
      const row = el("div", "enc-films");
      row.append(...reel.map((id) => filmButton(id, () => void this.film(id))));
      side.append(row);
    }
    side.append(this.card, this.index);
    wrap.append(this.scene, side);
    this.ctx.stage.append(wrap);
    this.arm(firstTimes(`enc:${this.book}`) ? 1200 : 9000);
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private async film(id: FilmId) {
    clearTimeout(this.idle);
    hideHand();
    await playFilm(id, this.ctx.lang);
    if (this.alive) this.arm();
  }

  /** The hand shows something that has not been opened yet. It is an invitation, not an order. */
  private arm(ms = 16000) {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive) return;
      const e = this.entries.find((x) => !this.found.has(x.id) && x !== this.cur);
      if (e && !this.cur) void showHand([this.at(e.id)]);
      this.arm();
    }, ms);
  }

  protected open(id: string, quiet = false) {
    const e = this.entries.find((x) => x.id === id);
    if (!e) return;
    hideHand();
    this.arm();
    this.cur = e;
    this.focus(id);
    this.index.querySelectorAll<HTMLElement>(".enc-dot").forEach((d) => {
      d.classList.toggle("on", d.dataset.id === id);
      if (d.dataset.id === id) d.classList.add("known");
    });
    const L = this.ctx.lang;
    const pic = el("div", "enc-pic");
    pic.append(this.icon(id));
    const name = el("b", "enc-name", e.name);
    name.dataset.say = voice.thing(this.book, id);
    this.card.replaceChildren(pic, name, el("p", "enc-text", e.text));
    if (e.chain.length) this.card.append(this.chain(e));
    for (const w of e.whys) {
      const b = el("button", "enc-why");
      b.append(el("i", "", "?"), el("span", "", w.q));
      b.addEventListener("pointerdown", (ev) => {
        ev.preventDefault();
        this.arm();
        if (b.classList.toggle("open")) {
          sfx.pop();
          b.append(el("em", "", w.a));
          void say(L, [...(speaks() ? w.ask : []), ...w.clips].filter(() => speaks()));
          b.scrollIntoView({ block: "nearest" });
        } else b.querySelector("em")?.remove();
      });
      this.card.append(b);
    }
    this.card.scrollTop = 0;
    if (!quiet) sfx.note(this.entries.indexOf(e));
    void say(L, speaks() ? e.clips : [voice.thing(this.book, id)]);
    this.discover(e);
  }

  /** Pictures one after another; each can be touched and says its name. */
  private chain(e: Entry) {
    const row = el("div", "enc-chain");
    e.chain.forEach((cp, i) => {
      const s = el("span", "enc-link");
      s.style.animationDelay = `${0.5 + i * 0.7}s`;
      if (i) s.append(el("i", "", "→"));
      const p = picture(cp);
      const w = pack(this.ctx.lang).read.find((x) => x.emoji === cp);
      if (w) p.dataset.say = voice.word(w.w);
      s.append(p);
      row.append(s);
    });
    return row;
  }

  private discover(e: Entry) {
    if (this.found.has(e.id)) return;
    this.found.add(e.id);
    progress.seen[this.seenKey(e.id)] = (progress.seen[this.seenKey(e.id)] ?? 0) + 1;
    save();
    this.ctx.mascot("happy");
    const [x, y] = center(this.at(e.id) ?? this.card);
    fx.ring(x, y);
    // the last find of a stop waits for the arrow: nobody is taken away from the middle of a page
    if (this.ctx.rounds && this.found.size >= this.ctx.rounds) return void this.scene.append(this.next);
    void this.ctx.reward(x, y, this.icon(e.id));
  }
  private leave() {
    if (!this.next.isConnected) return;
    const [x, y] = center(this.next);
    this.next.remove();
    stopVoice();
    void this.ctx.reward(x, y, this.icon(this.cur?.id ?? this.entries[0].id));
  }

  protected close() {
    this.cur = null;
    this.focus(null);
    this.index.querySelectorAll(".on").forEach((d) => d.classList.remove("on"));
  }

  key(hit: KeyHit) {
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (n) return this.open(this.entries[Number(n[1]) - 1]?.id);
    if (hit.code.startsWith("Arrow")) {
      const i = this.cur ? this.entries.indexOf(this.cur) + (/Right|Down/.test(hit.code) ? 1 : -1) : 0;
      return this.open(this.entries[(i + this.entries.length) % this.entries.length].id);
    }
    if (!/^(Enter|NumpadEnter|Space)$/.test(hit.code)) return;
    if (this.next.isConnected) return this.leave();
    this.card.querySelector(".enc-why")?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
  }
}

/** A place with its inhabitants. Where it matters there is a moon: at night some sleep and others wake up. */
export class PlaceGame extends Encyclopedia {
  constructor(protected book: PageId) {
    super();
  }

  protected build() {
    const P = content.pages[this.book];
    const T = pack(this.ctx.lang).pages[this.book];
    const ground = el("div", `enc-ground bg-${P.bg}`);
    if (!["deep", "savanna"].includes(P.bg)) ground.style.backgroundImage = `url(${scene(P.bg)})`;
    if (P.bg === "savanna") ground.style.backgroundImage = `url(${scene("yard")})`;
    this.scene.append(ground);
    for (const t of P.things) {
      const w = T[t.id];
      this.entries.push({ id: t.id, name: w.name, text: w.fact, clips: [voice.thing(this.book, t.id)], whys: [{ q: w.q, a: w.a, ask: [], clips: [] }], chain: t.chain });
      const b = el("button", "enc-thing");
      b.dataset.id = t.id;
      b.dataset.say = voice.thing(this.book, t.id);
      b.style.cssText = `left:${t.x}%;top:${t.y}%;--w:${t.w};z-index:${t.y}`;
      b.append(picture(t.id));
      if (P.night.length && !P.still.includes(t.id)) b.classList.add(P.night.includes(t.id) ? "owl" : "lark");
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.open(t.id);
      });
      this.scene.append(b);
    }
    if (!P.night.length) return;
    const moon = el("button", "paper enc-moon");
    moon.append(picture("1f319"));
    moon.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      sfx.pop();
      const night = this.scene.classList.toggle("night");
      moon.replaceChildren(picture(night ? "1f31e" : "1f319"));
    });
    this.scene.append(moon);
  }
  protected at(id: string) {
    return this.scene.querySelector(`[data-id="${id}"]`);
  }
  protected icon(id: string) {
    return picture(id);
  }
  protected focus(id: string | null) {
    this.scene.querySelectorAll<HTMLElement>(".enc-thing").forEach((t) => t.classList.toggle("on", t.dataset.id === id));
  }
}

/** A big picture of how something works. A touched part comes nearer; the arrow plays the whole story. */
export class KnowGame extends Encyclopedia {
  private svg!: SVGSVGElement;
  private full: number[] = [];
  private view: number[] = [];
  private raf = 0;
  private tour = 0;
  private go: (() => void) | null = null;
  private play = el("button", "paper enc-play", "▶");
  private icons = new Map<string, Element>();

  constructor(protected book: TopicId) {
    super();
  }

  protected build() {
    const T = pack(this.ctx.lang).topics[this.book];
    const C = content.topics[this.book];
    const d = DRAWINGS[this.book];
    const box = el("div", `know know-pic know-${this.book}`);
    box.innerHTML = `<svg viewBox="${d.box}" xmlns="http://www.w3.org/2000/svg">${d.svg}</svg>`;
    this.svg = box.querySelector("svg")!;
    this.full = this.view = d.box.split(" ").map(Number);
    this.scene.classList.add("drawn");
    this.scene.append(box, this.play);
    // in the order in which things happen, then the rest
    const order = [...new Set([...C.chains[0], ...C.parts])].filter((id) => C.parts.includes(id));
    for (const id of order) {
      const p = T.parts[id];
      this.entries.push({
        id, name: p.name, text: p.does, clips: [voice.part(this.book, id)], chain: [],
        whys: C.why.flatMap((x, i) => (x === id ? [{ q: T.why[i].q, a: T.why[i].because, ask: [voice.why(this.book, i)], clips: [voice.because(this.book, i)] }] : [])),
      });
    }
    this.svg.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const p = (e.target as Element).closest<SVGGElement>("[data-part]");
      this.endTour();
      if (p && p.dataset.part !== this.cur?.id && this.entries.some((x) => x.id === p.dataset.part)) this.open(p.dataset.part!);
      else this.close();
    });
    this.svg.querySelectorAll<SVGGElement>("[data-part]").forEach((p) => (p.dataset.say = voice.thing(this.book, p.dataset.part!)));
    this.play.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (this.go) return this.go();
      void this.story();
    });
  }
  stop() {
    cancelAnimationFrame(this.raf);
    this.go?.();
    super.stop();
  }
  private parts(id: string) {
    return [...this.svg.querySelectorAll<SVGGElement>(`[data-part="${id}"]`)];
  }
  protected at(id: string) {
    return this.parts(id)[0] ?? null;
  }
  protected icon(id: string) {
    if (!this.icons.has(id)) this.icons.set(id, partIcon(this.book, id));
    return this.icons.get(id)!.cloneNode(true) as Element;
  }

  protected focus(id: string | null) {
    this.svg.querySelectorAll(".about").forEach((x) => x.classList.remove("about"));
    this.svg.classList.toggle("near", !!id);
    if (!id) return this.zoom(this.full);
    const list = this.parts(id);
    list.forEach((p) => p.classList.add("about"));
    const [X, Y, W, H] = this.full;
    // a wheel is one wheel, not the whole length of the car
    const b = (list.length > 2 ? list.slice(0, 1) : list).map((p) => p.getBBox());
    const x1 = Math.min(...b.map((r) => r.x)), y1 = Math.min(...b.map((r) => r.y));
    const x2 = Math.max(...b.map((r) => r.x + r.width)), y2 = Math.max(...b.map((r) => r.y + r.height));
    const k = Math.min(1, Math.max(0.46, ((x2 - x1) * 1.5) / W, ((y2 - y1) * 1.5) / H));
    const [w, h] = [W * k, H * k];
    this.zoom([Math.max(X, Math.min(X + W - w, (x1 + x2) / 2 - w / 2)), Math.max(Y, Math.min(Y + H - h, (y1 + y2) / 2 - h / 2)), w, h]);
  }
  private zoom(to: number[]) {
    cancelAnimationFrame(this.raf);
    const from = this.view.slice();
    const t0 = performance.now();
    const step = (t: number) => {
      const p = Math.min(1, (t - t0) / 700);
      const e = p < 0.5 ? 2 * p * p : 1 - (2 - 2 * p) ** 2 / 2;
      this.view = from.map((v, i) => v + (to[i] - v) * e);
      this.svg.setAttribute("viewBox", this.view.join(" "));
      if (p < 1) this.raf = requestAnimationFrame(step);
    };
    this.raf = requestAnimationFrame(step);
  }

  private endTour() {
    this.tour++;
    this.go?.();
    this.go = null;
    this.svg.classList.remove("run", "assemble");
    this.play.textContent = "▶";
  }

  /** Part after part in the order in which things happen; then the whole thing runs. She turns the pages herself, or they turn slowly. */
  private async story() {
    this.endTour();
    const me = this.tour;
    const C = content.topics[this.book];
    const T = pack(this.ctx.lang).topics[this.book];
    const turn = (ms: number) => Promise.race([sleep(ms), new Promise<void>((r) => (this.go = r))]).then(() => (this.go = null));
    this.svg.querySelectorAll(".built").forEach((x) => x.classList.remove("built"));
    this.svg.classList.toggle("assemble", C.assemble);
    this.play.textContent = "▶▶";
    for (const id of C.chains[0]) {
      this.parts(id).forEach((p) => p.classList.add("built"));
      this.open(id, true);
      await turn(speaks() ? 7000 : 6000);
      if (!this.alive || me !== this.tour) return;
    }
    this.close();
    this.svg.classList.remove("assemble");
    this.svg.classList.add("run");
    this.card.replaceChildren(el("p", "enc-text", T.chains[0].end));
    this.play.textContent = "▶";
    sfx.chime();
    if (speaks()) void say(this.ctx.lang, [voice.chainEnd(this.book, 0)]);
  }
}
