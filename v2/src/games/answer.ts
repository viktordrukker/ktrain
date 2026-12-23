/**
 * What arithmetic, money and the clock share: a written task with a place for the answer, things to touch below it,
 * typed digits; a wrong answer only leaves the box empty again. If she waits, a picture shows how to work it out.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, somePraise } from "./common";
import { digitForCode, voice } from "../content";
import { nameIt, say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { type GameId, progress, save } from "../store";
import { level, levelUp } from "../learn";

export const int = (a: number, b: number) => a + Math.floor(Math.random() * (b - a + 1));

/** Clips that say a number: 34 = "thirty" + "four". */
export const sayNum = (n: number): string[] => (n <= 20 || n % 10 === 0 ? [voice.num(n)] : [voice.num(n - (n % 10)), voice.num(n % 10)]);

/** Sticks of ten and single cubes. */
export function blocks(t: number, o: number, tap?: (ten: boolean) => void) {
  const d = el("div", "blocks");
  for (let i = 0; i < t; i++) {
    const s = el("button", "stick");
    for (let k = 0; k < 10; k++) s.append(el("i"));
    if (tap) s.addEventListener("pointerdown", (e) => (e.preventDefault(), tap(true)));
    d.append(s);
  }
  const ones = el("div", "ones");
  for (let i = 0; i < o; i++) {
    const c = el("button", "cube");
    if (tap) c.addEventListener("pointerdown", (e) => (e.preventDefault(), tap(false)));
    ones.append(c);
  }
  d.append(ones);
  return d;
}

export abstract class AnswerGame extends BaseGame {
  kbdMode = "digits" as const;
  protected abstract game: GameId;
  protected eq!: HTMLElement;
  protected play!: HTMLElement;
  protected answer = 0;
  protected typed = "";
  protected busy = true;
  protected misses = 0;
  protected after: string[] = [];
  protected prompt: string[] = [];
  private idle = 0;
  private waits = 0;
  protected help: () => void = () => {};
  /** keys a task handles itself; true = taken */
  protected own: (code: string, digit: number | null) => boolean = () => false;
  protected onTyped: (n: number) => void = () => {};
  protected onWrong: () => void = () => {};
  /** called when a task is solved, before the level is counted */
  protected done: () => void = () => {};
  /** what goes to the row on top; by default the solved sum */
  protected token: (() => Element) | null = null;

  /** Build one task: fill eq and play, set answer, prompt, after, help. */
  protected abstract make(): void;

  /** how many digits to wait for, and what to show in the box when solved */
  protected digits() {
    return String(this.answer).length;
  }
  protected shown() {
    return String(this.answer);
  }

  protected get level() {
    return level(`${this.game}:${this.ctx.lang}`);
  }

  protected begin() {
    const wrap = el("div", "math");
    this.eq = el("div", "paper eq");
    this.play = el("div", "math-play");
    wrap.append(this.eq, this.play);
    // tap the sum to see it as dots or sticks; an answer after help does not count as solved alone
    this.eq.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (this.busy) return;
      this.misses = Math.max(1, this.misses);
      sfx.pop();
      this.help();
    });
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 200);
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private next() {
    this.typed = "";
    this.misses = this.waits = 0;
    this.help = this.onWrong = () => {};
    this.own = () => false;
    this.onTyped = () => {};
    this.after = [];
    this.token = null;
    this.done = () => {};
    this.play.replaceChildren();
    this.play.className = "math-play";
    this.eq.className = "paper eq";
    this.eq.replaceChildren();
    this.make();
    this.busy = false;
    say(this.ctx.lang, this.prompt, { gap: 60 });
    this.arm();
  }

  protected arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      if (this.waits++) {
        // an answer after help does not count as solved alone
        this.misses = Math.max(1, this.misses);
        this.help();
      }
      say(this.ctx.lang, this.prompt, { gap: 60 });
      this.arm();
    }, 13000);
  }

  /** The written sum. "?" is the place for the answer. */
  protected write(...parts: (string | number)[]) {
    this.eq.replaceChildren(...parts.map((p) => {
      if (p === "?") return el("span", "box now", "");
      const e = el("span", typeof p === "number" ? "num-t" : "sign-t", String(p));
      if (typeof p === "number" && p >= 0 && p <= 100) e.dataset.say = sayNum(p).join(" ");
      return e;
    }));
  }
  protected setBox(s: string) {
    const b = this.eq.querySelector(".box");
    if (b) b.textContent = s;
  }
  protected button(label: string, cls: string, fn: () => void) {
    const b = el("button", `paper m-btn ${cls}`, label);
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (!this.busy) fn();
    });
    return b;
  }

  // ------------------------------------------------------------------ answers

  key(hit: KeyHit) {
    if (this.busy) return;
    const d = digitForCode(hit.code);
    if (d !== null) void nameIt(this.ctx.lang, [voice.num(d)]);
    this.arm();
    if (this.own(hit.code, d)) return;
    if (/Backspace|Delete/.test(hit.code)) {
      this.typed = this.typed.slice(0, -1);
      return this.setBox(this.typed);
    }
    if (d === null) return;
    this.ctx.kbd?.press(hit.code, "good");
    sfx.pop();
    this.typed += String(d);
    this.setBox(this.typed);
    this.onTyped(Number(this.typed));
    if (this.typed.length >= this.digits()) {
      const n = Number(this.typed);
      this.busy = true;
      // a moment to look at what was typed
      this.later(() => {
        this.busy = false;
        this.typed = "";
        this.check(n);
      }, 350);
    }
  }

  protected check(n: number) {
    if (n === this.answer) void this.solved();
    else this.wrong();
  }

  hint() {
    if (this.busy) return;
    this.misses = Math.max(1, this.misses);
    this.help();
  }

  /** Nothing happens: the box is empty again. After three tries in a row the picture comes by itself. */
  protected wrong() {
    this.misses++;
    this.ctx.miss();
    this.setBox("");
    this.onWrong();
  }

  protected async solved(at: Element = this.eq) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    this.setBox(this.shown());
    this.eq.classList.add("right");
    at.classList.add("right");
    sfx.chime();
    const [x, y] = center(at.classList.contains("hide") ? this.play : at);
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    this.done();
    levelUp(this.game, this.ctx.lang, this.misses === 0);
    save();
    await say(this.ctx.lang, [...this.after, ...somePraise(this.ctx.lang, 0.25)], { gap: 40 });
    if (!(await this.wait(400))) return;
    await this.ctx.reward(x, y, this.token?.() ?? this.sumToken());
    if (this.alive) this.next();
  }

  /** "3 + 4 = 7", or only the answer where the task was a picture. */
  private sumToken() {
    const t = el("span", "tok");
    const parts = this.eq.matches(".hide, .text, .seq") ? [] : [...this.eq.children].map((c) => c.textContent ?? "");
    const at = [...this.eq.children].findIndex((c) => c.classList.contains("box"));
    if (parts.length && at === parts.length - 1) t.append(el("span", "tok-more", parts.slice(0, -1).join("")), el("b", "", parts[at]));
    else t.append(el("b", "", parts.length && parts.length < 4 ? parts.join("") : this.shown()));
    return t;
  }
}
