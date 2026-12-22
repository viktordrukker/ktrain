/** Instructions without words: a hand shows once what can be done here. It never gives the answer to a task away. */
import { content, img } from "./content";
import { progress, save } from "./store";
import { sleep } from "./games/common";

let live: HTMLElement | null = null;
let run = 0;

export function hideHand() {
  run++;
  live?.remove();
  live = null;
}

/** The hand goes to each element in turn and taps it; with drag it carries from the first to the next. */
export async function showHand(els: (Element | null | undefined)[], drag = false): Promise<void> {
  hideHand();
  const me = run;
  const at = (e: Element) => {
    const r = e.getBoundingClientRect();
    return [r.left + r.width / 2, r.top + r.height * 0.62];
  };
  const list = els.filter((e): e is Element => !!e?.isConnected);
  if (!list.length) return;
  const h = document.createElement("img");
  h.className = "show-hand";
  h.src = img(content.ui.point);
  h.alt = "";
  const pos = (e: Element, press: boolean) => {
    const [x, y] = at(e);
    h.style.transform = `translate(${x}px, ${y}px) translate(-50%, -6%) scaleY(-1) scale(${press ? 0.84 : 1})`;
  };
  // it appears where it is needed, it does not fly in from the corner
  pos(list[0], false);
  document.body.append(h);
  live = h;
  await sleep(60);
  h.classList.add("in");
  for (const [i, e] of list.entries()) {
    if (me !== run) return;
    pos(e, drag && i > 0);
    await sleep(i ? 750 : 420);
    if (me !== run) return;
    pos(e, true);
    await sleep(drag && !i ? 260 : 300);
    if (me !== run) return;
    if (!drag || i === list.length - 1) pos(e, false);
    await sleep(240);
  }
  if (me !== run) return;
  h.classList.remove("in");
  await sleep(350);
  if (me === run) hideHand();
}

/** Only the first two times she meets this kind of task. */
export function firstTimes(key: string, times = 2): boolean {
  const n = progress.shown[key] ?? 0;
  if (n >= times) return false;
  progress.shown[key] = n + 1;
  save();
  return true;
}
