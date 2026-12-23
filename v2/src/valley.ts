/**
 * "My valley": every stop of the walk gives one piece, and she builds a place of her own from them.
 * No prices and no points. Nothing can be done wrong here and nothing disappears.
 */
import type { GameId } from "./store";
import { progress, save, settings } from "./store";
import { wordFor, voice } from "./content";
import { el, picture, shuffle } from "./games/common";
import { say, sfx } from "./audio";

/** What an activity brings. The first ones are not repeated until everything has been found once. */
const PIECES: Record<GameId, string[]> = {
  read: ["1f33b", "1f337", "1f339", "1f33c", "1fabb"],
  type: ["1f332", "1f333", "1f344", "1fab5"],
  math: ["1f407", "1f411", "1f986", "1f413", "1f404", "1f40e"],
  car: ["1f697", "1f69c", "1f682", "1f6b2"],
  space: ["1f680", "1fa81", "1f388"],
  body: ["1f6dd", "26bd", "1f3a0"],
  house: ["1f3e1", "26f2", "1f6d6", "1f3e0"],
  money: ["1f9fa", "26f2", "1f3a0", "1fa91"],
  clock: ["1f989", "1f54a", "1f413"],
  comic: ["hare-happy", "wolf-happy", "bear-calm"],
  count: ["1f407", "1f33b", "1f411", "1f986", "1f3e1", "1f413", "1f332", "1f404", "1f98b", "1f3a0", "1f40e", "1f339", "1f415", "1f43f", "26f2"],
  digit: ["1f332", "1f344", "1f339", "1f3e0"],
  farm: ["1f411", "1f404", "1f40e", "1f413", "1f415"],
  forest: ["1f98c", "1f43f", "1f994", "1f344", "1f332"],
  sea: ["26f5", "1f986", "26f2"],
  africa: ["1f98b", "1f33e", "1f33b"],
  food: ["1f33e", "1f9fa", "1f33c"],
  film: ["26f2", "1fa91", "1f3a0", "26fa"],
  pen: ["1f33c", "1f98b", "1fabb", "1f3e0", "1f41e", "1f40c"],
  numword: ["1f33e", "1f994", "1f344"],
  order: ["1f33c", "26c4", "1f33f"],
  keys: ["1f3e1", "1f333", "1f411", "1f33b", "1f33f"],
  abc: ["1f337", "1f339", "1f40c", "1fabb"],
  mul: ["1f411", "1f404", "1f413"],
  eqn: ["26f2", "1f9fa", "1f3a0"],
  phys: ["1f680", "1f6dd", "26f5", "1f6b2"],
  sudoku: ["26fa", "1f43f", "1f98c"],
  tale: ["bear-calm", "wolf-happy", "hare-happy", "1fab5"],
  trace: ["1f98b", "1f41e", "1f40c"],
  robot: ["1f682", "26f5", "1f69c"],
  blueprint: ["26fa", "1f6d6", "1f3d5"],
  logic: ["1f994", "1f43f", "1f98c"],
  memory: ["1f415", "1f408", "1f33e"],
};
/** Width of a piece in % of the smaller side of the screen, standing in the middle of the meadow. */
const SIZE: Record<string, number> = {
  "1f3e1": 34, "1f3e0": 32, "1f6d6": 29, "1f3a0": 30, "1f332": 30, "1f333": 31, "26f2": 25, "26fa": 24, "1f3d5": 26, "1f6dd": 24, "1f682": 24, "1f69c": 22, "1f697": 21, "26f5": 20,
  "1f680": 24, "1f40e": 22, "1f404": 22, "1f98c": 21, "hare-happy": 17, "wolf-happy": 21, "bear-calm": 23, "1f6b2": 17, "1f98b": 8, "1f41e": 6, "1f40c": 8, "1f344": 9, "1f994": 10, "1f43f": 11, "26bd": 8, "1f9fa": 11,
};
const SKY = new Set(["1fa81", "1f388", "1f54a", "1f98b", "1f680", "1f989"]);
const HORIZON = 45; // % from the top
const WATER = new Set(["1f986", "26f5"]);
/** The pond of the painted meadow. */
const inPond = (x: number, y: number) => ((x - (innerWidth > innerHeight ? 80 : 74)) / 22) ** 2 + ((y - 60) / 13) ** 2 < 1;

export const pieceEl = (p: string, cls = "pic"): HTMLImageElement => {
  if (!p.includes("-")) return picture(p, cls);
  const i = el("img", cls);
  i.src = `./assets/art/${p}.webp`;
  i.alt = "";
  i.draggable = false;
  return i;
};

/** Every level has its own piece, always the same one: it can be seen on the map before it is won. */
export function pieceOf(g: GameId, level: number): string {
  // its own pieces first, then all the others: no two levels near each other bring the same
  const list = [...new Set([...PIECES[g], ...Object.values(PIECES).flat()])];
  return list[(level - 1) % list.length];
}
export function give(p: string) {
  progress.bag.push(p);
  save();
}

/** The next find: something she does not have yet, if there is any. */
export function find(g: GameId): string {
  const have = (p: string) => progress.valley.filter((v) => v.p === p).length + progress.bag.filter((x) => x === p).length;
  const p = shuffle(PIECES[g]).sort((a, b) => have(a) - have(b))[0];
  progress.bag.push(p);
  save();
  return p;
}

const clamp = (n: number, a: number, b: number) => Math.max(a, Math.min(b, n));

