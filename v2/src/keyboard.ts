/** On-screen keyboard that mirrors the physical keys (by event.code) in the selected language. */
import { type Lang, keyLabels, letterKind, pack, img, content, unitByLabel, voice } from "./content";

const DIGITS = ["Digit1", "Digit2", "Digit3", "Digit4", "Digit5", "Digit6", "Digit7", "Digit8", "Digit9", "Digit0"];
// row offsets (in key widths) like a real keyboard
const OFFSETS = [0, 0.35, 0.75];

export type KbdMode = "letters" | "digits" | "text" | "all"; // text = letters and a space bar, all = also digits

export class OnScreenKeyboard {
  el = document.createElement("div");
  private keys = new Map<string, HTMLElement>();
  private pointer = document.createElement("img");

  constructor(lang: Lang, mode: KbdMode) {
    this.el.className = `kbd kbd-${mode}`;
    const labels = keyLabels(lang);
    const rows: string[][] = [];
    if (mode === "digits" || mode === "all") rows.push(DIGITS);
    if (mode !== "digits") for (const r of pack(lang).keyboard.rows) rows.push(r.map((c) => c.split(":")[0]));
    if (mode === "text" || mode === "all") rows.push(["Space"]);
    rows.forEach((row, ri) => {
      const rowEl = document.createElement("div");
      rowEl.className = "kbd-row";
      const off = mode === "digits" ? 0 : (OFFSETS[mode === "all" ? ri - 1 : ri] ?? 0);
      rowEl.style.paddingLeft = `calc(var(--key) * ${off})`;
      row.forEach((code) => {
        const k = document.createElement("div");
        k.className = code === "Space" ? "key space" : "key";
        k.dataset.code = code;
        const label = code.startsWith("Digit") ? code.slice(5) : labels.get(code) ?? "";
        k.textContent = label;
        const u = code.startsWith("Digit") ? null : unitByLabel(lang, label);
        if (u) k.dataset.say = voice.letter(u);
        else if (code.startsWith("Digit")) k.dataset.say = voice.num(Number(label));
        if (label && !code.startsWith("Digit")) k.classList.add(letterKind(label));
        rowEl.appendChild(k);
        this.keys.set(code, k);
      });
      this.el.appendChild(rowEl);
    });
    this.pointer.className = "kbd-pointer";
    this.pointer.src = img(content.ui.point);
    this.pointer.alt = "";
    this.el.appendChild(this.pointer);
  }

  has(code: string) {
    return this.keys.has(normalizeCode(code));
  }

  press(code: string, kind: "hit" | "good" | "soft" = "hit") {
    const k = this.keys.get(normalizeCode(code));
    if (!k) return;
    k.classList.remove("hit", "good", "soft");
    void k.offsetWidth; // restart the animation
    k.classList.add(kind);
  }

  /** Glow + pointing hand over the key the child should find. */
  target(code: string | null, strong = true) {
    for (const k of this.keys.values()) k.classList.remove("target", "target-soft");
    this.pointer.classList.remove("show");
    if (!code) return;
    const k = this.keys.get(code);
    if (!k) return;
    k.classList.add(strong ? "target" : "target-soft");
    if (strong) {
      requestAnimationFrame(() => {
        const kr = k.getBoundingClientRect();
        const br = this.el.getBoundingClientRect();
        this.pointer.style.left = `${kr.left - br.left + kr.width / 2}px`;
        this.pointer.style.top = `${kr.top - br.top}px`;
        this.pointer.classList.add("show");
      });
    }
  }

  markDone(code: string, on: boolean) {
    this.keys.get(code)?.classList.toggle("done", on);
  }

  clearDone() {
    for (const k of this.keys.values()) k.classList.remove("done");
  }
}

export function normalizeCode(code: string) {
  const m = /^Numpad(\d)$/.exec(code);
  return m ? `Digit${m[1]}` : code;
}
