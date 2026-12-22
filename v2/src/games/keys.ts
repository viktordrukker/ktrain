/**
 * "Keyboard": the first steps of real typing. Keys come in pairs, one for each hand, from the middle row outwards.
 *  new  – two new keys: see the picture, hear the letter, press       row – a line of letters made of the open keys
 *  ear  – only the voice says the letter                              pic – what is it? press its first letter
 *  word – a word made of the keys that are already open
 * The keys she knows stay coloured: the keyboard itself shows how much of it is hers.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, letterPic, picture, center, pick, shuffle, letterEl, somePraise } from "./common";
import { type Unit, pack, voice, codeFor, letterKind, type ReadWord } from "../content";
import { normalizeCode } from "../keyboard";
import { say, speaks, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save, settings, findKey } from "../store";
import { levelUp, review } from "../learn";

const PAIRS = [["KeyF", "KeyJ"], ["KeyD", "KeyK"], ["KeyS", "KeyL"], ["KeyA", "Semicolon"], ["KeyG", "KeyH"], ["KeyR", "KeyU"], ["KeyE", "KeyI"], ["KeyT", "KeyY"], ["KeyW", "KeyO"], ["KeyQ", "KeyP"],
  ["KeyV", "KeyM"], ["KeyB", "KeyN"], ["KeyC", "Comma"], ["KeyX", "Period"], ["KeyZ", "Quote"], ["BracketLeft", "BracketRight"], ["Backquote"]];

type Kind = "name" | "new" | "row" | "ear" | "pic" | "word";
interface Cell {
  u: Unit | null;
  ch: string;
  code: string;
  el: HTMLElement;
}

export class KeysGame extends BaseGame {
  kbdMode = "letters" as const;
  private card!: HTMLElement;
  private line!: HTMLElement;
  private cells: Cell[] = [];
  private at = 0;
  private misses = 0;
  private here = 0;
  private busy = true;
  private idle = 0;
  private n = 0;
  private kind: Kind = "row";
  private telling = false;
  private prompt: string[] = [];
  private word?: ReadWord;
  private shown = new Set<number>();

  private get level() {
    return progress.levels[`keys:${this.ctx.lang}`] ?? 0;
  }
  /** Units typed with one key, by the key. */
  private byCode = new Map<string, Unit>();
  private pairs: string[][] = [];
  private get open() {
    return Math.min(this.pairs.length, 2 + Math.floor(this.level / 2));
  }

  protected begin() {
    for (const u of pack(this.ctx.lang).units) if (u.keys.length === 1 && !this.byCode.has(u.keys[0])) this.byCode.set(u.keys[0], u);
    this.pairs = PAIRS.map((p) => p.filter((c) => this.byCode.has(c))).filter((p) => p.length);
    const wrap = el("div", "keys-wrap");
    this.card = el("div", "keys-card");
    this.line = el("div", "paper keys-line");
    wrap.append(this.card, this.line);
    this.ctx.stage.append(wrap);
    this.ctx.kbd?.el.classList.add("hands");
    this.later(() => this.next(), 250);
  }

  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private known = (code: string) => (progress.finds[findKey(this.ctx.lang, this.byCode.get(code)?.id ?? "")] ?? 0) >= 3;

  private next() {
    const open = this.open;
    const codes = this.pairs.slice(0, open).flat();
    const newest = this.pairs[open - 1];
    const fresh = newest.filter((c) => !this.known(c));
    // a word in which every letter is open
    const words = pack(this.ctx.lang).read.filter((w) => w !== this.word && w.w.length <= 7 && [...w.w].every((c) => codes.includes(codeFor(this.ctx.lang, c) ?? "-")));
    const plan: Kind[] = fresh.length && !this.shown.has(open) ? ["new"] : ["row", "ear", "pic", "word", "row", "word"];
    let k = plan[this.n % plan.length];
    if (k === "word" && !words.length) k = "row";
    if (k === "ear" && !speaks()) k = "pic";
    // every keyboard lesson starts with her own name
    const name = settings.name.trim().toUpperCase();
    const mine = [...name].map((c) => codeFor(this.ctx.lang, c)).filter((c): c is string => !!c && this.byCode.has(c));
    if (this.n === 0 && name && mine.length === name.length) k = "name";
    if (k === "new") this.shown.add(open);
    this.kind = k;
    this.n++;
    this.at = this.misses = this.here = 0;
    this.telling = false;
    this.card.replaceChildren();
    this.line.replaceChildren();
    this.line.classList.remove("right");
    let list: string[];
    if (k === "name") list = mine;
    else if (k === "new") list = [...newest, ...newest, ...newest].slice(0, 6);
    else if (k === "row") {
      // more of the new ones, never three in a row
      list = [];
      while (list.length < Math.min(8, 5 + Math.floor(this.level / 6))) {
        const c = Math.random() < 0.45 ? pick(newest) : pick(codes);
        if (c !== list.at(-1) || Math.random() < 0.3) list.push(c);
      }
    } else if (k === "ear") list = shuffle(codes).slice(0, 4);
    else if (k === "pic") {
      const good = codes.filter((c) => this.starts(this.byCode.get(c)!));
      list = shuffle(good).slice(0, 3);
      if (!list.length) list = shuffle(codes).slice(0, 4);
    } else {
      this.word = words[Math.floor(Math.random() * words.length)];
      list = [...this.word.w].map((c) => codeFor(this.ctx.lang, c)!);
    }
    this.cells = list.map((code) => {
      const u = this.byCode.get(code) ?? null;
      const ch = u?.label ?? "";
      const hide = k === "ear" || k === "pic";
      const e = el("span", `ch ${hide ? "" : letterKind(ch)}`, hide ? "" : ch);
      this.line.append(e);
      return { u, ch, code, el: e };
    });
    this.prompt = [voice.game(({ name: "typeName", new: "keysNew", row: "keysRow", ear: "keysEar", pic: "keysPic", word: "keysWord" } as const)[k])];
    this.ctx.kbd?.clearDone();
    for (const c of this.byCode.keys()) this.ctx.kbd?.markDone(c, this.known(c));
    this.busy = false;
    this.mark(true);
  }
  private starts = (u: Unit) => !!u.emoji && !!u.word && u.word.toUpperCase().startsWith(u.label.toUpperCase());

  /** The next letter: big on the card, with its picture where the picture does not give the answer away. */
  private mark(first = false) {
    this.cells.forEach((c, i) => c.el.classList.toggle("now", i === this.at));
    const c = this.cells[this.at];
    this.here = 0;
    const u = c.u;
    const ask: string[] = first ? [...this.prompt] : [];
    this.card.className = `keys-card k-${this.kind}`;
    if (this.kind === "word") {
      if (first) this.card.replaceChildren(picture(this.word!.emoji, "pic keys-pic"));
    } else if (this.kind === "ear") {
      const b = el("button", "paper keys-ear", "?");
      b.addEventListener("pointerdown", (e) => (e.preventDefault(), void say(this.ctx.lang, [voice.letter(u!)])));
      this.card.replaceChildren(b);
      ask.push(voice.letter(u!));
    } else if (this.kind === "pic") {
      this.card.replaceChildren(letterPic(u!.emoji!, "pic keys-pic"));
    } else {
      this.card.replaceChildren(letterEl("paper keys-big", c.ch));
      if (u?.emoji) this.card.append(letterPic(u.emoji, "pic keys-pic"));
      if (first || this.kind === "new") ask.push(voice.letter(u!));
    }
    const strong = this.kind === "new" || ((this.kind === "row" || this.kind === "word" || this.kind === "name") && !this.known(c.code) && (progress.finds[findKey(this.ctx.lang, u?.id ?? "")] ?? 0) < 1);
    this.ctx.kbd?.target(strong ? c.code : null, strong);
    if (ask.length) say(this.ctx.lang, ask, { gap: 150 });
    this.arm();
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      const c = this.cells[this.at];
      this.ctx.kbd?.target(c.code, false);
      say(this.ctx.lang, this.kind === "pic" ? this.prompt : [voice.letter(c.u!)]);
      this.arm();
    }, 9000);
  }

  key(hit: KeyHit) {
    if (this.busy) return;
    if (this.telling) {
      // show the next picture; this key was pressed before she could see it
      this.telling = false;
      stopVoice();
      return this.mark();
    }
    const c = this.cells[this.at];
    const code = normalizeCode(hit.code);
    if (code === c.code) {
      this.ctx.kbd?.press(code, "good");
      c.el.textContent = c.ch;
      c.el.className = `ch on ${letterKind(c.ch)}`;
      const k = findKey(this.ctx.lang, c.u!.id);
      if (!this.here) progress.finds[k] = (progress.finds[k] ?? 0) + 1;
      review(k, this.here === 0);
      this.ctx.kbd?.markDone(code, this.known(code));
      sfx.note(this.at % 8);
      this.at++;
      if (this.at >= this.cells.length) return void this.done();
      // the letter sounds as it is pressed; the next one waits
      if (this.kind === "pic") {
        const u = c.u!;
        // "V is for volcano" is worth hearing, but the next key may cut it short
        const at = this.at;
        this.telling = true;
        void say(this.ctx.lang, [voice.letterWord(u)]).then(() => {
          if (!this.alive || !this.telling || at !== this.at) return;
          this.telling = false;
          this.mark();
        });
        return;
      }
      if (this.kind !== "ear" && this.kind !== "new") void say(this.ctx.lang, [voice.letter(c.u!)]);
      return this.mark();
    }
    if (/^(Shift|Control|Alt|Meta|CapsLock|Tab|Enter|Backspace|Arrow|Space|Digit|Numpad)/.test(hit.code)) return;
    if (this.ctx.lang === "uz" && /^(Quote|Backquote)/.test(hit.code)) return;
    this.ctx.kbd?.press(code, "soft");
    sfx.boop();
    this.misses++;
    this.here++;
    this.ctx.miss();
    this.arm();
    // first she hears what she has pressed, then sees where to go
    const wrong = this.byCode.get(code);
    if (this.here === 1 && wrong) say(this.ctx.lang, [voice.letter(wrong)]);
    else {
      this.ctx.kbd?.target(c.code, true);
      say(this.ctx.lang, [voice.letter(c.u!)]);
    }
  }

  private async done() {
    this.busy = true;
    clearTimeout(this.idle);
    this.ctx.kbd?.target(null);
    const good = this.misses <= Math.floor(this.cells.length / 5);
    levelUp("keys", this.ctx.lang, good);
    save();
    stopVoice();
    sfx.chime();
    this.line.classList.add("right");
    this.ctx.mascot("happy");
    const [x, y] = center(this.line);
    fx.leaves(x, y);
    const last = this.cells.at(-1)!;
    await say(this.ctx.lang, [...(this.kind === "word" ? [voice.word(this.word!.w)] : this.kind === "pic" || this.kind === "new" ? [voice.letterWord(last.u!)] : []), ...somePraise(this.ctx.lang, 0.3)], { gap: 150 });
    if (!(await this.wait(350))) return;
    await this.ctx.reward(x, y, this.kind === "word" ? picture(this.word!.emoji) : el("span", "tok", [...new Set(this.cells.map((c) => c.ch))].slice(0, 4).join("")));
    if (this.alive) this.next();
  }
}
