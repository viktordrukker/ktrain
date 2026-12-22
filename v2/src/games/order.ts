/**
 * "What comes first?": pictures of something that grows, burns down or gets built go into numbered places.
 * The first time the hand puts one there. When all stand, they are played like a flip-book: so the order explains itself.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, shuffle, pickLearning } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { firstTimes, showHand } from "../hand";
import { SEQUENCES } from "../topics/sequences";
import * as fx from "../fx";
import { progress, save } from "../store";

export interface Story {
  id: string;
  cards: HTMLElement[]; // in the right order
}

export abstract class SlotsGame extends BaseGame {
  kbdMode = null;
  protected wrap!: HTMLElement;
  private slots: HTMLElement[] = [];
  private cards: { k: number; el: HTMLElement }[] = [];
  private at = 0;
  protected misses = 0;
  protected busy = true;
  protected story!: Story;
  protected abstract game: "order" | "tale";
  protected abstract make(): Story;
  /** before the cards are mixed */
  protected async intro(): Promise<void> {}
  protected abstract told(): Promise<void>;
  protected token(): Element {
    return this.story.cards.at(-1)!.cloneNode(true) as Element;
  }

  protected begin() {
    this.wrap = el("div", "order-wrap");
    this.ctx.stage.append(this.wrap);
    this.later(() => void this.next(), 250);
  }

  protected async next() {
    this.story = this.make();
    this.busy = true;
    this.at = this.misses = 0;
    this.wrap.className = "order-wrap";
    this.slots = this.story.cards.map((_, i) => el("div", "order-slot", String(i + 1)));
    const top = el("div", "order-slots");
    top.append(...this.slots);
    const low = el("div", "order-cards");
    this.wrap.replaceChildren(top, low);
    await this.intro();
    if (!this.alive) return;
    let mix = shuffle([...this.story.cards.keys()]);
    while (mix.every((k, i) => k === i)) mix = shuffle(mix);
    this.cards = mix.map((k, n) => {
      const b = el("button", "paper order-card");
      b.dataset.k = String(k);
      b.append(this.story.cards[k]);
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        void this.put(n);
      });
      low.append(b);
      return { k, el: b };
    });
    this.mark();
    this.busy = false;
    say(this.ctx.lang, [voice.game("order")]);
    // the first picture is put in its place by the hand: now it is clear what to do with the rest
    if (firstTimes("order")) {
      this.busy = true;
      const first = this.cards.findIndex((c) => c.k === 0);
      if (!(await this.wait(900))) return;
      await showHand([this.cards[first].el, this.slots[0]], true);
      if (!this.alive) return;
      this.busy = false;
      await this.put(first);
    }
  }

  private idle = 0;
  private hint() {
    this.cards.find((x) => x.k === this.at)?.el.classList.add("glow");
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }
  private mark() {
    // she looks for a long time: the next picture shows itself
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => this.alive && !this.busy && this.hint(), 14000);
    this.slots.forEach((s, i) => s.classList.toggle("now", i === this.at));
  }

  private async put(n: number) {
    const c = this.cards[n];
    if (this.busy || !c || c.el.classList.contains("gone")) return;
    const slot = this.slots[this.at];
    if (c.k !== this.at) {
      this.misses++;
      this.ctx.miss();
      if (this.misses % 4 === 0) this.hint();
      return;
    }
    // it flies into its place
    const from = c.el.getBoundingClientRect();
    c.el.classList.remove("glow");
    c.el.classList.add("gone");
    const pic = this.story.cards[c.k];
    slot.replaceChildren(pic, el("b", "", String(this.at + 1)));
    slot.classList.add("on");
    const to = slot.getBoundingClientRect();
    pic.animate([{ transform: `translate(${from.left - to.left}px, ${from.top - to.top}px)` }, { transform: "none" }], { duration: 380, easing: "ease-out" });
    sfx.note(this.at + 1);
    this.at++;
    this.mark();
    if (this.at < this.slots.length) return;
    this.busy = true;
    stopVoice();
    if (!(await this.wait(450))) return;
    sfx.chime();
    this.ctx.mascot("happy");
    await this.told();
    if (!this.alive) return;
    const [x, y] = center(this.wrap);
    fx.leaves(x, y);
    const id = `${this.game}:${this.story.id}`;
    progress.seen[id] = (progress.seen[id] ?? 0) + 1;
    save();
    await this.ctx.reward(x, y, this.token());
    if (this.alive) void this.next();
  }

  /** Every place in turn, for as long as the callback needs. */
  protected async walk(each: (i: number) => Promise<unknown>) {
    for (let i = 0; i < this.slots.length && this.alive; i++) {
      this.slots.forEach((s, k) => s.classList.toggle("say", k === i));
      await each(i);
    }
    this.slots.forEach((s) => s.classList.remove("say"));
  }

  key(hit: KeyHit) {
    const m = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (m) void this.put(Number(m[1]) - 1);
  }
}

export class OrderGame extends SlotsGame {
  protected game = "order" as const;
  private last?: string;

  protected make(): Story {
    const id = (this.last = pickLearning(Object.keys(SEQUENCES), (k) => progress.seen[`order:${k}`] ?? 0, this.last));
    return {
      id,
      cards: SEQUENCES[id].map((svg) => {
        const d = el("div", "seq-pic");
        d.innerHTML = svg;
        return d;
      }),
    };
  }

  /** The flip-book: one picture in the middle, changing. */
  protected async told() {
    const film = el("div", "paper flipbook");
    this.wrap.append(film);
    this.wrap.classList.add("film");
    for (let round = 0; round < 2; round++)
      await this.walk(async (i) => {
        film.replaceChildren(this.story.cards[i].cloneNode(true));
        sfx.note(i + 1);
        await this.wait(round ? 620 : 800);
      });
    await this.wait(500);
  }
}
