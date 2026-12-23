/**
 * Real handwriting: a sheet, a pen, her own line. Nothing is snapped to the pattern, what she draws stays as she drew it.
 *  - Apple Pencil and S Pen: the line follows the pressure, all the points between two frames are used, so quick curves stay round.
 *  - Once a pen has been seen, fingers and the palm draw nothing. Without a pen a finger (or a mouse) writes.
 *  - The line is judged kindly: how much of the pattern is covered, and how much of the ink runs away from it.
 */
export interface Dot {
  x: number;
  y: number;
  p: number; // pressure 0..1
}
export type Stroke = Dot[];

let pen = false;
export const penSeen = () => pen;

export class Sheet {
  readonly canvas = document.createElement("canvas");
  private g: CanvasRenderingContext2D;
  strokes: Stroke[] = [];
  private live: Stroke | null = null;
  private id = -1;
  private k = 1;
  color = "#2f5a78";
  thick = 7;
  /** a stroke has been finished */
  onStroke: () => void = () => {};
  onDown: () => void = () => {};

  constructor() {
    this.canvas.className = "sheet";
    // the shortest way from the pen to the glass, where the browser knows it
    this.g = this.canvas.getContext("2d", { desynchronized: true })!;
    this.canvas.addEventListener("pointerdown", (e) => this.down(e));
    this.canvas.addEventListener("pointermove", (e) => this.move(e));
    for (const t of ["pointerup", "pointercancel"] as const) this.canvas.addEventListener(t, (e) => this.up(e));
  }

  fit() {
    const r = this.canvas.getBoundingClientRect();
    this.k = Math.min(2.5, devicePixelRatio || 1);
    this.canvas.width = Math.round(r.width * this.k);
    this.canvas.height = Math.round(r.height * this.k);
    this.redraw();
  }
  clear() {
    this.strokes = [];
    this.live = null;
    this.redraw();
  }

  private at(e: PointerEvent): Dot {
    const r = this.canvas.getBoundingClientRect();
    // a finger and a mouse have no pressure of their own
    return { x: e.clientX - r.left, y: e.clientY - r.top, p: e.pointerType === "pen" && e.pressure ? e.pressure : 0.5 };
  }
  private down(e: PointerEvent) {
    e.preventDefault();
    if (e.pointerType === "pen" && !pen) {
      pen = true;
      this.live = null; // the palm may have come first
      this.redraw();
    }
    if ((pen && e.pointerType !== "pen") || this.live || (e.pointerType === "mouse" && e.button)) return;
    this.id = e.pointerId;
    try {
      this.canvas.setPointerCapture(e.pointerId);
    } catch {
      /* a pointer that is gone already */
    }
    this.live = [this.at(e)];
    this.onDown();
    this.segment(this.live);
  }
  private move(e: PointerEvent) {
    if (!this.live || e.pointerId !== this.id) return;
    const all = e.getCoalescedEvents?.() ?? [];
    for (const x of all.length ? all : [e]) {
      const d = this.at(x);
      const last = this.live[this.live.length - 1];
      if (Math.hypot(d.x - last.x, d.y - last.y) < 0.8) continue;
      // the pressure changes smoothly, a hand does not flicker
      d.p = last.p * 0.6 + d.p * 0.4;
      this.live.push(d);
      this.segment(this.live);
    }
  }
  private up(e: PointerEvent) {
    if (!this.live || e.pointerId !== this.id) return;
    const s = this.live;
    this.live = null;
    // a touch by accident leaves nothing, a dot stays a dot
    this.strokes.push(s);
    this.onStroke();
  }

  private width = (p: number) => this.thick * (0.45 + p * 1.1);
  private segment(s: Stroke) {
    const g = this.g;
    g.save();
    g.scale(this.k, this.k);
    ink(g, s, Math.max(0, s.length - 3), this.color, this.width);
    g.restore();
  }
  redraw() {
    const g = this.g;
    g.clearRect(0, 0, this.canvas.width, this.canvas.height);
    g.save();
    g.scale(this.k, this.k);
    for (const s of [...this.strokes, ...(this.live ? [this.live] : [])]) ink(g, s, 0, this.color, this.width);
    g.restore();
  }
}

