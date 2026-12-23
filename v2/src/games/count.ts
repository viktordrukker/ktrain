/**
 * The counting trainer. The stages are in course.ts.
 *  climb – Aya runs up the clouds between the houses of the library, or down again: press the numbers in order, a cloud answers to its number
 *  many  – how many are here? the digits are below          find – a digit: which card has so many?
 * Right and wrong have a sound of their own. After several mistakes her mother comes with a hint (app.ts); if nothing is pressed for long, the hint comes too.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, shuffle } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { answered, nextNumber, task, type Climb, type Things } from "../course";
import { hideHand, showHand } from "../hand";
import { NumRow, numberKey } from "./numrow";
import * as fx from "../fx";
import { walk3d, type Walk3d } from "../walk3d";

const THINGS = ["1f34e", "1f350", "1f353", "1f337", "1f98b", "1f697", "2b50", "1f986", "1f344", "1f9c0", "1f388", "1f34b", "1f352", "1f955", "1f422", "1f407", "1f425", "26bd", "1f41e", "1f34c", "1f33b", "1f6a2", "1f680", "1f42c"];
const DICE: Record<number, [number, number][]> = {
  1: [[50, 50]], 2: [[30, 50], [70, 50]], 3: [[22, 70], [50, 28], [78, 70]], 4: [[30, 28], [70, 28], [30, 72], [70, 72]],
  5: [[26, 26], [74, 26], [50, 50], [26, 74], [74, 74]], 6: [[20, 30], [50, 30], [80, 30], [20, 72], [50, 72], [80, 72]],
};
type How = "dice" | "rows" | "loose";

/** A group of the same things, in a box 1.6 times as wide as high. */
export function group(n: number, cp: string, how: How = "dice"): HTMLElement {
  const g = el("div", "group");
  let at: [number, number][];
  if (how === "dice" && n <= 6) at = DICE[n];
  else if (how === "loose") {
    // twelve places, never touching each other
    const cells = shuffle(Array.from({ length: 12 }, (_, i) => [14 + (i % 4) * 24, 19 + Math.floor(i / 4) * 31] as [number, number])).slice(0, n);
    at = cells.map(([x, y]) => [x + Math.random() * 5 - 2.5, y + Math.random() * 6 - 3]);
  } else {
    // rows of five: what is over five is seen at once
    const top = Math.min(5, n);
    at = Array.from({ length: n }, (_, i) => [n <= 5 ? 50 + (i - (top - 1) / 2) * 19 : 12 + (i % 5) * 19, n <= 5 ? 50 : 30 + Math.floor(i / 5) * 42]);
  }
  const size = how === "dice" && n <= 6 ? [0, 48, 38, 31, 27, 24, 24][n] : 17;
  g.append(...at.map(([x, y]) => {
    const p = el("button", "thing");
    p.append(picture(cp));
    p.style.cssText = `left:${x}%;top:${y}%;width:${size}%`;
    return p;
  }));
  return g;
}

export class CountGame extends BaseGame {
  kbdMode = null;
  private wrap = el("div", "many-wrap");
  private card = el("div", "paper many-card");
  private row!: NumRow;
  private n = 0;
  private last = 0;
  private busy = true;
  private idle = 0;
  private asked = "";
  private lastThing = "";
  private lastHow = "";
  /** what went wrong in this task */
  private slips = new Set<number>();
  private misses = 0;
  /** where the right answer can be pressed */
  private aim: () => HTMLElement | null = () => null;

  // the climb
  private order: number[] = [];
  private step = 0;
  private low = 1; // the lowest number of the clouds
  private aya: Walk3d | null = null;
  private moving: Promise<void> = Promise.resolve();

  protected begin() {
    this.row = new NumRow((n) => this.answer(n));
    this.ctx.stage.append(this.wrap);
    this.later(() => void this.next(), 200);
  }
  stop() {
    clearTimeout(this.idle);
    this.aya?.stop();
    super.stop();
  }

