/**
 * "How many?": quantity before digits, without a single digit on the screen.
 *  same – find the group with as many things, though the things are different     give – one for each bird
 *  more – where are there more?
 * The answer is shown by pairing: every thing gets its partner, what is left over or missing is seen at once.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, pick, shuffle, somePraise } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { firstTimes, showHand } from "../hand";
import * as fx from "../fx";
import { progress, save } from "../store";
import { levelUp } from "../learn";
import { int } from "./answer";

const THINGS = ["1f34e", "1f350", "1f353", "1f337", "1f422", "1f98b", "1f697", "2b50", "1f986", "1f344", "1f9c0", "1f388"];
const DICE: Record<number, [number, number][]> = {
  1: [[50, 50]], 2: [[30, 32], [70, 68]], 3: [[26, 26], [50, 50], [74, 74]], 4: [[28, 28], [72, 28], [28, 72], [72, 72]],
  5: [[25, 25], [75, 25], [50, 50], [25, 75], [75, 75]], 6: [[28, 20], [72, 20], [28, 50], [72, 50], [28, 80], [72, 80]],
};

/** A group of the same things: as on a dice, in rows of five, or lying about. */
export function group(n: number, cp: string, how: "dice" | "rows" | "loose" = "dice"): HTMLElement {
  const g = el("div", "group");
  let at: [number, number][];
  if (how === "loose" || (how === "dice" && n <= 6)) {
    if (how === "dice") at = DICE[n];
    else {
      const cells = shuffle(Array.from({ length: 12 }, (_, i) => [16 + (i % 4) * 22.6, 20 + Math.floor(i / 4) * 30] as [number, number])).slice(0, n);
      at = cells.map(([x, y]) => [x + Math.random() * 6 - 3, y + Math.random() * 8 - 4]);
    }
  } else {
    // rows of five, each in the middle: how much is missing to five is seen at once
    const step = n <= 3 ? 30 : n === 4 ? 23 : 18.5;
    at = Array.from({ length: n }, (_, i) => [n <= 5 ? 50 - ((n - 1) * step) / 2 + i * step : 13 + (i % 5) * 18.5, n <= 5 ? 50 : 32 + Math.floor(i / 5) * 36]);
  }
  const size = how === "dice" && n <= 6 ? [0, 60, 44, 36, 40, 32, 30][n] : how === "loose" ? 24 : n <= 3 ? 29 : n === 4 ? 23 : 18;
  g.append(...at.map(([x, y]) => {
    const p = picture(cp, "pic thing");
    p.style.cssText = `left:${x}%;top:${y}%;width:${size}%`;
    return p;
  }));
  return g;
}

type Kind = "same" | "give" | "more";

export class CountGame extends BaseGame {
  kbdMode = null;
  private head!: HTMLElement;
  private row!: HTMLElement;
  private busy = true;
  private misses = 0;
  private n = int(0, 3); // not always the same task first
  private prompt: string[] = [];
  private own: (code: string) => void = () => {};
  private idle = 0;
  private hint: () => void = () => {};

  private get level() {
    return progress.levels[`count:${this.ctx.lang}`] ?? 0;
  }

