/** "Find the letter" / "Find the number": the voice asks, the on-screen keyboard shows where. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, disp, pick, countItems, center, somePraise, pickLearning } from "./common";
import { type Unit, pack, voice, digitForCode } from "../content";
import { normalizeCode } from "../keyboard";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save, findKey } from "../store";

interface Target {
  id: string;
  label: string;
  keys: string[];
  prompt: string;
  after: string[];
  unit?: Unit;
  digit?: number;
  byPicture?: boolean;
}

export class FindGame extends BaseGame {
  kbdMode: "letters" | "digits";
  private target: Target | null = null;
  private step = 0;
  private busy = false;
  private misses = 0;
  private bubble!: HTMLElement;
  private reveal!: HTMLElement;
  private idleTimer = 0;
  private last?: Target;

  constructor(private kind: "letters" | "digits") {
    super();
    this.kbdMode = kind;
  }

  private all(): Target[] {
    const { lang } = this.ctx;
    if (this.kind === "digits") {
      return [1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((n) => ({
        id: `#${n}`,
        label: String(n),
        keys: [`Digit${n}`],
        prompt: voice.findDigit(n),
        after: [voice.digit(n)],
        digit: n,
      }));
    }
    const P = pack(lang);
    return P.order.map((id) => {
      const u = P.units.find((x) => x.id === id)!;
      return { id: u.id, label: u.label, keys: u.keys, prompt: voice.find(u), after: [voice.letterWord(u)], unit: u };
    });
  }

  private score = (t: Target) => progress.finds[findKey(this.ctx.lang, t.id)] ?? 0;

  /** Unlock letters gradually: start with 4, add one when every open letter was found twice. */
  private pool(): Target[] {
    const all = this.all();
    const lvlKey = `find:${this.ctx.lang}:${this.kind}`;
    let n = Math.max(this.kind === "digits" ? 3 : 4, progress.levels[lvlKey] ?? 0);
    while (n < all.length && all.slice(0, n).every((t) => this.score(t) >= 2)) n++;
    progress.levels[lvlKey] = n;
    return all.slice(0, n);
  }

  protected begin() {
    const wrap = el("div", "find-wrap");
    this.bubble = el("div", "find-bubble");
    this.reveal = el("div", "find-reveal");
    wrap.append(this.bubble, this.reveal);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 300);
  }

  private next() {
    this.busy = false;
    this.misses = 0;
    this.step = 0;
    const pool = this.pool();
    let t = pickLearning(pool, this.score, this.last);
    // once a few letters are known, sometimes start from the picture: hear the word, find its first letter
    const u = t.unit;
    if (u?.emoji && u.word && u.word.toUpperCase().startsWith(u.label.toUpperCase()) && pool.length >= 6 && this.score(t) >= 2 && Math.random() < 0.4)
      t = { ...t, prompt: voice.firstLetter(u), byPicture: true };
    this.target = this.last = t;
    this.reveal.replaceChildren();
    this.bubble.className = "find-bubble appear";
    this.bubble.replaceChildren();
    if (t.byPicture && t.unit?.emoji) {
      this.bubble.classList.add("by-picture");
      this.bubble.append(picture(t.unit.emoji, "pic bubble-pic"), el("span", "part hidden-letter", disp(t.label)));
    } else if (t.keys.length > 1) {
      // Uzbek digraph: show each key's letter so the child sees the two presses
      for (const ch of t.label) this.bubble.append(el("span", "part", ch));
    } else this.bubble.append(el("span", "part", disp(t.label)));
    this.bubble.style.setProperty("--hue", String(Math.floor(Math.random() * 360)));
    this.ctx.kbd?.clearDone();
    if (t.byPicture) this.ctx.kbd?.target(null);
    else this.hint(this.score(t) < 3);
    say(this.ctx.lang, [t.prompt]);
    this.armIdle();
  }

  private hint(strong: boolean) {
    if (!this.target) return;
    this.ctx.kbd?.target(this.target.keys[this.step], strong);
  }

  private armIdle() {
    clearTimeout(this.idleTimer);
    this.idleTimer = window.setTimeout(() => {
      if (!this.alive || this.busy || !this.target) return;
      this.hint(true);
      say(this.ctx.lang, [this.target.prompt]);
      this.armIdle();
    }, 9000);
  }

  stop() {
    clearTimeout(this.idleTimer);
    super.stop();
  }

  key(hit: KeyHit) {
    const t = this.target;
    const kbd = this.ctx.kbd;
    if (!t || this.busy) {
      kbd?.press(hit.code, "soft");
      return;
    }
    this.armIdle();
    const code = normalizeCode(hit.code);
    // numbers on the numeric keypad count too
    const want = t.keys[this.step];
    const ok = code === want || (this.kind === "digits" && digitForCode(hit.code) === t.digit);
    if (ok) {
      kbd?.press(want, "good");
      kbd?.markDone(want, true);
      const parts = this.bubble.querySelectorAll(".part");
      parts[Math.min(this.step, parts.length - 1)]?.classList.add("lit");
      this.step++;
      if (this.step < t.keys.length) {
        sfx.note(this.step + 3);
        this.hint(true);
        return;
      }
      return void this.success(t);
    }
    // Ignore the ʻ key in Uzbek (it is optional for Oʻ / Gʻ) and lone modifier keys.
    if (/^(Quote|Backquote|Shift|Control|Alt|Meta|CapsLock|Tab|Fn)/.test(hit.code)) return;
    this.miss(hit.code);
  }

  private miss(code: string) {
    this.misses++;
    this.ctx.kbd?.press(code, "soft");
    sfx.boop();
    this.ctx.miss();
    this.bubble.classList.remove("wiggle");
    void this.bubble.offsetWidth;
    this.bubble.classList.add("wiggle");
    this.ctx.mascot("oops");
    this.hint(true);
    if (this.misses % 3 === 2 && this.target) say(this.ctx.lang, [this.target.prompt]);
  }

  private async success(t: Target) {
    this.busy = true;
    clearTimeout(this.idleTimer);
    stopVoice();
    const { lang } = this.ctx;
    const k = findKey(lang, t.id);
    progress.finds[k] = (progress.finds[k] ?? 0) + 1;
    save();
    this.ctx.kbd?.target(null);
    sfx.chime();
    const [x, y] = center(this.bubble);
    this.bubble.className = "find-bubble burst";
    fx.stars(x, y, 22);
    this.ctx.mascot("happy");
    // reveal the picture (letters) or the counted objects (digits)
    if (t.byPicture) {
      const L = el("div", "big-letter", disp(t.label));
      L.style.setProperty("--hue", String(Math.floor(Math.random() * 360)));
      this.reveal.append(L);
    } else if (t.unit?.emoji) {
      const p = picture(t.unit.emoji, "pic reveal-pic pop-in");
      this.reveal.append(p);
      if (t.unit.word) this.reveal.append(el("div", "word-caption", t.unit.word));
    } else if (t.digit !== undefined) {
      const grid = el("div", "count-grid");
      const item = pick(countItems);
      for (let i = 0; i < t.digit; i++) {
        const p = picture(item, "pic count-pic pop-in");
        p.style.animationDelay = `${i * 80}ms`;
        grid.append(p);
      }
      if (t.digit === 0) grid.append(el("div", "zero-bubble"));
      this.reveal.append(grid);
    }
    const rewarded = this.ctx.reward(x, y);
    await say(lang, [...t.after, ...somePraise(lang, 0.25)], { gap: 60 });
    if (!this.alive) return;
    await rewarded;
    if (!this.alive) return;
    this.later(() => this.next(), 200);
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight * 0.35);
    if (this.target && !this.busy) this.hint(true);
  }
}
