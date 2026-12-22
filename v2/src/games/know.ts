/**
 * The encyclopedia: a picture that explains how something works (car, planets, body, house).
 *  fix   – something happened: which part?               why   – a question about the reason, three possible answers
 *  ask   – a riddle about what a part does               label – read the name, find it
 *  chain – follow the power, the water, the air in order, or build step by step from cards; then the picture comes to life
 * The first visit is a lesson: the picture explains itself part by part, and only then come the questions.
 * Nothing is asked by name alone: she knows what a wheel is. A wrong tap is a small lesson: the voice tells what was tapped,
 * and a wrong reason gets something to think about, not "no".
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, shuffle } from "./common";
import { content, pack, voice, type TopicId, type WhyKey } from "../content";
import { DRAWINGS, partIcon } from "../topics";
import { say, speaks, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { firstTimes } from "../hand";
import { progress, save } from "../store";
import { levelUp, pickNext, review } from "../learn";
import { wordEl } from "./read";

type Kind = "why" | "label" | "ask" | "fix" | "chain";

export class KnowGame extends BaseGame {
  kbdMode = null;
  private head!: HTMLElement;
  private svg!: SVGSVGElement;
  private kind: Kind = "fix";
  private i = 0; // which chain, puzzle or question
  private want: string[] = [];
  private prompt: string[] = [];
  private key_ = "";
  private n = 0;
  private misses = 0;
  private busy = true;
  private focus = -1;
  private last = "";
  private idle = 0;
  private tray!: HTMLElement;

  constructor(private topic: TopicId) {
    super();
  }

  protected begin() {
    const wrap = el("div", `know know-${this.topic}`);
    this.head = el("div", "paper know-head");
    const box = el("div", "know-pic");
    const d = DRAWINGS[this.topic];
    box.innerHTML = `<svg viewBox="${d.box}" xmlns="http://www.w3.org/2000/svg">${d.svg}</svg>`;
    this.svg = box.querySelector("svg")!;
    this.svg.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const p = (e.target as Element).closest<SVGGElement>("[data-part]");
      if (p) void this.tap(p.dataset.part!);
    });
    this.tray = el("div", "know-tray");
    wrap.append(this.head, box, this.tray);
    this.ctx.stage.append(wrap);
    const again = el("button", "paper lesson-btn");
    again.append(el("i"));
    again.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (!this.go && !this.busy) void this.lesson();
    });
    wrap.append(again);
    this.later(() => (firstTimes(`lesson:${this.topic}`, 1) ? void this.lesson() : this.next()), 300);
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private get T() {
    return pack(this.ctx.lang).topics[this.topic];
  }
  private parts(id: string) {
    return this.svg.querySelectorAll<SVGGElement>(`[data-part="${id}"]`);
  }

  private go: (() => void) | null = null;

  /** Part after part in the order in which things happen; then the whole thing runs. She turns the pages. */
  private async lesson() {
    const { lang } = this.ctx;
    const t = this.topic;
    const C = content.topics[t];
    this.busy = true;
    clearTimeout(this.idle);
    this.svg.querySelectorAll(".num").forEach((x) => x.remove());
    this.svg.querySelectorAll(".hint, .tapped, .focus, .about, .built").forEach((x) => x.classList.remove("hint", "tapped", "focus", "about", "built"));
    this.svg.classList.remove("run");
    this.svg.classList.toggle("assemble", C.assemble);
    this.head.classList.remove("right");
    const on = el("button", "paper m-btn ok lesson-next", "▶");
    this.tray.replaceChildren(on);
    const page = async (text: (string | Node)[], clips: string[]) => {
      const line = el("div", "read-line");
      line.append(...text);
      this.head.replaceChildren(line);
      const said = speaks() ? say(lang, clips) : Promise.resolve(true); // the text is on the page already
      await new Promise<void>((r) => {
        this.go = r;
        on.onpointerdown = (e) => (e.preventDefault(), r());
        void said.then(() => this.later(r, speaks() ? 1200 : 9000));
      });
      this.go = null;
      stopVoice();
      sfx.pop();
    };
    const chain = C.chains[0];
    for (const [i, id] of chain.entries()) {
      this.parts(id).forEach((p) => p.classList.add("built", "about"));
      if (!C.assemble) this.number(id, i + 1);
      progress.seen[`pt:${t}:${id}`] = (progress.seen[`pt:${t}:${id}`] ?? 0) + 1;
      const p = this.T.parts[id];
      await page([el("b", "", `${p.name}. `), p.does], [voice.part(t, id)]);
      if (!this.alive) return;
      this.parts(id).forEach((x) => x.classList.remove("about"));
    }
    this.svg.classList.remove("assemble");
    this.svg.classList.add("run");
    await page([this.T.chains[0].end], [voice.chainEnd(t, 0)]);
    if (!this.alive) return;
    save();
    this.next();
  }

  private next() {
    const lv = progress.levels[`${this.topic}:${this.ctx.lang}`] ?? 0;
    const plan: Kind[] = lv < 10 ? ["fix", "why", "chain", "ask", "why", "label"] : ["why", "fix", "chain", "why", "fix", "ask"];
    this.kind = plan[this.n % plan.length];
    this.n++;
    this.misses = 0;
    this.head.classList.remove("right");
    this.svg.classList.remove("run", "assemble");
    this.svg.querySelectorAll(".built").forEach((x) => x.classList.remove("built"));
    this.tray.replaceChildren();
    this.svg.querySelectorAll(".hint, .tapped, .focus, .num, .about").forEach((x) => (x.classList.contains("num") ? x.remove() : x.classList.remove("hint", "tapped", "focus", "about")));
    const { lang } = this.ctx;
    const t = this.topic;
    const all = content.topics[t].parts;
    const score = (id: string) => progress.seen[`kn:${t}:${id}`] ?? 0;
    if (this.kind === "chain") {
      const C = content.topics[t].chains;
      const i = (this.i = pickNext([...C.keys()], (k) => `${lang}:ch:${t}:${k}`, (k) => progress.seen[`ch:${t}:${k}`] ?? 0));
      this.want = [...C[i]];
      this.prompt = [voice.chainAsk(t, i)];
      this.head.replaceChildren(el("div", "read-line", this.T.chains[i].ask));
      this.key_ = `ch:${t}:${i}`;
      if (content.topics[t].assemble && i === 0) this.cards();
    } else if (this.kind === "why") {
      const W = content.topics[t].why;
      const i = (this.i = pickNext([...W.keys()], (k) => `${lang}:why:${t}:${k}`, (k) => progress.seen[`why:${t}:${k}`] ?? 0));
      this.want = [W[i]];
      this.head.replaceChildren(el("div", "read-line", this.T.why[i].q));
      this.key_ = `why:${t}:${i}`;
      const order = this.reasons();
      this.prompt = [voice.why(t, i), ...order.map((k) => voice.whyOption(t, i, k))];
      this.parts(W[i]).forEach((p) => p.classList.add("about"));
    } else if (this.kind === "fix") {
      const F = content.topics[t].fix;
      const i = pickNext([...F.keys()], (k) => `${lang}:fix:${t}:${k}`, (k) => progress.seen[`fix:${t}:${k}`] ?? 0);
      this.want = [F[i]];
      this.prompt = [voice.fix(t, i)];
      this.head.replaceChildren(el("div", "read-line", this.T.fix[i]));
      this.key_ = `fix:${t}:${i}`;
    } else {
      const id = (this.last = pickNext(all, (x) => `${lang}:kn:${t}:${x}`, score, this.last));
      this.want = [id];
      this.key_ = `kn:${t}:${id}`;
      const p = this.T.parts[id];
      this.prompt = this.kind === "ask" ? [voice.partAsk(t, id)] : [voice.game("partHere")];
      this.head.replaceChildren(this.kind === "ask" ? el("div", "read-line", p.ask) : wordEl({ syl: [p.label] }));
    }
    this.busy = false;
    say(lang, this.prompt, this.kind === "why" ? { gap: 350 } : undefined);
    this.arm();
  }

  /** Three possible reasons to read or to listen to. */
  private reasons(): WhyKey[] {
    const order = shuffle<WhyKey>(["a", "b", "c"]);
    order.forEach((k, n) => {
      const b = el("button", "paper why-card");
      b.dataset.k = k;
      b.append(el("span", "badge", String(n + 1)), el("span", "", this.T.why[this.i][k]));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        void this.reason(k, b);
      });
      this.tray.append(b);
    });
    return order;
  }

  private async reason(k: WhyKey, card: HTMLElement) {
    if (this.busy || card.classList.contains("used")) return;
    this.arm();
    const { lang } = this.ctx;
    const [t, i] = [this.topic, this.i];
    if (k !== "a") {
      this.misses++;
      this.ctx.miss();
      sfx.boop();
      this.ctx.mascot("think");
      card.classList.add("used");
      return void say(lang, [voice.whyHint(t, i)]);
    }
    this.busy = true;
    clearTimeout(this.idle);
    card.classList.add("right");
    this.tray.querySelectorAll(".why-card:not(.right)").forEach((x) => x.classList.add("used"));
    const [x, y] = center(card);
    fx.ring(x, y);
    this.head.replaceChildren(el("div", "read-line", this.T.why[i].because));
    this.score();
    await say(lang, [voice.because(t, i)]);
    if (!(await this.wait(700))) return;
    await this.ctx.reward(x, y, partIcon(t, this.want[0]));
    if (this.alive) this.next();
  }

  /** Solved: joy, memory and level. */
  private score() {
    stopVoice();
    sfx.chime();
    this.ctx.mascot("happy");
    this.head.classList.add("right");
    const right = this.misses === 0;
    if (right) progress.seen[this.key_] = (progress.seen[this.key_] ?? 0) + 1;
    review(`${this.ctx.lang}:${this.key_}`, right);
    levelUp(this.topic, this.ctx.lang, right);
    save();
  }

  /** Building from cards: the picture starts empty, every right card adds its part. */
  private cards() {
    this.svg.classList.add("assemble");
    shuffle(content.topics[this.topic].chains[0]).forEach((id, i) => {
      const b = el("button", "paper step-card");
      b.dataset.step = id;
      b.append(wordEl({ syl: [this.T.parts[id].label] }), el("span", "badge", String(i + 1)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        void this.tap(id);
      });
      this.tray.append(b);
    });
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      say(this.ctx.lang, this.prompt);
      this.arm();
    }, 15000);
  }

  private flash(id: string, cls: string) {
    this.parts(id).forEach((p) => {
      p.classList.remove(cls);
      void p.getBoundingClientRect();
      p.classList.add(cls);
    });
  }

  private async tap(id: string) {
    if (this.busy) return;
    this.arm();
    const { lang } = this.ctx;
    const t = this.topic;
    if (this.kind === "why") {
      // looking around while thinking is welcome
      this.flash(id, "tapped");
      this.later(() => this.parts(id).forEach((p) => p.classList.remove("tapped")), 1600);
      return void say(lang, [voice.part(t, id)]);
    }
    const building = this.svg.classList.contains("assemble");
    const card = this.tray.querySelector<HTMLElement>(`[data-step="${id}"]`);
    if (building && (!card || card.classList.contains("used"))) return void say(lang, [voice.part(t, id)]);
    if (id !== this.want[0]) {
      this.misses++;
      this.ctx.miss();
      sfx.boop();
      this.flash(id, "tapped");
      this.later(() => this.parts(id).forEach((p) => p.classList.remove("tapped")), 1600);
      this.ctx.mascot("think");
      if (building) {
        // not "wrong" but "too early": say why
        card!.classList.remove("shake");
        void card!.offsetWidth;
        card!.classList.add("shake");
        if (this.misses >= 3) this.tray.querySelector(`[data-step="${this.want[0]}"]`)?.classList.add("glow");
        return void say(lang, [voice.tooEarly(t, id)]);
      }
      if (this.misses >= 2) this.flash(this.want[0], "hint");
      void say(lang, [voice.part(t, id)]);
      return;
    }
    this.parts(id).forEach((p) => p.classList.remove("hint"));
    progress.seen[`pt:${t}:${id}`] = (progress.seen[`pt:${t}:${id}`] ?? 0) + 1;
    if (building) {
      this.parts(id).forEach((p) => p.classList.add("built"));
      card!.classList.add("used");
      card!.classList.remove("glow");
    }
    this.flash(id, "found");
    this.later(() => this.parts(id).forEach((p) => p.classList.remove("found")), 1800);
    const [x, y] = center(this.parts(id)[0]);
    fx.ring(x, y);
    if (this.kind === "chain") {
      this.want.shift();
      const n = content.topics[t].chains[this.i].length - this.want.length;
      if (!building) this.number(id, n);
      sfx.note(n);
      if (this.want.length) {
        void say(lang, [voice.part(t, id)]);
        return;
      }
    }
    this.busy = true;
    clearTimeout(this.idle);
    this.score();
    if (this.kind === "chain") {
      this.svg.classList.remove("assemble");
      this.tray.replaceChildren();
      this.svg.classList.add("run");
      this.head.replaceChildren(el("div", "read-line", this.T.chains[this.i].end));
      await say(lang, [voice.chainEnd(t, this.i)]);
      if (!(await this.wait(1500))) return;
    } else {
      await say(lang, [voice.part(t, id)]);
      if (!(await this.wait(450))) return;
    }
    await this.ctx.reward(x, y, partIcon(t, id));
    if (this.alive) this.next();
  }

  /** A numbered bead on a part of the chain. */
  private number(id: string, n: number) {
    const b = (this.parts(id)[0] as SVGGraphicsElement).getBBox();
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.setAttribute("class", "num");
    g.innerHTML = `<circle cx="${b.x + b.width / 2}" cy="${b.y + b.height / 2}" r="17"/><text x="${b.x + b.width / 2}" y="${b.y + b.height / 2 + 8}">${n}</text>`;
    this.svg.append(g);
  }

  key(hit: KeyHit) {
    if (this.go) return /^(Enter|NumpadEnter|Space|ArrowRight)$/.test(hit.code) ? this.go() : undefined;
    if (this.busy) return;
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    const step = n && (this.tray.children[Number(n[1]) - 1] as HTMLElement | undefined);
    if (step) return void step.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
    const ids = content.topics[this.topic].parts;
    if (hit.code.startsWith("Arrow")) {
      this.focus = (this.focus + (/Right|Down/.test(hit.code) ? 1 : -1) + ids.length) % ids.length;
      this.svg.querySelectorAll(".focus").forEach((x) => x.classList.remove("focus"));
      this.parts(ids[this.focus]).forEach((p) => p.classList.add("focus"));
      sfx.pop();
    } else if (/^(Enter|NumpadEnter|Space)$/.test(hit.code) && this.focus >= 0) void this.tap(ids[this.focus]);
  }
}
