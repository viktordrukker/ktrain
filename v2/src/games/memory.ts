/**
 * Pairs. While reading has not begun, a pair is a digit and as many things: numbers are met once more, in another way.
 * Later a pair is a written word and its picture.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, center, praiseClip } from "./common";
import { pack, voice } from "../content";

interface Pair {
  written: () => HTMLElement;
  shown: () => HTMLElement;
  clip: string;
}
import { wordEl } from "./read";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { save } from "../store";
import { level, levelUpKey } from "../learn";
import { isOpen } from "../path";
import { met } from "../course";
import { group } from "./count";

export class MemoryGame extends BaseGame {
  kbdMode = null;
  private grid!: HTMLElement;
  private cards: { el: HTMLElement; item: Pair; word: boolean; done: boolean }[] = [];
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
    const lvl = level(this.levelKey);
    const pairs = lvl < 2 ? 3 : lvl < 4 ? 4 : lvl < 7 ? 5 : 6;
    const max = lvl < 3 ? 5 : lvl < 7 ? 6 : 8;
    const pool = shuffle(pack(this.ctx.lang).read.filter((w) => w.w.length <= max));
    const things = shuffle(["1f34e", "1f353", "2b50", "1f98b", "1f350", "1f337"]);
    const items: Pair[] = isOpen("read")
      ? pool.filter((w, i) => pool.findIndex((x) => x.emoji === w.emoji) === i).slice(0, pairs).map((w) => ({ written: () => wordEl(w), shown: () => picture(w.emoji), clip: voice.word(w.w) }))
      : shuffle(met()).slice(0, pairs).map((n, i) => ({ written: () => el("span", "mem-num con", String(n)), shown: () => group(n, things[i], n <= 6 ? "dice" : "rows"), clip: voice.num(n) }));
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
      front.append(word ? item.written() : item.shown());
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
    say(this.ctx.lang, [voice.game(isOpen("read") ? "pairs" : "pairsNum")]);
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
    void say(this.ctx.lang, [c.item.clip]);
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
      say(this.ctx.lang, [a.item.clip]);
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
    levelUpKey(this.levelKey, true);
    save();
    const [x, y] = center(this.grid);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    const rewarded = this.ctx.reward(x, y, this.cards.find((c) => !c.word)!.item.written());
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.deal(), 400);
  }
}
