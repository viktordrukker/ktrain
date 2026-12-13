/** "Build a word": picture + letter tiles; the keyboard shows the next key. Short words first. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, disp, center, praiseClip, pickLearning } from "./common";
import { type Word, pack, voice, unitByLabel } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class WordsGame extends BaseGame {
  kbdMode = "letters" as const;
  private word: Word | null = null;
  private keys: string[][] = []; // per tile
  private tile = 0;
  private step = 0;
  private busy = false;
  private tiles: HTMLElement[] = [];
  private pic!: HTMLElement;
  private row!: HTMLElement;
  private last?: Word;

  private score = (w: Word) => progress.words[`${this.ctx.lang}:${w.id}`] ?? 0;

  private pool(): Word[] {
    const words = pack(this.ctx.lang).words;
    const done = words.reduce((a, w) => a + Math.min(3, this.score(w)), 0);
    const tier = Math.max(done < 8 ? 0 : done < 20 ? 1 : 2, progress.levels[`words:${this.ctx.lang}`] ?? 0);
    const maxParts = [3, 4, 99][Math.min(2, tier)];
    const p = words.filter((w) => w.parts.length <= maxParts);
    return p.length ? p : words;
  }

  protected begin() {
    const wrap = el("div", "words-wrap");
    this.pic = el("div", "words-pic");
    this.row = el("div", "tiles");
    wrap.append(this.pic, this.row);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 300);
  }

  private next() {
    const { lang } = this.ctx;
    this.busy = false;
    const w = pickLearning(this.pool(), this.score, this.last);
    this.word = this.last = w;
    this.tile = 0;
    this.step = 0;
    this.keys = w.parts.map((p) => unitByLabel(lang, p)?.keys ?? []);
    this.pic.replaceChildren(picture(w.emoji, "pic words-img pop-in"));
    this.row.replaceChildren();
    this.tiles = w.parts.map((p, i) => {
      const t = el("div", "tile", disp(p.length > 1 ? p[0] + p.slice(1).toLowerCase() : p));
      t.style.setProperty("--hue", String((i * 70 + 20) % 360));
      this.row.append(t);
      return t;
    });
    this.focus();
    say(lang, [voice.buildWord(w)]);
  }

  private focus() {
    this.tiles.forEach((t, i) => t.classList.toggle("current", i === this.tile));
    const code = this.keys[this.tile]?.[this.step];
    this.ctx.kbd?.target(code ?? null, true);
  }

  key(hit: KeyHit) {
    if (!this.word || this.busy) {
      this.ctx.kbd?.press(hit.code, "soft");
      return;
    }
    const want = this.keys[this.tile][this.step];
    if (hit.code === want) {
      this.ctx.kbd?.press(want, "good");
      this.step++;
      if (this.step < this.keys[this.tile].length) return this.focus();
      const t = this.tiles[this.tile];
      t.classList.add("lit");
      const [x, y] = center(t);
      fx.sparks(x, y);
      sfx.note(this.tile * 2 + 2);
      const u = unitByLabel(this.ctx.lang, this.word.parts[this.tile]);
      this.tile++;
      this.step = 0;
      if (this.tile >= this.tiles.length) return void this.done();
      if (u) say(this.ctx.lang, [voice.letter(u)]);
      return this.focus();
    }
    if (/^(Quote|Backquote|Shift|Control|Alt|Meta|CapsLock|Tab|Fn)/.test(hit.code)) return;
    this.ctx.kbd?.press(hit.code, "soft");
    sfx.boop();
    this.ctx.miss();
    const t = this.tiles[this.tile];
    t.classList.remove("wiggle");
    void t.offsetWidth;
    t.classList.add("wiggle");
    this.ctx.mascot("oops");
  }

  private async done() {
    const w = this.word!;
    const { lang } = this.ctx;
    this.busy = true;
    stopVoice();
    this.ctx.kbd?.target(null);
    const k = `${lang}:${w.id}`;
    progress.words[k] = (progress.words[k] ?? 0) + 1;
    save();
    this.row.classList.add("cheer");
    const [x, y] = center(this.pic);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    const rewarded = this.ctx.reward(x, y);
    await say(lang, [voice.wordDone(w), praiseClip(lang)], { gap: 150 });
    this.row.classList.remove("cheer");
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 600);
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight * 0.35);
  }
}
