/** "Let's count": objects appear, the child presses (or taps) the right number.
 *  Pedagogy: 1-3 first (subitizing), then up to 5, then to 9. A miss → we count together aloud. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, pick, center, praiseClip } from "./common";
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
    const max = lvl < 6 ? 3 : lvl < 16 ? 5 : 9;
    let n = 1 + Math.floor(Math.random() * max);
    if (n === this.last) n = (n % max) + 1;
    this.n = this.last = n;
    this.busy = false;
    this.misses = 0;
    const item = pick(content.vocab).emoji;
    this.grid.replaceChildren();
    this.grid.dataset.n = String(n);
    for (let i = 0; i < n; i++) {
      const p = picture(item, "pic count-pic pop-in");
      p.style.animationDelay = `${i * 120}ms`;
      this.grid.append(p);
    }
    this.ctx.kbd?.target(null);
    say(this.ctx.lang, [voice.game("howMany")]);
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
    const pics = [...this.grid.children] as HTMLElement[];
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
    fx.stars(x, y, 24);
    this.ctx.mascot("happy");
    const rewarded = this.ctx.reward(x, y);
    await say(lang, [voice.digit(this.n), praiseClip(lang)], { gap: 120 });
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 500);
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight * 0.35);
  }
}