  private things = () => [...this.wrap.querySelectorAll<HTMLElement>(".many-card .thing")];
  private thing = () => (this.lastThing = shuffle(THINGS.filter((x) => x !== this.lastThing))[0]);

  private async next() {
    const t = task();
    this.busy = true;
    this.misses = 0;
    this.slips.clear();
    this.aya?.stop();
    this.aya = null;
    this.row.clear();
    this.wrap.className = `many-wrap c-${t.kind}`;
    delete this.wrap.dataset.want;
    // every task of this game happens in the same sky
    document.body.classList.add("on-sky");
    if (t.kind === "climb") await this.climb(t);
    else {
      this.n = this.last = nextNumber(t, this.last);
      if (t.kind === "many") this.many(t);
      else this.find(t);
    }
    if (!this.alive) return;
    this.wrap.dataset.want = String(this.n);
    this.busy = false;
    const ask = t.kind !== "climb" ? (t.kind === "many" ? "countHow" : "countFind") : t.back ? "countBoth" : t.from > t.to ? "countDown" : "countUp";
    // the question is said when it changes, not every time
    if (this.asked !== ask) void say(this.ctx.lang, [voice.game(ask)]);
    this.asked = ask;
    this.arm();
  }

  // ------------------------------------------------------------------ up and down the clouds

