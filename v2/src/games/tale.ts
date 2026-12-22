/** "Tell the story": four mixed pictures are put in order, then the story is told: first hers, aloud, then the voice's. */
import type { KeyHit } from "../input";
import { BaseGame, el, shuffle, center, pickLearning } from "./common";
import { content, voice } from "../content";
import { draw } from "./comic";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class TaleGame extends BaseGame {
  kbdMode = null;
  private row!: HTMLElement;
  private i = 0;
  private last?: number;
  private at = 0;
  private busy = true;
  private misses = 0;
  private cards: { k: number; el: HTMLElement }[] = [];

  protected begin() {
    this.row = el("div", "tale");
    this.ctx.stage.append(this.row);
    this.later(() => this.next(), 250);
  }

  private next() {
    this.i = this.last = pickLearning([...content.comics.keys()], (k) => progress.seen[`tale:${content.comics[k].id}`] ?? 0, this.last);
    const c = content.comics[this.i];
    const good = c.options.findIndex((o) => o.good);
    const pics = [...c.frames.map((f) => draw(f.s, f.bg)), draw(c.options[good].s, c.frames[2].bg)];
    let order = shuffle([0, 1, 2, 3]);
    while (order.every((k, n) => k === n)) order = shuffle(order);
    this.at = this.misses = 0;
    this.row.classList.remove("ready");
    this.cards = order.map((k, n) => {
      const b = el("button", "paper tale-card");
      b.dataset.k = String(k);
      b.append(pics[k], el("span", "badge", String(n + 1)), el("b", "tale-no"));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.tap(n);
      });
      return { k, el: b };
    });
    this.row.replaceChildren(...this.cards.map((x) => x.el));
    this.busy = false;
    say(this.ctx.lang, [voice.game("tale")]);
  }

  private clip(k: number) {
    const good = content.comics[this.i].options.findIndex((o) => o.good);
    return k < 3 ? [voice.frame(this.i, k)] : [voice.option(this.i, good), voice.outcome(this.i, good)];
  }

  private tap(n: number) {
    const c = this.cards[n];
    if (this.busy || !c || c.el.classList.contains("on")) return;
    if (c.k !== this.at) {
      this.misses++;
      this.ctx.miss();
      this.ctx.mascot("think");
      sfx.boop();
      c.el.classList.remove("shake");
      void c.el.offsetWidth;
      c.el.classList.add("shake");
      say(this.ctx.lang, [voice.game("taleNo")]);
      if (this.misses >= 3) this.cards.find((x) => x.k === this.at)?.el.classList.add("glow");
      return;
    }
    c.el.classList.add("on");
    c.el.classList.remove("glow");
    c.el.querySelector(".tale-no")!.textContent = String(this.at + 1);
    c.el.style.order = String(this.at - 10);
    sfx.note(this.at + 2);
    this.at++;
    if (this.at === 4) void this.told();
  }

  /** The pictures stand in order. Her own story comes first; a tap or a key starts the voice's. */
  private async told() {
    this.busy = true;
    stopVoice();
    sfx.chime();
    this.ctx.mascot("happy");
    this.row.classList.add("ready");
    const { lang } = this.ctx;
    const mine = el("button", "paper tale-talk");
    mine.append(el("span", "tale-mouth"), el("span", "tale-next", "▶"));
    this.row.append(mine);
    await say(lang, [voice.game("taleTell")]);
    if (!this.alive) return;
    await new Promise<void>((r) => {
      this.go = r;
      mine.addEventListener("pointerdown", (e) => (e.preventDefault(), r()));
      this.later(r, 45000);
    });
    this.go = null;
    mine.remove();
    for (let k = 0; k < 4 && this.alive; k++) {
      this.cards.forEach((x) => x.el.classList.toggle("say", x.k === k));
      await say(lang, this.clip(k), { gap: 200 });
      if (!(await this.wait(250))) return;
    }
    if (!this.alive) return;
    const id = `tale:${content.comics[this.i].id}`;
    progress.seen[id] = (progress.seen[id] ?? 0) + 1;
    save();
    const [x, y] = center(this.row);
    fx.leaves(x, y);
    const c = content.comics[this.i];
    await this.ctx.reward(x, y, draw([c.options.find((o) => o.good)!.icon]));
    if (this.alive) this.next();
  }
  private go: (() => void) | null = null;

  key(hit: KeyHit) {
    if (this.go && /^(Enter|NumpadEnter|Space)$/.test(hit.code)) return this.go();
    const m = /^(?:Digit|Numpad)([1-4])$/.exec(hit.code);
    if (m) this.tap(Number(m[1]) - 1);
  }
}

