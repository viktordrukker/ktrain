/**
 * "Numbers": the shapes of the digits and what they mean, one after another from 1.
 *  meet – the digit beside so many things; trace it        pick – a group: which digit writes it?
 *  find – a digit: which group is it?                       key  – find it on the keyboard
 *  hole – 1 2 _ 4: which one is missing?                    flip – which one is written the right way round?
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, pick, shuffle, somePraise } from "./common";
import { digitForCode, voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { firstTimes, showHand } from "../hand";
import { Tracer } from "../tracer";
import * as fx from "../fx";
import { progress, save } from "../store";
import { levelUp, pickNext, review } from "../learn";
import { group } from "./count";

const ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0];
/** Digits that are easily taken for each other. */
const LIKE: Record<number, number[]> = { 0: [6, 8], 1: [7, 4], 2: [5, 7], 3: [8, 5], 4: [9, 1], 5: [2, 3], 6: [9, 8], 7: [1, 4], 8: [3, 6], 9: [6, 4] };
const THINGS = ["1f34e", "1f353", "2b50", "1f422", "1f350", "1f98b"];
type Kind = "meet" | "pick" | "find" | "key" | "hole" | "flip";

export class DigitGame extends BaseGame {
  kbdMode = "digits" as const;
  private wrap!: HTMLElement;
  private tracer = new Tracer();
  private busy = true;
  private misses = 0;
  private n = Math.floor(Math.random() * 5);
  private d = 1;
  private last = -1;
  private met = false;
  private kind: Kind = "meet";
  private prompt: string[] = [];
  private idle = 0;
  private hint: () => void = () => {};
  private cards: HTMLElement[] = [];

  private get level() {
    return progress.levels[`digit:${this.ctx.lang}`] ?? 0;
  }
  private seen = (d: number) => progress.seen[`digit:${d}`] ?? 0;

  protected begin() {
    this.wrap = el("div", "digit-wrap");
    this.ctx.stage.append(this.wrap);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    this.tracer.stop();
    super.stop();
  }

