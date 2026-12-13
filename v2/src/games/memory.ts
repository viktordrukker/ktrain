/** "Pairs": memory game. Tap a card (or press its number) to flip it; find matching pictures.
 *  3 pairs at first, 4 pairs later. A mismatch just flips back — no penalty. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, center, praiseClip } from "./common";
import { content, voice, type VocabItem } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save, settings } from "../store";

export class MemoryGame extends BaseGame {
  kbdMode = null;
  private grid!: HTMLElement;
  private cards: { el: HTMLElement; item: VocabItem; done: boolean }[] = [];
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
    const pairs = lvl < 3 ? 3 : 4;
    const items = shuffle(content.vocab).slice(0, pairs);
    const deck = shuffle([...items, ...items]);
    this.grid.replaceChildren();
    this.grid.dataset.n = String(deck.length);
    this.open = [];
    this.busy = false;
    const back = content.themes[settings.theme].icon;
    this.cards = deck.map((item, i) => {
      const card = el("button", "mem-card pop-in");
      card.style.animationDelay = `${i * 70}ms`;
      const inner = el("div", "mem-inner");
      const front = el("div", "mem-face mem-front");
      front.append(picture(item.emoji, "pic"));
      const b = el("div", "mem-face mem-back");
      b.append(picture(back, "pic"));
      inner.append(b, front);
      card.append(inner, el("span", "badge", String(i + 1)));
      card.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.flip(i);
      });
      this.grid.append(card);
      return { el: card, item, done: false };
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
      fx.stars(x, y, 16);
      this.ctx.mascot("happy");
      this.busy = false;
      if (this.cards.every((k) => k.done)) return void this.won();
      say(this.ctx.lang, [voice.vocabName(a.item)]);
      return;
    }
    await new Promise((r) => setTimeout(r, 1000));
    if (!this.alive) return;
    sfx.boop();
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
    const rewarded = this.ctx.reward(x, y);
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.deal(), 900);
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight / 2);
  }
}
