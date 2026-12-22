/** One sign to trace, stroke by stroke in writing order. A dot shows the way once, then the child leads it. */
import { STROKES } from "./strokes";
import { el } from "./games/common";
import { sfx } from "./audio";

const NS = "http://www.w3.org/2000/svg";
const NEAR = 17; // how far from the line still counts, in box units

export class Tracer {
  readonly card: HTMLElement = el("div", "paper trace-card");
  private svg!: SVGSVGElement;
  private dot!: SVGCircleElement;
  private strokes: { pts: DOMPoint[]; ink: SVGPathElement; len: number }[] = [];
  private cur = 0;
  private at = 0;
  private raf = 0;
  private on = false;
  private done: () => void = () => {};

  constructor() {
    this.card.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (e.pointerType !== "mouse") this.card.setPointerCapture(e.pointerId);
      this.move(e);
    });
    this.card.addEventListener("pointermove", (e) => this.move(e));
  }

  stop() {
    this.on = false;
    cancelAnimationFrame(this.raf);
  }

  start(label: string, kind: string, done: () => void) {
    this.done = done;
    this.card.classList.remove("right");
    this.svg = document.createElementNS(NS, "svg");
    this.svg.setAttribute("viewBox", "-14 -28 128 158");
    const mk = (d: string, cls: string) => {
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", d);
      p.setAttribute("class", cls);
      this.svg.append(p);
      return p;
    };
    const defs = STROKES[label];
    defs.forEach((d) => mk(d, "ghost"));
    defs.forEach((d) => mk(d, "guide"));
    this.strokes = defs.map((d) => {
      const ink = mk(d, `ink ${kind}`);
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
    this.on = true;
    this.show();
  }

  /** The dot walks along the stroke once and comes back. */
  show() {
    if (!this.on) return;
    this.at = 0;
    const s = this.strokes[this.cur];
    const t0 = performance.now() + 350;
    const ms = Math.min(1600, 350 + s.len * 9);
    cancelAnimationFrame(this.raf);
    const step = (now: number) => {
      if (!this.on || this.at > 0) return;
      const t = Math.min(1, Math.max(0, (now - t0) / ms));
      this.put(t >= 1 ? 0 : Math.round(t * (s.pts.length - 1)));
      if (t < 1) this.raf = requestAnimationFrame(step);
    };
    this.put(0);
    this.raf = requestAnimationFrame(step);
  }

  private put(i: number) {
    const p = this.strokes[this.cur].pts[i];
    this.dot.setAttribute("cx", String(p.x));
    this.dot.setAttribute("cy", String(p.y));
  }

  private move(e: PointerEvent) {
    if (!this.on) return;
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
      return this.show();
    }
    this.on = false;
    cancelAnimationFrame(this.raf);
    this.dot.remove();
    this.done();
  }
}
