/**
 * "Reading": the voice never reads the answer aloud first, otherwise it would not be reading.
 *  Resting on a written word says it syllable by syllable: putting it together is her part.
 *  find  – hear a syllable (English: a short word) and find it written
 *  pic   – read a word, find its picture; tapping a syllable says it
 *  word  – see a picture, find the right spelling among look-alikes
 *  sent  – read a sentence, choose one of three pictures that differ in one detail
 *  do    – read an instruction and do it on the keyboard
 */
import type { KeyHit } from "../input";
import type { KbdMode } from "../keyboard";
import { ChoiceGame, type Round } from "./choice";
import { el, picture, shuffle, pick, somePraise } from "./common";
import { content, pack, voice, letterKind, codeFor, digitForCode, type ReadWord, type Scene } from "../content";
import { say, sfx } from "../audio";
import { progress, settings } from "../store";
import { pickNext } from "../learn";

/** A word as coloured letters, split into syllables that can be tapped. */
export function wordEl(w: { syl: string[] }, onTap?: (s: string) => void, say_?: (s: string) => string): HTMLElement {
  const box = el("div", "read-word");
  for (const s of w.syl) {
    const b = el(onTap ? "button" : "span", "syl");
    for (const u of s.match(/[OG]ʻ|SH|CH|./gu) ?? []) b.append(el("span", letterKind(u), u));
    if (onTap && say_) b.dataset.say = say_(s);
    if (onTap)
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        e.stopPropagation();
        onTap(s);
      });
    box.append(b);
  }
  return box;
}

export function sceneEl(sc: Scene): HTMLElement {
  const d = el("div", "scene");
  for (const [cp, x, y, w] of sc) {
    const p = picture(cp);
    p.style.cssText = `left:${x}%;top:${y}%;width:${w}%`;
    d.append(p);
  }
  return d;
}

/** Words that look alike are the best wrong answers. */
function lookAlikes(t: ReadWord, all: ReadWord[], n: number): ReadWord[] {
  const score = (w: ReadWord) =>
    (w.w[0] === t.w[0] ? 3 : 0) + (w.w.at(-1) === t.w.at(-1) ? 1 : 0) + [...new Set(w.w)].filter((c) => t.w.includes(c)).length * 0.6 - Math.abs(w.w.length - t.w.length) + Math.random() * 1.5;
  const out: ReadWord[] = [];
  for (const w of all.filter((x) => x.emoji !== t.emoji).sort((a, b) => score(b) - score(a)))
    if (out.length < n && !out.some((o) => o.emoji === w.emoji)) out.push(w);
  return out;
}

/** Misspell a word: swap two letters or change one, never into a real word from the list. */
function misspell(w: ReadWord, all: ReadWord[], lang: "ru" | "en" | "uz"): string[] {
  const vows = lang === "ru" ? "АОУИЫЕ" : "AEIOU";
  const out = new Set<string>();
  const a = w.w.match(/[OG]ʻ|SH|CH|./gu)!;
  for (let t = 0; t < 60 && out.size < 2; t++) {
    const b = a.slice();
    const i = Math.floor(Math.random() * b.length);
    if (t % 2 && i + 1 < b.length) [b[i], b[i + 1]] = [b[i + 1], b[i]];
    else if (vows.includes(b[i])) b[i] = pick([...vows].filter((v) => v !== b[i]));
    else continue;
    const s = b.join("");
    if (s !== w.w && !all.some((x) => x.w === s)) out.add(s);
  }
  return [...out];
}

/** A word the way it is read: by syllables, where the language has them. A misspelt word says nothing. */
const slow = (w?: ReadWord): string[] => (!w ? [] : w.syl.length > 1 ? w.syl.map((s) => voice.syl(s)) : [voice.word(w.w)]);

const seen = (id: string) => progress.seen[id] ?? 0;

export class ReadGame extends ChoiceGame {
  kbdMode: KbdMode | null = "all";
  private task: { want: string[]; at: number; done: string[] } | null = null;

  protected get levelKey() {
    return `read:${this.ctx.lang}`;
  }

  protected begin() {
    super.begin();
    this.ctx.kbd?.el.classList.add("off");
  }

