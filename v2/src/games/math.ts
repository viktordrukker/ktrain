/**
 * Arithmetic you can touch.
 *  line  – drive a car along the numbers: 3 + 4            ten   – fill a frame of ten: 7 + ? = 10
 *  scale – add weights until the scales are level          build – make 34 from tens and ones
 *  which – read a number from tens and ones                seq   – 2, 4, 6, ?
 *  cmp   – which is bigger                                 eq    – a written sum, sometimes with a hole
 *  story – a small problem told aloud
 * After two misses, or when she taps the sum, a picture shows how to work it out.
 */
import { el, picture, pick } from "./common";
import { content, voice } from "../content";
import { say, sfx } from "../audio";
import { progress } from "../store";
import { pickNext } from "../learn";
import { AnswerGame, blocks, int, sayNum } from "./answer";

type Kind = "line" | "ten" | "scale" | "build" | "which" | "seq" | "cmp" | "eq" | "story";
const KINDS: [number, Kind[]][] = [
  [8, ["line", "line", "ten", "scale", "cmp", "story", "seq"]],
  [20, ["line", "eq", "eq", "ten", "scale", "which", "seq", "story"]],
  [34, ["eq", "eq", "line", "build", "which", "seq", "scale", "story", "cmp"]],
  [1e9, ["eq", "eq", "eq", "build", "which", "seq", "scale", "story", "cmp"]],
];
export class MathGame extends AnswerGame {
  protected game = "math" as const;
  private lastKind?: Kind;

  protected make() {
    const kinds = KINDS.find(([max]) => this.level < max)![1].filter((k) => k !== this.lastKind);
    const kind = (this.lastKind = pick(kinds));
    this.play.classList.add(`m-${kind}`);
    const make: Record<Kind, () => void> = {
      line: () => this.line(), ten: () => this.ten(), scale: () => this.scale(), build: () => this.build(), which: () => this.which(),
      seq: () => this.seq(), cmp: () => this.cmp(), eq: () => this.written(), story: () => this.story(),
    };
    make[kind]();
  }

  // ------------------------------------------------------------------ kinds

  private sum(max: number, minus: boolean): [number, number, "+" | "−"] {
    if (minus && Math.random() < 0.5) {
      const a = int(Math.max(3, Math.floor(max / 2)), max);
      return [a, int(1, Math.min(a - 1, max > 10 ? 9 : 5)), "−"];
    }
    const s = int(Math.max(3, Math.floor(max / 2)), max);
    const b = int(1, Math.min(s - 1, max > 10 ? 9 : 5));
    return [s - b, b, "+"];
  }

