/**
 * The copybook: real handwriting with a pencil on the glass (Apple Pencil, S Pen; a finger will do).
 * A row of the same sign on ruled paper. In the first place the way is shown and the pattern is clear, then it grows paler, in the last one only the beginning is marked.
 * Levels: sticks, hooks, ovals; digits; letters of the language. Her own line stays on the sheet as it is.
 * What does not look like the sign yet simply fades, and the dot shows the way again.
 */
import type { KeyHit } from "../input";
import { BaseGame, center, el } from "./common";
import { unitByLabel, voice } from "../content";
import { copybook, pathOf } from "../copybook";
import { Sheet, type Stroke, ink, judge, keep, pack } from "../ink";
import { say, sfx } from "../audio";
import * as fx from "../fx";
import { level, levelUp, today } from "../learn";

const NS = "http://www.w3.org/2000/svg";

export class PenGame extends BaseGame {
  kbdMode = null;
  private wrap!: HTMLElement;
  private paper!: HTMLElement;
  private guide!: SVGSVGElement;
  private sheet = new Sheet();
  private sign = "";
  private cells = 3;
  private at = 0;
  private turn = 0;
  private from = 0; // strokes of the places that are done
  private misses = 0;
  private busy = true;
  private idle = 0;
  private wait_ = 0;
  private raf = 0;
  private box = { x: 0, y: 0, k: 1 }; // the present place: 100 × 120 units, k px each
  private pattern: { x: number; y: number }[] = [];
  private resize = () => this.lay();

