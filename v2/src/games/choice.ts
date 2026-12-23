/**
 * Base for "choose one of a few cards". Answer by tapping a card or pressing 1-4 (or arrows + Enter).
 * A wrong card does nothing at all. Resting on a card says its name; if she waits long, the task is repeated, then the answer lights up.
 */
import type { KeyHit } from "../input";
import type { KbdMode } from "../keyboard";
import { BaseGame, el, shuffle, pick, center, somePraise } from "./common";
import { type ColorItem, type ShapeItem, content, voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";
import { level, levelUpKey, review } from "../learn";
import { listened } from "../names";

export interface Round {
  id: string; // progress key
  prompt: string[];
  options: HTMLElement[];
  correct: number;
  after: string[];
  praise?: boolean; // false: the "after" line already says enough
  header?: HTMLElement;
  rows?: boolean; // wide cards for written words
  names?: (i: number) => string[]; // what a card says when the mouse or a finger rests on it
  tip?: string[]; // where to look, if she waits
  token?: Element; // for the row on top; by default the right card
}

const SHAPE_SVG: Record<string, string> = {
  circle: '<circle cx="50" cy="50" r="42"/>',
  square: '<rect x="10" y="10" width="80" height="80" rx="12"/>',
  triangle: '<path d="M50 8 L93 88 L7 88 Z" stroke-linejoin="round"/>',
  star: '<path d="M50 5 L61 37 L95 38 L68 59 L78 92 L50 72 L22 92 L32 59 L5 38 L39 37 Z" stroke-linejoin="round"/>',
  heart: '<path d="M50 88 C10 60 5 35 22 20 C35 9 47 16 50 27 C53 16 65 9 78 20 C95 35 90 60 50 88 Z"/>',
};

export function shapeEl(id: string, color: string): HTMLElement {
  const d = el("div", "shape");
  d.innerHTML = `<svg viewBox="0 0 100 100" fill="${color}" stroke="rgba(0,0,0,.18)" stroke-width="3">${SHAPE_SVG[id]}</svg>`;
  return d;
}

/** The right card for the row on top; written words keep their colours. */
function small(o?: HTMLElement): Element | undefined {
  const c = o?.cloneNode(true) as HTMLElement | undefined;
  c?.classList.toggle("tok", c.classList.contains("read-word"));
  return c;
}

export abstract class ChoiceGame extends BaseGame {
  kbdMode: KbdMode | null = null;
  protected round: Round | null = null;
  private busy = false;
  private focusIdx = -1;
  private wrap!: HTMLElement;
  private head!: HTMLElement;
  private grid!: HTMLElement;
  protected misses = 0;
  private idleTimer = 0;
  private waits = 0;
  protected abstract levelKey: string;
  protected abstract make(level: number): Round;

  protected get level() {
    return level(this.levelKey);
  }

  protected begin() {
    this.wrap = el("div", "choice-wrap");
    this.head = el("div", "choice-head");
    this.grid = el("div", "choice-grid");
    this.wrap.append(this.head, this.grid);
    this.ctx.stage.append(this.wrap);
    this.later(() => this.next(), 300);
  }

  stop() {
    clearTimeout(this.idleTimer);
    super.stop();
  }

  private next() {
    this.busy = false;
    this.misses = this.waits = 0;
    this.focusIdx = -1;
    const r = this.make(this.level);
    this.round = r;
    this.head.replaceChildren(...(r.header ? [r.header] : []));
    this.head.classList.toggle("empty", !r.header);
    this.grid.replaceChildren();
    this.grid.dataset.n = String(r.options.length);
    this.grid.classList.toggle("rows", !!r.rows);
    r.options.forEach((o, i) => {
      const card = el("button", "choice-card pop-in");
      card.style.animationDelay = `${i * 90}ms`;
      const names = r.names?.(i) ?? [];
      if (names.length) card.dataset.say = names.join(" ");
      card.append(o, el("span", "badge", String(i + 1)));
      card.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.answer(i);
      });
      this.grid.append(card);
    });
    say(this.ctx.lang, r.prompt);
    this.armIdle();
  }

  private armIdle() {
    clearTimeout(this.idleTimer);
    this.idleTimer = window.setTimeout(() => {
      if (!this.alive || this.busy || !this.round) return;
      // she looks for a long time: once more what to do, then where to look, then the answer itself
      this.waits++;
      if (this.waits > 2) this.cards()[this.round.correct]?.classList.add("glow");
      say(this.ctx.lang, this.waits === 2 && this.round.tip ? this.round.tip : this.round.prompt);
      this.armIdle();
    }, 10000);
  }

  private cards() {
    return [...this.grid.children] as HTMLElement[];
  }

  key(hit: KeyHit) {
    if (!this.round || this.busy) return;
    const n = this.round.options.length;
    const m = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (m && Number(m[1]) <= n) return this.answer(Number(m[1]) - 1);
    if (hit.code === "ArrowRight" || hit.code === "ArrowDown") this.moveFocus(1);
    else if (hit.code === "ArrowLeft" || hit.code === "ArrowUp") this.moveFocus(-1);
    else if ((hit.code === "Space" || hit.code === "Enter" || hit.code === "NumpadEnter") && this.focusIdx >= 0) this.answer(this.focusIdx);
    else {
      sfx.pop();
    }
  }

  private moveFocus(d: number) {
    const cs = this.cards();
    this.focusIdx = (this.focusIdx + d + cs.length) % cs.length;
    cs.forEach((c, i) => c.classList.toggle("focus", i === this.focusIdx));
    sfx.note(this.focusIdx + 3);
  }

  hint() {
    if (this.busy || !this.round) return;
    if (this.round.tip && !this.waits) void say(this.ctx.lang, this.round.tip);
    this.waits = Math.max(this.waits, 1);
    this.cards()[this.round.correct]?.classList.add("glow");
  }

  /** A miss, whatever way the answer was given: only remembered, never shown. */
  protected missed() {
    this.misses++;
    this.ctx.miss();
  }

  private async answer(i: number) {
    const r = this.round;
    if (!r || this.busy) return;
    const card = this.cards()[i];
    if (i !== r.correct) return listened() ? undefined : this.missed();
    card.classList.add("right");
    this.cards().forEach((c, j) => j !== i && c.classList.add("fade"));
    await this.solved(card, [...r.after, ...somePraise(this.ctx.lang)]);
  }

  protected async solved(at: Element, after: string[]) {
    const r = this.round!;
    this.busy = true;
    clearTimeout(this.idleTimer);
    stopVoice();
    at.classList.add("right");
    const [x, y] = center(at);
    sfx.chime();
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    const right = this.misses === 0;
    if (r.id.includes(":")) review(`${this.ctx.lang}:${r.id}`, right);
    if (right) progress.seen[r.id] = (progress.seen[r.id] ?? 0) + 1;
    levelUpKey(this.levelKey, right);
    save();
    await say(this.ctx.lang, after, { gap: 180 });
    if (!(await this.wait(350))) return;
    await this.ctx.reward(x, y, r.token ?? small(r.options[r.correct]));
    if (this.alive) this.next();
  }
}

