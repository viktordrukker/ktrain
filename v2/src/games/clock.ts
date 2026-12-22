/**
 * "The clock": hands that can be turned. The hour hand creeps along with the minute hand, as in a real clock.
 *  read  – what time is it?        set – turn the hands to a time that is written in words
 *  later – what time will it be in two hours? The hands can be turned to find out.
 */
import { el, pick } from "./common";
import { pack, voice } from "../content";
import { say, sfx } from "../audio";
import { AnswerGame, int } from "./answer";

type Kind = "read" | "set" | "later";
const NS = "http://www.w3.org/2000/svg";

export class ClockGame extends AnswerGame {
  protected game = "clock" as const;
  private last?: Kind;
  private t = 0; // minutes from twelve, 0..719

  protected make() {
    const lv = this.level;
    const kinds: Kind[] = lv < 3 ? ["read", "set"] : lv < 18 ? ["read", "set", "later"] : ["read", "set", "later", "later"];
    const k = (this.last = pick(kinds.filter((x) => x !== this.last)));
    this.play.classList.add("clock", `m-${k}`);
    const h = int(1, 12);
    const half = lv >= 8 && k !== "later" && Math.random() < 0.6;
    const { lang } = this.ctx;
    const words = half ? pack(lang).clock.half[h - 1] : pack(lang).clock.hour[h - 1];
    const clip = half ? voice.half(h) : voice.hour(h);
    this.ctx.kbd?.el.classList.toggle("still", k === "set");
    this.token = () => el("span", "tok", k === "later" ? `${this.typedHour}:00` : `${h}:${half ? "30" : "00"}`);
    if (k === "read") {
      this.t = (h % 12) * 60 + (half ? 30 : 0);
      this.answer = h;
      this.write("?", half ? ":30" : ":00");
      this.prompt = [voice.game("clockRead")];
      this.after = [clip];
      this.dial(false);
      this.help = () => {
        this.play.querySelector("svg")!.classList.add("tip");
        void say(lang, [voice.game("clockHelp")]);
      };
    } else if (k === "set") {
      this.answer = (h % 12) * 60 + (half ? 30 : 0);
      this.eq.classList.add("text");
      this.eq.replaceChildren(el("div", "read-line", words.replace(/\.$/, "")));
      if (lv < 14) this.eq.append(el("span", "num-t", `${h}:${half ? "30" : "00"}`));
      this.prompt = [voice.game("clockSet"), clip];
      this.after = [clip];
      do this.t = int(0, 11) * 60;
      while (this.t === this.answer);
      this.dial(true, lv < 8 ? 60 : 30);
      this.help = () => {
        this.play.querySelector("svg")!.classList.add("tip");
        this.write(`${h}:${half ? "30" : "00"}`);
        void say(lang, [voice.game("clockHelp")]);
      };
    } else {
      const n = lv < 10 ? int(1, 2) : int(1, 3);
      const to = ((h + n - 1) % 12) + 1;
      this.t = (h % 12) * 60;
      this.answer = (to % 12) * 60;
      this.write(`${h}:00`, "+", n, "=", "?", ":00");
      this.prompt = [voice.hour(h), voice.later(n)];
      this.after = [voice.hour(to)];
      this.dial(true, 60);
      this.typedHour = to;
      this.help = () => {
        this.play.querySelector("svg")!.classList.add("tip");
        this.ghost(h, n);
      };
    }
  }
  private typedHour = 0;

  /** For "later" she may type the hour or turn the hands; both mean the same answer. */
  protected check(n: number) {
    if (this.last === "later" && this.fromKeys) n = n === this.typedHour ? this.answer : -1;
    super.check(n);
  }
  private fromKeys = true;
  protected digits() {
    return this.last === "later" ? String(this.typedHour).length : String(this.answer).length;
  }
  protected shown() {
    return this.last === "later" ? String(this.typedHour) : this.last === "read" ? String(this.answer) : "";
  }

  private ghost(h: number, n: number) {
    const g = this.play.querySelector(".arcs")!;
    g.replaceChildren();
    for (let i = 0; i < n; i++) {
      const a = (((h + i) % 12) * 30 + 15 - 90) * (Math.PI / 180);
      const e = document.createElementNS(NS, "text");
      e.setAttribute("x", String(Math.cos(a) * 58));
      e.setAttribute("y", String(Math.sin(a) * 58 + 6));
      e.textContent = `+${i + 1}`;
      g.append(e);
    }
  }

