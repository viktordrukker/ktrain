import type { KeyHit } from "../input";
import type { OnScreenKeyboard, KbdMode } from "../keyboard";
import { type Lang, content, img, pack, letterKind } from "../content";
import { settings } from "../store";

export type Mood = "happy" | "think" | "oops" | "dance" | "idle";

export interface Ctx {
  lang: Lang;
  stage: HTMLElement;
  kbd: OnScreenKeyboard | null;
  /** how many finds end this stop of the walk; 0 in free play */
  rounds: number;
  /** one round done; on the daily walk the last one ends the activity (then it never resolves).
   *  The token is what she has just made, small: it goes to the row on top. */
  reward(x?: number, y?: number, token?: Element): Promise<void>;
  mascot(m: Mood): void;
  celebrate(x?: number, y?: number, big?: boolean): void;
  /** a wrong try: a soft sound; after three of them in one task somebody comes with a hint */
  miss(): void;
  /** bring the hint now */
  help(): void;
}

export interface Game {
  kbdMode: KbdMode | null;
  start(ctx: Ctx): void;
  key(hit: KeyHit): void;
  stop(): void;
  /** show the way in this very task */
  hint?(): void;
}

export function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

export function picture(cp: string, cls = "pic"): HTMLImageElement {
  const i = el("img", cls);
  i.src = img(cp);
  i.alt = "";
  i.draggable = false;
  return i;
}

/** The picture of a letter: painted for the alphabet book if there is one, otherwise the usual one. */
export function letterPic(cp: string, cls = "pic"): HTMLImageElement {
  const i = picture(cp, cls);
  if (content.art.primer.includes(cp)) {
    i.src = `./assets/primer/${cp}.webp`;
    i.classList.add("painted");
  }
  return i;
}

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
export const pick = <T,>(a: readonly T[]): T => a[Math.floor(Math.random() * a.length)];
export function shuffle<T>(a: T[]): T[] {
  const b = a.slice();
  for (let i = b.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [b[i], b[j]] = [b[j], b[i]];
  }
  return b;
}

export const praiseClip = (lang: Lang) => `p_${Math.floor(Math.random() * pack(lang).phrases.praise.length)}`;
/** Praise now and then, not after every answer: keeps the pace quick. */
export const somePraise = (lang: Lang, chance = 0.3): string[] => (Math.random() < chance ? [praiseClip(lang)] : []);

/** Letter as shown on screen: capitals, optionally with the small letter. */
export function disp(label: string): string {
  if (!settings.lowercase) return label;
  const low = label.toLowerCase();
  return low === label ? label : label + low;
}

/** A letter in the colour of its kind: vowels warm, consonants blue. */
export function letterEl(cls: string, label: string): HTMLElement {
  return el("div", `${cls} ${letterKind(label)}`, disp(label));
}

/** Centre of an element, for aiming effects. */
export function center(e: Element): [number, number] {
  const r = e.getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height / 2];
}

/** Base class: guards timers so nothing fires after the game is left. */
export abstract class BaseGame implements Game {
  abstract kbdMode: KbdMode | null;
  protected ctx!: Ctx;
  protected alive = false;
  private timers: number[] = [];

  start(ctx: Ctx) {
    this.ctx = ctx;
    this.alive = true;
    this.begin();
  }
  stop() {
    this.alive = false;
    this.timers.forEach(clearTimeout);
  }
  protected later(fn: () => void, ms: number) {
    this.timers.push(window.setTimeout(() => this.alive && fn(), ms));
  }
  protected async wait(ms: number) {
    await sleep(ms);
    return this.alive;
  }
  protected abstract begin(): void;
  abstract key(hit: KeyHit): void;
}

/** Weighted choice that prefers less-practised items. */
export function pickLearning<T>(items: T[], score: (t: T) => number, avoid?: T): T {
  const pool = items.length > 1 && avoid !== undefined ? items.filter((i) => i !== avoid) : items;
  const weights = pool.map((t) => 1 / (1 + score(t)) + 0.15);
  let r = Math.random() * weights.reduce((a, b) => a + b, 0);
  for (let i = 0; i < pool.length; i++) if ((r -= weights[i]) <= 0) return pool[i];
  return pool[pool.length - 1];
}

