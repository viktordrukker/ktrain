/**
 * The counting trainer. The levels are in course.ts, four kinds of tasks:
 *  many   – things on a card: how many are here? The digits are below. Touching the things counts them aloud
 *  find   – a digit: which card has so many?
 *  ladder – steps from one up: press the numbers in order and the hero climbs; every step says its name
 *  gap    – a row of numbers with a hole
 * A wrong answer does nothing. A new number is shown first. If she waits, the hand counts with her, and only then the answer begins to glow.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, shuffle } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { answered, current, firstTask, met, nextNumber, task, type CountTask } from "../course";
import { hideHand, showHand } from "../hand";
import { NumRow, numberKey } from "./numrow";
import * as fx from "../fx";
import { heroPic } from "../worlds";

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
  private kind: CountTask = "many";
  private n = 0;
  private counted = 0;
  private misses = 0;
  private busy = true;
  private idle = 0;
  private waits = 0;
  private lastThing = "";
  private shownNew = 0;
  private helping = false;
  private asked = "";
  /** where the right answer can be pressed, for the hint */
  private aim: () => HTMLElement | null = () => null;

  protected begin() {
    this.row = new NumRow((n) => this.answer(n));
    this.ctx.stage.append(this.wrap);
    this.later(() => void this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private things() {
    return [...this.card.querySelectorAll<HTMLElement>(".thing")];
  }
  private thing() {
    return (this.lastThing = shuffle(THINGS.filter((x) => x !== this.lastThing))[0]);
  }

  private async next() {
    const { fresh } = current();
    this.kind = task();
    this.busy = true;
    this.counted = this.misses = this.waits = 0;
    this.row.clear();
    this.row.quiet = false;
    // the dots under the digits help while a number is new
    this.row.el.classList.toggle("with-dots", !!fresh);
    this.wrap.className = `many-wrap c-${this.kind}`;
    this.card = el("div", "paper many-card");
    if (this.kind === "ladder") this.ladder();
    else {
      this.n = nextNumber(this.n);
      if (this.kind === "find") this.find();
      else if (this.kind === "gap") this.gap();
      else if (!(await this.many())) return;
    }
    this.wrap.dataset.want = String(this.n);
    this.busy = false;
    // the question is asked once for every kind of task
    const ask = ({ many: "countHow", find: "countFind", ladder: "countUp", gap: "countGap" } as const)[this.kind];
    if (this.asked !== ask) void say(this.ctx.lang, [voice.game(ask)]);
    this.asked = ask;
    this.arm();
  }

  // ------------------------------------------------------------------ how many?

  private async many(): Promise<boolean> {
    const { fresh } = current();
    const how: How = fresh ? (this.n <= 6 ? "dice" : "rows") : shuffle<How>(["dice", "rows", "loose"])[0];
    this.card.append(group(this.n, this.thing(), how));
    this.things().forEach((t) => t.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.touch(t);
    }));
    this.wrap.replaceChildren(this.card, this.row.el);
    this.aim = () => this.row.key(this.n);
    if (fresh && this.n === fresh && this.shownNew !== fresh && firstTask()) {
      this.shownNew = fresh;
      return this.show();
    }
    return true;
  }

  /** The new number: the things come one by one while it is counted, then its digit steps forward. */
  private async show(): Promise<boolean> {
    this.row.quiet = true;
    const ts = this.things();
    ts.forEach((t) => t.classList.add("away"));
    if (!(await this.wait(500))) return false;
    if (!(await this.count(true))) return false;
    this.row.key(this.n).classList.add("glow");
    await say(this.ctx.lang, [voice.num(this.n)]);
    if (!(await this.wait(1100))) return false;
    ts.forEach((t) => t.classList.remove("met"));
    this.row.clear();
    this.row.quiet = false;
    return true;
  }

  /** Aloud, one thing after another; the row walks along. */
  private async count(slow: boolean): Promise<boolean> {
    for (const [i, t] of this.things().entries()) {
      t.classList.remove("away");
      t.classList.add("met");
      if (slow) {
        this.row.key(i + 1).classList.add("lit");
        await say(this.ctx.lang, [voice.num(i + 1)]);
        this.row.key(i + 1).classList.remove("lit");
        if (!(await this.wait(180))) return false;
      } else {
        sfx.note(i);
        if (!(await this.wait(130))) return false;
      }
    }
    return true;
  }

  private touch(t: HTMLElement) {
    if (this.busy || t.classList.contains("met")) return;
    t.classList.add("met");
    this.counted++;
    this.arm();
    void say(this.ctx.lang, [voice.num(this.counted)]);
    if (current().fresh) {
      this.row.clear();
      this.row.key(this.counted).classList.add("lit");
    }
  }

  // ------------------------------------------------------------------ where are so many?

  private find() {
    const top = Math.max(3, current().to);
    // the neighbours are the hardest to tell apart, so they come later
    const near = shuffle([1, -1, 2, -2, 3, -3].map((d) => this.n + d).filter((x) => x >= 1 && x <= top));
    const list = shuffle([this.n, ...near.slice(0, 2)]);
    const big = el("div", "paper find-digit con", String(this.n));
    big.dataset.say = voice.num(this.n);
    const cp = this.thing();
    const cards = el("div", "find-cards");
    list.forEach((k) => {
      const b = el("button", "paper find-card");
      b.dataset.n = String(k);
      b.dataset.say = voice.num(k);
      b.append(group(k, cp, k <= 6 ? "dice" : "rows"));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.answer(k);
      });
      cards.append(b);
    });
    this.wrap.replaceChildren(big, cards);
    this.aim = () => cards.querySelector(`[data-n="${this.n}"]`);
    void say(this.ctx.lang, [voice.num(this.n)]);
  }

  // ------------------------------------------------------------------ which one is missing?

  private gap() {
    const top = Math.max(5, current().to);
    const from = Math.max(1, Math.min(top - 4, this.n - 1 - Math.floor(Math.random() * 3)));
    const line = el("div", "paper gap-line");
    for (let k = from; k < from + 5; k++) {
      const c = el("span", k === this.n ? "gap-cell hole" : "gap-cell", k === this.n ? "" : String(k));
      if (k !== this.n) c.dataset.say = voice.num(k);
      line.append(c);
    }
    this.wrap.replaceChildren(line, this.row.el);
    this.aim = () => this.row.key(this.n);
  }

  // ------------------------------------------------------------------ one step after another

  private ladder() {
    const top = Math.max(3, ...met().filter((x) => x <= current().to));
    const steps = el("div", "stairs");
    steps.style.setProperty("--n", String(top));
    for (let k = 1; k <= top; k++) {
      const s = el("div", "stair");
      s.style.setProperty("--k", String(k));
      s.append(el("b", "", ""));
      steps.append(s);
    }
    const hero = el("img", "pic stairs-hero");
    hero.src = heroPic("happy");
    hero.alt = "";
    steps.append(hero);
    // the digits lie mixed up: the order has to come from her own head
    const pool = el("div", "stair-keys");
    shuffle(Array.from({ length: top }, (_, i) => i + 1)).forEach((k) => {
      const b = el("button", "num-key");
      b.dataset.n = String(k);
      b.dataset.say = voice.num(k);
      b.append(el("span", "num-digit", String(k)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.answer(k);
      });
      pool.append(b);
    });
    this.wrap.replaceChildren(steps, pool);
    this.n = 1;
    this.aim = () => pool.querySelector(`[data-n="${this.n}"]`);
  }

  private async climb() {
    const k = this.n;
    const top = this.wrap.querySelectorAll(".stair").length;
    const s = this.wrap.querySelectorAll<HTMLElement>(".stair")[k - 1];
    s.classList.add("on");
    s.querySelector("b")!.textContent = String(k);
    const b = this.aim()!;
    b.classList.remove("glow");
    b.classList.add("gone");
    const hero = this.wrap.querySelector<HTMLElement>(".stairs-hero")!;
    hero.style.setProperty("--k", String(k));
    this.waits = 0;
    if (k < top) {
      this.n++;
      this.wrap.dataset.want = String(this.n);
      this.arm();
      return void say(this.ctx.lang, [voice.num(k)]);
    }
    // the top: all the numbers once more, from one to the end
    this.busy = true;
    clearTimeout(this.idle);
    hideHand();
    stopVoice();
    await say(this.ctx.lang, [voice.num(k)]);
    for (const [i, x] of [...this.wrap.querySelectorAll(".stair")].entries()) {
      x.classList.add("say");
      await say(this.ctx.lang, [voice.num(i + 1)]);
      if (!this.alive) return;
      x.classList.remove("say");
    }
    await this.solved(hero, 0, this.misses <= 2, el("span", "tok con", `1–${top}`));
  }

  // ------------------------------------------------------------------ help and answers

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => void this.help(), this.waits ? 7000 : 10000);
  }
  /** She is thinking, or lost: first the hand counts with her, then the answer glows. */
  private async help() {
    if (!this.alive || this.busy || this.helping) return;
    clearTimeout(this.idle);
    this.waits++;
    if (this.waits === 1 && this.kind === "many") {
      this.helping = true;
      this.things().forEach((t) => t.classList.remove("met"));
      this.counted = 0;
      for (const [i, t] of this.things().entries()) {
        if (this.busy || !this.alive || t.classList.contains("met")) break;
        void showHand([t]);
        if (!(await this.wait(520)) || this.busy) break;
        t.classList.add("met");
        this.counted = i + 1;
        await say(this.ctx.lang, [voice.num(i + 1)]);
      }
      hideHand();
      this.helping = false;
    } else if (this.waits === 1 && this.kind === "ladder" && this.n > 1) {
      // what has been counted already, up to the step where she stands
      await say(this.ctx.lang, Array.from({ length: this.n - 1 }, (_, i) => voice.num(i + 1)));
    } else if (this.waits === 1) void say(this.ctx.lang, [voice.num(this.n)]);
    else this.aim()?.classList.add("glow");
    if (this.alive && !this.busy) this.arm();
  }

  private answer(n: number) {
    if (this.busy) return;
    if (n === this.n) return void (this.kind === "ladder" ? this.climb() : this.good());
    // a step she has already passed is not a mistake
    if (this.kind === "ladder" && n < this.n) return;
    // nothing happens; it is only remembered that this number needs more meetings
    this.misses++;
    // pressing one after another is guessing: the things are counted together
    if (this.misses % 3 === 0) {
      this.waits = this.kind === "many" ? 0 : 1;
      void this.help();
    }
  }

  private async good() {
    this.busy = true;
    clearTimeout(this.idle);
    hideHand();
    stopVoice();
    const { fresh } = current();
    this.row.clear();
    this.row.quiet = true;
    const k = this.aim()!;
    k.classList.add("right");
    if (this.kind === "gap") this.wrap.querySelector(".hole")!.textContent = String(this.n);
    this.ctx.mascot("happy");
    await say(this.ctx.lang, [voice.num(this.n)]);
    if (this.kind === "find") k.querySelectorAll(".thing").forEach((t) => t.classList.add("met"));
    if (this.kind === "many") {
      this.things().forEach((t) => t.classList.remove("met"));
      if (!(await this.wait(120))) return;
      // while the number is new, it is counted aloud each time; later a quick look is enough
      if (!(await this.count(!!fresh && this.n === fresh))) return;
    }
    // one press beside it is not a mistake: on a tablet that is how a digit is heard
    await this.solved(k, this.n, this.misses <= 1, el("span", "tok con", String(this.n)));
  }

  private async solved(at: Element, n: number, right: boolean, token: Element) {
    sfx.chime();
    const [x, y] = center(at);
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    answered(n, right);
    if (this.misses) this.ctx.miss();
    if (!(await this.wait(550))) return;
    await this.ctx.reward(x, y, token);
    if (this.alive) void this.next();
  }

  key(hit: KeyHit) {
    const d = numberKey(hit.code);
    if (!d || this.busy) return;
    void say(this.ctx.lang, [voice.num(d)]);
    this.answer(d);
  }
}
