/**
 * The first screen is already the keyboard: she writes her own name (or "hello") and the day begins.
 * The first key wakes the sound; the voice greets her and names every letter she presses.
 */
import { type Lang, codeFor, letterKind, pack, voice, unitByLabel } from "./content";
import { settings } from "./store";
import { OnScreenKeyboard } from "./keyboard";
import { el } from "./games/common";
import { heroPic, isPainted } from "./worlds";
import { say, sfx, unlockAudio } from "./audio";
import type { KeyHit } from "./input";

export class StartScreen {
  private cells: { el: HTMLElement; ch: string; code: string }[] = [];
  private at = 0;
  private woke = false;
  private kbd: OnScreenKeyboard;
  private idle = 0;
  private missed = 0;

  constructor(host: HTMLElement, private wake: () => void, private done: () => void, skip: () => void) {
    const lang: Lang = settings.lang;
    const name = settings.name.trim().toUpperCase();
    const mine = !!name && [...name].every((c) => c !== " " && codeFor(lang, c));
    this.prompt = [voice.game(mine ? "startName" : "startWord")];
    const wrap = el("div", "start");
    const line = el("div", "start-line");
    for (const ch of mine ? name : pack(lang).ui.hello) {
      const c = el("span", `start-key ${letterKind(ch)}`, ch);
      line.append(c);
      this.cells.push({ el: c, ch, code: codeFor(lang, ch)! });
    }
    this.kbd = new OnScreenKeyboard(lang, "letters");
    this.kbd.el.classList.add("hands");
    this.kbd.el.addEventListener("pointerdown", (e) => {
      const k = (e.target as HTMLElement).closest(".key") as HTMLElement | null;
      e.preventDefault();
      e.stopPropagation();
      if (k) this.key({ code: k.dataset.code!, key: k.textContent ?? "", time: performance.now() });
    });
    const board = el("div", "kbd-wrap start-kbd");
    board.append(this.kbd.el);
    // for those in a hurry, and for hands that cannot type yet
    const go = el("button", "paper play-btn");
    go.setAttribute("aria-label", "Играть");
    go.append(el("span", "play-tri"));
    go.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      e.stopPropagation();
      clearTimeout(this.idle);
      skip();
    });
    if (isPainted()) {
      const h = el("img", "pic start-hero");
      h.src = heroPic("happy");
      h.alt = "";
      wrap.append(h);
    }
    wrap.append(line, board, go);
    wrap.addEventListener("pointerdown", () => this.hello());
    host.append(wrap);
    this.mark();
  }
  private prompt: string[];

  stop() {
    clearTimeout(this.idle);
  }

  private hello() {
    if (this.woke) return;
    this.woke = true;
    unlockAudio();
    this.wake();
    void say(settings.lang, this.prompt);
  }

  private mark() {
    this.cells.forEach((c, i) => c.el.classList.toggle("now", i === this.at));
    // the key is shown at once only when it is hard to find
    this.kbd.target(this.cells[this.at]?.code ?? null, this.missed >= 1);
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      this.kbd.target(this.cells[this.at]?.code ?? null, true);
      if (this.woke) void say(settings.lang, this.prompt);
    }, 8000);
  }

  key(h: KeyHit) {
    if (/^(Enter|NumpadEnter)$/.test(h.code) && this.woke) return this.done();
    const first = !this.woke;
    this.hello();
    const c = this.cells[this.at];
    if (!c) return;
    if (h.code !== c.code) {
      if (first || !/^(Key|Bracket|Semicolon|Quote|Comma|Period|Backquote)/.test(h.code)) return;
      this.kbd.press(h.code, "soft");
      sfx.boop();
      this.missed++;
      return this.mark();
    }
    this.missed = 0;
    this.kbd.press(h.code, "good");
    c.el.classList.add("on");
    sfx.note(this.at);
    const u = unitByLabel(settings.lang, c.ch);
    if (u && !first) void say(settings.lang, [voice.letter(u)]);
    this.at++;
    this.mark();
    if (this.at >= this.cells.length) {
      clearTimeout(this.idle);
      window.setTimeout(this.done, 700);
    }
  }
}
