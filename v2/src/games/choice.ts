/**
 * Picture-choice games for thinking and vocabulary. Answer by tapping a card or pressing 1-4
 * (or arrows + Space/Enter). No wrong-answer penalty: the card just shakes and the voice repeats.
 *
 *  VocabGame  "What is it?"  – words (animals, food, transport, things), colours, shapes.
 *  LogicGame  "Think!"       – odd one out, what comes next, biggest / smallest, where are more.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, pick, center, somePraise, pickLearning } from "./common";
import { type VocabItem, content, voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";
import { pickNext, review } from "../learn";

export interface Round {
  id: string; // progress key
  prompt: string[];
  options: HTMLElement[];
  correct: number;
  after: string[];
  praise?: boolean; // false: the "after" line already says enough
  header?: HTMLElement;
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

export function balloonEl(color: string): HTMLElement {
  const d = el("div", "shape balloon-shape");
  d.innerHTML = `<svg viewBox="0 0 100 130"><path d="M50 98 C48 110 56 116 50 128" stroke="#888" stroke-width="2.5" fill="none"/>
  <ellipse cx="50" cy="50" rx="38" ry="46" fill="${color}"/><path d="M45 95 L55 95 L50 88 Z" fill="${color}"/>
  <ellipse cx="36" cy="32" rx="8" ry="13" fill="rgba(255,255,255,.55)" transform="rotate(-25 36 32)"/></svg>`;
  return d;
}

const BRIGHT = content.colors.map((c) => c.hex);

export abstract class ChoiceGame extends BaseGame {
  kbdMode = null;
  protected round: Round | null = null;
  private busy = false;
  private focusIdx = -1;
  private wrap!: HTMLElement;
  private head!: HTMLElement;
  private grid!: HTMLElement;
  private misses = 0;
  private idleTimer = 0;
  protected abstract levelKey: string;
  protected abstract make(level: number): Round;

  protected get level() {
    return progress.levels[this.levelKey] ?? 0;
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
    this.misses = 0;
    this.focusIdx = -1;
    const r = this.make(this.level);
    this.round = r;
    this.head.replaceChildren(...(r.header ? [r.header] : []));
    this.head.classList.toggle("empty", !r.header);
    this.grid.replaceChildren();
    this.grid.dataset.n = String(r.options.length);
    r.options.forEach((o, i) => {
      const card = el("button", "choice-card pop-in");
      card.style.animationDelay = `${i * 90}ms`;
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
      say(this.ctx.lang, this.round.prompt);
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

  private async answer(i: number) {
    const r = this.round;
    if (!r || this.busy) return;
    this.armIdle();
    const card = this.cards()[i];
    if (i !== r.correct) {
      this.misses++;
      sfx.boop();
      this.ctx.miss();
      card.classList.remove("shake");
      void card.offsetWidth;
      card.classList.add("shake");
      this.ctx.mascot("oops");
      if (this.misses >= 2) this.cards()[r.correct].classList.add("glow");
      if (this.misses % 2 === 1) say(this.ctx.lang, r.prompt);
      return;
    }
    this.busy = true;
    clearTimeout(this.idleTimer);
    stopVoice();
    card.classList.add("right");
    this.cards().forEach((c, j) => j !== i && c.classList.add("fade"));
    const [x, y] = center(card);
    sfx.chime();
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    if (r.id.includes(":")) review(`${this.ctx.lang}:${r.id}`, this.misses === 0);
    if (this.misses === 0) {
      progress.seen[r.id] = (progress.seen[r.id] ?? 0) + 1;
      progress.levels[this.levelKey] = this.level + 1;
    }
    save();
    const rewarded = this.ctx.reward(x, y);
    await say(this.ctx.lang, [...r.after, ...(r.praise === false ? [] : somePraise(this.ctx.lang))], { gap: 180 });
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 400);
  }

}

// ------------------------------------------------------------------ helpers

const vocab = content.vocab;
const byCat = (cat: string) => vocab.filter((v) => v.cat === cat);
const cats = [...new Set(vocab.map((v) => v.cat))];
const seen = (id: string) => progress.seen[id] ?? 0;

function distractors(target: VocabItem, n: number, sameCat: boolean): VocabItem[] {
  const pool = vocab.filter((v) => v !== target && (sameCat ? v.cat === target.cat : v.cat !== target.cat));
  return shuffle(pool.length >= n ? pool : vocab.filter((v) => v !== target)).slice(0, n);
}

function placeAt<T>(items: T[], correct: T): { list: T[]; idx: number } {
  const list = shuffle([...items, correct]);
  return { list, idx: list.indexOf(correct) };
}

// ------------------------------------------------------------------ "What is it?"

export class VocabGame extends ChoiceGame {
  protected get levelKey() {
    return `vocab:${this.ctx.lang}`;
  }

  protected make(level: number): Round {
    const n = level < 8 ? 2 : level < 25 ? 3 : 4;
    const kind = level < 5 ? "word" : pick(["word", "word", "word", "color", "shape"]);
    if (kind === "color") {
      const target = pickLearning(content.colors, (c) => seen(`color:${c.id}`));
      const others = shuffle(content.colors.filter((c) => c !== target)).slice(0, n - 1);
      const { list, idx } = placeAt(others, target);
      return {
        id: `color:${target.id}`,
        prompt: [voice.colorWhere(target)],
        options: list.map((c) => balloonEl(c.hex)),
        correct: idx,
        after: [voice.colorName(target)],
      };
    }
    if (kind === "shape") {
      const target = pickLearning(content.shapes, (s) => seen(`shape:${s.id}`));
      const others = shuffle(content.shapes.filter((s) => s !== target)).slice(0, n - 1);
      const { list, idx } = placeAt(others, target);
      const colors = shuffle(BRIGHT);
      return {
        id: `shape:${target.id}`,
        prompt: [voice.shapeWhere(target)],
        options: list.map((s, i) => shapeEl(s.id, colors[i % colors.length])),
        correct: idx,
        after: [voice.shapeName(target)],
      };
    }
    const target = pickNext(vocab, (v) => `${this.ctx.lang}:v:${v.emoji}`, (v) => seen(`v:${v.emoji}`));
    const { list, idx } = placeAt(distractors(target, n - 1, level >= 15), target);
    return {
      id: `v:${target.emoji}`,
      prompt: [voice.vocabWhere(target)],
      options: list.map((v) => picture(v.emoji, "pic choice-pic")),
      correct: idx,
      after: [voice.vocabName(target)],
    };
  }
}

// ------------------------------------------------------------------ "Think!"

export class LogicGame extends ChoiceGame {
  protected get levelKey() {
    return `logic:${this.ctx.lang}`;
  }

  protected make(level: number): Round {
    const kinds =
      level < 4
        ? ["size", "more", "shadow"]
        : level < 10
          ? ["odd", "size", "more", "odd", "shadow"]
          : level < 14
            ? ["odd", "next", "next", "size", "more", "odd", "shadow"]
            : ["odd", "next", "next", "matrix", "matrix", "more", "shadow"];
    const kind = pick(kinds);
    if (kind === "odd") return this.odd(level);
    if (kind === "next") return this.next_(level);
    if (kind === "more") return this.more(level);
    if (kind === "shadow") return this.shadow(level);
    if (kind === "matrix") return this.matrix();
    return this.size(level);
  }

  private odd(level: number): Round {
    const [a, b] = shuffle(cats);
    const same = shuffle(byCat(a)).slice(0, level < 12 ? 2 : 3);
    const odd = pick(byCat(b));
    const { list, idx } = placeAt(same, odd);
    return {
      id: `odd:${a}:${b}`,
      prompt: [voice.game("odd")],
      options: list.map((v) => picture(v.emoji, "pic choice-pic")),
      correct: idx,
      after: [voice.vocabName(odd)],
    };
  }

  private next_(level: number): Round {
    const [p1, p2, p3] = shuffle(vocab).slice(0, 3);
    const patterns = level < 16 ? [[0, 1]] : [[0, 1], [0, 0, 1], [0, 1, 2]];
    const pat = pick(patterns);
    const items = [p1, p2, p3];
    const seqLen = pat.length === 2 ? 5 : 6;
    const seq = Array.from({ length: seqLen }, (_, i) => items[pat[i % pat.length]]);
    const answer = items[pat[seqLen % pat.length]];
    const header = el("div", "pattern");
    seq.forEach((v, i) => {
      const p = picture(v.emoji, "pic pattern-pic pop-in");
      p.style.animationDelay = `${i * 120}ms`;
      header.append(p);
    });
    header.append(el("div", "pattern-q", "?"));
    const opts = shuffle([p1, p2, p3]);
    return {
      id: `next:${pat.join("")}`,
      prompt: [voice.game("next")],
      header,
      options: opts.map((v) => picture(v.emoji, "pic choice-pic")),
      correct: opts.indexOf(answer),
      after: [voice.vocabName(answer)],
    };
  }

  /** 2x2 table: rows share a shape, columns share a colour; one cell is missing. */
  private matrix(): Round {
    const [s1, s2] = shuffle(content.shapes).slice(0, 2);
    const [c1, c2] = shuffle(content.colors).slice(0, 2);
    const cells = [[s1, c1], [s1, c2], [s2, c1], [s2, c2]] as const;
    const hole = Math.floor(Math.random() * 4);
    const header = el("div", "matrix");
    cells.forEach(([s, c], i) => {
      const cell = el("div", "matrix-cell pop-in");
      cell.style.animationDelay = `${i * 120}ms`;
      if (i === hole) cell.append(el("div", "pattern-q", "?"));
      else cell.append(shapeEl(s.id, c.hex));
      header.append(cell);
    });
    const [rs, rc] = cells[hole];
    const otherS = rs === s1 ? s2 : s1;
    const otherC = rc === c1 ? c2 : c1;
    const third = shuffle(content.shapes.filter((x) => x !== s1 && x !== s2))[0];
    const opts = shuffle([
      { s: rs, c: rc, ok: true },
      { s: rs, c: otherC, ok: false },
      { s: otherS, c: rc, ok: false },
      { s: third, c: rc, ok: false },
    ]).slice(0, 3);
    if (!opts.some((o) => o.ok)) opts[0] = { s: rs, c: rc, ok: true };
    return {
      id: "matrix",
      prompt: [voice.game("missing")],
      header,
      options: opts.map((o) => shapeEl(o.s.id, o.c.hex)),
      correct: opts.findIndex((o) => o.ok),
      after: [voice.shapeName(rs)],
    };
  }

  /** Silhouette on top, pictures below: whose shadow is it? */
  private shadow(level: number): Round {
    const target = pick(vocab);
    const others = distractors(target, level < 8 ? 1 : 2, level >= 14);
    const { list, idx } = placeAt(others, target);
    const header = el("div", "shadow-box");
    header.append(picture(target.emoji, "pic shadow-pic"));
    return {
      id: `shadow:${target.emoji}`,
      prompt: [voice.game("shadow")],
      header,
      options: list.map((v) => picture(v.emoji, "pic choice-pic")),
      correct: idx,
      after: [voice.vocabName(target)],
    };
  }

  private size(level: number): Round {
    const v = pick(vocab);
    const big = Math.random() < 0.5 || level < 2;
    const sizes = shuffle(level < 6 ? [0.45, 1] : [0.4, 0.68, 1]);
    const target = big ? Math.max(...sizes) : Math.min(...sizes);
    return {
      id: big ? "big" : "small",
      prompt: [voice.game(big ? "big" : "small")],
      options: sizes.map((s) => {
        const p = picture(v.emoji, "pic choice-pic");
        p.style.transform = `scale(${s})`;
        return p;
      }),
      correct: sizes.indexOf(target),
      after: [],
    };
  }

  private more(level: number): Round {
    const v = pick(vocab);
    const max = level < 6 ? 5 : 8;
    const a = 1 + Math.floor(Math.random() * max);
    let b = 1 + Math.floor(Math.random() * max);
    if (Math.abs(a - b) < (level < 6 ? 2 : 1)) b = a + (a <= max / 2 ? 2 : -2);
    b = Math.max(1, b);
    const counts = [a, b];
    const opts = counts.map((n) => {
      const g = el("div", "group");
      for (let i = 0; i < n; i++) g.append(picture(v.emoji, "pic group-pic"));
      return g;
    });
    return {
      id: "more",
      prompt: [voice.game("more")],
      options: opts,
      correct: a > b ? 0 : 1,
      after: [voice.digit(Math.max(a, b))],
    };
  }
}
