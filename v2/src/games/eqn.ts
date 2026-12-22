/**
 * Equations before algebra: a bag on the scales hides a number.
 *  bag    – x + 3 = 8: take the same from both sides until the bag is alone     twins – x + x = 8, x + x + 1 = 9
 *  shapes – two lines, two hidden numbers                                        x     – only the written equation
 */
import { el, pick, shuffle } from "./common";
import { content, voice } from "../content";
import { sfx } from "../audio";
import { firstTimes, showHand } from "../hand";
import { shapeEl } from "./choice";
import { AnswerGame, int, sayNum } from "./answer";

type Kind = "bag" | "twins" | "shapes" | "x";
const BAG = '<svg viewBox="0 0 100 110"><path d="M36 26 Q50 34 64 26 L70 40 Q96 66 86 92 Q80 106 50 106 Q20 106 14 92 Q4 66 30 40 Z" fill="#b98a57" stroke="#6f4f36" stroke-width="4" stroke-linejoin="round"/><path d="M32 38 Q50 46 68 38" fill="none" stroke="#6f4f36" stroke-width="5"/><path d="M36 26 Q30 12 42 14 Q50 4 58 14 Q70 12 64 26" fill="#cda06b" stroke="#6f4f36" stroke-width="4" stroke-linejoin="round"/><text x="50" y="86" text-anchor="middle" font-size="42" font-weight="700" fill="#fcfaf2">x</text></svg>';

export class EqnGame extends AnswerGame {
  protected game = "eqn" as const;
  private last?: Kind;

  protected make() {
    const lv = this.level;
    const kinds: Kind[] = lv < 6 ? ["bag", "bag", "twins"] : lv < 16 ? ["bag", "twins", "shapes", "x"] : ["twins", "shapes", "x", "x"];
    const pool = kinds.filter((k) => k !== this.last);
    const k = (this.last = pick(pool.length ? pool : kinds));
    this.play.classList.add("eqn", `m-${k}`);
    this.token = () => el("span", "tok", `x=${this.answer}`);
    if (k === "bag") this.scales(1, int(1, lv < 6 ? 4 : 6), int(2, lv < 6 ? 6 : 9));
    else if (k === "twins") this.scales(2, lv < 8 ? 0 : int(0, 3), int(2, lv < 8 ? 4 : 6));
    else if (k === "shapes") this.shapes();
    else this.written();
    this.after = sayNum(this.answer);
  }

  private line(bags: number, a: number, right: number | string) {
    const parts: (string | number)[] = [];
    for (let i = 0; i < bags; i++) parts.push(...(i ? ["+", "x"] : ["x"]));
    if (a) parts.push("+", a);
    this.write(...parts, "=", right);
    const q = el("span", "eqn-x");
    q.append(el("span", "sign-t", "x ="), el("span", "box now"));
    this.eq.append(q);
    if (this.typed) this.setBox(this.typed);
  }

