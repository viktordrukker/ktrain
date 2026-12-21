/** Free typing: every letter key shows its letter and a word. No goals, no mistakes, no fireworks. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, letterEl, pick, countItems } from "./common";
import { unitForCode, unitByLabel, digitForCode, voice } from "../content";
import { say, sfx } from "../audio";
import { progress, save } from "../store";

export class FreeGame extends BaseGame {
  kbdMode = "all" as const;
  private card!: HTMLElement;
  private lastCode = "";
  private lastTime = 0;

  protected begin() {
    this.card = el("div", "free-card");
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
    sfx.pop();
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
    const L = letterEl("big-letter", u.label);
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
    sfx.pop();
    this.ctx.mascot("happy");
    say(lang, [voice.letterWord(u)]);
  }

  private showDigit(n: number) {
    const { lang } = this.ctx;
    const box = el("div", "letter-show digit-show");
    const L = el("div", "big-letter", String(n));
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
    sfx.pop();
    say(lang, [voice.digit(n)]);
  }

}
