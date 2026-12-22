/**
 * The times table, understood before it is remembered: equal rows, a rectangle, equal steps, then the written sum.
 *  array – rows of dots: how many altogether?      rect – paint a rectangle of 3 rows by 4
 *  skip  – 3, 6, 9, ?                              eq   – 3 × 4 = ?       hole – 4 × ? = 12
 * Every solved product colours its square in the big table of the book of discoveries.
 */
import { el, pick } from "./common";
import { voice } from "../content";
import { sfx } from "../audio";
import { firstTimes, showHand } from "../hand";
import { progress } from "../store";
import { AnswerGame, int, sayNum } from "./answer";

type Kind = "array" | "rect" | "skip" | "eq" | "hole";
/** From the easy ones to the hard ones. */
const TABLES = [2, 10, 5, 3, 4, 6, 9, 8, 7];
export const mulKey = (a: number, b: number) => `mul:${Math.min(a, b)}x${Math.max(a, b)}`;

export class MulGame extends AnswerGame {
  protected game = "mul" as const;
  private last?: Kind;

  private pair(): [number, number] {
    const lv = this.level;
    const top = Math.min(TABLES.length - 1, Math.floor(lv / 4));
    const b = Math.random() < 0.6 ? TABLES[top] : TABLES[int(0, top)];
    const max = Math.min(10, 4 + Math.floor(lv / 2));
    // what has not been solved yet comes first
    const as = Array.from({ length: max - 1 }, (_, i) => i + 2).sort((x, y) => (progress.seen[mulKey(x, b)] ?? 0) - (progress.seen[mulKey(y, b)] ?? 0) + (Math.random() - 0.5) * 1.5);
    return [as[0], b];
  }

  protected make() {
    const lv = this.level;
    const kinds: Kind[] = lv < 4 ? ["array", "rect", "skip"] : lv < 14 ? ["array", "eq", "skip", "rect", "eq"] : ["eq", "eq", "hole", "skip", "rect"];
    const k = (this.last = pick(kinds.filter((x) => x !== this.last)));
    this.play.classList.add("mul", `m-${k}`);
    const [a, b] = this.pair();
    this.after = [...sayNum(a), voice.game("times"), ...sayNum(b), voice.game("equals"), ...sayNum(a * b)];
    this.done = () => {
      const key = mulKey(a, b);
      if (this.misses === 0) progress.seen[key] = (progress.seen[key] ?? 0) + 1;
    };
    if (k === "rect") this.rect(a, b);
    else if (k === "skip") this.skip(b);
    else {
      const hole = k === "hole";
      this.answer = hole ? b : a * b;
      this.write(...(hole ? [a, "×", "?", "=", a * b] : [a, "×", b, "=", "?"]));
      this.prompt = k === "array" ? [voice.game("mulArray")] : hole ? [voice.game("missing")] : [...sayNum(a), voice.game("times"), ...sayNum(b), voice.game("solve")];
      this.help = () => this.play.replaceChildren(this.dots(a, b, true));
      if (k === "array") {
        this.play.append(this.dots(a, b, false));
        this.help = () => this.play.querySelector(".mul-dots")!.classList.add("sums");
      }
    }
  }

  /** Rows of dots; with sums on the right: 4, 8, 12. */
  private dots(a: number, b: number, sums: boolean) {
    const d = el("div", "paper mul-dots" + (sums ? " sums" : ""));
    d.style.setProperty("--b", String(b));
    d.style.setProperty("--a", String(a));
    for (let r = 0; r < a; r++) {
      const row = el("div", "mul-row");
      for (let c = 0; c < b; c++) row.append(el("i", c < 5 ? "p" : "q"));
      row.append(el("b", "", String((r + 1) * b)));
      d.append(row);
    }
    return d;
  }

  private rect(a: number, b: number) {
    this.answer = a * b;
    this.write(a, "×", b);
    this.prompt = [voice.game("mulRect"), ...sayNum(a), voice.game("times"), ...sayNum(b)];
    const N = Math.max(6, a, b);
    const g = el("div", "paper mul-rect");
    g.style.setProperty("--n", String(N));
    const cells: HTMLElement[] = [];
    let [r, c] = [0, 0];
    const draw = () => {
      cells.forEach((x, i) => x.classList.toggle("on", Math.floor(i / N) < r && i % N < c));
      this.arm();
    };
    const set = (nr: number, nc: number) => {
      if (this.busy) return;
      [r, c] = [Math.max(1, Math.min(N, nr)), Math.max(1, Math.min(N, nc))];
      sfx.pop();
      draw();
    };
    for (let i = 0; i < N * N; i++) {
      const x = el("button", "mul-cell");
      x.dataset.rc = `${Math.floor(i / N) + 1},${(i % N) + 1}`;
      cells.push(x);
      g.append(x);
    }
    let down = false;
    const at = (e: PointerEvent) => {
      const t = (document.elementFromPoint(e.clientX, e.clientY) as HTMLElement | null)?.closest<HTMLElement>(".mul-cell");
      if (!t || !g.contains(t)) return;
      const [nr, nc] = t.dataset.rc!.split(",").map(Number);
      if (nr !== r || nc !== c) set(nr, nc);
    };
    g.addEventListener("pointerdown", (e) => (e.preventDefault(), (down = true), at(e)));
    g.addEventListener("pointermove", (e) => down && at(e));
    g.addEventListener("pointerup", () => (down = false));
    const ok = () => {
      if (!r) return;
      // 3 × 4 and 4 × 3 are the same rectangle, turned
      if ((r === a && c === b) || (r === b && c === a)) {
        this.write(a, "×", b, "=", a * b);
        void this.solved(g);
      } else this.wrong(r * c);
    };
    const ctl = el("div", "m-ctl");
    ctl.append(this.button("✓", "ok", ok));
    this.play.append(g, ctl);
    this.own = (code) => {
      if (code === "ArrowDown") set(r + 1, Math.max(1, c));
      else if (code === "ArrowUp") set(r - 1, Math.max(1, c));
      else if (code === "ArrowRight") set(Math.max(1, r), c + 1);
      else if (code === "ArrowLeft") set(Math.max(1, r), c - 1);
      else if (/Enter|Space/.test(code)) ok();
      return true;
    };
    this.help = () => cells.forEach((x, i) => x.classList.toggle("way", Math.floor(i / N) < a && i % N < b));
    this.token = () => el("span", "tok", `${a}×${b}`);
    if (firstTimes("mul:rect")) this.later(() => void showHand([cells[0], cells[N * 2 + 3], ctl.firstElementChild]), 900);
  }

  private skip(b: number) {
    const from = int(1, this.level < 8 ? 2 : 6);
    const s = Array.from({ length: 4 }, (_, i) => b * (from + i));
    this.answer = b * (from + 4);
    this.write(...s, "?");
    this.eq.classList.add("seq");
    this.prompt = [voice.game("mulSkip")];
    this.after = sayNum(this.answer);
    this.done = () => {
      const key = mulKey(from + 4, b);
      if (this.misses === 0 && from + 4 <= 10) progress.seen[key] = (progress.seen[key] ?? 0) + 1;
    };
    this.help = () => this.play.replaceChildren(el("div", "paper tip-step", `+ ${b}`));
  }
}
