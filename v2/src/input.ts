/**
 * Keyboard guard for a toddler:
 *  - swallows every key (no browser shortcuts, zoom, find, reload, back...) while the game is active;
 *  - ignores auto-repeat from a held key;
 *  - detects palm smashes (many keys at once) and reports them as one "smash" event;
 *  - forgets held keys when the window loses focus, so a lost keyup never leaves a key "stuck".
 */

import { isIOS } from "./touch";

export interface KeyHit {
  code: string;
  key: string;
  time: number;
}

type Handler = (hit: KeyHit) => void;

const SMASH_WINDOW = 140; // ms
const SMASH_KEYS = 4; // keys within the window, or held together
const TOGETHER = 45; // ms: closer presses are one touch
const SMASH_COOLDOWN = 650; // ms during which further keys are ignored

export class KeyGuard {
  active = false;
  onKey: Handler = () => {};
  onSmash: (x: KeyHit) => void = () => {};
  /** keys that are always allowed through to the page (e.g. inside the parent panel) */
  passThrough = () => false;

  private held = new Set<string>();
  private recent: number[] = [];
  private pending: KeyHit[] = [];
  private flushTimer = 0;
  private cooldownUntil = 0;

  constructor() {
    const opts = { capture: true } as const;
    addEventListener("keydown", (e) => this.down(e), opts);
    addEventListener("keyup", (e) => this.up(e), opts);
    addEventListener("keypress", (e) => this.block(e), opts);
    addEventListener("blur", () => this.held.clear());
    // a key that is still waiting belongs to what was chosen before this touch
    addEventListener("pointerdown", () => this.pending.length && (clearTimeout(this.flushTimer), this.flush()), opts);
    document.addEventListener("visibilitychange", () => this.held.clear());
  }

  private block(e: KeyboardEvent) {
    if (!this.active || this.passThrough()) return false;
    e.preventDefault();
    e.stopImmediatePropagation();
    return true;
  }

  private up(e: KeyboardEvent) {
    this.held.delete(e.code);
    this.block(e); // e.g. stops a lone Alt release from focusing the browser menu
  }

  private down(e: KeyboardEvent) {
    if (!this.block(e)) return;
    if (e.repeat || e.isComposing) return;
    // the moment of the press itself: on a busy page events are handled late and in a heap
    const now = e.timeStamp || performance.now();
    this.held.add(e.code || e.key);
    this.recent = this.recent.filter((t) => now - t < SMASH_WINDOW);
    this.recent.push(now);
    const hit: KeyHit = { code: e.code || e.key, key: e.key, time: now };

    if (now < this.cooldownUntil) return;
    if (this.recent.length >= SMASH_KEYS || this.held.size >= SMASH_KEYS) {
      this.pending = [];
      clearTimeout(this.flushTimer);
      this.cooldownUntil = now + SMASH_COOLDOWN;
      this.recent = [];
      this.onSmash(hit);
      return;
    }
    // Delay very slightly so that the first keys of a smash are not counted as real presses.
    this.pending.push(hit);
    clearTimeout(this.flushTimer);
    this.flushTimer = window.setTimeout(() => this.flush(), TOGETHER);
  }

  private flush() {
    const list = this.pending;
    this.pending = [];
    // 2-3 keys landing together: only the first one counts. Keys pressed one after another are all real, even if they waited here together
    let last = -1000;
    for (const hit of list) {
      if (hit.time - last < TOGETHER) this.onExtra(hit);
      else this.onKey(hit);
      last = hit.time;
    }
  }

  /** extra keys pressed in the same instant: a little sparkle, nothing more */
  onExtra: Handler = () => {};
}

// ------------------------------------------------------------- browser-level protection

export const browserGuard = {
  playing: false,
  init() {
    // Block right-click menu, text selection, dragging pictures, pinch / ctrl+wheel zoom.
    const stop = (e: Event) => this.playing && e.preventDefault();
    addEventListener("contextmenu", (e) => e.preventDefault());
    addEventListener("dragstart", (e) => e.preventDefault());
    addEventListener("selectstart", stop);
    addEventListener("wheel", (e) => (e.ctrlKey || (this.playing && !(e.target as Element).closest?.(".album-sheet, .panel, .worlds-row"))) && e.preventDefault(), { passive: false });
    addEventListener("gesturestart", (e) => e.preventDefault());
    addEventListener("touchmove", (e) => this.playing && e.touches.length > 1 && e.preventDefault(), { passive: false });
    // Ctrl+W / closing the tab: ask the browser to confirm (only shown after interaction).
    addEventListener("beforeunload", (e) => {
      if (this.playing) {
        e.preventDefault();
        e.returnValue = "";
      }
    });
  },
};

// ------------------------------------------------------------- fullscreen + keyboard lock

type KbLock = { lock?: (keys?: string[]) => Promise<void>; unlock?: () => void };

export const isFullscreen = () => !!document.fullscreenElement;

export async function enterFullscreen(): Promise<boolean> {
  if (isIOS) return false;
  try {
    if (!document.fullscreenElement) await document.documentElement.requestFullscreen({ navigationUI: "hide" });
  } catch {
    return false;
  }
  try {
    // In fullscreen Chrome lets the page capture Esc, Alt+Tab, Win, Ctrl+W, etc.
    // (to leave fullscreen a grown-up has to HOLD Esc for 2 seconds).
    await (navigator as unknown as { keyboard?: KbLock }).keyboard?.lock?.();
  } catch {
    /* not supported: we still block what we can */
  }
  return true;
}

export async function exitFullscreen() {
  try {
    (navigator as unknown as { keyboard?: KbLock }).keyboard?.unlock?.();
  } catch {
    /* ignore */
  }
  if (document.fullscreenElement) await document.exitFullscreen().catch(() => {});
}
