/**
 * "Money": a small shop.
 *  pay    – put coins on the plate, exactly the price     coins  – how much is here?
 *  enough – is it enough for this thing?                  both   – two things together
 *  change – you pay ten, what do you get back?
 */
import { el, picture, pick } from "./common";
import { content, pack, voice } from "../content";
import { sfx } from "../audio";
import { firstTimes, showHand } from "../hand";
import { AnswerGame, int, sayNum } from "./answer";

type Kind = "pay" | "coins" | "enough" | "both" | "change";
const COINS = [1, 2, 5, 10];

function coin(n: number, tag: "button" | "span" = "span"): HTMLElement {
  const c = el(tag, `coin c${n}`, String(n));
  c.dataset.say = voice.num(n);
  return c;
}
/** The fewest coins for a sum, big ones first. */
function split(sum: number, max = 10): number[] {
  const out: number[] = [];
  for (const c of [10, 5, 2, 1].filter((x) => x <= max)) while (sum >= c) out.push(c), (sum -= c);
  return out;
}

export class MoneyGame extends AnswerGame {
  protected game = "money" as const;
  private last?: Kind;

  protected make() {
    const kinds: Kind[] = this.level < 10 ? ["pay", "pay", "coins", "enough", "both"] : ["pay", "coins", "both", "change", "change", "enough"];
    const k = (this.last = pick(kinds.filter((x) => x !== this.last)));
    this.play.classList.add("money", `m-${k}`);
    this.ctx.kbd?.el.classList.toggle("still", k === "pay" || k === "enough");
    if (k === "pay") this.pay();
    else if (k === "coins") this.coins();
    else if (k === "enough") this.enough();
    else if (k === "both") this.both();
    else this.change();
  }

  private item(max: number, not?: string): [string, number] {
    const [cp, base] = pick(content.shop.filter(([c, p]) => p <= max && c !== not));
    return [cp, max > 10 && base < 8 ? base + int(4, Math.min(10, max - base)) : base];
  }

  private goods(cp: string, price: number) {
    const d = el("div", "goods");
    d.append(picture(cp), el("span", "paper price", String(price)));
    return d;
  }