  protected begin() {
    const wrap = el("div", "count-wrap");
    this.head = el("div", "count-head");
    this.row = el("div", "count-row");
    wrap.append(this.head, this.row);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private next() {
    const lv = this.level;
    const plan: Kind[] = lv < 5 ? ["same", "give", "same", "more"] : ["give", "same", "more", "same"];
    const k = plan[this.n++ % plan.length];
    this.misses = 0;
    this.head.replaceChildren();
    this.row.replaceChildren();
    this.row.className = `count-row c-${k}`;
    this.busy = false;
    const max = lv < 5 ? 4 : lv < 10 ? 6 : 10;
    if (k === "same") this.same(int(lv < 5 ? 1 : 3, max));
    else if (k === "give") this.give(int(2, Math.min(8, max)));
    else this.more(max);
    say(this.ctx.lang, this.prompt);
    this.arm();
    if (firstTimes(`count:${k}`)) this.later(() => this.hint(), 700);
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      say(this.ctx.lang, this.prompt);
      this.hint();
      this.arm();
    }, 14000);
  }

  /** Walks over both groups together, one thing after another. Resolves when every thing has met its partner. */
  private async pair(a: Element, b: Element) {
    const [A, B] = [a, b].map((g) => [...g.querySelectorAll(".thing")]);
    for (let i = 0; i < Math.max(A.length, B.length); i++) {
      const both = !!A[i] && !!B[i];
      for (const t of [A[i], B[i]]) t?.classList.add(both ? "met" : "alone");
      if (both) sfx.note(i);
      if (!(await this.wait(both ? 230 : 160))) return;
    }
  }
  private clear() {
    this.head.parentElement!.querySelectorAll(".met, .alone").forEach((t) => t.classList.remove("met", "alone"));
  }

  private card(g: HTMLElement, i: number, go: (b: HTMLElement) => void) {
    const b = el("button", "paper count-card");
    b.append(g);
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (!this.busy && !b.classList.contains("used")) go(b);
    });
    b.dataset.i = String(i);
    return b;
  }

  private choose(cards: HTMLElement[]) {
    this.row.append(...cards);
    this.own = (code) => {
      const m = /^(?:Digit|Numpad)([1-9])$/.exec(code);
      if (m) cards[Number(m[1]) - 1]?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
    };
  }

  private async wrong(b: HTMLElement, a: Element) {
    this.misses++;
    this.ctx.miss();
    this.ctx.mascot("think");
    sfx.boop();
    this.busy = true;
    this.arm();
    await this.pair(a, b);
    if (!(await this.wait(900))) return;
    this.clear();
    b.classList.add("used");
    this.busy = false;
    if (this.misses >= 2) this.row.querySelector('[data-ok="1"]')?.classList.add("glow");
  }

  private same(n: number) {
    const [x, y] = shuffle(THINGS);
    const how = this.level < 5 ? "dice" : pick(["dice", "loose"] as const);
    const target = el("div", "paper count-card target");
    target.append(group(n, x, how));
    this.head.append(target);
    const near = shuffle([n - 1, n + 1, n + 2, n - 2].filter((q) => q > 0 && q <= 10)).slice(0, 2);
    // another thing and another order: only the number is the same
    const cards = shuffle([n, ...near]).map((q, i) => {
      const c = this.card(group(q, y, n > 6 ? "rows" : pick(["dice", "loose", "rows"] as const)), i, (b) => (q === n ? void this.good(b, target, [target, b]) : void this.wrong(b, target)));
      if (q === n) c.dataset.ok = "1";
      return c;
    });
    this.choose(cards);
    this.prompt = [voice.game("countSame")];
    this.hint = () => void showHand([target, this.row]);
  }

  private more(max: number) {
    const [x, y] = shuffle(THINGS);
    const a = int(1, max - 1);
    const b = Math.min(max, a + int(1, this.level < 5 ? 3 : 2));
    const cards = shuffle([a, b]).map((q, i) => {
      // the bigger number may well be made of the closer group: look at how many, not at how much room
      const c = this.card(group(q, q === a ? x : y, q === a ? "loose" : "rows"), i, (el_) => (q === b ? void this.good(el_, this.row.querySelector(".count-card:not([data-ok])")!, []) : void this.wrong(el_, this.row.querySelector('[data-ok="1"]')!)));
      if (q === b) c.dataset.ok = "1";
      return c;
    });
    this.choose(cards);
    this.prompt = [voice.game("countMore")];
    this.hint = () => void showHand(cards);
  }

  /** One seed for each bird: put as many as there are, then the tick. */
  private give(n: number) {
    const who = pick(["1f986", "1f430", "1f43f", "1f414", "1f425", "1f98a"].filter((c) => c !== "1f414"));
    const what = pick(["1f34e", "1f955", "1f353", "1f350", "1f33b"]);
    const guests = el("div", "paper count-card target wide");
    guests.append(group(n, who, "rows"));
    this.head.append(guests);
    const plate = el("div", "paper count-card wide give-plate");
    let have = 0;
    const draw = () => {
      const g = group(Math.max(1, have), what, "rows");
      if (!have) g.replaceChildren();
      plate.replaceChildren(g);
      this.arm();
    };
    const add = () => {
      if (this.busy || have >= 10) return;
      have++;
      sfx.pop();
      draw();
    };
    const take = () => {
      if (this.busy || !have) return;
      have--;
      sfx.pop();
      draw();
    };
    plate.addEventListener("pointerdown", (e) => (e.preventDefault(), take()));
    const src = el("button", "paper give-src");
    src.append(picture(what));
    src.addEventListener("pointerdown", (e) => (e.preventDefault(), add()));
    const ok = el("button", "paper m-btn ok", "✓");
    const check = async () => {
      if (this.busy || !have) return;
      if (have === n) return void this.good(plate, guests, [guests, plate]);
      this.misses++;
      this.ctx.miss();
      sfx.boop();
      this.ctx.mascot("think");
      this.busy = true;
      await this.pair(guests, plate);
      if (!(await this.wait(900))) return;
      this.clear();
      this.busy = false;
    };
    ok.addEventListener("pointerdown", (e) => (e.preventDefault(), void check()));
    const ctl = el("div", "give-ctl");
    ctl.append(src, ok);
    this.row.append(plate, ctl);
    draw();
    this.own = (code) => (/^(Space|ArrowRight|ArrowUp)$/.test(code) ? add() : /^(Backspace|ArrowLeft|ArrowDown)$/.test(code) ? take() : /Enter/.test(code) && void check());
    this.prompt = [voice.game("countGive")];
    this.hint = () => void showHand([src, src, ok]);
  }

  private async good(b: HTMLElement, a: Element, partners: Element[]) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    b.classList.add("right");
    this.ctx.mascot("happy");
    await this.pair(a, b);
    if (!this.alive) return;
    sfx.chime();
    const [x, y] = center(b);
    fx.leaves(x, y);
    levelUp("count", this.ctx.lang, this.misses === 0);
    save();
    await say(this.ctx.lang, somePraise(this.ctx.lang, 0.3));
    if (!(await this.wait(partners.length ? 700 : 900))) return;
    const small = b.querySelector(".group")!.cloneNode(true) as HTMLElement;
    await this.ctx.reward(x, y, small);
    if (this.alive) this.next();
  }

  key(hit: KeyHit) {
    if (!this.busy) this.own(hit.code);
  }
}
