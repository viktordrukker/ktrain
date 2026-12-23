/**
 * "The alphabet book": one letter at a time, from four sides, so that it becomes a sound, a sign, a key and a part of a word.
 *  key   – see it with its picture and find it on the keyboard     start – which of three things begins with it?
 *  small – find the same letter written small                       all   – find it everywhere in a word
 *  syl   – how many syllables does the word have? (languages that are read by syllables)
 */
import type { KeyHit } from "../input";
import { BaseGame, el, letterPic, picture, center, shuffle, letterEl, somePraise } from "./common";
import { type Unit, pack, voice, letterKind } from "../content";
import { normalizeCode } from "../keyboard";
import { nameIt, say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save, findKey } from "../store";
import { pickNext, review } from "../learn";
import { listened } from "../names";

type Step = "key" | "start" | "small" | "all" | "syl";

export class AbcGame extends BaseGame {
  kbdMode = "letters" as const;
  private page!: HTMLElement;
  private task!: HTMLElement;
  private u!: Unit;
  private last?: Unit;
  private steps: Step[] = [];
  private busy = true;
  private misses = 0;
  private here = 0;
  private prompt: string[] = [];
  private left = 0;
  private typed = 0;
  private idle = 0;
  private pages = 0;
  private waits = 0;
  private after: string[] = []; // the word taken apart, once it is solved

