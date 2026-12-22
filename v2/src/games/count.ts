/**
 * "How many are here?" Things on a card, the nine digits below. The lessons are in course.ts.
 * Touching the things counts them aloud: one, two, three. A wrong digit does nothing; the right one is named and the things are counted once more.
 * A new number is shown first. If she waits, the hand counts with her, and only then the digit begins to glow.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, shuffle } from "./common";
import { digitForCode, voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { answered, current, nextNumber } from "../course";
import { hideHand, showHand } from "../hand";
import { NumRow } from "./numrow";
import * as fx from "../fx";
import { progress } from "../store";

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
  private card!: HTMLElement;
  private row!: NumRow;
  private n = 0;
  private counted = 0;
  private misses = 0;
  private busy = true;
  private idle = 0;
  private waits = 0;
  private lastThing = "";
  private shownNew = 0;
  private helping = false;
  private asked = false;

  protected begin() {
    const wrap = el("div", "many-wrap");
    this.card = el("div", "paper many-card");
    this.row = new NumRow((n) => this.answer(n));
    wrap.append(this.card, this.row.el);
    this.ctx.stage.append(wrap);
    this.later(() => void this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private things() {
    return [...this.card.querySelectorAll<HTMLElement>(".thing")];
  }

  private async next() {
    const { fresh } = current();
    this.n = nextNumber(this.n);
    this.busy = true;
    this.counted = this.misses = this.waits = 0;
    this.row.clear();
    // the dots under the digits help while a number is new
    this.row.el.classList.toggle("with-dots", !!fresh);
    this.card.classList.remove("right");
    const cp = (this.lastThing = shuffle(THINGS.filter((x) => x !== this.lastThing))[0]);
    const how: How = fresh ? (this.n <= 6 ? "dice" : "rows") : shuffle<How>(["dice", "rows", "loose"])[0];
    this.card.replaceChildren(group(this.n, cp, how));
    this.things().forEach((t) => t.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.touch(t);
    }));
    if (fresh && this.n === fresh && this.shownNew !== fresh && progress.course.at === 0) {
      this.shownNew = fresh;
      if (!(await this.show())) return;
    }
    this.busy = false;
    // the question is the same every time: asked once is enough
    if (!this.asked) void say(this.ctx.lang, [voice.game("countHow")]);
    this.asked = true;
    this.arm();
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
        if (!(await this.wait(150))) return false;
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

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => void this.help(), this.waits ? 7000 : 10000);
  }
  /** She is thinking, or lost: first the hand counts with her, then the digit glows. */
  private async help() {
    if (!this.alive || this.busy || this.helping) return;
    clearTimeout(this.idle);
    this.waits++;
    if (this.waits === 1) {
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
    } else this.row.key(this.n).classList.add("glow");
    if (this.alive && !this.busy) this.arm();
  }

  private answer(n: number) {
    if (this.busy) return;
    if (n === this.n) return void this.good();
    // nothing happens; it is only remembered that this number needs more meetings
    this.misses++;
    // pressing one after another is guessing: the things are counted together
    if (this.misses % 3 === 0) {
      this.waits = 0;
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
    const k = this.row.key(this.n);
    k.classList.add("right");
    this.ctx.mascot("happy");
    await say(this.ctx.lang, [voice.num(this.n)]);
    this.things().forEach((t) => t.classList.remove("met"));
    if (!(await this.wait(120))) return;
    // while the number is new, it is counted aloud each time; later a quick look is enough
    if (!(await this.count(!!fresh && this.n === fresh))) return;
    sfx.chime();
    const [x, y] = center(k);
    fx.leaves(x, y);
    // one press beside it is not a mistake: on a tablet that is how a digit is heard
    answered(this.n, this.misses <= 1);
    if (this.misses) this.ctx.miss();
    if (!(await this.wait(650))) return;
    this.row.quiet = false;
    await this.ctx.reward(x, y, el("span", "tok con", String(this.n)));
    if (this.alive) void this.next();
  }

  key(hit: KeyHit) {
    const d = digitForCode(hit.code);
    if (!d || this.busy) return;
    void say(this.ctx.lang, [voice.num(d)]);
    this.answer(d);
  }
}
