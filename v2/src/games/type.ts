/**
 * "Typing": copy a word, write a word by ear, type a line with spaces, a sentence, your own name.
 * The key is shown only after a miss or a long pause. The next letter waits, nothing wrong is ever printed.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, pick, somePraise } from "./common";
import { pack, voice, letterKind, codeFor, unitByLabel, type ReadWord } from "../content";
import { say, sfx } from "../audio";
import * as fx from "../fx";
import { progress, save, settings } from "../store";
import { levelUp, pickNext, review } from "../learn";

interface Line {
  text: string; // capitals, with spaces
  pic?: string;
  ear?: boolean;
  prompt: string[];
  after: string[];
  key: string;
}

export class TypeGame extends BaseGame {
  kbdMode = "text" as const;
  private pic!: HTMLElement;
  private row!: HTMLElement;
  private line!: Line;
  private cells: { el: HTMLElement; ch: string; code: string | null }[] = [];
  private at = 0;
  private misses = 0;
  private here = 0; // misses on this letter
  private busy = true;
  private idle = 0;
  private n = 0;
  private last?: ReadWord;

  private get level() {
    return progress.levels[`type:${this.ctx.lang}`] ?? 0;
  }

  protected begin() {
    const wrap = el("div", "type-wrap");
    this.pic = el("div", "type-pic");
    this.row = el("div", "paper type-line");
    this.pic.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (!this.busy && this.line.ear) say(this.ctx.lang, this.line.after); // hear it again
    });
    wrap.append(this.pic, this.row);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 200);
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private choose(): Line {
    const { lang } = this.ctx;
    const L = pack(lang);
    const lv = this.level;
    const name = settings.name.trim().toUpperCase();
    if (name && this.n % 6 === 1 && [...name].every((c) => c === " " || codeFor(lang, c))) return { text: name, prompt: [voice.game("typeName")], after: [], key: "name" };
    const kinds = lv < 8 ? ["copy"] : lv < 18 ? ["copy", "ear"] : lv < 32 ? ["ear", "phrase", "phrase"] : ["ear", "phrase", "sentence", "sentence"];
    const k = pick(kinds);
    if (k === "phrase") {
      const i = pickNext([...L.typePhrases.keys()], (x) => `${lang}:tp:${x}`, (x) => progress.seen[`tp:${x}`] ?? 0);
      return { text: L.typePhrases[i].toUpperCase(), prompt: [voice.game("typePhrase")], after: [voice.phrase(i)], key: `tp:${i}` };
    }
    if (k === "sentence") {
      const all = L.sentences.flatMap((g, a) => g.map((_, b) => [a, b] as const)).filter(([a, b]) => L.sentences[a][b].length < (lv < 44 ? 26 : 40));
      const [a, b] = pickNext(all, ([x, y]) => `${lang}:ts:${x}.${y}`, ([x, y]) => progress.seen[`ts:${x}.${y}`] ?? 0);
      return { text: L.sentences[a][b].replace(/,/g, "").toUpperCase(), prompt: [voice.game("typePhrase")], after: [voice.sentence(a, b)], key: `ts:${a}.${b}` };
    }
    const max = lv < 4 ? 4 : lv < 14 ? 6 : 9;
    const w = (this.last = pickNext(L.read.filter((x) => x.w.length <= max && x.w.length >= (lv < 14 ? 3 : 4)), (x) => `${lang}:tw:${x.w}`, (x) => progress.seen[`tw:${x.w}`] ?? 0, this.last));
    const ear = k === "ear";
    return { text: w.w, pic: w.emoji, ear, prompt: ear ? [voice.game("typeEar"), voice.word(w.w)] : [voice.game("typeCopy")], after: [voice.word(w.w)], key: `tw:${w.w}` };
  }

  private next() {
    this.line = this.choose();
    this.n++;
    this.at = this.misses = this.here = 0;
    this.pic.replaceChildren(...(this.line.pic ? [picture(this.line.pic)] : []));
    this.row.replaceChildren();
    this.row.classList.toggle("long", this.line.text.length > 9);
    this.cells = [];
    // words stay together when a long line wraps
    for (const [i, word] of this.line.text.split(" ").entries()) {
      if (i) this.cells.push({ el: this.row.appendChild(el("span", "ch gap")), ch: " ", code: "Space" });
      const box = this.row.appendChild(el("span", "tw"));
      for (const ch of word) {
        const c = box.appendChild(el("span", `ch ${letterKind(ch)}`, this.line.ear ? "" : ch));
        this.cells.push({ el: c, ch, code: codeFor(this.ctx.lang, ch) });
      }
    }
    this.busy = false;
    this.skip();
    this.mark();
    say(this.ctx.lang, this.line.prompt);
  }

  /** Marks without a key (the ʻ of Oʻ) type themselves. */
  private skip() {
    while (this.at < this.cells.length && !this.cells[this.at].code) this.print(this.cells[this.at++]);
  }
  private print(c: { el: HTMLElement; ch: string }) {
    if (c.ch !== " ") c.el.textContent = c.ch;
    c.el.classList.add("on");
  }

  private mark() {
    this.here = 0;
    this.cells.forEach((c, i) => c.el.classList.toggle("now", i === this.at));
    this.ctx.kbd?.target(null);
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => this.alive && !this.busy && this.help(), 8000);
  }

  private help() {
    const c = this.cells[this.at];
    if (!c?.code) return;
    this.ctx.kbd?.target(c.code, false);
    const u = unitByLabel(this.ctx.lang, c.ch);
    if (u && this.line.ear) say(this.ctx.lang, [voice.letter(u)]);
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    const c = this.cells[this.at];
    if (hit.code === c.code) {
      this.ctx.kbd?.press(hit.code, "good");
      this.print(c);
      sfx.pop();
      this.at++;
      this.skip();
      if (this.at >= this.cells.length) return void this.done();
      return this.mark();
    }
    if (/^(Quote|Backquote|Shift|Control|Alt|Meta|CapsLock|Tab|Enter|Backspace|Arrow)/.test(hit.code)) return;
    this.ctx.kbd?.press(hit.code, "soft");
    sfx.boop();
    this.misses++;
    this.here++;
    this.ctx.miss();
    if (this.here >= 2) this.help();
  }

  private async done() {
    this.busy = true;
    clearTimeout(this.idle);
    this.cells.forEach((c) => c.el.classList.remove("now"));
    this.ctx.kbd?.target(null);
    const { lang } = this.ctx;
    // one slip in a long line is still a good line
    const good = this.misses <= Math.floor(this.cells.length / 8);
    if (this.line.key !== "name") {
      if (good) progress.seen[this.line.key] = (progress.seen[this.line.key] ?? 0) + 1;
      review(`${lang}:${this.line.key}`, good);
    }
    levelUp("type", lang, good);
    save();
    sfx.chime();
    const [x, y] = center(this.row);
    fx.leaves(x, y);
    this.ctx.mascot("happy");
    await say(lang, [...this.line.after, ...somePraise(lang)], { gap: 180 });
    if (!(await this.wait(350))) return;
    await this.ctx.reward(x, y, this.line.pic ? picture(this.line.pic) : el("span", "tok", this.line.text.split(" ")[0]));
    if (this.alive) this.next();
  }
}