/** The line itself: round, through the middles of the points, thicker where the hand presses. */
export function ink(g: CanvasRenderingContext2D, s: Stroke, from: number, color: string, width: (p: number) => number) {
  g.strokeStyle = g.fillStyle = color;
  g.lineCap = g.lineJoin = "round";
  if (s.length === 1) {
    g.beginPath();
    g.arc(s[0].x, s[0].y, width(s[0].p) / 2, 0, 7);
    g.fill();
    return;
  }
  for (let i = Math.max(1, from); i < s.length; i++) {
    const [a, b, c] = [s[Math.max(0, i - 2)], s[i - 1], s[i]];
    g.lineWidth = width((b.p + c.p) / 2);
    g.beginPath();
    g.moveTo((a.x + b.x) / 2, (a.y + b.y) / 2);
    g.quadraticCurveTo(b.x, b.y, (b.x + c.x) / 2, (b.y + c.y) / 2);
    if (i === s.length - 1) g.lineTo(c.x, c.y);
    g.stroke();
  }
}

/** How well the ink follows the pattern: covered part, and the part that ran away. near = how far still counts, in px. */
export function judge(ink: Stroke[], pattern: { x: number; y: number }[], near: number): { covered: number; stray: number } {
  // points of the ink at even distances: a slow hand leaves many of them in one place
  const dots: Dot[] = [];
  for (const s of ink)
    for (const [i, d] of s.entries()) {
      const last = dots[dots.length - 1];
      if (i && last) {
        const n = Math.floor(Math.hypot(d.x - last.x, d.y - last.y) / (near * 0.3));
        for (let k = 1; k <= n; k++) dots.push({ x: last.x + ((d.x - last.x) * k) / n, y: last.y + ((d.y - last.y) * k) / n, p: d.p });
      } else dots.push(d);
    }
  if (!dots.length) return { covered: 0, stray: 0 };
  const close = (a: { x: number; y: number }, list: { x: number; y: number }[], r: number) => list.some((b) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < r * r);
  return { covered: pattern.filter((p) => close(p, dots, near)).length / pattern.length, stray: dots.filter((d) => !close(d, pattern, near * 1.25)).length / dots.length };
}

// ------------------------------------------------------------------ the copybook she has written

const KEY = "ktrain2.ink";
export interface Page {
  d: string; // day
  t: string; // what was written
  w: number;
  h: number;
  s: number[][]; // every stroke as x, y, pressure of 0..100, one after another
}
export function pages(): Page[] {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? "[]");
  } catch {
    return [];
  }
}
export function keep(p: Page) {
  const all = pages();
  // one page of a kind a day; the first ever stays, so that the way can be seen
  const list = [...all.filter((x) => !(x.d === p.d && x.t === p.t)), p];
  while (list.length > 40) list.splice(8, 1);
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch {
    /* full: the writing itself is not lost, only the copy for parents */
  }
}
export const pack = (s: Stroke[]): number[][] => s.map((x) => x.filter((_, i) => i % 2 === 0 || i === x.length - 1).flatMap((d) => [Math.round(d.x), Math.round(d.y), Math.round(d.p * 100)]));
export function pageEl(p: Page): HTMLCanvasElement {
  const c = document.createElement("canvas");
  c.width = 480;
  c.height = Math.round((480 * p.h) / p.w);
  const g = c.getContext("2d")!;
  const k = 480 / p.w;
  g.scale(k, k);
  for (const s of p.s) {
    const dots: Stroke = [];
    for (let i = 0; i < s.length; i += 3) dots.push({ x: s[i], y: s[i + 1], p: s[i + 2] / 100 });
    ink(g, dots, 0, "#2f5a78", (q) => (p.w / 75) * (0.45 + q * 1.1));
  }
  return c;
}