  protected begin() {
    const wrap = el("div", "abc-wrap");
    this.page = el("div", "paper abc-page");
    this.task = el("div", "abc-task");
    wrap.append(this.page, this.task);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private units() {
    const L = pack(this.ctx.lang);
    return L.order.map((id) => L.units.find((u) => u.id === id)!);
  }
  /** A word is cut into the letters of its own language: SH is one letter in Uzbek and two in English. */
  private cut(w: string): string[] {
    const units = this.units().map((x) => x.label.toUpperCase()).sort((x, y) => y.length - x.length);
    const out: string[] = [];
    for (let i = 0; i < w.length; i += out.at(-1)!.length) out.push(units.find((x) => w.startsWith(x, i)) ?? w[i]);
    return out;
  }
  private starts = (u: Unit) => !!u.emoji && !!u.word && u.word.toUpperCase().startsWith(u.label.toUpperCase());

  private next() {
    const { lang } = this.ctx;
    // the letters in teaching order, a window that moves on as they are learned
    const all = this.units().filter((u) => u.emoji);
    const seen = (u: Unit) => progress.seen[`abc:${lang}:${u.id}`] ?? 0;
    // two letters to begin with; one more when the earlier ones have been met three times each
    const open = Math.min(all.length, 2 + all.filter((u) => seen(u) >= 3).length);
    // every other page is for a letter that is not firm yet, the least met first; the rest is review
    const weak = all.slice(0, open).filter((x) => seen(x) < 3 && x !== this.last).sort((a, b) => seen(a) - seen(b));
    const u = (this.u = this.last = this.pages++ % 2 === 0 && weak.length ? weak[0] : pickNext(all.slice(0, open), (x) => `${lang}:abc:${x.id}`, seen, this.last));
    this.misses = 0;
    const low = u.label.toLowerCase();
    this.steps = ["key", ...(this.starts(u) ? (["start"] as Step[]) : []), ...(low !== u.label ? (["small"] as Step[]) : []), pack(lang).cons && Math.random() < 0.5 ? "syl" : "all"];
    const word = el("div", "abc-word");
    const at = u.word!.toUpperCase().indexOf(u.label.toUpperCase());
    word.append(u.word!.slice(0, at), el("b", letterKind(u.label), u.word!.slice(at, at + u.label.length)), u.word!.slice(at + u.label.length));
    this.page.replaceChildren(letterEl("abc-letter", u.label), letterPic(u.emoji!, "pic abc-pic"), word);
    this.page.classList.remove("right");
    this.step();
  }

  private step() {
    const { lang } = this.ctx;
    const u = this.u;
    const s: Step = this.steps[0];
    this.here = this.waits = 0;
    this.typed = 0;
    this.busy = false;
    this.ctx.kbd?.target(null);
    this.ctx.kbd?.el.classList.toggle("off", s !== "key");
    this.page.classList.toggle("small", s !== "key");
    this.task.replaceChildren();
    if (s === "key") {
      this.prompt = [voice.letterWord(u), voice.game("abcKey")];
    } else if (s === "start") {
      const others = shuffle(this.units().filter((x) => x.id !== u.id && this.starts(x) && x.emoji !== u.emoji && !x.word!.toUpperCase().startsWith(u.label[0].toUpperCase()))).slice(0, 2);
      // not the picture from the page: another thing with the same first letter, if the language has one
      const more = pack(lang).read.filter((w) => this.cut(w.w)[0] === u.label.toUpperCase() && w.emoji !== u.emoji && !(lang === "en" && /^(SH|CH|TH|KN|WR|PH)/.test(w.w)));
      const w = more.length ? more[Math.floor(Math.random() * more.length)] : null;
      const right = { cp: w?.emoji ?? u.emoji!, clip: w ? voice.word(w.w) : voice.letterWord(u), ok: true };
      this.cards(shuffle([right, ...others.map((x) => ({ cp: x.emoji!, clip: voice.letterWord(x), ok: false }))]).map((o) => ({ node: picture(o.cp, "pic"), ok: o.ok, clip: o.clip })));
      this.prompt = [voice.game("abcStart"), voice.letter(u)];
    } else if (s === "small") {
      const others = shuffle(this.units().filter((x: Unit) => x.id !== u.id && x.label.length === u.label.length && x.label.toLowerCase() !== x.label)).slice(0, 3);
      this.cards(shuffle([u, ...others]).map((x) => ({ node: el("span", `abc-low ${letterKind(x.label)}`, x.label.toLowerCase()), ok: x === u, clip: voice.letter(x) })));
      this.prompt = [voice.game("abcSmall")];
    } else if (s === "syl") {
      const pool = pack(lang).read.filter((w) => w.w.includes(u.label.toUpperCase()) && w.syl.length <= 4);
      const w = pool.length ? pool[Math.floor(Math.random() * pool.length)] : pack(lang).read[8];
      this.cards([1, 2, 3, 4].map((n) => ({ node: el("span", "abc-low", String(n)), ok: n === w.syl.length, clip: voice.num(n) })));
      const h = el("button", "paper abc-hear");
      h.append(picture(w.emoji));
      h.addEventListener("pointerdown", (e) => (e.preventDefault(), void say(lang, [voice.word(w.w)])));
      this.task.prepend(h);
      this.after = w.syl.length > 1 ? w.syl.map((x) => voice.syl(x)) : [voice.word(w.w)];
      this.prompt = [voice.word(w.w), voice.game("abcSyl")];
    } else {
      const L = u.label.toUpperCase();
      const times = (w: string) => this.cut(w).filter((x) => x === L).length;
      // only words in which the letter can really be found
      const pool = pack(lang).read.filter((w) => w.w.length >= 4 && times(w.w));
      const word = [...pool].sort((a, b) => times(b.w) - times(a.w) || Math.random() - 0.5)[Math.floor(Math.random() * Math.min(4, pool.length))]?.w ?? u.word!.toUpperCase();
      const tiles = this.cut(word);
      this.left = tiles.filter((p) => p === L).length;
      const row = el("div", "abc-tiles");
      tiles.forEach((p, i) => {
        const b = el("button", "paper abc-tile", p);
        b.append(el("span", "badge", String(i + 1)));
        const x = pack(lang).units.find((q) => q.label.toUpperCase() === p);
        if (x) b.dataset.say = voice.letter(x);
        b.addEventListener("pointerdown", (e) => (e.preventDefault(), this.tile(b, p === L)));
        row.append(b);
      });
      this.task.append(row);
      this.prompt = [voice.game("abcAll"), voice.letter(u)];
    }
    say(lang, this.prompt, { gap: 200 });
    this.arm();
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      if (this.steps[0] === "key" || this.waits++) this.hint();
      say(this.ctx.lang, this.prompt, { gap: 200 });
      this.arm();
    }, 12000);
  }

  private cards(list: { node: HTMLElement; ok: boolean; clip: string }[]) {
    const s = this.steps[0];
    const row = el("div", "abc-cards");
    list.forEach((o, i) => {
      const b = el("button", "paper abc-card");
      b.dataset.ok = o.ok ? "1" : "";
      b.dataset.say = o.clip;
      b.append(o.node, el("span", "badge", String(i + 1)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        if (this.busy) return;
        if (o.ok) {
          b.classList.add("right");
          return void this.good(b, s === "syl" ? this.after : [o.clip]);
        }
        if (!listened()) this.bad();
      });
      row.append(b);
    });
    this.task.append(row);
  }

  private tile(b: HTMLElement, ok: boolean) {
    if (this.busy || b.classList.contains("right")) return;
    if (!ok) return listened() ? undefined : this.bad();
    b.classList.add("right");
    sfx.note(this.left + 2);
    if (--this.left === 0) void this.good(b, []);
  }

  /** Nothing happens. The answer lights up when she has waited for long, or has tried them all. */
  private bad() {
    this.misses++;
    this.here++;
    this.ctx.miss();
    if (this.here >= 4) this.hint();
  }
  private hint() {
    if (this.steps[0] === "key") this.ctx.kbd?.target(this.u.keys[this.typed], true);
    this.task.querySelector('[data-ok="1"]')?.classList.add("glow");
  }

  private async good(at: Element, clips: string[]) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    sfx.chime();
    fx.ring(...center(at));
    this.ctx.mascot("happy");
    if (clips.length) await say(this.ctx.lang, clips);
    if (!(await this.wait(300))) return;
    this.steps.shift();
    if (this.steps.length) return this.step();
    const { lang } = this.ctx;
    const u = this.u;
    const right = this.misses <= 1;
    progress.seen[`abc:${lang}:${u.id}`] = (progress.seen[`abc:${lang}:${u.id}`] ?? 0) + 1;
    if (progress.seen[`abc:${lang}:${u.id}`] === 3) dispatchEvent(new CustomEvent("levelup", { detail: { g: "abc", level: this.units().filter((x) => (progress.seen[`abc:${lang}:${x.id}`] ?? 0) >= 3).length } }));
    progress.finds[findKey(lang, u.id)] = (progress.finds[findKey(lang, u.id)] ?? 0) + 1;
    review(`${lang}:abc:${u.id}`, right);
    save();
    this.page.classList.add("right");
    const [x, y] = center(this.page);
    fx.leaves(x, y);
    await say(lang, somePraise(lang, 0.5));
    if (!(await this.wait(800))) return;
    await this.ctx.reward(x, y, letterEl("tok", u.label));
    if (this.alive) this.next();
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (this.steps[0] !== "key") {
      if (n) (this.task.querySelectorAll(".abc-card, .abc-tile")[Number(n[1]) - 1] as HTMLElement | undefined)?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
      return;
    }
    const code = normalizeCode(hit.code);
    if (code === this.u.keys[this.typed]) {
      this.ctx.kbd?.press(code, "good");
      if (++this.typed >= this.u.keys.length) return void this.good(this.page, [voice.letter(this.u)]);
      return;
    }
    if (/^(Quote|Backquote|Shift|Control|Alt|Meta|CapsLock|Tab|Digit|Numpad|Arrow|Space|Enter)/.test(hit.code) && !(this.ctx.lang === "ru" && /^(Quote|Backquote)/.test(hit.code))) return;
    this.ctx.kbd?.press(code, "soft");
    const x = pack(this.ctx.lang).units.find((q) => q.keys.length === 1 && q.keys[0] === code);
    // a key says what it is, right or wrong
    if (x) void nameIt(this.ctx.lang, [voice.letter(x)]);
    this.bad();
  }
}
