/**
 * Numbers in words: 5 and "five". A word says itself by syllables, a digit says its name.
 *  read – a word: which digit?    write – a digit or as many things: which word?    type – the word, letter by letter, once it is known
 */
import type { KeyHit } from "../input";
import type { KbdMode } from "../keyboard";
import { ChoiceGame, type Round } from "./choice";
import { el, pick, shuffle } from "./common";
import { pack, voice, codeFor, letterKind } from "../content";
import { group } from "./count";
import { wordEl } from "./read";
import { sfx } from "../audio";
import { pickNext } from "../learn";
import { progress } from "../store";

export class NumWordGame extends ChoiceGame {
  kbdMode: KbdMode | null = "letters";
  private line: { text: string; at: number } | null = null;
  protected get levelKey() {
    return `numword:${this.ctx.lang}`;
  }
  protected begin() {
    super.begin();
    this.ctx.kbd?.el.classList.add("off");
  }

  protected make(level: number): Round {
    this.line = null;
    this.ctx.kbd?.el.classList.add("off");
    const words = pack(this.ctx.lang).numbers;
    const top = Math.min(level < 10 ? 10 : 20, 3 + level);
    const n = pickNext(Array.from({ length: top }, (_, i) => i + 1), (x) => `${this.ctx.lang}:nw:${x}`, (x) => progress.seen[`nw:${x}`] ?? 0);
    const near = shuffle(Array.from({ length: top }, (_, i) => i + 1).filter((x) => x !== n)).slice(0, 2);
    const list = shuffle([n, ...near]);
    const word = (x: number) => wordEl({ syl: [words[x].toUpperCase()] });
    const kind = pick(level < 3 ? ["read", "write"] : level < 7 ? ["read", "write", "write", "type"] : ["read", "write", "type", "type"]);
    const id = `nw:${n}`;
    const digit = (x: number) => el("span", "numword-digit con", String(x));
    const head = el("div", "paper read-card numword-head");
    if (kind === "read") {
      head.append(word(n));
      return { id, prompt: [voice.game("numRead")], header: head, options: list.map(digit), names: (i) => [voice.num(list[i])], correct: list.indexOf(n), after: [voice.num(n)], token: el("span", "tok", words[n].toUpperCase()) };
    }
    if (n <= 10 && Math.random() < 0.4) {
      const g = el("div", "numword-group");
      g.append(group(n, pick(["1f34e", "1f353", "2b50", "1f98b", "1f350"]), n <= 6 ? "dice" : "rows"));
      head.append(g);
    } else head.append(digit(n));
    if (kind === "write") return { id, prompt: [voice.game("numWrite")], header: head, options: list.map(word), names: (i) => [voice.num(list[i])], correct: list.indexOf(n), after: [voice.num(n)], rows: true, token: el("span", "tok", words[n].toUpperCase()) };
    // the whole word is there, pale: it is learned by typing it
    const text = words[n].toUpperCase();
    this.line = { text, at: 0 };
    this.ctx.kbd?.el.classList.remove("off");
    const row = el("div", "numword-line");
    for (const ch of text) row.append(el("span", `ch ${letterKind(ch)}`, ch));
    head.append(row);
    this.later(() => this.mark(), 0);
    return { id, prompt: [voice.game("numType"), voice.num(n)], header: head, options: [], correct: -1, after: [voice.num(n)], token: el("span", "tok", text) };
  }

  private mark() {
    const l = this.line;
    if (!l) return;
    // marks without a key (the ʻ of Oʻ) write themselves
    while (l.at < l.text.length && !codeFor(this.ctx.lang, l.text[l.at])) l.at++;
    this.ctx.stage.querySelectorAll(".numword-line .ch").forEach((c, i) => (c.classList.toggle("on", i < l.at), c.classList.toggle("now", i === l.at)));
  }

  key(hit: KeyHit) {
    const l = this.line;
    if (!l) return super.key(hit);
    if (l.at >= l.text.length) return;
    if (hit.code !== codeFor(this.ctx.lang, l.text[l.at])) {
      if (/^(Key|Bracket|Semicolon|Quote|Comma|Period|Backquote)/.test(hit.code)) {
        this.ctx.kbd?.press(hit.code, "soft");
        this.missed();
        if (this.misses % 3 === 0) this.ctx.kbd?.target(codeFor(this.ctx.lang, l.text[l.at]), false);
      }
      return;
    }
    this.ctx.kbd?.press(hit.code, "good");
    this.ctx.kbd?.target(null);
    sfx.note(l.at);
    l.at++;
    this.mark();
    if (l.at >= l.text.length) void this.solved(this.ctx.stage.querySelector(".numword-head")!, this.round!.after);
  }
}
