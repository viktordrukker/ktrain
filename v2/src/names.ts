/**
 * Everything that has a name says it: rest the mouse on it, or touch it. A finger that slides along a row names one thing after another
 * and chooses nothing; a tap names and answers. Give an element data-say="clip clip" and it takes part.
 * Inside ".quiet" nothing is named: something is being shown or counted there.
 */
import { nameIt, unlockAudio } from "./audio";
import { settings } from "./store";

let on: HTMLElement | null = null;
let timer = 0;

function find(at: Element | null): HTMLElement | null {
  const e = at?.closest?.<HTMLElement>("[data-say]") ?? null;
  return e && !e.closest(".quiet") ? e : null;
}
function name(e: HTMLElement | null) {
  if (e === on) return;
  on?.classList.remove("said");
  on = e;
  if (!e) return;
  e.classList.add("said");
  void nameIt(settings.lang, e.dataset.say!.split(" "));
}

export function initNames() {
  addEventListener("pointerover", (e) => {
    if (e.pointerType !== "mouse") return;
    clearTimeout(timer);
    const f = find(e.target as Element);
    if (f === on) return;
    // passing by is not resting
    timer = window.setTimeout(() => name(f), f ? 110 : 0);
  }, { capture: true });
  addEventListener("pointerdown", (e) => {
    if (e.pointerType === "mouse" || !e.isTrusted) return;
    const f = find(e.target as Element);
    on = null;
    if (f) unlockAudio();
    name(f);
  }, { capture: true });
  addEventListener("pointermove", (e) => {
    if (e.pointerType === "mouse" || !on) return;
    const f = find(document.elementFromPoint(e.clientX, e.clientY));
    if (f) name(f);
  }, { capture: true });
  for (const t of ["pointerup", "pointercancel"]) addEventListener(t, (e) => (e as PointerEvent).pointerType !== "mouse" && (on?.classList.remove("said"), (on = null)), { capture: true });
}