  protected make(level: number): Round {
    this.task = null;
    this.ctx.kbd?.el.classList.add("off");
    const kinds =
      level < 6 ? ["find"] : level < 14 ? ["pic", "pic", "find"] : level < 26 ? ["pic", "word", "word"] : level < 40 ? ["sent", "sent", "word", "pic"] : ["sent", "sent", "do", "do", "word"];
    // finding what was said needs a voice; without it she reads short words from the start
    const k = pick(settings.voice ? kinds : kinds.map((x) => (x === "find" ? "pic" : x)));
    return k === "find" ? this.find(level) : k === "pic" ? this.pic(level) : k === "word" ? this.word(level) : k === "sent" ? this.sent() : this.doIt();
  }

  private words(level: number): ReadWord[] {
    const all = pack(this.ctx.lang).read;
    const en = this.ctx.lang === "en";
    const max = level < 6 ? 3 : level < 14 ? (en ? 4 : 5) : level < 22 ? (en ? 6 : 7) : 99;
    const min = level < 22 ? 2 : 5;
    return all.filter((w) => w.w.length <= max && w.w.length >= min);
  }

  private find(level: number): Round {
    const L = pack(this.ctx.lang);
    if (!L.cons) {
      const pool = L.read.filter((w) => w.w.length === 3);
      const t = pickNext(pool, (w) => `en:rd:${w.w}`, (w) => seen(`rd:${w.w}`));
      const list = shuffle([t, ...lookAlikes(t, pool, 2)]);
      return { id: `rd:${t.w}`, prompt: [voice.game("readFind"), voice.word(t.w)], options: list.map((w) => wordEl({ syl: [w.w] })), correct: list.indexOf(t), after: [voice.word(t.w)], names: (i) => [voice.word(list[i].w)] };
    }
    // МА / АМ / МУ / НА: order and every letter matter
    const c = pick([...L.cons.slice(0, level < 3 ? 5 : L.cons.length)]);
    const v = pick([...L.vows]);
    const back = L.cons.indexOf(c) < 6 && Math.random() < 0.3;
    const s = back ? v + c : c + v;
    const v2 = pick([...L.vows].filter((x) => x !== v));
    const c2 = pick([...L.cons.slice(0, 6)].filter((x) => x !== c));
    const wrong = shuffle([back ? c + v : v + c, back ? v2 + c : c + v2, back ? v + c2 : c2 + v]).slice(0, level < 3 ? 2 : 3);
    const list = shuffle([s, ...wrong]);
    return { id: `rd:${s}`, prompt: [voice.game("readFind"), voice.syl(s)], options: list.map((x) => wordEl({ syl: [x] })), correct: list.indexOf(s), after: [voice.syl(s)], names: (i) => (L.cons.slice(0, 6).includes(list[i][1]) || L.vows.includes(list[i][1]) ? [voice.syl(list[i])] : []) };
  }

  private header(node: HTMLElement) {
    const h = el("div", "paper read-card");
    h.append(node);
    return h;
  }

  private pic(level: number): Round {
    const pool = this.words(level);
    const t = pickNext(pool, (w) => `${this.ctx.lang}:rd:${w.w}`, (w) => seen(`rd:${w.w}`));
    const list = shuffle([t, ...lookAlikes(t, pool, level < 14 ? 2 : 3)]);
    const spoken = this.ctx.lang !== "en" && t.syl.length > 1;
    return {
      id: `rd:${t.w}`, prompt: [voice.game("readPic")], header: this.header(wordEl(t, spoken ? (s) => void say(this.ctx.lang, [voice.syl(s)]) : undefined, voice.syl)),
      options: list.map((w) => picture(w.emoji, "pic choice-pic")), correct: list.indexOf(t), after: [voice.word(t.w)], names: (i) => [voice.word(list[i].w)], token: el("span", "tok", t.w),
    };
  }