// ------------------------------------------------------------------ "Think!"

/** Patterns that go on, and tables where every row and column follows a rule. */
export class LogicGame extends ChoiceGame {
  protected get levelKey() {
    return `logic:${this.ctx.lang}`;
  }

  protected make(level: number): Round {
    const kind = pick(level < 10 ? ["next", "table", "odd"] : level < 22 ? ["next", "table", "square", "weigh", "odd"] : ["next", "square", "square", "weigh", "odd"]);
    if (kind === "weigh") return this.weigh(level);
    if (kind === "odd") return this.odd();
    return kind === "next" ? this.next_(level) : kind === "table" ? this.table() : this.square();
  }

  private next_(level: number): Round {
    // shapes with colours: two things change at once later on
    const [a, b, c] = shuffle(content.shapes).slice(0, 3);
    const [x, y, z] = shuffle(content.colors).slice(0, 3);
    const items = level < 10 ? [[a, x], [b, y], [c, z]] as const : [[a, x], [a, y], [b, x]] as const;
    const pat = pick(level < 6 ? [[0, 1, 1], [0, 1, 2]] : [[0, 1, 1], [0, 1, 2], [0, 0, 1, 1], [0, 1, 2, 1], [0, 0, 1, 2]]);
    const len = pat.length + 2 + Math.floor(Math.random() * 2);
    const show = (i: number) => shapeEl(items[pat[i % pat.length]][0].id, items[pat[i % pat.length]][1].hex);
    const header = el("div", "pattern");
    for (let i = 0; i < len; i++) header.append(show(i));
    header.append(el("div", "pattern-q", "?"));
    const want = pat[len % pat.length];
    const opts = shuffle([0, 1, 2]);
    return {
      id: `next:${pat.join("")}`, prompt: [voice.game("next")], header,
      options: opts.map((k) => shapeEl(items[k][0].id, items[k][1].hex)), names: (i) => [voice.shapeName(items[opts[i]][0]), voice.colorName(items[opts[i]][1])], correct: opts.indexOf(want), after: [voice.shapeName(items[want][0])], tip: [voice.game("tipNext")],
    };
  }

