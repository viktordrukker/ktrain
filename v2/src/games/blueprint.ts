/**
 * "Build by the plan": copy a small brick picture, like following a construction-set instruction.
 *  copy   — the plan is on the left, build the same on the right.
 *  mirror — half of the picture is built, finish the other half (symmetry, like a butterfly).
 * Pick a colour (tap or digits 1-5, 0 = eraser), then tap cells (or arrows + Space).
 */
import type { KeyHit } from "../input";
import { BaseGame, el, shuffle, center, praiseClip } from "./common";
import { content, voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { progress, save } from "../store";

interface Tier {
  cols: number;
  rows: number;
  colors: number;
  fill: number; // share of filled cells
  mirror: boolean;
}

const TIERS: Tier[] = [
  { cols: 2, rows: 2, colors: 2, fill: 1, mirror: false },
  { cols: 3, rows: 3, colors: 3, fill: 0.6, mirror: false },
  { cols: 4, rows: 3, colors: 3, fill: 0.65, mirror: true },
  { cols: 4, rows: 4, colors: 4, fill: 0.6, mirror: false },
  { cols: 4, rows: 4, colors: 4, fill: 0.65, mirror: true },
  { cols: 5, rows: 4, colors: 5, fill: 0.6, mirror: false },
];

const COLORS = ["red", "blue", "yellow", "green", "orange"].map((id) => content.colors.find((c) => c.id === id)!);
const EMPTY = -1;

export class BlueprintGame extends BaseGame {
  kbdMode = null;
  private t!: Tier;
  private target: number[] = [];
  private built: number[] = [];
  private locked = new Set<number>();
  private palette: number[] = [];
  private color = 0;
  private cursor = -1;
  private busy = false;
  private tries = 0;
  private wrap!: HTMLElement;
  private buildEl!: HTMLElement;
  private palEl!: HTMLElement;

  private get tier() {
    return Math.min(TIERS.length - 1, progress.levels["blueprint"] ?? 0);
  }

  protected begin() {
    this.wrap = el("div", "bp-wrap");
    this.ctx.stage.append(this.wrap);
    this.later(() => this.next(), 300);
  }

  private next() {
    this.t = TIERS[this.tier];
    const { cols, rows, colors, fill, mirror } = this.t;
    const n = cols * rows;
    this.palette = shuffle([...COLORS.keys()]).slice(0, colors);
    const rnd = () => this.palette[Math.floor(Math.random() * colors)];
    let target: number[];
    do {
      target = Array.from({ length: n }, () => (Math.random() < fill ? rnd() : EMPTY));
      if (mirror) for (let r = 0; r < rows; r++) for (let c = cols / 2; c < cols; c++) target[r * cols + c] = target[r * cols + (cols - 1 - c)];
    } while (new Set(target.filter((x) => x !== EMPTY)).size < Math.min(2, colors) || target.filter((x) => x !== EMPTY).length < Math.ceil(n * 0.4));
    this.target = target;
    this.built = Array(n).fill(EMPTY);
    this.locked.clear();
    if (mirror)
      for (let r = 0; r < rows; r++)
        for (let c = 0; c < cols / 2; c++) {
          const i = r * cols + c;
          this.built[i] = target[i];
          this.locked.add(i);
        }
    this.color = this.palette[0];
    this.cursor = -1;
    this.busy = false;
    this.tries = 0;
    this.render();
    say(this.ctx.lang, [voice.game(mirror ? "bpMirror" : "bpCopy")]);
  }

  // ------------------------------------------------------------------ drawing

  private board(cells: number[], cls: string, interactive: boolean): HTMLElement {
    const b = el("div", `bp-board ${cls}`);
    b.style.setProperty("--cols", String(this.t.cols));
    b.style.setProperty("--rows", String(this.t.rows));
    cells.forEach((v, i) => {
      const c = el(interactive ? "button" : "div", "bp-cell");
      c.dataset.i = String(i);
      this.paintCell(c, v);
      if (this.locked.has(i)) c.classList.add("locked");
      if (this.t.mirror && i % this.t.cols === this.t.cols / 2) c.classList.add("mid");
      if (interactive)
        c.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          this.put(i);
        });
      b.append(c);
    });
    return b;
  }

  private paintCell(c: HTMLElement, v: number) {
    c.classList.toggle("brick", v !== EMPTY);
    c.style.setProperty("--c", v === EMPTY ? "transparent" : COLORS[v].hex);
  }

  private render() {
    this.wrap.replaceChildren();
    const row = el("div", "bp-row");
    if (!this.t.mirror) {
      const plan = this.board(this.target, "plan", false);
      row.append(plan, el("div", "bp-arrow", "→"));
    }
    this.buildEl = this.board(this.built, "build" + (this.t.mirror ? " mirror" : ""), true);
    row.append(this.buildEl);
    this.palEl = el("div", "bp-palette");
    this.palette.forEach((ci, k) => {
      const b = el("button", "bp-color");
      b.style.setProperty("--c", COLORS[ci].hex);
      b.dataset.c = String(ci);
      b.append(el("span", "badge", String(k + 1)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.choose(ci);
      });
      this.palEl.append(b);
    });
    const er = el("button", "bp-color eraser", "✕");
    er.dataset.c = String(EMPTY);
    er.append(el("span", "badge", "0"));
    er.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.choose(EMPTY);
    });
    this.palEl.append(er);
    this.wrap.append(row, this.palEl);
    this.markColor();
  }

  private markColor() {
    this.palEl.querySelectorAll<HTMLElement>(".bp-color").forEach((b) => b.classList.toggle("on", Number(b.dataset.c) === this.color));
  }

  private cells() {
    return [...this.buildEl.children] as HTMLElement[];
  }

  // ------------------------------------------------------------------ input

  private choose(ci: number) {
    if (this.busy) return;
    this.color = ci;
    this.markColor();
    sfx.pop();
    if (ci !== EMPTY) say(this.ctx.lang, [voice.colorName(COLORS[ci])]);
  }

  key(hit: KeyHit) {
    if (!this.t || this.busy) return;
    const m = /^(?:Digit|Numpad)([0-9])$/.exec(hit.code);
    if (m) {
      const k = Number(m[1]);
      if (k === 0) return this.choose(EMPTY);
      if (k <= this.palette.length) return this.choose(this.palette[k - 1]);
      return void sfx.pop();
    }
    const { cols, rows } = this.t;
    const mv: Record<string, number> = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols };
    if (hit.code in mv) {
      if (this.cursor < 0) this.cursor = this.firstOpen();
      else {
        const n = this.cursor + mv[hit.code];
        const sameRow = Math.floor(n / cols) === Math.floor(this.cursor / cols);
        if (n >= 0 && n < cols * rows && (Math.abs(mv[hit.code]) !== 1 || sameRow)) this.cursor = n;
      }
      this.cells().forEach((c, i) => c.classList.toggle("cursor", i === this.cursor));
      sfx.note(3 + (this.cursor % 7));
      return;
    }
    if ((hit.code === "Space" || hit.code === "Enter" || hit.code === "NumpadEnter") && this.cursor >= 0) return this.put(this.cursor);
    sfx.pop();
  }

  private firstOpen() {
    const i = this.built.findIndex((_, k) => !this.locked.has(k));
    return Math.max(0, i);
  }

  private put(i: number) {
    if (this.busy) return;
    const c = this.cells()[i];
    if (this.locked.has(i)) {
      c.classList.remove("nope");
      void c.offsetWidth;
      c.classList.add("nope");
      return void sfx.boop();
    }
    this.built[i] = this.built[i] === this.color ? EMPTY : this.color;
    this.paintCell(c, this.built[i]);
    c.classList.remove("snap");
    void c.offsetWidth;
    c.classList.add("snap");
    sfx.note(this.built[i] === EMPTY ? 1 : 5 + (this.color % 5));
    this.check();
  }

  private check() {
    const filled = this.built.filter((x) => x !== EMPTY).length;
    const want = this.target.filter((x) => x !== EMPTY).length;
    if (this.built.every((v, i) => v === this.target[i])) return void this.win();
    if (filled < want) return;
    // the right number of bricks but something differs: show where, gently
    this.tries++;
    this.ctx.miss();
    this.ctx.mascot("think");
    say(this.ctx.lang, [voice.game("bpAlmost")]);
    this.cells().forEach((c, i) => {
      if (this.built[i] === this.target[i]) return;
      c.classList.remove("wrong");
      void c.offsetWidth;
      c.classList.add("wrong");
    });
  }

  private async win() {
    this.busy = true;
    stopVoice();
    this.buildEl.classList.add("done");
    const [x, y] = center(this.buildEl);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    if (this.tries === 0) {
      const w = (progress.levels["blueprint:wins"] ?? 0) + 1;
      progress.levels["blueprint:wins"] = w;
      if (w >= 2 && this.tier < TIERS.length - 1) {
        progress.levels["blueprint"] = this.tier + 1;
        progress.levels["blueprint:wins"] = 0;
      }
    }
    save();
    const small = this.buildEl.cloneNode(true) as HTMLElement;
    small.classList.add("tok-board");
    const rewarded = this.ctx.reward(x, y, small);
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 400);
  }
}
