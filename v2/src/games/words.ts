/** "Build a word": picture + letter tiles; the keyboard shows the next key. Short words first. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, disp, center } from "./common";
import { type Word, pack, voice, unitByLabel, letterKind } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";
import { pickNext, review } from "../learn";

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
  private tier = 0;
  private ear = false; // spell by ear: letters stay hidden, the key is shown only after a miss
  private hinted = false;
  private missed = 0;
  private idle = 0;

  private score = (w: Word) => progress.words[`${this.ctx.lang}:${w.id}`] ?? 0;

  private pool(): Word[] {
    const words = pack(this.ctx.lang).words;
    const done = words.reduce((a, w) => a + Math.min(3, this.score(w)), 0);
    const tier = Math.max(done < 8 ? 0 : done < 20 ? 1 : 2, progress.levels[`words:${this.ctx.lang}`] ?? 0);
    this.tier = tier;
    const maxParts = [3, 4, 99, 99][Math.min(3, tier)];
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
    const w = pickNext(this.pool(), (x) => `${lang}:w:${x.id}`, this.score, this.last);
    this.word = this.last = w;
    this.tile = 0;
    this.step = 0;
    this.keys = w.parts.map((p) => unitByLabel(lang, p)?.keys ?? []);
    // tier 2: sometimes, tier 3: mostly — known words are spelled by ear
    this.ear = this.score(w) >= 1 && Math.random() < (this.tier >= 3 ? 0.8 : this.tier >= 2 ? 0.4 : 0);
    this.hinted = false;
    this.pic.replaceChildren(picture(w.emoji, "pic words-img pop-in"));
    this.row.replaceChildren();
    this.tiles = w.parts.map((p) => {
      const label = disp(p.length > 1 ? p[0] + p.slice(1).toLowerCase() : p);
      const t = el("div", "tile" + (this.ear ? " blank" : ""), this.ear ? "" : label);
      t.dataset.label = label;
      t.classList.add(letterKind(p));
      this.row.append(t);
      return t;
    });
    this.focus();
    say(lang, [voice.buildWord(w)]);
  }

  private focus() {
    this.tiles.forEach((t, i) => t.classList.toggle("current", i === this.tile));
    const code = this.keys[this.tile]?.[this.step];
    clearTimeout(this.idle);
    if (this.ear && !this.hinted) {
      this.ctx.kbd?.target(null);
      // stuck for a while: help a little
      this.idle = window.setTimeout(() => this.alive && !this.busy && this.hint(), 9000);
      return;
    }
    this.ctx.kbd?.target(code ?? null, !this.ear);
  }

  private hint() {
    this.hinted = true;
    const u = this.word && unitByLabel(this.ctx.lang, this.word.parts[this.tile]);
    if (u) say(this.ctx.lang, [voice.letter(u)]);
    this.focus();
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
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
      t.classList.remove("blank");
      t.textContent = t.dataset.label ?? "";
      this.hinted = false;
      const [x, y] = center(t);
      fx.ring(x, y);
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
    this.missed++;
    if (this.ear && !this.hinted) this.hint();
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
    review(`${lang}:w:${w.id}`, this.missed === 0);
    this.missed = 0;
    save();
    this.row.classList.add("cheer");
    const [x, y] = center(this.pic);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    const rewarded = this.ctx.reward(x, y);
    await say(lang, [voice.wordDone(w)]);
    this.row.classList.remove("cheer");
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 500);
  }
}
