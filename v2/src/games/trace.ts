/** "Trace the letter": follow each stroke in writing order. A dot shows the way once, then the child leads it.
 *  A finger, a pen or a mouse all work; with a mouse no button has to be held. No mistakes: off the line it just waits. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, letterEl } from "./common";
import { type Unit, letterKind, pack, voice } from "../content";
import { say, sfx } from "../audio";
import { Tracer } from "../tracer";
import { STROKES } from "../strokes";
import * as fx from "../fx";
import { progress, save, settings } from "../store";
import { pickNext, review } from "../learn";

export class TraceGame extends BaseGame {
  kbdMode = null;
  private tracer = new Tracer();
  private side!: HTMLElement;
  private unit!: Unit;
  private last?: Unit;
  private busy = true;
  private told = false;

  protected begin() {
    const wrap = el("div", "trace-wrap");
    this.side = el("div", "trace-side");
    wrap.append(this.tracer.card, this.side);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 200);
  }

  stop() {
    this.tracer.stop();
    super.stop();
  }

  /** The letters she already meets in "find", so that seeing, hearing and writing go together. */
  private pool(): Unit[] {
    const L = pack(this.ctx.lang);
    const open = Math.max(6, Object.keys(progress.seen).filter((k) => k.startsWith(`abc:${this.ctx.lang}:`)).length + 3);
    const known = L.order.slice(0, open).map((id) => L.units.find((u) => u.id === id)!);
    // the letters of her own name come first: they are the ones she will need
    const name = settings.name.toUpperCase();
    const own = L.units.filter((u) => name.includes(u.label.toUpperCase()));
    const fresh = own.filter((u) => !progress.seen[this.key_(u)]);
    return (fresh.length ? fresh : [...new Set([...own, ...known])]).filter((u) => STROKES[u.label]);
  }
  private key_ = (u: Unit) => `trace:${this.ctx.lang}:${u.id}`;

  private next() {
    this.unit = this.last = pickNext(this.pool(), this.key_, (u) => progress.seen[this.key_(u)] ?? 0, this.last);
    this.side.replaceChildren();
    this.busy = false;
    say(this.ctx.lang, this.told ? [voice.letter(this.unit)] : [voice.game("trace"), voice.letter(this.unit)]);
    this.told = true;
    this.tracer.start(this.unit.label, letterKind(this.unit.label), () => void this.finish());
  }

  private async finish() {
    this.busy = true;
    const { lang } = this.ctx;
    const u = this.unit;
    progress.seen[this.key_(u)] = (progress.seen[this.key_(u)] ?? 0) + 1;
    review(this.key_(u), true);
    save();
    sfx.chime();
    const [x, y] = center(this.tracer.card);
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    if (u.emoji) {
      this.side.append(picture(u.emoji, "pic pop-in"));
      if (u.word) this.side.append(el("div", "word-caption", u.word));
    }
    await say(lang, [voice.letterWord(u)]);
    if (!(await this.wait(500))) return;
    await this.ctx.reward(x, y, letterEl("tok", u.label));
    if (this.alive) this.next();
  }

  key(_hit: KeyHit) {
    if (!this.busy) this.tracer.show(); // a key shows the way once more
  }
}
