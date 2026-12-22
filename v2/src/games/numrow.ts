/** The nine digits in their constant order. Each says its name (names.ts). Pressing the wrong one does nothing at all. */
import { el } from "./common";
import { voice } from "../content";

export class NumRow {
  readonly el = el("div", "num-row");
  private keys: HTMLElement[] = [];

  constructor(pressed: (n: number) => void) {
    for (let n = 1; n <= 9; n++) {
      const b = el("button", "num-key");
      b.dataset.n = String(n);
      b.dataset.say = voice.num(n);
      const dots = el("span", "num-dots");
      for (let i = 0; i < n; i++) dots.append(el("i"));
      b.append(el("span", "num-digit", String(n)), dots);
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        pressed(n);
      });
      this.keys.push(b);
    }
    this.el.append(...this.keys);
  }

  /** While a number is being shown the row does not talk. */
  set quiet(on: boolean) {
    this.el.classList.toggle("quiet", on);
  }
  key(n: number) {
    return this.keys[n - 1];
  }
  clear() {
    this.keys.forEach((k) => k.classList.remove("right", "glow", "lit"));
  }
}
