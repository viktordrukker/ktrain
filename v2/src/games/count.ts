/** "Let's count": objects appear, the child presses (or taps) the right number.
 *  Pedagogy: 1-3 first (subitizing), then up to 5, then to 9. A miss → we count together aloud. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, pick, center, somePraise } from "./common";
import { content, voice, digitForCode } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class CountGame extends BaseGame {
  kbdMode = "digits" as const;
  private n = 0;
  private busy = false;
  private grid!: HTMLElement;
  private misses = 0;
  private last = 0;

  private get levelKey() {
    return `count:${this.ctx.lang}`;
  }

  protected begin() {
    const wrap = el("div", "count-wrap");
    this.grid = el("div", "count-grid count-big");
    wrap.append(this.grid);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 300);
  }

  private next() {
    const lvl = progress.levels[this.levelKey] ?? 0;
    if (lvl >= 22 && Math.random() < 0.5) return lvl >= 30 && Math.random() < 0.5 ? this.left() : this.sum(lvl);
    const max = lvl < 6 ? 3 : lvl < 16 ? 5 : 9;
    let n = 1 + Math.floor(Math.random() * max);
    if (n === this.last) n = (n % max) + 1;
    this.n = this.last = n;
    this.busy = false;
    this.misses = 0;
    const item = pick(content.vocab).emoji;
    this.grid.replaceChildren();
    this.grid.classList.remove("sum");
    this.grid.dataset.n = String(n);
    for (let i = 0; i < n; i++) {
      const p = picture(item, "pic count-pic pop-in");
      p.style.animationDelay = `${i * 120}ms`;
      this.grid.append(p);
    }
    this.ctx.kbd?.target(null);
    say(this.ctx.lang, [voice.game("howMany")]);
  }

  /** "5 - 2": some have gone (only their outlines stay), how many are left? */
  private left() {
    const all = 3 + Math.floor(Math.random() * 4);
    const gone = 1 + Math.floor(Math.random() * Math.min(3, all - 1));
    this.n = this.last = all - gone;
    this.busy = false;
    this.misses = 0;
    const item = pick(content.vocab.filter((v) => v.cat === "animals")).emoji;
    this.grid.replaceChildren();
    this.grid.classList.remove("sum");
    this.grid.dataset.n = String(all);
    for (let i = 0; i < all; i++) {
      const away = i >= all - gone;
      const p = picture(item, away ? "pic count-pic gone-pic" : "pic count-pic");
      this.grid.append(p);
    }
    this.ctx.kbd?.target(null);
    say(this.ctx.lang, [voice.game("left")]);
  }

  /** "2 + 3": two groups of the same thing, how many altogether? (sum up to 9) */
  private sum(lvl: number) {
    const top = lvl < 32 ? 6 : 9;
    let a = 1 + Math.floor(Math.random() * (top - 1));
    let b = 1 + Math.floor(Math.random() * Math.min(4, top - a));
    if (a + b === this.last) [a, b] = [b, a];
    this.n = this.last = a + b;
    this.busy = false;
    this.misses = 0;
    const item = pick(content.vocab).emoji;
    this.grid.replaceChildren();
    this.grid.classList.add("sum");
    this.grid.dataset.n = String(a + b);
    const group = (k: number, delay: number) => {
      const g = el("div", "sum-group");
      for (let i = 0; i < k; i++) {
        const p = picture(item, "pic count-pic pop-in");
        p.style.animationDelay = `${delay + i * 120}ms`;
        g.append(p);
      }
      return g;
    };
    this.grid.append(group(a, 0), el("div", "sum-plus pop-in", "+"), group(b, a * 120 + 300));
    this.ctx.kbd?.target(null);
    say(this.ctx.lang, [voice.game("total")]);
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    const d = digitForCode(hit.code);
    this.ctx.kbd?.press(hit.code, d === this.n ? "good" : "soft");
    if (d === null) {
      sfx.pop();
      return;
    }
    if (d === this.n) return void this.success();
    this.misses++;
    sfx.boop();
    this.ctx.miss();
    this.ctx.mascot("oops");
    void this.countTogether();
  }

  /** Point at each object and say the numbers, then show the key. */
  private async countTogether() {
    this.busy = true;
    const { lang } = this.ctx;
    await say(lang, [voice.game("count")]);
    const pics = [...this.grid.querySelectorAll<HTMLElement>(".count-pic:not(.gone-pic)")];
    for (let i = 0; i < pics.length && this.alive; i++) {
      pics[i].classList.add("counted");
      sfx.note(i + 2);
      await say(lang, [voice.digit(i + 1)]);
    }
    if (!this.alive) return;
    this.ctx.kbd?.target(`Digit${this.n}`, true);
    pics.forEach((p) => p.classList.remove("counted"));
    this.busy = false;
  }

  private async success() {
    this.busy = true;
    stopVoice();
    const { lang } = this.ctx;
    if (this.misses === 0) progress.levels[this.levelKey] = (progress.levels[this.levelKey] ?? 0) + 1;
    save();
    this.ctx.kbd?.target(null);
    const [x, y] = center(this.grid);
    sfx.chime();
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    const rewarded = this.ctx.reward(x, y);
    await say(lang, [voice.digit(this.n), ...somePraise(lang)], { gap: 180 });
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 400);
  }
}