  private dial(live: boolean, step = 60) {
    const nums = Array.from({ length: 12 }, (_, i) => {
      const a = ((i + 1) * 30 - 90) * (Math.PI / 180);
      return `<text class="n" x="${(Math.cos(a) * 74).toFixed(1)}" y="${(Math.sin(a) * 74 + 7).toFixed(1)}">${i + 1}</text>`;
    }).join("");
    const marks = Array.from({ length: 60 }, (_, i) => `<path d="M0 -90 V${i % 5 ? -87 : -84}" transform="rotate(${i * 6})" class="${i % 5 ? "min" : "five"}"/>`).join("");
    const box = el("div", "dial" + (live ? " live" : ""));
    box.innerHTML = `<svg viewBox="-104 -104 208 208" xmlns="${NS}"><circle r="102" class="rim"/><circle r="94" class="face"/>${marks}${nums}<g class="arcs"></g>
      <g class="hand hour"><path d="M0 12 V-34"/><path class="tip-a" d="M-8 -32 L0 -46 L8 -32 Z"/></g><g class="hand minute"><path d="M0 14 V-63"/></g><circle r="6.5" class="pin"/></svg>`;
    const svg = box.querySelector("svg")!;
    const [H, M] = [svg.querySelector<SVGGElement>(".hour")!, svg.querySelector<SVGGElement>(".minute")!];
    // angles keep growing, so that the hands never spin back through the whole dial
    let abs = this.t;
    const draw = () => {
      H.style.transform = `rotate(${abs * 0.5}deg)`;
      M.style.transform = `rotate(${abs * 6}deg)`;
      this.t = ((abs % 720) + 720) % 720;
      if (this.last === "later") this.setBox(this.t % 60 === 0 && abs !== start ? String(this.t / 60 || 12) : "");
    };
    const start = abs;
    const turn = (d: number) => {
      if (this.busy) return;
      abs += d;
      sfx.pop();
      draw();
      this.arm();
    };
    draw();
    this.play.append(box);
    if (!live) return;
    let mode: "h" | "m" | null = null;
    const at = (e: PointerEvent) => {
      const r = svg.getBoundingClientRect();
      const x = e.clientX - r.left - r.width / 2;
      const y = e.clientY - r.top - r.height / 2;
      return { deg: (Math.atan2(x, -y) * 180) / Math.PI, far: Math.hypot(x, y) / (r.width / 2) };
    };
    const move = (e: PointerEvent) => {
      if (!mode || this.busy) return;
      const { deg } = at(e);
      const period = mode === "h" ? 720 : 60;
      const want = (((deg / 360) * period) % period + period) % period;
      // the nearest moment with this position of the hand
      let d = want - (((abs % period) + period) % period);
      if (d > period / 2) d -= period;
      if (d < -period / 2) d += period;
      const snap = mode === "h" ? step : 5;
      const next = Math.round((abs + d) / snap) * snap;
      if (next === abs) return;
      abs = next;
      if (abs % step === 0) sfx.note(3);
      draw();
      this.arm();
    };
    svg.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      svg.setPointerCapture(e.pointerId);
      mode = at(e).far < 0.62 ? "h" : "m";
      move(e);
    });
    svg.addEventListener("pointermove", move);
    svg.addEventListener("pointerup", () => {
      mode = null;
      abs = Math.round(abs / 5) * 5;
      draw();
    });
    const done = () => {
      this.fromKeys = false;
      this.check(this.t);
      this.fromKeys = true;
    };
    const ctl = el("div", "m-ctl clock-ctl");
    ctl.append(this.button("↺", "", () => turn(-step)), this.button("↻", "", () => turn(step)), this.button("✓", "ok", done));
    this.play.append(ctl);
    this.own = (code, d) => {
      if (code === "ArrowRight" || code === "ArrowUp") turn(step);
      else if (code === "ArrowLeft" || code === "ArrowDown") turn(-step);
      else if (/Enter|Space/.test(code)) done();
      else return this.last === "set" && d !== null;
      return true;
    };
  }
}
