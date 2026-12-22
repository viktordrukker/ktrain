/** "Trace the letter": follow each stroke in writing order. A dot shows the way once, then the child leads it.
 *  A finger, a pen or a mouse all work; with a mouse no button has to be held. No mistakes: off the line it just waits. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, letterEl } from "./common";
import { type Unit, letterKind, pack, voice } from "../content";
import { say, sfx } from "../audio";
import { STROKES } from "../strokes";
import * as fx from "../fx";
import { progress, save, settings } from "../store";
import { pickNext, review } from "../learn";

const NS = "http://www.w3.org/2000/svg";
const NEAR = 17; // how far from the line still counts, in box units

export class TraceGame extends BaseGame {
  kbdMode = null;
  private card!: HTMLElement;
  private side!: HTMLElement;
  private svg!: SVGSVGElement;
  private dot!: SVGCircleElement;
  private unit!: Unit;
  private last?: Unit;
  private strokes: { pts: DOMPoint[]; ink: SVGPathElement; len: number }[] = [];
  private cur = 0;
  private at = 0;
  private demo = 0;
  private busy = true;
  private told = false;

  protected begin() {
    const wrap = el("div", "trace-wrap");
    this.card = el("div", "paper trace-card");
    this.side = el("div", "trace-side");
    wrap.append(this.card, this.side);
    this.ctx.stage.append(wrap);
    this.card.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (e.pointerType !== "mouse") this.card.setPointerCapture(e.pointerId);
      this.move(e);
    });
    this.card.addEventListener("pointermove", (e) => this.move(e));
    this.later(() => this.next(), 200);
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
    this.svg = document.createElementNS(NS, "svg");
    this.svg.setAttribute("viewBox", "-14 -28 128 158");
    const mk = (d: string, cls: string) => {
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", d);
      p.setAttribute("class", cls);
      this.svg.append(p);
      return p;
    };
    const defs = STROKES[this.unit.label];
    defs.forEach((d) => mk(d, "ghost"));
    defs.forEach((d) => mk(d, "guide"));
    this.strokes = defs.map((d) => {
      const ink = mk(d, `ink ${letterKind(this.unit.label)}`);
      const len = ink.getTotalLength();
      const n = Math.max(1, Math.round(len / 3));
      ink.style.strokeDasharray = `${len + 20}`;
      ink.style.strokeDashoffset = `${len + 20}`;
      return { ink, len, pts: Array.from({ length: n + 1 }, (_, i) => ink.getPointAtLength((len * i) / n)) };
    });
    this.dot = document.createElementNS(NS, "circle");
    this.dot.setAttribute("r", "7.5");
    this.dot.setAttribute("class", "dot");
    this.svg.append(this.dot);
    this.card.replaceChildren(this.svg);
    this.cur = 0;
    this.busy = false;
    say(this.ctx.lang, this.told ? [voice.letter(this.unit)] : [voice.game("trace"), voice.letter(this.unit)]);
    this.told = true;
    this.show();
  }

  /** Start a stroke: the dot walks along it once and comes back. */
  private show() {
    this.at = 0;
    const s = this.strokes[this.cur];
    const t0 = performance.now() + 350;
    const ms = Math.min(1600, 350 + s.len * 9);
    cancelAnimationFrame(this.demo);
    const step = (now: number) => {
      if (!this.alive || this.at > 0) return;
      const t = Math.min(1, Math.max(0, (now - t0) / ms));
      this.put(t >= 1 ? 0 : Math.round(t * (s.pts.length - 1)));
      if (t < 1) this.demo = requestAnimationFrame(step);
    };
    this.put(0);
    this.demo = requestAnimationFrame(step);
  }

  private put(i: number) {
    const p = this.strokes[this.cur].pts[i];
    this.dot.setAttribute("cx", String(p.x));
    this.dot.setAttribute("cy", String(p.y));
  }

  private move(e: PointerEvent) {
    if (this.busy || !this.svg) return;
    const m = this.svg.getScreenCTM();
    if (!m) return;
    const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
    const s = this.strokes[this.cur];
    const far = (i: number) => Math.hypot(s.pts[i].x - q.x, s.pts[i].y - q.y);
    let to = this.at;
    // look only a little ahead, so the line cannot be jumped over
    for (let i = this.at; i <= Math.min(s.pts.length - 1, this.at + 7); i++) if (far(i) < NEAR && (to === this.at || far(i) <= far(to))) to = i;
    if (to === this.at && !(this.at === 0 && far(0) < NEAR && s.pts.length <= 2)) return;
    if (s.pts.length <= 2) to = s.pts.length - 1; // a dot, as in Ё
    this.at = to;
    this.put(to);
    s.ink.style.strokeDashoffset = String(s.len + 20 - (s.len * to) / (s.pts.length - 1) - (to === s.pts.length - 1 ? 20 : 0));
    if (to < s.pts.length - 2) return;
    s.ink.style.strokeDashoffset = "0";
    this.cur++;
    if (this.cur < this.strokes.length) {
      sfx.note(this.cur + 1);
      this.show();
    } else void this.finish();
  }

  private async finish() {
    this.busy = true;
    cancelAnimationFrame(this.demo);
    this.dot.remove();
    const { lang } = this.ctx;
    const u = this.unit;
    progress.seen[this.key_(u)] = (progress.seen[this.key_(u)] ?? 0) + 1;
    review(this.key_(u), true);
    save();
    sfx.chime();
    const [x, y] = center(this.card);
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
    if (!this.busy) this.show(); // a key shows the way once more
  }
}
