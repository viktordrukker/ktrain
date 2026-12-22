/** "Word and picture": a memory game where every pair is a written word and its picture. 4, then 5 and 6 pairs. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, center, praiseClip } from "./common";
import { pack, voice, type ReadWord } from "../content";
import { wordEl } from "./read";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class MemoryGame extends BaseGame {
  kbdMode = null;
  private grid!: HTMLElement;
  private cards: { el: HTMLElement; item: ReadWord; word: boolean; done: boolean }[] = [];
  private open: number[] = [];
  private busy = false;

  private get levelKey() {
    return "memory";
  }

  protected begin() {
    const wrap = el("div", "memory-wrap");
    this.grid = el("div", "memory-grid");
    wrap.append(this.grid);
    this.ctx.stage.append(wrap);
    this.later(() => this.deal(), 300);
  }

  private deal() {
    const lvl = progress.levels[this.levelKey] ?? 0;
    const pairs = lvl < 3 ? 4 : lvl < 7 ? 5 : 6;
    const max = lvl < 3 ? 5 : lvl < 7 ? 6 : 8;
    const pool = shuffle(pack(this.ctx.lang).read.filter((w) => w.w.length <= max));
    const items = pool.filter((w, i) => pool.findIndex((x) => x.emoji === w.emoji) === i).slice(0, pairs);
    const deck = shuffle(items.flatMap((item) => [{ item, word: true }, { item, word: false }]));
    this.grid.replaceChildren();
    this.grid.dataset.n = String(deck.length);
    this.open = [];
    this.busy = false;
    const back = "1f33f";
    this.cards = deck.map(({ item, word }, i) => {
      const card = el("button", "mem-card pop-in");
      card.style.animationDelay = `${i * 70}ms`;
      const inner = el("div", "mem-inner");
      const front = el("div", "mem-face mem-front");
      front.append(word ? wordEl(item) : picture(item.emoji));
      const b = el("div", "mem-face mem-back");
      b.append(picture(back, "pic"));
      inner.append(b, front);
      card.append(inner);
      if (i < 9) card.append(el("span", "badge", String(i + 1)));
      card.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.flip(i);
      });
      this.grid.append(card);
      return { el: card, item, word, done: false };
    });
    say(this.ctx.lang, [voice.game("pairs")]);
  }

  key(hit: KeyHit) {
    const m = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (m && Number(m[1]) <= this.cards.length) return this.flip(Number(m[1]) - 1);
    sfx.pop();
  }

  private async flip(i: number) {
    const c = this.cards[i];
    if (this.busy || !c || c.done || this.open.includes(i)) return;
    c.el.classList.add("flipped");
    sfx.note(i + 2);
    this.open.push(i);
    if (this.open.length < 2) return;
    const [a, b] = this.open.map((j) => this.cards[j]);
    this.busy = true;
    if (a.item === b.item) {
      a.done = b.done = true;
      this.open = [];
      await new Promise((r) => setTimeout(r, 300));
      a.el.classList.add("matched");
      b.el.classList.add("matched");
      const [x, y] = center(b.el);
      sfx.chime();
      fx.ring(x, y);
      this.ctx.mascot("happy");
      this.busy = false;
      if (this.cards.every((k) => k.done)) return void this.won();
      say(this.ctx.lang, [voice.word(a.item.w)]);
      return;
    }
    await new Promise((r) => setTimeout(r, 1200));
    if (!this.alive) return;
    a.el.classList.remove("flipped");
    b.el.classList.remove("flipped");
    this.open = [];
    this.busy = false;
  }

  private async won() {
    this.busy = true;
    stopVoice();
    progress.levels[this.levelKey] = (progress.levels[this.levelKey] ?? 0) + 1;
    save();
    const [x, y] = center(this.grid);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    const rewarded = this.ctx.reward(x, y, picture(this.cards[0].item.emoji));
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.deal(), 400);
  }
}
