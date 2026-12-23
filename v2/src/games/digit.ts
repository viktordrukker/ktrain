/**
 * "Numbers": the shape and the name of each digit. On the way it comes after counting to ten.
 *  draw – trace it, stroke by stroke; it says its name      hear – its name is said: which one is it?
 * As in counting, a wrong digit does nothing.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, pick } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { knows, numKey } from "../course";
import { Tracer } from "../tracer";
import { NumRow, numberKey } from "./numrow";
import { group } from "./count";
import * as fx from "../fx";
import { progress, save } from "../store";
import { level, levelUp, review } from "../learn";

export class DigitGame extends BaseGame {
  kbdMode = null;
  private wrap!: HTMLElement;
  private tracer = new Tracer();
  private row!: NumRow;
  private busy = true;
  private misses = 0;
  private turn = 0;
  private n = 0;
  private kind: "draw" | "hear" = "draw";
  private idle = 0;
  private waits = 0;

  protected begin() {
    this.wrap = el("div", "digit-wrap");
    this.row = new NumRow((n) => this.answer(n));
    this.ctx.stage.append(this.wrap);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    this.tracer.stop();
    super.stop();
  }

  private get level() {
    return level(`digit:${this.ctx.lang}`);
  }
  /** Ten levels, one for each digit: it is drawn, found, drawn again. Then five levels where all of them take turns. */
  private choose(): number {
    const own = this.level < 10 ? this.level + 1 : 0;
    if (own && this.turn % 5 !== 2) return own;
    const all = Array.from({ length: own || 10 }, (_, i) => i + 1).filter((n) => n !== this.n || own === 1);
    const weak = all.filter((n) => !knows(n));
    return pick(weak.length && Math.random() < 0.6 ? weak : all);
  }

  private next() {
    this.kind = (["draw", "hear", "draw", "hear", "draw"] as const)[this.turn % 5];
    // what has just been drawn is asked for next
    if (this.kind === "draw" || !this.n) this.n = this.choose();
    this.turn++;
    this.misses = this.waits = 0;
    this.busy = false;
    this.wrap.dataset.want = String(this.n);
    this.wrap.className = `digit-wrap d-${this.kind}`;
    if (this.kind === "draw") {
      this.tracer.start(String(this.n), "con", () => void this.good(this.tracer.card));
      const side = el("div", "paper digit-group");
      side.append(group(this.n, pick(["1f34e", "1f353", "2b50", "1f98b", "1f350"]), this.n <= 6 ? "dice" : "rows"));
      this.wrap.replaceChildren(this.tracer.card, side);
    } else {
      this.row.clear();
      const ear = el("button", "paper ear-btn");
      ear.innerHTML = '<svg viewBox="0 0 100 100"><path d="M18 38 H36 L58 18 V82 L36 62 H18 Z" fill="#3b6b88"/><path d="M70 34 Q82 50 70 66 M80 22 Q100 50 80 78" fill="none" stroke="#3b6b88" stroke-width="8" stroke-linecap="round"/></svg>';
      ear.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        void say(this.ctx.lang, [voice.num(this.n)]);
      });
      this.wrap.replaceChildren(ear, this.row.el);
    }
    void say(this.ctx.lang, [...(this.turn < 3 ? [voice.game(this.kind === "draw" ? "digitMeet" : "digitHear")] : []), voice.num(this.n)]);
    this.arm();
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      this.waits++;
      void say(this.ctx.lang, [voice.num(this.n)]);
      if (this.kind === "draw") this.tracer.show();
      else if (this.waits > 1) this.row.key(this.n).classList.add("glow");
      this.arm();
    }, 9000);
  }

  hint() {
    if (this.busy) return;
    if (this.kind === "draw") this.tracer.show();
    else this.row.key(this.n).classList.add("glow");
  }

  private answer(n: number) {
    if (this.busy || this.kind !== "hear") return;
    if (n === this.n) return void this.good(this.row.key(n));
    this.misses++;
    this.ctx.miss();
  }

  private async good(at: HTMLElement) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    this.row.clear();
    at.classList.add("right");
    this.ctx.mascot("happy");
    const [x, y] = center(at);
    fx.leaves(x, y);
    await say(this.ctx.lang, [voice.num(this.n)]);
    sfx.chime();
    progress.seen[`digit:${this.n}`] = (progress.seen[`digit:${this.n}`] ?? 0) + 1;
    levelUp("digit", this.ctx.lang, this.misses <= 1);
    if (this.kind === "hear") review(numKey(this.n), this.misses <= 1);
    save();
    if (!(await this.wait(700))) return;
    await this.ctx.reward(x, y, el("span", "tok con", String(this.n)));
    if (this.alive) this.next();
  }

  key(hit: KeyHit) {
    const d = numberKey(hit.code);
    if (!d || this.busy || this.kind !== "hear") return;
    this.answer(d);
  }
}