export function renderValley(host: HTMLElement, onEmpty: () => void): { key(n: number): void } {
  const field = el("div", "valley");
  const tray = el("div", "paper valley-tray");
  host.append(field, tray);

  const put = (e: HTMLElement, v: { p: string; x: number; y: number }) => {
    // farther away is smaller; the sky has no distance
    const k = v.y < HORIZON ? 0.62 : 0.6 + ((v.y - HORIZON) / (100 - HORIZON)) * 0.75;
    e.style.left = `${v.x}%`;
    e.style.top = `${v.y}%`;
    e.style.width = `${(SIZE[v.p] ?? 13) * k}vmin`;
    e.style.zIndex = String(Math.round(v.y));
  };
  const place = (p: string, x: number, y: number) => ({ p, x: clamp(x, 3, 97), y: clamp(y, SKY.has(p) ? 16 : HORIZON + 4, 97) });

  /** Follow the finger. Below, the point is where the piece stands, not its middle. */
  const drag = (e: PointerEvent, box: HTMLElement, v: { p: string; x: number; y: number }, done: (moved: boolean) => void) => {
    const [sx, sy] = [e.clientX, e.clientY];
    const [ox, oy] = [v.x, v.y];
    let moved = false;
    box.setPointerCapture(e.pointerId);
    const move = (m: PointerEvent) => {
      if (!moved && Math.hypot(m.clientX - sx, m.clientY - sy) < 8) return;
      moved = true;
      box.classList.add("held");
      Object.assign(v, place(v.p, ox + ((m.clientX - sx) / innerWidth) * 100, oy + ((m.clientY - sy) / innerHeight) * 100));
      put(box, v);
    };
    const up = () => {
      box.removeEventListener("pointermove", move);
      box.classList.remove("held");
      done(moved);
    };
    box.addEventListener("pointermove", move);
    box.addEventListener("pointerup", up, { once: true });
    box.addEventListener("pointercancel", up, { once: true });
  };

  const stand = (v: { p: string; x: number; y: number }) => {
    const b = el("button", "piece");
    b.dataset.p = v.p;
    b.append(pieceEl(v.p));
    put(b, v);
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      drag(e, b, v, (moved) => {
        if (moved) return void (sfx.pop(), save());
        b.classList.remove("nudge");
        void b.offsetWidth;
        b.classList.add("nudge");
        const w = wordFor(settings.lang, v.p);
        if (w) void say(settings.lang, [voice.word(w.w)]);
        else sfx.note(Math.round(v.x / 12));
      });
    });
    field.append(b);
    return b;
  };
  progress.valley.forEach(stand);

  const take = (i: number, x: number, y: number) => {
    const p = progress.bag.splice(i, 1)[0];
    const v = place(p, x, y);
    progress.valley.push(v);
    save();
    fill();
    return { v, b: stand(v) };
  };
  /** A tap puts the piece on a free spot; from there it can be moved. */
  const auto = (i: number) => {
    if (!progress.bag[i]) return;
    const sky = SKY.has(progress.bag[i]);
    const swims = WATER.has(progress.bag[i]);
    let best = [40, 76, -1];
    for (let t = 0; t < 60; t++) {
      const [x, y] = [12 + Math.random() * 76, sky ? 18 + Math.random() * 20 : HORIZON + 10 + Math.random() * 30];
      if (!sky && inPond(x, y) !== swims) continue;
      const d = Math.min(99, ...progress.valley.map((v) => Math.hypot(v.x - x, (v.y - y) * 1.4)));
      if (d > best[2]) best = [x, y, d];
    }
    const { b } = take(i, best[0], best[1]);
    b.classList.add("grow");
    sfx.chime();
    if (!progress.bag.length) onEmpty();
  };
  const fill = () => {
    tray.classList.toggle("empty", !progress.bag.length);
    tray.replaceChildren(
      ...progress.bag.slice(0, 9).map((p, i) => {
        const b = el("button", "tray-piece");
        b.append(pieceEl(p), el("span", "badge", String(i + 1)));
        b.addEventListener("pointerdown", (e) => {
          e.preventDefault();
          const [sx, sy] = [e.clientX, e.clientY];
          b.setPointerCapture(e.pointerId);
          let v: { p: string; x: number; y: number } | null = null;
          let ghost: HTMLElement | null = null;
          b.addEventListener("pointermove", (m) => {
            if (!ghost && Math.hypot(m.clientX - sx, m.clientY - sy) < 10) return;
            ghost ??= field.appendChild(Object.assign(el("div", "piece held"), { innerHTML: "" }));
            if (!ghost.firstChild) ghost.append(pieceEl(p));
            b.classList.add("gone");
            v = place(p, (m.clientX / innerWidth) * 100, (m.clientY / innerHeight) * 100 + 4);
            put(ghost, v);
          });
          const end = (ok: boolean) => {
            ghost?.remove();
            b.classList.remove("gone");
            if (!ok) return;
            if (!v) return auto(progress.bag.indexOf(p));
            take(progress.bag.indexOf(p), v.x, v.y);
            sfx.chime();
            if (!progress.bag.length) onEmpty();
          };
          b.addEventListener("pointerup", () => end(true), { once: true });
          b.addEventListener("pointercancel", () => end(false), { once: true });
        });
        return b;
      }),
    );
  };
  fill();
  return { key: (n) => auto(n - 1) };
}
