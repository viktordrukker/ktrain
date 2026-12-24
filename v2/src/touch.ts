/**
 * Tablets: a swipe is not a tap, and no swipe leaves the game.
 *  - A touch counts when the finger is lifted where it landed. A finger that slides across the cards chooses nothing.
 *    Keys answer at once, and things that are dragged (letters to trace, pieces, clock hands) are left alone.
 *  - Swiping from the edge does not go "back" in the browser; where the system does it anyway, the game goes one step back itself.
 *  - The page does not move, stretch or reload under the finger; only lists scroll.
 */
const DRAGS = ".key, .sheet, .piece, .tray-piece, .trace-card, .dial.live, .mul-rect, .gear, input, .panel, .parent-check";
const SCROLLS = ".album-sheet, .worlds-row, .panel, .cinema-grid, .enc-card";
const SLOP = 14; // px a finger may wander during a tap
const EDGE = 26; // px at the sides where iOS starts its "back" and "forward" swipes

/** iPad and iPhone. There a swipe down throws a page out of full screen, so the game does not use it. */
export const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
export const isTouch = () => matchMedia("(pointer: coarse)").matches;

export function initTouch(back: () => boolean) {
  const taps = new Map<number, { at: Element; x: number; y: number }>();
  addEventListener("pointerdown", (e) => {
    if (e.pointerType === "mouse" || !e.isTrusted) return;
    const at = e.target as Element;
    if (at.closest?.(DRAGS)) return;
    e.stopImmediatePropagation();
    taps.set(e.pointerId, { at, x: e.clientX, y: e.clientY });
  }, { capture: true });
  addEventListener("pointermove", (e) => {
    const t = taps.get(e.pointerId);
    if (t && Math.hypot(e.clientX - t.x, e.clientY - t.y) > SLOP) taps.delete(e.pointerId);
  }, { capture: true });
  addEventListener("pointercancel", (e) => taps.delete(e.pointerId), { capture: true });
  addEventListener("pointerup", (e) => {
    const t = taps.get(e.pointerId);
    taps.delete(e.pointerId);
    if (!t || !t.at.isConnected) return;
    t.at.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, clientX: t.x, clientY: t.y, pointerId: e.pointerId, pointerType: e.pointerType }));
  }, { capture: true });

  document.addEventListener("touchstart", (e) => {
    const x = e.touches[0].clientX;
    if ((x < EDGE || x > innerWidth - EDGE) && e.cancelable) e.preventDefault();
  }, { passive: false });
  document.addEventListener("touchmove", (e) => {
    if (!(e.target as Element).closest?.(SCROLLS) && e.cancelable) e.preventDefault();
  }, { passive: false });

  // one spare step in the history: "back" lands here and the game takes one step back instead of closing
  history.pushState({ trap: 1 }, "", location.href);
  addEventListener("popstate", () => {
    if (back()) history.pushState({ trap: 1 }, "", location.href);
  });
}
