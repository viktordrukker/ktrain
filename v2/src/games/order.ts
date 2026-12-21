/** "What comes next?": put three pictures of a small story in order, then hear the story. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, center, pickLearning } from "./common";
import { content, voice } from "../content";
import { say, sfx } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class OrderGame extends BaseGame {
  kbdMode = null;
  private slots!: HTMLElement;
  private row!: HTMLElement;
  private story!: (typeof content.order)[number];
  private last?: (typeof content.order)[number];
  private step = 0;
  private misses = 0;
  private busy = true;

  protected begin() {
    const wrap = el("div", "order-wrap");
    this.slots = el("div", "order-slots");
    this.row = el("div", "order-row");
    wrap.append(this.slots, this.row);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 200);
  }

  private next() {
    this.story = this.last = pickLearning(content.order, (s) => progress.seen[`or:${s.id}`] ?? 0, this.last);
    this.step = 0;
    this.misses = 0;
    this.busy = false;
    this.slots.replaceChildren(...this.story.pics.map(() => el("div", "slot")));
    let mixed = shuffle(this.story.pics);
    while (mixed.every((p, i) => p === this.story.pics[i])) mixed = shuffle(this.story.pics);
    this.row.replaceChildren(
      ...mixed.map((cp, i) => {
        const c = el("button", "paper order-card");
        c.dataset.cp = cp;
        c.append(picture(cp), el("span", "badge", String(i + 1)));
        c.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          void this.choose(c);
        });
        return c;
      }),
    );
    this.mark();
    say(this.ctx.lang, [voice.game("order")]);
  }

  private mark() {
    [...this.slots.children].forEach((s, i) => s.classList.toggle("now", i === this.step));
  }

  key(hit: KeyHit) {
    const m = /^(?:Digit|Numpad)([1-3])$/.exec(hit.code);
    const c = m && (this.row.children[Number(m[1]) - 1] as HTMLElement);
    if (c) void this.choose(c);
  }

  private async choose(c: HTMLElement) {
    if (this.busy || c.classList.contains("used")) return;
    const cp = c.dataset.cp!;
    if (cp !== this.story.pics[this.step]) {
      this.misses++;
      this.ctx.miss();
      sfx.boop();
      this.ctx.mascot("think");
      c.classList.remove("shake");
      void c.offsetWidth;
      c.classList.add("shake");
      if (this.misses === 1) say(this.ctx.lang, [voice.tryAgain]);
      if (this.misses >= 2) this.row.querySelector(`[data-cp="${this.story.pics[this.step]}"]`)?.classList.add("glow");
      return;
    }
    c.classList.add("used");
    this.row.querySelectorAll(".glow").forEach((x) => x.classList.remove("glow"));
    this.slots.children[this.step].append(picture(cp, "pic pop-in"));
    sfx.note(this.step * 2);
    this.step++;
    this.mark();
    if (this.step < this.story.pics.length) return;
    this.busy = true;
    if (!this.misses) progress.seen[`or:${this.story.id}`] = (progress.seen[`or:${this.story.id}`] ?? 0) + 1;
    save();
    const [x, y] = center(this.slots);
    sfx.chime();
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    await say(this.ctx.lang, [voice.order(this.story.id)]);
    if (!(await this.wait(500))) return;
    await this.ctx.reward(x, y);
    if (this.alive) this.next();
  }
}
