/** Sudoku with shapes, 4 by 4: every row, column and square has each shape once. More empty places as it gets easier for her. */
import type { KeyHit } from "../input";
import { BaseGame, el, shuffle, center, praiseClip } from "./common";
import { content, voice } from "../content";
import { shapeEl } from "./choice";
import { say, sfx, stopVoice } from "../audio";
import { firstTimes, showHand } from "../hand";
import * as fx from "../fx";
import { progress, save } from "../store";
import { level, levelUp } from "../learn";

const COLOR = ["red", "blue", "yellow", "green"];

export class SudokuGame extends BaseGame {
  kbdMode = null;
  private board!: HTMLElement;
  private pal!: HTMLElement;
  private full: number[] = [];
  private now: number[] = [];
  private cur = -1;
  private busy = true;
  private misses = 0;
  private told = false;

  private get level() {
    return level("sudoku");
  }

  protected begin() {
    const wrap = el("div", "sud-wrap");
    this.board = el("div", "paper sud");
    this.pal = el("div", "sud-pal");
    wrap.append(this.board, this.pal);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 250);
  }

  private next() {
    // every 4×4 sudoku is a shuffle of this one
    const base = [0, 1, 2, 3, 2, 3, 0, 1, 1, 0, 3, 2, 3, 2, 1, 0];
    const sym = shuffle([0, 1, 2, 3]);
    const swap = Math.random() < 0.5;
    const rows = [...(Math.random() < 0.5 ? [0, 1] : [1, 0]), ...(Math.random() < 0.5 ? [2, 3] : [3, 2])];
    this.full = Array.from({ length: 16 }, (_, i) => {
      const [r, c] = [rows[Math.floor(i / 4)], i % 4];
      return sym[base[swap ? c * 4 + r : r * 4 + c]];
    });
    // take away as long as the rest still has one answer
    this.now = this.full.slice();
    let holes = Math.min(11, 5 + this.level);
    for (const i of shuffle([...Array(16).keys()])) {
      if (!holes) break;
      const keep = this.now[i];
      this.now[i] = -1;
      if (this.count(this.now.slice()) === 1) holes--;
      else this.now[i] = keep;
    }
    this.misses = 0;
    this.busy = false;
    this.cur = this.now.indexOf(-1);
    this.board.classList.remove("done");
    this.draw();
    if (!this.told) say(this.ctx.lang, [voice.game("sudoku")]);
    this.told = true;
    if (firstTimes("sudoku")) this.later(() => void showHand([this.pal.children[0], this.board.children[this.cur]]), 900);
  }

  private clash(b: number[], i: number, v: number) {
    for (let j = 0; j < 16; j++) {
      if (j === i || b[j] !== v) continue;
      const [r, c, q, d] = [Math.floor(i / 4), i % 4, Math.floor(j / 4), j % 4];
      if (r === q || c === d || (r >> 1 === q >> 1 && c >> 1 === d >> 1)) return j;
    }
    return -1;
  }
  private count(b: number[]): number {
    const i = b.indexOf(-1);
    if (i < 0) return 1;
    let n = 0;
    for (let v = 0; v < 4 && n < 2; v++)
      if (this.clash(b, i, v) < 0) {
        b[i] = v;
        n += this.count(b);
        b[i] = -1;
      }
    return n;
  }

  private shape = (v: number) => shapeEl(["circle", "square", "triangle", "star"][v], content.colors.find((c) => c.id === COLOR[v])!.hex);

  private draw() {
    this.board.replaceChildren(
      ...this.now.map((v, i) => {
        const b = el("button", "sud-cell" + (v < 0 ? " free" : "") + (i === this.cur ? " now" : ""));
        b.dataset.i = String(i);
        if (v >= 0) b.append(this.shape(v));
        b.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          if (this.busy || this.now[i] >= 0) return;
          this.cur = i;
          sfx.pop();
          this.draw();
        });
        return b;
      }),
    );
    this.pal.replaceChildren(
      ...[0, 1, 2, 3].map((v) => {
        const b = el("button", "paper sud-pick");
        b.append(this.shape(v), el("span", "badge", String(v + 1)));
        b.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          this.put(v);
        });
        return b;
      }),
    );
  }

  private put(v: number) {
    if (this.busy || this.cur < 0) return;
    const i = this.cur;
    const j = this.clash(this.now, i, v);
    if (j >= 0 || this.full[i] !== v) {
      this.misses++;
      this.ctx.miss();
      if (this.misses < 3) return;
      // several tries in a row: what stands in the way shows itself
      if (j >= 0) {
        // show the one that is in the way
        const c = this.board.children[j];
        c.classList.remove("clash");
        void (c as HTMLElement).offsetWidth;
        c.classList.add("clash");
        if (this.misses === 3) say(this.ctx.lang, [voice.game("sudokuNo")]);
      } else {
        // it fits now but leaves no way on: offer a place where only one shape is possible
        const only = this.now.findIndex((x, k) => x < 0 && [0, 1, 2, 3].filter((q) => this.clash(this.now, k, q) < 0).length === 1);
        if (only >= 0 && only !== i) {
          this.cur = only;
          this.draw();
        }
      }
      return;
    }
    this.now[i] = v;
    sfx.note(this.now.filter((x) => x >= 0).length % 8);
    this.cur = this.now.indexOf(-1);
    this.draw();
    if (this.cur < 0) void this.won();
  }

  private async won() {
    this.busy = true;
    stopVoice();
    sfx.chime();
    this.board.classList.add("done");
    this.ctx.mascot("dance");
    levelUp("sudoku", this.ctx.lang, this.misses <= 1);
    save();
    const [x, y] = center(this.board);
    fx.leaves(x, y);
    const small = this.board.cloneNode(true) as HTMLElement;
    small.className = "tok-sud";
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!(await this.wait(400))) return;
    await this.ctx.reward(x, y, small);
    if (this.alive) this.next();
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    const n = /^(?:Digit|Numpad)([1-4])$/.exec(hit.code);
    if (n) return this.put(Number(n[1]) - 1);
    const d = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 4, ArrowUp: -4 }[hit.code];
    if (!d) return;
    // the next free place in that direction
    for (let k = 1, i = this.cur; k < 16; k++) {
      i = (i + d + 16) % 16;
      if (this.now[i] < 0) {
        this.cur = i;
        sfx.pop();
        return this.draw();
      }
    }
  }
}