  /** 2x2: rows share a shape, columns share a colour. */
  private table(): Round {
    const S = shuffle(content.shapes).slice(0, 2);
    const C = shuffle(content.colors).slice(0, 2);
    return this.grid2(S.flatMap((s) => C.map((c) => ({ s, c }))), 2);
  }

  /** 3x3: every row and every column has each shape and each colour once. */
  private square(): Round {
    const S = shuffle(content.shapes).slice(0, 3);
    const C = shuffle(content.colors).slice(0, 3);
    return this.grid2(Array.from({ length: 9 }, (_, i) => ({ s: S[(Math.floor(i / 3) + (i % 3)) % 3], c: C[(Math.floor(i / 3) * 2 + (i % 3)) % 3] })), 3);
  }

  private grid2(cells: { s: ShapeItem; c: ColorItem }[], n: number): Round {
    const hole = Math.floor(Math.random() * cells.length);
    const t = cells[hole];
    const header = el("div", `matrix m${n}`);
    cells.forEach(({ s, c }, i) => {
      const d = el("div", "matrix-cell");
      d.append(i === hole ? el("div", "pattern-q", "?") : shapeEl(s.id, c.hex));
      header.append(d);
    });
    const same = (a: typeof t, b: typeof t) => a.s === b.s && a.c === b.c;
    const all = cells.flatMap(({ s }) => cells.map(({ c }) => ({ s, c }))).filter((o) => !same(o, t));
    const wrong: (typeof t)[] = [];
    for (const o of shuffle(all).sort((a, b) => Number(b.s === t.s || b.c === t.c) - Number(a.s === t.s || a.c === t.c))) if (wrong.length < 3 && !wrong.some((w) => same(w, o))) wrong.push(o);
    const opts = shuffle([t, ...wrong]);
    return { id: `table${n}`, prompt: [voice.game("missing")], header, options: opts.map((o) => shapeEl(o.s.id, o.c.hex)), names: (i) => [voice.shapeName(opts[i].s), voice.colorName(opts[i].c)], correct: opts.indexOf(t), after: [voice.shapeName(t.s), voice.colorName(t.c)], tip: [voice.game("tipTable")] };
  }

  /** A is heavier than B, B is heavier than C: nobody has weighed A against C. */
  private weigh(level: number): Round {
    const n = level < 26 ? 3 : 4;
    const S = shuffle(content.shapes).slice(0, n);
    const C = shuffle(content.colors.filter((c) => c.id !== "white")).slice(0, n);
    const things = S.map((s, i) => ({ s, c: C[i] })); // from heavy to light
    const header = el("div", "weigh");
    const pairs = shuffle(Array.from({ length: n - 1 }, (_, i) => i));
    for (const i of pairs) {
      const flip = Math.random() < 0.5;
      const d = el("div", `paper weigh-pair ${flip ? "right-down" : "left-down"}`);
      const [l, r] = flip ? [things[i + 1], things[i]] : [things[i], things[i + 1]];
      const beam = el("div", "weigh-beam");
      beam.append(shapeEl(l.s.id, l.c.hex), shapeEl(r.s.id, r.c.hex));
      d.append(beam, el("div", "weigh-post"));
      header.append(d);
    }
    const max = Math.random() < 0.5;
    const want = max ? 0 : n - 1;
    const opts = shuffle(things.map((_, i) => i));
    return {
      id: `weigh${n}`, prompt: [voice.game(max ? "weighMax" : "weighMin")], header, options: opts.map((i) => shapeEl(things[i].s.id, things[i].c.hex)), names: (i) => [voice.shapeName(things[opts[i]].s), voice.colorName(things[opts[i]].c)], correct: opts.indexOf(want),
      after: [voice.shapeName(things[want].s)], tip: [voice.game("weighTip")],
    };
  }

  /** Three are alike in one way only; the other property is different everywhere, so it cannot be the rule. */
  private odd(): Round {
    const byShape = Math.random() < 0.5;
    const S = shuffle(content.shapes);
    const C = shuffle(content.colors.filter((c) => c.id !== "white"));
    const items = byShape ? [0, 1, 2, 3].map((i) => ({ s: i ? S[0] : S[1], c: C[i] })) : [0, 1, 2, 3].map((i) => ({ s: S[i], c: i ? C[0] : C[1] }));
    const opts = shuffle([0, 1, 2, 3]);
    return { id: byShape ? "odd:shape" : "odd:colour", prompt: [voice.game("odd")], options: opts.map((i) => shapeEl(items[i].s.id, items[i].c.hex)), names: (i) => [voice.shapeName(items[opts[i]].s), voice.colorName(items[opts[i]].c)], correct: opts.indexOf(0), after: [byShape ? voice.shapeName(items[0].s) : voice.colorName(items[0].c)], tip: [voice.game("oddTip")] };
  }
}