  private pay() {
    const [cp, price] = this.item(this.level < 10 ? 10 : 20);
    const on: number[] = [];
    const sum = () => on.reduce((a, b) => a + b, 0);
    let show = this.level < 4; // the running total is a help for the first purchases
    this.answer = price;
    this.eq.classList.add("hide");
    this.prompt = [voice.game("pay")];
    this.after = sayNum(price);
    this.token = () => picture(cp);
    const plate = el("div", "plate");
    const total = el("div", "total");
    const draw = () => {
      plate.replaceChildren(
        ...on.map((c, i) => {
          const b = coin(c, "button");
          b.addEventListener("pointerdown", (e) => {
            e.preventDefault();
            if (this.busy) return;
            on.splice(i, 1);
            sfx.pop();
            draw();
          });
          return b;
        }),
      );
      total.textContent = show && on.length ? String(sum()) : "";
      this.arm();
    };
    const add = (c: number) => {
      if (this.busy || on.length >= 14) return;
      on.push(c);
      sfx.pop();
      draw();
    };
    const tray = el("div", "m-ctl");
    for (const c of COINS) {
      const b = coin(c, "button");
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        add(c);
      });
      tray.append(b);
    }
    const ok = () => on.length > 0 && (sum() === price ? void this.solved(plate) : this.wrong());
    tray.append(this.button("✓", "ok", ok));
    const side = el("div", "pay-side");
    side.append(plate, total, tray);
    this.play.append(this.goods(cp, price), side);
    draw();
    this.own = (code, d) => {
      if (d === 1 || d === 2 || d === 5) add(d);
      else if (d === 0) add(10);
      else if (/Backspace|Delete/.test(code) && on.length) on.pop(), draw();
      else if (/Enter|Space/.test(code)) ok();
      return true;
    };
    if (firstTimes("money:pay")) this.later(() => void showHand([tray.children[1], plate, tray.lastElementChild]), 900);
    this.onWrong = () => {
      show = true;
      draw();
    };
    this.help = () => {
      show = true;
      draw();
      const rest = price - sum();
      const next = split(Math.max(0, rest))[0];
      tray.querySelectorAll(".coin").forEach((b, i) => b.classList.toggle("way", COINS[i] === next));
    };
  }

  /** Coins on a plate, in a line so that they can be counted on from the biggest. */
  private pile(sum: number) {
    const cs = split(sum, sum > 10 ? 10 : 5);
    // sometimes change a coin for smaller ones, so that the same sum looks different
    if (Math.random() < 0.6) {
      const i = cs.findIndex((c) => c === 5 || c === 2);
      if (i >= 0) cs.splice(i, 1, ...(cs[i] === 5 ? [2, 2, 1] : [1, 1]));
    }
    const plate = el("div", "plate");
    plate.append(...cs.sort((a, b) => b - a).map((c) => coin(c)));
    return { plate, cs };
  }
  /** Help: under every coin, how much there is so far. */
  private runningTotal(plate: HTMLElement, cs: number[]) {
    let s = 0;
    plate.querySelectorAll(".coin").forEach((c, i) => {
      s += cs[i];
      if (!c.querySelector("b")) c.append(el("b", "", String(s)));
    });
  }

  private coins() {
    const n = this.level < 10 ? int(4, 10) : int(9, 20);
    const { plate, cs } = this.pile(n);
    this.answer = n;
    this.write("?");
    this.prompt = [voice.game("coins")];
    this.after = sayNum(n);
    this.play.append(plate);
    this.help = () => this.runningTotal(plate, cs);
  }

  private enough() {
    const max = this.level < 10 ? 10 : 20;
    const [cp, price] = this.item(max);
    const have = Math.max(1, Math.min(max, price + pick([-3, -2, -1, 0, 1, 2])));
    const { plate, cs } = this.pile(have);
    const yes = have >= price;
    this.eq.classList.add("hide");
    this.prompt = [voice.game("enough")];
    this.after = sayNum(have);
    this.token = () => picture(cp);
    const ctl = el("div", "m-ctl");
    const btns = pack(this.ctx.lang).clock.yes.map((t, i) => {
      const b = this.button(t, "word", () => ((i === 0) === yes ? void this.solved(b) : this.wrong()));
      ctl.append(b);
      return b;
    });
    const side = el("div", "pay-side");
    side.append(plate, ctl);
    this.play.append(this.goods(cp, price), side);
    this.own = (code, d) => {
      const i = code === "ArrowLeft" || d === 1 ? 0 : code === "ArrowRight" || d === 2 ? 1 : -1;
      if (i >= 0) (i === 0) === yes ? void this.solved(btns[i]) : this.wrong();
      return true;
    };
    this.help = () => this.runningTotal(plate, cs);
  }

  private both() {
    const max = this.level < 10 ? 6 : 10;
    const [a, p] = this.item(max);
    const [b, q] = this.item(this.level < 10 ? Math.max(3, 10 - p) : 10, a);
    this.answer = p + q;
    this.write(p, "+", q, "=", "?");
    this.prompt = [voice.game("both")];
    this.after = [...sayNum(p), voice.game("plus"), ...sayNum(q), voice.game("equals"), ...sayNum(p + q)];
    this.play.append(this.goods(a, p), el("div", "sign-t big-plus", "+"), this.goods(b, q));
    this.help = () => {
      const row = el("div", "plate");
      const cs = [...Array<number>(p).fill(1), ...Array<number>(q).fill(1)];
      row.append(...cs.map((c) => coin(c)));
      this.play.replaceChildren(row);
      this.runningTotal(row, cs);
    };
  }

  private change() {
    const paid = this.level < 24 ? 10 : 20;
    const [cp, base] = this.item(paid === 10 ? 9 : 19);
    const price = Math.min(paid - 1, base);
    this.answer = paid - price;
    this.write(paid, "−", price, "=", "?");
    this.prompt = [...sayNum(paid), voice.game("minus"), ...sayNum(price), voice.game("change")];
    this.after = [...sayNum(paid), voice.game("minus"), ...sayNum(price), voice.game("equals"), ...sayNum(this.answer)];
    const purse = el("div", "plate");
    purse.append(...Array.from({ length: paid / 10 }, () => coin(10)));
    this.play.append(this.goods(cp, price), purse);
    // give change the way a shopkeeper does: count on from the price
    this.help = () => {
      const row = el("div", "plate");
      for (let i = price + 1; i <= paid; i++) {
        const c = coin(1);
        c.append(el("b", "", String(i)));
        row.append(c);
      }
      this.play.replaceChildren(this.goods(cp, price), row);
    };
  }
}