  private async climb(t: Climb) {
    const [a, b] = [Math.min(t.from, t.to), Math.max(t.from, t.to)];
    const count = b - a + 1;
    const way = Array.from({ length: count }, (_, i) => (t.from < t.to ? a + i : b - i));
    this.order = t.back ? [...way, ...way.slice(0, -1).reverse()] : way;
    this.step = 0;
    const sky = this.sky();
    const tall = innerHeight > innerWidth;
    // from the lower house to the upper one, a little to and fro like a real path
    const spot = (n: number): [number, number] => {
      const k = count > 1 ? (n - a) / (count - 1) : 0;
      return tall ? [14 + 72 * k, 60 - 40 * k + Math.sin(n * 2.4) * 1.6] : [15 + 70 * k, 69 - 45 * k + Math.sin(n * 2.4) * 2];
    };
    const size = Math.min(tall ? 21 : 13.5, (tall ? 112 : 92) / count);
    for (let n = a; n <= b; n++) {
      const [x, y] = spot(n);
      const c = el("div", "cloud");
      c.dataset.n = String(n);
      c.style.cssText = `left:${x}%;top:${y}%;--w:${size}vw`;
      // until the living picture is there (or where it cannot be), the cloud is a plain image
      const pic = el("img", "pic");
      pic.src = `./assets/steps/${(n % 4) + 1}.webp`;
      pic.alt = "";
      c.append(pic, el("b", "", ""));
      sky.append(c);
    }
    const keys = el("div", "stair-keys");
    shuffle(way).forEach((n) => {
      const k = el("button", "num-key");
      k.dataset.n = String(n);
      k.append(el("span", "num-digit", String(n)));
      k.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.answer(n);
      });
      keys.append(k);
    });
    // where she starts: at the foot of the clouds, or at the top door
    const start = spot(t.from);
    const before: [number, number] = t.from < t.to ? [Math.max(4, start[0] - size * 0.95), start[1] + (tall ? 5 : 8)] : [Math.min(96, start[0] + size * 0.95), start[1] - (tall ? 3 : 5)];
    this.wrap.replaceChildren(sky, keys);
    this.aim = () => keys.querySelector(`[data-n="${this.n}"]`);
    this.n = this.order[0];
    this.moving = Promise.resolve();
    // the last place in the list is where she waits before the first step
    const places = [...Array.from({ length: count }, (_, i) => spot(a + i)), before].map(([x, y]) => [x, y] as [number, number]);
    const marks = [...sky.querySelectorAll<HTMLElement>(".cloud b")];
    this.aya = await walk3d(sky, places, count, {
      hero: "sky", size: tall ? 0.19 : 0.2, quick: true,
      pads: Array.from({ length: count }, (_, i) => ({ src: `./assets/steps/${((a + i) % 4) + 1}.webp`, x: spot(a + i)[0], y: spot(a + i)[1], w: (size / 100) * innerWidth })),
      ride: (i, down, wide) => {
        const b = marks[i];
        if (b) b.style.transform = Math.abs(down) < 0.05 ? "" : `translateY(${down.toFixed(2)}px) scale(${wide.toFixed(3)}, ${(2 - wide).toFixed(3)})`;
      },
    });
    if (!this.alive) return void this.aya?.stop();
    sky.classList.toggle("alive", !!this.aya);
    this.low = a;
    t.given.forEach((n) => this.show(this.cloud(n), n));
    this.auto();
  }
  private sky() {
    const s = el("div", "climb");
    s.style.backgroundImage = `url(./assets/worlds/sky-${innerHeight > innerWidth ? "port" : "land"}.webp)`;
    return s;
  }
  private show(c: HTMLElement, n: number) {
    c.classList.add("on");
    this.aya?.pad(n - this.low, true);
    c.querySelector("b")!.textContent = String(n);
  }
  private cloud = (n: number) => this.wrap.querySelector<HTMLElement>(`.cloud[data-n="${n}"]`)!;

  /** The number is right: its cloud comes up, she runs on. */
  private run(n: number) {
    const c = this.cloud(n);
    this.show(c, n);
    c.classList.remove("bump");
    void c.offsetWidth;
    c.classList.add("bump");
    const a = Number(this.wrap.querySelector<HTMLElement>(".cloud")!.dataset.n);
    const aya = this.aya;
    this.moving = this.moving.then(() => aya?.jump(n - a));
  }
  private async forward(n: number) {
    clearTimeout(this.idle);
    this.aim()?.classList.remove("glow");
    sfx.note(this.step);
    void say(this.ctx.lang, [voice.num(n)]);
    this.run(n);
    this.step++;
    const t = task() as Climb;
    const top = Math.abs(t.to - t.from) + 1;
    // turning round at the end: the numbers go away, now they have to be remembered backwards
    if (t.back && this.step === top) {
      const g = t.given;
      this.wrap.querySelectorAll<HTMLElement>(".cloud").forEach((c) => {
        if (g.includes(Number(c.dataset.n)) || Number(c.dataset.n) === t.to) return;
        c.classList.remove("on");
        this.aya?.pad(Number(c.dataset.n) - this.low, false);
        c.querySelector("b")!.textContent = "";
      });
    }
    if (this.step >= this.order.length) return void this.arrived(t);
    this.n = this.order[this.step];
    this.wrap.dataset.want = String(this.n);
    this.arm();
    this.auto();
  }
  /** Steps that have their number already carry her by themselves. */
  private auto() {
    const t = task();
    if (t.kind !== "climb" || !t.given.includes(this.n)) return;
    this.busy = true;
    this.later(() => {
      this.busy = false;
      void this.forward(this.n);
    }, 620);
  }
  private async arrived(t: Climb) {
    this.busy = true;
    delete this.wrap.dataset.want;
    clearTimeout(this.idle);
    hideHand();
    await this.moving;
    if (!this.alive) return;
    sfx.chime();
    await this.aya?.joy();
    if (!this.alive) return;
    const mine = [...new Set(this.order)].filter((n) => !t.given.includes(n));
    await this.finish(this.cloud(t.back ? t.from : t.to), mine, this.misses <= 1, el("span", "tok con", t.back ? `${t.from}↔${t.to}` : `${t.from}–${t.to}`));
  }

  // ------------------------------------------------------------------ how many, and where are so many

  private many(t: Things) {
    const how = shuffle((["dice", "rows", "loose"] as How[]).filter((x) => x !== this.lastHow))[0];
    this.lastHow = how;
    this.card = el("div", "paper many-card");
    this.card.append(group(this.n, this.thing(), how));
    this.card.querySelectorAll<HTMLElement>(".thing").forEach((x) => x.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (this.busy || x.classList.contains("met")) return;
      x.classList.add("met");
      this.arm();
      void say(this.ctx.lang, [voice.num(this.card.querySelectorAll(".met").length)]);
    }));
    this.row.el.classList.toggle("with-dots", t.to <= 6);
    this.wrap.replaceChildren(this.sky(), this.card, this.row.el);
    this.aim = () => this.row.key(this.n);
  }

  private find(t: Things) {
    // the neighbours are the hardest to tell apart
    const near = shuffle([1, -1, 2, -2, 3, -3].map((d) => this.n + d).filter((x) => x >= Math.max(1, t.from - 1) && x <= Math.max(3, t.to)));
    const big = el("div", "paper find-digit con", String(this.n));
    const cp = this.thing();
    const cards = el("div", "find-cards");
    shuffle([this.n, ...near.slice(0, 2)]).forEach((k) => {
      const b = el("button", "paper find-card");
      b.dataset.n = String(k);
      b.append(group(k, cp, k <= 6 ? "dice" : "rows"));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.answer(k);
      });
      cards.append(b);
    });
    this.wrap.replaceChildren(this.sky(), big, cards);
    this.aim = () => cards.querySelector(`[data-n="${this.n}"]`);
    void say(this.ctx.lang, [voice.num(this.n)]);
  }

  // ------------------------------------------------------------------ hints and answers

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      this.ctx.help();
      this.arm();
    }, 15000);
  }
  /** What her mother does when she comes: she counts with her up to the place, then points. */
  async hint() {
    if (this.busy) return;
    const t = task();
    if (t.kind === "many") {
      const ts = this.things();
      ts.forEach((x) => x.classList.remove("met"));
      for (const [i, x] of ts.entries()) {
        if (this.busy || !this.alive || !x.isConnected) return hideHand();
        void showHand([x]);
        if (!(await this.wait(480))) return;
        x.classList.add("met");
        await say(this.ctx.lang, [voice.num(i + 1)]);
      }
      hideHand();
    } else if (t.kind === "climb" && this.step) await say(this.ctx.lang, this.order.slice(Math.max(0, this.step - 3), this.step).map((n) => voice.num(n)));
    if (this.alive && !this.busy) this.aim()?.classList.add("glow");
  }

  private answer(n: number) {
    if (this.busy) return;
    const t = task();
    if (n === this.n) return void (t.kind === "climb" ? this.forward(n) : this.good());
    this.misses++;
    this.slips.add(this.n);
    this.aya?.doubt();
    this.ctx.miss();
  }

  private async good() {
    this.busy = true;
    clearTimeout(this.idle);
    hideHand();
    stopVoice();
    this.row.clear();
    const k = this.aim()!;
    k.classList.add("right");
    sfx.chime();
    this.ctx.mascot("happy");
    await say(this.ctx.lang, [voice.num(this.n)]);
    // the eyes check the answer: every thing lights up once
    const all = task().kind === "find" ? [...k.querySelectorAll<HTMLElement>(".thing")] : this.things();
    all.forEach((x) => x.classList.remove("met"));
    for (const x of all) {
      x.classList.add("met");
      if (!(await this.wait(90))) return;
    }
    await this.finish(k, [this.n], this.misses <= 1, el("span", "tok con", String(this.n)));
  }

  private async finish(at: Element, numbers: number[], right: boolean, token: Element) {
    const [x, y] = center(at);
    fx.leaves(x, y);
    answered(numbers, this.slips, right);
    if (!(await this.wait(450))) return;
    await this.ctx.reward(x, y, token);
    if (this.alive) void this.next();
  }

  key(hit: KeyHit) {
    const d = numberKey(hit.code);
    if (d && !this.busy) this.answer(d);
  }
}