  private line() {
    const lv = this.level;
    const max = lv < 20 ? 10 : 20;
    const [a, b, op] = this.sum(max, lv >= 4);
    this.answer = op === "+" ? a + b : a - b;
    this.write(a, op, b, "=", "?");
    this.prompt = [voice.num(a), voice.game(op === "+" ? "plus" : "minus"), voice.num(b), voice.game("line")];
    this.after = [voice.num(a), voice.game(op === "+" ? "plus" : "minus"), voice.num(b), voice.game("equals"), voice.num(this.answer)];
    const road = el("div", "road");
    road.style.setProperty("--n", String(max));
    const hops = el("div", "hops");
    const car = picture("1f697", "pic road-car");
    let at = a;
    const draw = () => {
      car.style.left = `${(at / max) * 100}%`;
      hops.replaceChildren();
      const step = at >= a ? 1 : -1;
      for (let i = a; i !== at; i += step) {
        const h = el("i", "hop");
        h.style.left = `${(Math.min(i, i + step) / max) * 100}%`;
        h.append(el("b", "", String(Math.abs(i + step - a))));
        hops.append(h);
      }
      this.setBox(at === a ? "" : String(at));
    };
    const go = (to: number) => {
      if (this.busy) return;
      at = Math.max(0, Math.min(max, to));
      sfx.note(at % 8);
      draw();
      this.arm();
    };
    for (let i = 0; i <= max; i++) {
      const m = el("button", "mark" + (i === a ? " from" : ""), String(i));
      m.style.left = `${(i / max) * 100}%`;
      m.dataset.say = voice.num(i);
      m.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        go(i);
      });
      road.append(m);
    }
    road.append(hops, car);
    const ctl = el("div", "m-ctl");
    ctl.append(this.button("←", "", () => go(at - 1)), this.button("→", "", () => go(at + 1)), this.button("✓", "ok", () => at !== a && this.check(at)));
    this.play.append(road, ctl);
    draw();
    this.own = (code) => {
      if (code === "ArrowRight" || code === "ArrowUp") go(at + 1);
      else if (code === "ArrowLeft" || code === "ArrowDown") go(at - 1);
      else if (/Enter|Space/.test(code)) at !== a && this.check(at);
      else return false;
      return true;
    };
    this.onTyped = (n) => {
      at = Math.min(max, n);
      draw();
    };
    this.help = () => {
      // the hops show how far to go
      at = a;
      draw();
      road.classList.add("show");
      road.querySelectorAll(".mark").forEach((m, i) => m.classList.toggle("way", op === "+" ? i > a && i <= a + b : i < a && i >= a - b));
    };
  }

  private ten() {
    const a = int(this.level < 8 ? 5 : 2, 9);
    this.answer = 10 - a;
    this.write(a, "+", "?", "=", 10);
    this.prompt = [voice.game("ten")];
    this.after = [voice.num(a), voice.game("plus"), voice.num(10 - a), voice.game("equals"), voice.num(10)];
    const f = el("div", "paper ten");
    const cells = Array.from({ length: 10 }, (_, i) => {
      const c = el("button", "cell" + (i < a ? " a" : ""));
      c.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        if (this.busy || i < a) return;
        c.classList.toggle("b");
        sfx.pop();
        this.arm();
      });
      f.append(c);
      return c;
    });
    this.play.append(f);
    this.onTyped = (n) => cells.forEach((c, i) => c.classList.toggle("b", i >= a && i < a + n));
    this.help = () => cells.forEach((c, i) => i >= a && ((c.className = "cell b"), (c.textContent = String(i - a + 1))));
  }

  private scale() {
    const lv = this.level;
    const total = int(lv < 8 ? 4 : 7, lv < 8 ? 9 : lv < 20 ? 12 : 18);
    const left = lv < 20 ? [total] : ((a) => [a, total - a])(int(2, total - 2));
    const fixed = int(1, Math.max(1, total - 2));
    const added: number[] = [];
    this.answer = total;
    const weight = (n: number, cls = "") => {
      const w = el("button", `weight ${cls}`, String(n));
      w.style.setProperty("--s", String(0.75 + n * 0.035));
      w.dataset.say = sayNum(n).join(" ");
      return w;
    };
    const beam = el("div", "bar");
    const L = el("div", "pan pan-a");
    const Rp = el("div", "pan pan-b");
    beam.append(L, Rp);
    const stand = el("div", "scale");
    stand.append(beam, el("div", "post"));
    left.forEach((n) => L.append(weight(n, "fix")));
    const sum = () => fixed + added.reduce((x, y) => x + y, 0);
    const draw = () => {
      Rp.replaceChildren(weight(fixed, "fix"), ...added.map((n, i) => {
        const w = weight(n);
        w.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          if (this.busy) return;
          added.splice(i, 1);
          sfx.pop();
          draw();
        });
        return w;
      }));
      const d = Math.max(-5, Math.min(5, sum() - total));
      beam.style.setProperty("--tilt", `${d * 2.4}deg`);
      const eq: (string | number)[] = [];
      left.forEach((n, i) => (i ? eq.push("+", n) : eq.push(n)));
      eq.push(sum() === total ? "=" : sum() < total ? ">" : "<", fixed);
      added.forEach((n) => eq.push("+", n));
      this.write(...eq);
      if (sum() === total) this.later(() => !this.busy && sum() === total && void this.solved(), 500);
    };
    const add = (n: number) => {
      if (added.length >= 5) return;
      added.push(n);
      sfx.pop();
      this.arm();
      if (sum() > total) {
        // too heavy: it tips over, that is the answer already
        this.misses++;
        this.ctx.miss();
        if (this.misses >= 3) this.help();
      }
      draw();
    };
    const tray = el("div", "tray");
    for (let n = 1; n <= (lv < 20 ? 5 : 9); n++) {
      const w = weight(n);
      w.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        if (!this.busy) add(n);
      });
      tray.append(w);
    }
    this.play.append(stand, tray);
    this.prompt = [voice.game("scale")];
    this.own = (code, d) => {
      if (d && d <= (lv < 20 ? 5 : 9)) add(d);
      else if (/Backspace|Delete/.test(code) && added.length) {
        added.pop();
        draw();
      } else return false;
      return true;
    };
    this.help = () => tray.children[Math.max(0, total - sum() - 1)]?.classList.add("way");
    draw();
  }

  private build() {
    const n = this.level < 34 ? int(11, 40) : int(21, 99);
    let t = 0;
    let o = 0;
    this.answer = n;
    this.write(n);
    this.prompt = [...sayNum(n), voice.game("build")];
    this.after = sayNum(n);
    const box = el("div", "paper tens-box");
    const draw = () => {
      box.replaceChildren(blocks(t, o, (ten) => {
        if (this.busy) return;
        if (ten) t--;
        else o--;
        sfx.pop();
        draw();
      }));
      this.arm();
    };
    const add = (ten: boolean) => {
      if (ten ? t >= 9 : o >= 12) return;
      if (ten) t++;
      else o++;
      sfx.pop();
      draw();
    };
    const ctl = el("div", "m-ctl");
    const b10 = this.button("", "add10", () => add(true));
    b10.append(blocks(1, 0), el("b", "", "10"));
    const b1 = this.button("", "add1", () => add(false));
    b1.append(blocks(0, 1), el("b", "", "1"));
    ctl.append(b10, b1, this.button("✓", "ok", () => this.check(t * 10 + o)));
    this.play.append(box, ctl);
    draw();
    this.own = (code, d) => {
      if (d === 1) add(false);
      else if (d === 0) add(true);
      else if (/Backspace|Delete/.test(code)) {
        if (o) o--;
        else if (t) t--;
        draw();
      } else if (/Enter|Space/.test(code)) this.check(t * 10 + o);
      else return d !== null;
      return true;
    };
    this.help = () => {
      this.write(Math.floor(n / 10) * 10, "+", n % 10, "=", n);
      b10.classList.toggle("way", t < Math.floor(n / 10));
      b1.classList.toggle("way", t >= Math.floor(n / 10));
    };
  }

  private which() {
    const n = this.level < 20 ? int(10, 19) : this.level < 34 ? int(11, 50) : int(21, 99);
    this.answer = n;
    this.write("?");
    this.prompt = [voice.game("which")];
    this.after = sayNum(n);
    const box = el("div", "paper tens-box");
    box.append(blocks(Math.floor(n / 10), n % 10));
    this.play.append(box);
    this.help = () => this.write(Math.floor(n / 10) * 10, "+", n % 10, "=", "?");
  }

  private seq() {
    const lv = this.level;
    const step = lv < 8 ? pick([1, 1, 2]) : lv < 20 ? pick([1, 2, -1]) : lv < 34 ? pick([2, 5, 10, -1, -2]) : pick([3, 5, 10, -2, -5, -10]);
    const from = step > 0 ? (Math.abs(step) >= 5 ? (step === 10 && lv >= 34 ? int(1, 30) : step * int(0, 3)) : int(1, 6)) : Math.abs(step) * int(4, 7) + (step === -1 ? 3 : 0);
    const a = Array.from({ length: 4 }, (_, i) => from + step * i);
    this.answer = from + step * 4;
    this.write(...a, "?");
    this.eq.classList.add("seq");
    this.prompt = [voice.game("seq")];
    this.after = [...a.slice(-1), this.answer].flatMap(sayNum);
    this.help = () => this.play.replaceChildren(el("div", "paper tip-step", `${step > 0 ? "+" : "−"} ${Math.abs(step)}`));
  }

  private cmp() {
    const max = this.level < 8 ? 10 : this.level < 34 ? 40 : 100;
    const a = int(1, max);
    let b = Math.random() < 0.4 && a > 12 && a < 100 ? (a % 10) * 10 + Math.floor(a / 10) : int(1, max); // 25 and 52
    if (a === b) b = a === max ? a - 1 : a + 1;
    const big = Math.max(a, b);
    this.eq.classList.add("hide");
    this.prompt = [voice.game("cmp")];
    this.after = sayNum(big);
    const cards = [a, b].map((n, i) => {
      const c = this.button(String(n), "cmp-card", () => {
        if (n === big) void this.solved(c);
        else this.wrong();
      });
      c.append(el("span", "badge", i ? "→" : "←"));
      c.dataset.say = sayNum(n).join(" ");
      return c;
    });
    this.play.append(...cards);
    this.own = (code) => {
      const c = code === "ArrowLeft" ? cards[0] : code === "ArrowRight" ? cards[1] : null;
      c?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
      return true;
    };
    this.help = () => cards.forEach((c, i) => {
      const n = [a, b][i];
      if (!c.querySelector(".blocks")) c.append(blocks(Math.floor(n / 10), n % 10));
    });
  }

  private sumOf(a: number, b: number, op: "+" | "−", hole: boolean) {
    const r = op === "+" ? a + b : a - b;
    const O = voice.game(op === "+" ? "plus" : "minus");
    this.answer = hole ? b : r;
    this.write(...(hole ? [a, op, "?", "=", r] : [a, op, b, "=", "?"]));
    this.prompt = hole ? [voice.game("missing")] : [...sayNum(a), O, ...sayNum(b), voice.game("solve")];
    this.after = [...sayNum(a), O, ...sayNum(b), voice.game("equals"), ...sayNum(r)];
    this.help = () => {
      if (a > 20 || r > 20) {
        const w = el("div", "two");
        w.append(blocks(Math.floor(a / 10), a % 10), el("span", "sign-t", op), blocks(Math.floor(b / 10), b % 10));
        return this.play.replaceChildren(w);
      }
      // rows of five dots: first the whole, then what is added or taken away
      const d = el("div", "paper dots");
      const n = op === "+" ? a + b : a;
      for (let i = 0; i < n; i++) d.append(el("i", op === "+" ? (i < a ? "a" : "b") : i < r ? "a" : "x"));
      this.play.replaceChildren(d);
    };
  }

  private written() {
    const lv = this.level;
    if (lv < 20) return this.sumOf(...this.sum(10, true), false);
    if (lv < 34) return this.sumOf(...this.sum(20, true), Math.random() < 0.2);
    if (Math.random() < 0.4) {
      const a = int(1, 8) * 10;
      const b = Math.random() < 0.5 ? int(1, 9) : int(1, Math.max(1, 9 - a / 10)) * 10;
      return this.sumOf(a, b, "+", false);
    }
    this.sumOf(...this.sum(20, true), Math.random() < 0.4);
  }

  private story() {
    const S = content.stories;
    const i = pickNext([...S.keys()], (k) => `${this.ctx.lang}:sm:${k}`, (k) => progress.seen[`sm:${k}`] ?? 0);
    progress.seen[`sm:${i}`] = (progress.seen[`sm:${i}`] ?? 0) + 1;
    this.answer = S[i].n;
    this.eq.classList.add("text");
    this.eq.replaceChildren(el("div", "read-line", S[i][this.ctx.lang]), el("span", "box now"));
    this.prompt = [voice.story(i)];
    this.after = [voice.num(S[i].n)];
    this.play.append(picture(S[i].pic, "pic story-pic"));
    this.help = () => void say(this.ctx.lang, this.prompt);
  }


}
