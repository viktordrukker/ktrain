/** "Magic keys": every key does something delightful. No goals, no mistakes. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, disp, pick, countItems, center } from "./common";
import { unitForCode, unitByLabel, digitForCode, voice } from "../content";
import { say, sfx } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

export class FreeGame extends BaseGame {
  kbdMode = "all" as const;
  private card!: HTMLElement;
  private lastCode = "";
  private lastTime = 0;
  private col = 0;

  protected begin() {
    this.card = el("div", "free-card");
    const hint = el("div", "free-hint");
    hint.append(picture("2728", "pic pulse"));
    this.card.append(hint);
    this.ctx.stage.append(this.card);
    say(this.ctx.lang, [voice.game("introFree")]);
  }

  key(hit: KeyHit) {
    const { lang } = this.ctx;
    progress.presses++;
    save();
    this.ctx.kbd?.press(hit.code);
    const now = hit.time;
    // Uzbek: O/G followed by the ʻ key shows Oʻ / Gʻ
    let unit = unitForCode(lang, hit.code);
    if (lang === "uz" && (hit.code === "Quote" || hit.code === "Backquote") && now - this.lastTime < 1500) {
      if (this.lastCode === "KeyO") unit = unitByLabel(lang, "Oʻ");
      if (this.lastCode === "KeyG") unit = unitByLabel(lang, "Gʻ");
    }
    this.lastCode = hit.code;
    this.lastTime = now;

    const digit = digitForCode(hit.code);
    if (unit) return this.showLetter(unit);
    if (digit !== null) return this.showDigit(digit);
    this.fun(hit.code);
  }

  private swap(node: HTMLElement) {
    for (const old of [...this.card.children] as HTMLElement[]) {
      if (old.classList.contains("leave")) continue;
      old.classList.add("leave");
      setTimeout(() => old.remove(), 350);
    }
    this.card.append(node);
  }

  private showLetter(u: NonNullable<ReturnType<typeof unitForCode>>) {
    const { lang } = this.ctx;
    const box = el("div", "letter-show");
    const L = el("div", "big-letter", disp(u.label));
    L.style.setProperty("--hue", String((this.col++ * 47) % 360));
    box.append(L);
    if (u.emoji) {
      const p = picture(u.emoji, "pic big-pic pop-in");
      box.append(p);
      const w = el("div", "word-caption");
      // highlight the letter inside the word
      const word = u.word ?? "";
      const i = word.toUpperCase().indexOf(u.label.toUpperCase());
      if (i >= 0) {
        w.append(document.createTextNode(word.slice(0, i)));
        w.append(el("b", "", word.slice(i, i + u.label.length)));
        w.append(document.createTextNode(word.slice(i + u.label.length)));
      } else w.textContent = word;
      box.append(w);
    }
    this.swap(box);
    sfx.note(this.col);
    const [x, y] = center(L);
    fx.sparks(x, y);
    this.ctx.mascot("happy");
    say(lang, [voice.letterWord(u)]);
  }

  private showDigit(n: number) {
    const { lang } = this.ctx;
    const box = el("div", "letter-show digit-show");
    const L = el("div", "big-letter", String(n));
    L.style.setProperty("--hue", String((n * 36) % 360));
    const grid = el("div", "count-grid");
    const item = pick(countItems);
    for (let i = 0; i < n; i++) {
      const p = picture(item, "pic count-pic pop-in");
      p.style.animationDelay = `${i * 70}ms`;
      grid.append(p);
    }
    if (n === 0) grid.append(el("div", "zero-bubble"));
    box.append(L, grid);
    this.swap(box);
    sfx.note(n + 2);
    say(lang, [voice.digit(n)]);
  }

  private fun(code: string) {
    const W = innerWidth;
    switch (code) {
      case "Space":
        fx.bubbles(16);
        sfx.bubbles();
        break;
      case "Enter":
      case "NumpadEnter":
        fx.balloons(8);
        sfx.chime();
        this.ctx.mascot("dance");
        break;
      case "ArrowLeft":
        fx.shower(W, -1);
        sfx.whoosh();
        break;
      case "ArrowRight":
        fx.shower(0, 1);
        sfx.whoosh();
        break;
      case "ArrowUp":
      case "ArrowDown":
        sfx.boing();
        this.ctx.mascot("dance");
        fx.stars(W / 2, innerHeight * 0.4, 18);
        break;
      case "Backspace":
      case "Delete":
        sfx.whoosh();
        this.swap(el("div"));
        break;
      default:
        sfx.pop();
        fx.stars(Math.random() * W, innerHeight * (0.2 + Math.random() * 0.4), 10);
    }
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight * 0.4);
    this.ctx.mascot("dance");
  }
}