  /** Bags and cubes on the left, cubes on the right. What is taken from one side has to be taken from the other. */
  private scales(bags: number, a: number, x: number) {
    this.answer = x;
    let left = a;
    let right = bags * x + a;
    this.prompt = [voice.game(bags > 1 ? "eqnTwins" : "eqnBag")];
    const stand = el("div", "scale");
    const beam = el("div", "bar");
    const L = el("div", "pan pan-a");
    const R = el("div", "pan pan-b");
    beam.append(L, R);
    stand.append(beam, el("div", "post"));
    const cube = () => el("i", "eq-cube");
    const pile = (n: number, cls = "") => {
      const p = el("div", `eq-pile ${cls}`);
      for (let i = 0; i < n; i++) p.append(cube());
      return p;
    };
    let split = false;
    const draw = () => {
      L.replaceChildren(...Array.from({ length: bags }, () => {
        const b = el("div", "eq-bag");
        b.innerHTML = BAG;
        return b;
      }), ...(left ? [pile(left)] : []));
      // one pile for every bag: that is the answer to "how many in each"
      R.replaceChildren(...(split && !left ? Array.from({ length: bags }, () => pile(x, "share")) : [pile(right)]));
      this.line(bags, left, right);
      minus.classList.toggle("off", !left);
    };
    const take = () => {
      if (this.busy || !left) return;
      left--;
      right--;
      sfx.pop();
      // for a moment the scales sway and come to rest again: they are still equal
      beam.style.setProperty("--tilt", left % 2 ? "1.6deg" : "-1.6deg");
      this.later(() => beam.style.setProperty("--tilt", "0deg"), 350);
      draw();
      this.arm();
    };
    const minus = this.button("−1", "eq-minus", take);
    minus.prepend(cube());
    minus.append(cube());
    stand.addEventListener("pointerdown", (e) => (e.preventDefault(), take()));
    this.play.append(stand, minus);
    if (!a) minus.classList.add("gone");
    draw();
    this.own = (code) => {
      if (!/^(Minus|NumpadSubtract|Space|ArrowDown)$/.test(code)) return false;
      take();
      return true;
    };
    if (a && firstTimes("eqn:minus")) this.later(() => void showHand([minus]), 900);
    this.help = () => {
      while (left) left--, right--;
      split = true;
      draw();
    };
  }

  /** ▲ + ▲ = 8 and ▲ + ● = 7: what is ●? */
  private shapes() {
    const [s, t] = shuffle(content.shapes).slice(0, 2);
    const [c, d] = shuffle(content.colors.filter((k) => k.id !== "white" && k.id !== "black")).slice(0, 2);
    const max = this.level < 14 ? 5 : 9;
    const a = int(1, max);
    let b = int(1, max);
    if (a === b) b = (b % max) + 1;
    const three = this.level >= 18 && Math.random() < 0.5;
    this.answer = b;
    const A = () => shapeEl(s.id, c.hex);
    const B = () => shapeEl(t.id, d.hex);
    const row = (...n: (Node | string)[]) => {
      const r = el("div", "eqn-row");
      r.append(...n.map((x) => (typeof x === "string" ? el("span", "sign-t", x) : x)));
      return r;
    };
    const num = (n: number) => el("span", "num-t", String(n));
    const card = el("div", "paper eqn-rows");
    card.append(three ? row(A(), "+", A(), "+", A(), "=", num(3 * a)) : row(A(), "+", A(), "=", num(2 * a)), row(A(), "+", B(), "=", num(a + b)));
    this.eq.replaceChildren(B(), el("span", "sign-t", "="), el("span", "box now"));
    this.eq.classList.add("eqn-ask");
    this.prompt = [voice.game("eqnShapes")];
    this.play.append(card);
    this.token = () => {
      const k = el("span", "tok");
      k.append(`${three ? 3 * a : 2 * a}→${b}`);
      return k;
    };
    this.help = () => {
      // the first number is given, the second is hers
      if (card.querySelector(".eqn-tip")) return;
      const r = row(A(), "=", num(a));
      r.classList.add("eqn-tip");
      card.insertBefore(r, card.lastChild);
    };
  }

  private written() {
    const lv = this.level;
    const max = lv < 16 ? 10 : 20;
    const x = int(2, max - 2);
    const plus = Math.random() < 0.6;
    const a = plus ? int(1, max - x) : int(1, x - 1);
    this.answer = x;
    this.write("x", plus ? "+" : "−", a, "=", plus ? x + a : x - a);
    const q = el("span", "eqn-x");
    q.append(el("span", "sign-t", "x ="), el("span", "box now"));
    this.eq.append(q);
    this.prompt = [voice.game("eqnX")];
    this.help = () => {
      // the whole as dots: the known part is crossed out or added, the rest is x
      const d = el("div", "paper dots");
      if (plus) for (let i = 0; i < x + a; i++) d.append(el("i", i < x ? "a" : "x"));
      else for (let i = 0; i < x; i++) d.append(el("i", i < x - a ? "a" : "b"));
      this.play.replaceChildren(d);
    };
  }
}
