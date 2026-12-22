/**
 * The encyclopedia: a picture that explains how something works (car, planets, body).
 *  where – hear the name and what it does, find it       label – read the name, find it
 *  ask   – a riddle about what a part does               fix   – something happened: which part?
 *  chain – show the way in order, or build it step by step from cards; then the picture comes to life
 * A wrong tap is a small lesson too: the voice tells what was tapped.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, center, shuffle } from "./common";
import { content, pack, voice, type TopicId } from "../content";
import { DRAWINGS } from "../topics";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";
import { levelUp, pickNext, review } from "../learn";
import { wordEl } from "./read";

type Kind = "where" | "label" | "ask" | "fix" | "chain";

export class KnowGame extends BaseGame {
  kbdMode = null;
  private head!: HTMLElement;
  private svg!: SVGSVGElement;
  private kind: Kind = "where";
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
    this.later(() => this.next(), 300);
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

  private next() {
    const lv = progress.levels[`${this.topic}:${this.ctx.lang}`] ?? 0;
    const plan: Kind[] = lv < 6 ? ["where", "where", "label", "ask", "chain"] : lv < 14 ? ["label", "ask", "label", "fix", "chain"] : ["ask", "label", "fix", "ask", "chain"];
    this.kind = plan[this.n % plan.length];
    this.n++;
    this.misses = 0;
    this.head.classList.remove("right");
    this.svg.classList.remove("run", "assemble");
    this.svg.querySelectorAll(".built").forEach((x) => x.classList.remove("built"));
    this.tray.replaceChildren();
    this.svg.querySelectorAll(".hint, .tapped, .focus, .num").forEach((x) => (x.classList.contains("num") ? x.remove() : x.classList.remove("hint", "tapped", "focus")));
    const { lang } = this.ctx;
    const t = this.topic;
    const all = content.topics[t].parts;
    const score = (id: string) => progress.seen[`kn:${t}:${id}`] ?? 0;
    if (this.kind === "chain") {
      this.want = [...content.topics[t].chain];
      this.prompt = [voice.chainAsk(t)];
      this.head.replaceChildren(el("div", "read-line", this.T.ask));
      this.key_ = "";
      if (content.topics[t].assemble) this.cards();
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
      this.prompt = this.kind === "where" ? [voice.partWhere(t, id)] : this.kind === "ask" ? [voice.partAsk(t, id)] : [voice.game("partHere")];
      this.head.replaceChildren(this.kind === "ask" ? el("div", "read-line", p.ask) : wordEl({ syl: [p.label] }));
    }
    this.busy = false;
    say(lang, this.prompt);
    this.arm();
  }

  /** Building from cards: the picture starts empty, every right card adds its part. */
  private cards() {
    this.svg.classList.add("assemble");
    shuffle(content.topics[this.topic].chain).forEach((id, i) => {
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
      if (!building) this.number(id, content.topics[t].chain.length - this.want.length);
      sfx.note(content.topics[t].chain.length - this.want.length);
      if (this.want.length) {
        void say(lang, [voice.part(t, id)]);
        return;
      }
    }
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    sfx.chime();
    this.ctx.mascot("happy");
    this.head.classList.add("right");
    const right = this.misses === 0;
    if (this.key_) {
      if (right) progress.seen[this.key_] = (progress.seen[this.key_] ?? 0) + 1;
      review(`${lang}:${this.key_}`, right);
    }
    levelUp(this.topic, lang, right);
    save();
    if (this.kind === "chain") {
      this.svg.classList.remove("assemble");
      this.tray.replaceChildren();
      this.svg.classList.add("run");
      await say(lang, [voice.chainEnd(t)]);
      if (!(await this.wait(1500))) return;
    } else {
      await say(lang, [voice.part(t, id)]);
      if (!(await this.wait(450))) return;
    }
    await this.ctx.reward(x, y);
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
    if (this.busy) return;
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    const step = n && (this.tray.children[Number(n[1]) - 1] as HTMLElement | undefined);
    if (step) return void this.tap(step.dataset.step!);
    const ids = content.topics[this.topic].parts;
    if (hit.code.startsWith("Arrow")) {
      this.focus = (this.focus + (/Right|Down/.test(hit.code) ? 1 : -1) + ids.length) % ids.length;
      this.svg.querySelectorAll(".focus").forEach((x) => x.classList.remove("focus"));
      this.parts(ids[this.focus]).forEach((p) => p.classList.add("focus"));
      sfx.pop();
    } else if (/^(Enter|NumpadEnter|Space)$/.test(hit.code) && this.focus >= 0) void this.tap(ids[this.focus]);
  }
}