  private word(level: number): Round {
    const all = pack(this.ctx.lang).read;
    const pool = this.words(level).filter((w) => w.w.length >= 3);
    const t = pickNext(pool, (w) => `${this.ctx.lang}:wr:${w.w}`, (w) => seen(`wr:${w.w}`));
    const wrong = level < 18 ? lookAlikes(t, pool, 2).map((w) => w.w) : misspell(t, all, this.ctx.lang);
    const list = shuffle([t.w, ...wrong]);
    const h = el("div", "paper head-pic");
    h.append(picture(t.emoji));
    return { id: `wr:${t.w}`, prompt: [voice.game("readWord")], header: h, options: list.map((w) => wordEl({ syl: [w] })), correct: list.indexOf(t.w), after: [voice.word(t.w)], rows: true, names: (i) => slow(all.find((w) => w.w === list[i])) };
  }

  private sent(): Round {
    const S = pack(this.ctx.lang).sentences;
    const all = S.flatMap((g, i) => g.map((_, j) => [i, j] as const));
    const [g, i] = pickNext(all, ([a, b]) => `${this.ctx.lang}:st:${a}.${b}`, ([a, b]) => seen(`st:${a}.${b}`));
    const order = shuffle([0, 1, 2]);
    return {
      id: `st:${g}.${i}`, prompt: [voice.game("readSent")], header: this.header(el("div", "read-line", S[g][i])),
      options: order.map((k) => sceneEl(content.scenes[g][k])), correct: order.indexOf(i), after: [voice.sentence(g, i)],
    };
  }

  /** The only prompt is written: read it and do it. */
  private doIt(): Round {
    const { lang } = this.ctx;
    const L = pack(lang);
    const kind = pick(["digit", "letter", "word", "sum", "space"] as const);
    let text = L.doIt[kind];
    let want: string[] = [];
    if (kind === "digit" || kind === "sum") {
      const n = kind === "sum" ? 3 + Math.floor(Math.random() * 7) : Math.floor(Math.random() * 10);
      const a = 1 + Math.floor(Math.random() * (n - 1));
      text = text.replace("{N}", String(n)).replace("{A}", String(a)).replace("{B}", String(n - a));
      want = [`Digit${n}`];
    } else if (kind === "letter") {
      const u = pick(L.units.filter((x) => x.keys.length === 1 && !x.label.includes("ʻ")));
      text = text.replace("{L}", u.label);
      want = [...u.keys];
    } else if (kind === "word") {
      const w = pick(L.words.filter((x) => x.parts.length <= 4));
      text = text.replace("{W}", w.text);
      want = [...w.text].map((c) => codeFor(lang, c)).filter((c): c is string => !!c);
    } else {
      const n = pick([2, 3, 4]);
      text = text.replace("{N}", String(n));
      want = Array(n).fill("Space");
    }
    this.task = { want, at: 0, done: [] };
    this.ctx.kbd?.el.classList.remove("off");
    this.ctx.kbd?.target(null);
    const h = this.header(el("div", "read-line", text));
    const dots = el("div", "do-dots");
    want.forEach(() => dots.append(el("i")));
    h.append(dots);
    return { id: `do:${kind}`, prompt: [voice.game("readDo")], header: h, options: [], correct: -1, after: [], token: el("span", "tok", kind === "word" ? text.split(/[\s:]+/).at(-1) : kind === "space" ? "␣" : want.map((c) => c.replace("Digit", "")).length === 1 && kind !== "letter" ? want[0].replace("Digit", "") : (L.units.find((x) => x.keys[0] === want[0])?.label ?? "✓")) };
  }

  key(hit: KeyHit) {
    const t = this.task;
    if (!t) return super.key(hit);
    if (t.at >= t.want.length) return;
    const d = digitForCode(hit.code);
    const code = d === null ? hit.code : `Digit${d}`;
    if (code === t.want[t.at]) {
      t.at++;
      this.ctx.kbd?.press(hit.code, "good");
      this.ctx.kbd?.target(null);
      this.ctx.stage.querySelectorAll(".do-dots i")[t.at - 1]?.classList.add("on");
      sfx.note(t.at);
      if (t.at === t.want.length) void this.solved(this.ctx.stage.querySelector(".read-card")!, somePraise(this.ctx.lang, 1));
      return;
    }
    if (/^(Quote|Backquote|Shift|Control|Alt|Meta|CapsLock|Tab)/.test(hit.code)) return;
    this.ctx.kbd?.press(hit.code, "soft");
    this.missed();
    if (this.misses >= 4) this.ctx.kbd?.target(t.want[t.at], false);
  }
}