  private next() {
    const lv = this.level;
    const open = ORDER.slice(0, Math.min(10, 3 + Math.floor(lv / 2)));
    const known = open.filter((d) => this.seen(d));
    // a new digit is met first, then comes a question about those she has met; so it never is ten times the same
    const fresh = this.met && known.length > 1 ? undefined : open.find((d) => !this.seen(d));
    this.met = fresh !== undefined;
    const d = fresh ?? pickNext(known.length ? known : open, (x) => `digit:${x}`, this.seen, this.last);
    const plan: Kind[] = lv < 6 ? ["pick", "find", "key", "meet"] : ["pick", "key", "hole", "find", "flip"];
    let k: Kind = fresh !== undefined ? "meet" : plan[this.n++ % plan.length];
    if (k === "flip" && [0, 8, 1].includes(d)) k = "pick";
    if (k === "find" && d === 0) k = "key";
    this.d = this.last = d;
    this.kind = k;
    this.misses = 0;
    this.cards = [];
    this.wrap.className = `digit-wrap d-${k}`;
    this.wrap.replaceChildren();
    this.ctx.kbd?.target(null);
    this.ctx.kbd?.el.classList.toggle("off", k !== "key" && k !== "pick" && k !== "hole");
    this.busy = false;
    const cp = pick(THINGS);
    const things = () => {
      const c = el("div", "paper digit-group");
      if (d) c.append(group(d, cp, "rows"));
      return c;
    };
    const big = () => el("div", "paper digit-big", String(d));
    if (k === "meet") {
      this.wrap.append(this.tracer.card, things());
      this.tracer.start(String(d), "con", () => void this.good(this.tracer.card));
      this.prompt = [voice.game("digitMeet"), voice.num(d)];
      this.hint = () => this.tracer.show();
    } else if (k === "find") {
      const near = shuffle([d - 1, d + 1, d + 2, d - 2].filter((q) => q > 0 && q < 10)).slice(0, 2);
      this.wrap.append(big(), this.options([d, ...near].map((q) => ({ node: group(q, cp, "rows"), ok: q === d })), "groups"));
      this.prompt = [voice.game("digitFind")];
      this.hint = () => void showHand([this.wrap.firstElementChild, this.wrap.lastElementChild]);
    } else if (k === "key") {
      this.wrap.append(big(), things());
      this.prompt = [voice.game("digitKey"), voice.num(d)];
      this.hint = () => this.ctx.kbd?.target(`Digit${d}`, true);
    } else if (k === "flip") {
      const wrong = el("span", "flipped", String(d));
      this.wrap.append(things(), this.options([{ node: el("span", "", String(d)), ok: true }, { node: wrong, ok: false }], "digits"));
      this.prompt = [voice.game("digitFlip")];
      this.hint = () => void showHand(this.cards);
    } else {
      const wrong = shuffle([...new Set([...LIKE[d], ...open.filter((x) => x !== d)])]).slice(0, 2);
      let top: HTMLElement;
      if (k === "pick") top = things();
      else {
        // four neighbours with a gap
        const from = Math.max(0, Math.min(6, d - (d ? 1 + Math.floor(Math.random() * 2) : 0)));
        top = el("div", "paper digit-line");
        for (let i = from; i < from + 4; i++) top.append(el("span", i === d ? "box now" : "", i === d ? "" : String(i)));
      }
      this.wrap.append(top, this.options([d, ...wrong].map((q) => ({ node: el("span", "", String(q)), ok: q === d })), "digits"));
      this.prompt = [voice.game(k === "pick" ? "digitPick" : "digitHole")];
      this.hint = () => void showHand([top, this.wrap.lastElementChild]);
    }
    say(this.ctx.lang, this.prompt);
    this.arm();
    if (k !== "meet" && firstTimes(`digit:${k}`)) this.later(() => this.hint(), 700);
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      say(this.ctx.lang, this.prompt);
      this.hint();
      this.arm();
    }, 12000);
  }

  private options(list: { node: HTMLElement; ok: boolean }[], cls: string) {
    const row = el("div", `digit-row ${cls}`);
    this.cards = shuffle(list).map(({ node, ok }) => {
      const b = el("button", "paper digit-card");
      if (ok) b.dataset.ok = "1";
      b.append(node);
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        if (this.busy || b.classList.contains("used")) return;
        if (ok) return void this.good(b);
        b.classList.add("used");
        this.miss();
      });
      row.append(b);
      return b;
    });
    return row;
  }

  private miss() {
    this.misses++;
    this.ctx.miss();
    this.ctx.mascot("think");
    sfx.boop();
    this.arm();
    if (this.misses >= 2) {
      this.wrap.querySelector('[data-ok="1"]')?.classList.add("glow");
      if (this.kind === "key") this.ctx.kbd?.target(`Digit${this.d}`, true);
    }
  }

  private async good(b: HTMLElement) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    b.classList.add("right");
    const gap = this.wrap.querySelector(".digit-line .box");
    if (gap) gap.textContent = String(this.d);
    this.ctx.kbd?.target(null);
    this.ctx.mascot("happy");
    // the digit and the things together: count them once
    const all = [...(b.querySelector(".group") ?? this.wrap.querySelector(".digit-group .group") ?? el("i")).querySelectorAll(".thing")];
    for (const [i, t] of all.entries()) {
      t.classList.add("met");
      sfx.note(i);
      if (!(await this.wait(210))) return;
    }
    sfx.chime();
    const [x, y] = center(b);
    fx.leaves(x, y);
    const right = this.misses === 0;
    progress.seen[`digit:${this.d}`] = this.seen(this.d) + 1;
    review(`digit:${this.d}`, right);
    levelUp("digit", this.ctx.lang, right);
    save();
    await say(this.ctx.lang, [voice.num(this.d), ...somePraise(this.ctx.lang, 0.25)]);
    if (!(await this.wait(600))) return;
    await this.ctx.reward(x, y, el("span", "tok con", String(this.d)));
    if (this.alive) this.next();
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    const d = digitForCode(hit.code);
    if (this.kind === "find" || this.kind === "flip") {
      if (d) this.cards[d - 1]?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
      return;
    }
    if (d === null) return;
    if (this.kind === "meet") return; // here the finger writes
    this.ctx.kbd?.press(hit.code, d === this.d ? "good" : "soft");
    if (d === this.d) void this.good(this.wrap.querySelector<HTMLElement>('[data-ok="1"]') ?? (this.wrap.firstElementChild as HTMLElement));
    else this.miss();
  }
}