  protected begin() {
    this.wrap = el("div", "pen-wrap");
    this.paper = el("div", "paper pen-paper");
    this.guide = document.createElementNS(NS, "svg");
    this.guide.setAttribute("class", "pen-guide");
    this.paper.append(this.guide as unknown as HTMLElement, this.sheet.canvas);
    const rub = el("button", "paper pen-rub");
    rub.innerHTML = '<svg viewBox="0 0 100 100"><g transform="rotate(-38 50 50)"><rect x="14" y="32" width="72" height="36" rx="9" fill="#e9b7a4" stroke="#5a4642" stroke-width="5"/><path d="M58 32 V68" stroke="#5a4642" stroke-width="5"/><rect x="60" y="34" width="24" height="32" rx="7" fill="#7fa3b8"/></g></svg>';
    rub.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (!this.busy) this.fade();
    });
    this.wrap.append(this.paper, rub);
    this.ctx.stage.append(this.wrap);
    this.sheet.onDown = () => clearTimeout(this.wait_);
    this.sheet.onStroke = () => this.look();
    addEventListener("resize", this.resize);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    clearTimeout(this.wait_);
    cancelAnimationFrame(this.raf);
    removeEventListener("resize", this.resize);
    super.stop();
  }

  private next() {
    const book = copybook(this.ctx.lang);
    const lv = Math.min(book.length - 1, level(`pen:${this.ctx.lang}`));
    const own = book[lv];
    this.sign = own[this.turn % own.length];
    // the row grows and the signs get smaller, as in a real copybook
    this.cells = Math.min(innerHeight > innerWidth ? 4 : 6, (innerHeight > innerWidth ? 2 : 3) + Math.floor(this.turn / own.length) + (lv > 6 ? 1 : 0));
    this.turn++;
    this.at = this.from = this.misses = 0;
    this.wrap.dataset.want = this.sign;
    this.paper.classList.remove("right");
    this.sheet.clear();
    this.lay();
    this.busy = false;
    if (this.turn === 1) void say(this.ctx.lang, [voice.game("penWrite"), ...this.name()]);
    else void say(this.ctx.lang, this.name());
    this.show();
  }
  private name(): string[] {
    if (/^\d+$/.test(this.sign)) return [voice.num(Number(this.sign))];
    const u = unitByLabel(this.ctx.lang, this.sign);
    return u ? [voice.letter(u)] : [];
  }

  /** The ruled paper, the patterns and the place for every sign. */
  private lay() {
    this.sheet.fit();
    const r = this.paper.getBoundingClientRect();
    const [W, H] = [this.sheet.canvas.clientWidth || r.width, this.sheet.canvas.clientHeight || r.height];
    const k = Math.min(W / this.cells / 118, H / 168);
    const left = (W - this.cells * 118 * k) / 2;
    const top = (H - 120 * k) / 2;
    this.sheet.thick = Math.max(4, 7.5 * k);
    this.guide.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const y = (v: number) => top + v * k;
    let out = "";
    for (let x = -H; x < W + H; x += 30 * k) out += `<path class="slant" d="M${x + H * 0.36} 0 L${x} ${H}"/>`;
    out += `<path class="rule" d="M0 ${y(10)} H${W} M0 ${y(110)} H${W}"/><path class="rule half" d="M0 ${y(60)} H${W}"/>`;
    for (let i = 0; i < this.cells; i++) {
      const clear = i === 0 ? "clear" : i < this.cells - 1 ? "pale" : "none";
      out += `<g class="pen-cell ${clear}" data-i="${i}" transform="translate(${left + i * 118 * k + 9 * k} ${top}) scale(${k})">${pathOf(this.sign).map((d) => `<path d="${d}"/>`).join("")}</g>`;
    }
    this.guide.innerHTML = `${out}<circle class="pen-dot" r="${7 * k}"/>`;
    this.place(left, top, k);
  }
  private place(left: number, top: number, k: number) {
    this.box = { x: left + this.at * 118 * k + 9 * k, y: top, k };
    this.guide.querySelectorAll(".pen-cell").forEach((c, i) => (c.classList.toggle("now", i === this.at), c.classList.toggle("past", i < this.at)));
    this.pattern = [];
    for (const p of this.guide.querySelectorAll<SVGPathElement>(`.pen-cell[data-i="${this.at}"] path`)) {
      const n = Math.max(2, Math.round(p.getTotalLength() / 5));
      for (let i = 0; i <= n; i++) {
        const q = p.getPointAtLength((p.getTotalLength() * i) / n);
        this.pattern.push({ x: this.box.x + q.x * k, y: this.box.y + q.y * k });
      }
    }
  }

  /** The dot goes along the sign once, stroke after stroke, and waits at the beginning. */
  private show() {
    cancelAnimationFrame(this.raf);
    clearTimeout(this.idle);
    const dot = this.guide.querySelector<SVGCircleElement>(".pen-dot")!;
    const paths = [...this.guide.querySelectorAll<SVGPathElement>(`.pen-cell[data-i="${this.at}"] path`)];
    const { x, y, k } = this.box;
    const put = (p: DOMPoint) => (dot.setAttribute("cx", String(x + p.x * k)), dot.setAttribute("cy", String(y + p.y * k)));
    const t0 = performance.now();
    const full = this.at === 0 || this.misses > 0;
    const go = (t: number) => {
      if (!this.alive) return;
      let s = Math.max(0, (t - t0 - 250) / 1000) * 130; // units a second
      let i = 0;
      while (i < paths.length && s > paths[i].getTotalLength() + 26) s -= paths[i++].getTotalLength() + 26;
      if (!full || i >= paths.length || this.sheet.strokes.length > this.from) return put(paths[0].getPointAtLength(0));
      put(paths[i].getPointAtLength(Math.min(s, paths[i].getTotalLength())));
      this.raf = requestAnimationFrame(go);
    };
    this.raf = requestAnimationFrame(go);
    this.idle = window.setTimeout(() => this.alive && !this.busy && this.sheet.strokes.length === this.from && (this.misses++, this.show()), 12000);
  }

  private mine = (): Stroke[] => this.sheet.strokes.slice(this.from);
  /** After every stroke: is the sign there already? If the pen rests and it is not, the ink fades. */
  private look() {
    if (this.busy) return;
    clearTimeout(this.wait_);
    const { covered, stray } = judge(this.mine(), this.pattern, 15 * this.box.k);
    if (covered >= 0.8 && stray <= 0.32) return void this.written();
    this.wait_ = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      // nearly right is right
      if (covered >= 0.66 && stray <= 0.42) return void this.written();
      this.misses++;
      this.ctx.miss();
      this.fade();
    }, 1700);
  }
  private fade() {
    this.sheet.strokes.length = this.from;
    this.sheet.canvas.animate([{ opacity: 1 }, { opacity: 0.35 }, { opacity: 1 }], { duration: 420 });
    this.later(() => (this.sheet.redraw(), this.show()), 200);
  }

  private async written() {
    this.busy = true;
    clearTimeout(this.wait_);
    clearTimeout(this.idle);
    cancelAnimationFrame(this.raf);
    this.from = this.sheet.strokes.length;
    sfx.note(this.at + 1);
    this.at++;
    if (this.at < this.cells) {
      if (!(await this.wait(260))) return;
      this.misses = Math.min(this.misses, 1);
      this.lay();
      this.busy = false;
      return this.show();
    }
    this.guide.querySelector(".pen-dot")!.remove();
    this.paper.classList.add("right");
    this.ctx.mascot("happy");
    const c = this.sheet.canvas;
    keep({ d: today(), t: this.sign, w: Math.round(c.clientWidth), h: Math.round(c.clientHeight), s: pack(this.sheet.strokes) });
    levelUp("pen", this.ctx.lang, this.misses <= 1);
    await say(this.ctx.lang, this.name());
    sfx.chime();
    const [x, y] = center(this.paper);
    fx.leaves(x, y);
    if (!(await this.wait(900))) return;
    await this.ctx.reward(x, y, this.token());
    if (this.alive) this.next();
  }
  /** Her own hand goes to the row on top, not a printed letter. */
  private token(): Element {
    const c = document.createElement("canvas");
    c.className = "tok-ink";
    c.width = c.height = 120;
    const g = c.getContext("2d")!;
    const { x, y, k } = this.box;
    g.scale(120 / (124 * k), 120 / (124 * k));
    g.translate(-x + 12 * k, -y);
    for (const s of this.sheet.strokes) ink(g, s, 0, "#2f5a78", (p) => 11 * k * (0.45 + p * 1.1));
    return c;
  }

  key(_hit: KeyHit) {
    /* the hand writes, not the keyboard */
  }
}
