/**
 * Demo level, the wood. The child leads Aya; where the way ends the child opens it: presses signs in a row, draws a bridge, gives light.
 * Nothing is written and nothing is marked: every next place is laid out a little easier or a little harder than the last one.
 */
import "@fontsource/andika/cyrillic-700.css";
import "@fontsource/andika/latin-700.css";
import "./demo.css";
import type { Texture } from "three";
import { Aya, Sprite, Stage, clamp, drawn, has, lerp, letter } from "./engine";
import points from "./points.json";
import { Pal, butterflies, crane, flowers, leaves } from "./life";
import { ARROW, build, many, plan, star, type Kind, type Plan, type Step, rungs } from "./routes";
import { WALKS, geo, glade, scene, type Ask, type Geo, type World } from "./scenes";
import { fact, sister, speak } from "./talk";
import { setMusic, setTheme, sfx, unlockAudio } from "../audio";
import { windAt } from "../wind";

const el = <K extends keyof HTMLElementTagNameMap>(t: K, c = "") => {
  const e = document.createElement(t);
  e.className = c;
  document.body.append(e);
  return e;
};
/** Where a sign lives on the keyboard. */
const CODE: Record<string, string> = { "←": "ArrowLeft", "↑": "ArrowUp", "↓": "ArrowDown", "→": "ArrowRight", "␣": "Space", "⌫": "Backspace" };
for (let i = 0; i < 10; i++) CODE[i] = `Digit${i}`;
"Q W E R T Y U I O P BracketLeft BracketRight A S D F G H J K L Semicolon Quote Z X C V B N M Comma Period".split(" ").forEach((c, i) => (CODE["ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ"[i]] = c.length > 1 ? c : `Key${c}`));
const LINE: Record<string, string> = { К: "lK", О: "lO", Т: "lT", А: "lA", "␣": "sp", "↓": "aD", "→": "aR", "↑": "aU" };
const line = (s: string) => (many(s) ? `n${s}` : LINE[s] ?? `l${CODE[s]}`);

// ------------------------------------------------------------------ how hard the next place is
/** One number for every tool; it only shapes the next task and is never shown. */
const skill = { keys: 1, pen: 1, fly: 1 };
function learn(tool: keyof typeof skill, seconds: number, slips: number) {
  if (slips >= 2 || seconds > 14) skill[tool] = Math.max(0, skill[tool] - 1);
  else if (!slips && seconds < 5) skill[tool] = Math.min(4, skill[tool] + 1);
}

// ------------------------------------------------------------------ input
type Point = { x: number; y: number };
let onKey: ((code: string) => void) | null = null;
/** true: this touch belongs to the task, she does not walk for it */
let onDown: ((p: Point, e: PointerEvent) => boolean | void) | null = null;
let onMove: ((p: Point, e: PointerEvent) => void) | null = null;
let onKeyUp: ((code: string) => void) | null = null;
let onWheel: ((d: number) => void) | null = null;
/** several fingers at once belong to the task */
let fingers = false;
let onUp: ((p: Point, e: PointerEvent) => void) | null = null;
/** A real keyboard has been used: the caps on the glass are not needed then. */
let keyboard = !matchMedia("(any-pointer: coarse)").matches && !navigator.maxTouchPoints;
let pen = false;

const keys = el("div", "keys away");
addEventListener("keydown", (e) => {
  if (e.ctrlKey || e.metaKey || /^F\d/.test(e.code)) return;
  e.preventDefault();
  if (e.repeat) return;
  if (/^(Key|Digit|Arrow|Space|Enter)/.test(e.code) && !keyboard) {
    keyboard = true;
  }
  onKey?.(e.code);
});
addEventListener("keyup", (e) => onKeyUp?.(e.code));
addEventListener("wheel", (e) => (e.preventDefault(), onWheel?.(e.deltaY)), { passive: false });
addEventListener("contextmenu", (e) => e.preventDefault());

/** The row at the bottom: which keys come next, from left to right. On the glass they are the keys themselves. */
function strip(signs: string[], press: (s: string) => void) {
  keys.replaceChildren();
  for (const [i, s] of signs.entries()) {
    const b = document.createElement("button");
    b.className = `cap${s === "␣" ? " wide" : ""}${many(s) ? " stars" : ""}`;
    if (s in ARROW) b.innerHTML = `<svg viewBox="0 0 100 100" style="transform:rotate(${ARROW[s]}deg)"><path d="M12 50H82M54 20l30 30-30 30" fill="none" stroke="#6d3f86" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    else if (s === "␣") b.innerHTML = '<svg viewBox="0 0 200 60"><path d="M12 14v30h176V14" fill="none" stroke="#6d3f86" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    else if (s === "⌫") b.innerHTML = '<svg viewBox="0 0 100 100"><path d="M36 20H88V80H36L10 50zM50 38l24 24M74 38L50 62" fill="none" stroke="#c05b45" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    else b.textContent = s;
    if (many(s)) b.append(Object.assign(document.createElement("i"), { textContent: "★".repeat(many(s)) }));
    b.dataset.s = s;
    b.dataset.i = String(i);
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      press(s);
    });
    keys.append(b);
  }
  keys.classList.remove("away");
}
const cap = (i: number) => keys.querySelector<HTMLElement>(`[data-i="${i}"]`);

// ------------------------------------------------------------------ pictures that stand in until the painted ones come
const soil = () =>
  drawn(1024, 420, (g) => {
    const s = g.createLinearGradient(0, 0, 0, 420);
    s.addColorStop(0, "#41552f");
    s.addColorStop(0.35, "#2c3a26");
    s.addColorStop(1, "#131d16");
    g.fillStyle = s;
    g.fillRect(0, 30, 1024, 390);
    for (let i = 0; i < 520; i++) {
      const x = (i * 197) % 1024;
      g.strokeStyle = `hsl(${78 + ((i * 7) % 30)} 42% ${28 + ((i * 13) % 26)}%)`;
      g.lineWidth = 5;
      g.beginPath();
      g.moveTo(x, 44);
      g.quadraticCurveTo(x + 4, 24, x + ((i * 11) % 18) - 9, 8 + ((i * 17) % 20));
      g.stroke();
    }
  });

const ring = () =>
  drawn(256, 256, (g) => {
    g.lineCap = "round";
    g.setLineDash([30, 28]);
    for (const [w, c] of [[17, "#6d3f86"], [10, "#fff3c0"]] as const) (g.strokeStyle = c), (g.lineWidth = w), g.beginPath(), g.arc(128, 128, 112, 0, 7), g.stroke();
  });
const wing = () =>
  drawn(256, 256, (g) => {
    for (const s of [-1, 1]) {
      g.save();
      g.translate(128, 118);
      g.rotate(s * 0.6);
      g.fillStyle = "#ffffffcc";
      g.beginPath();
      g.ellipse(s * 46, -10, 48, 24, 0, 0, 7);
      g.fill();
      g.restore();
    }
    g.fillStyle = "#ffe27a";
    g.beginPath();
    g.ellipse(128, 138, 24, 38, 0, 0, 7);
    g.fill();
    g.fillStyle = "#54382b";
    g.beginPath();
    g.arc(128, 100, 20, 0, 7);
    g.fill();
  });

// ------------------------------------------------------------------ what is asked now: for the tests only
/** what Aya would say now if she were asked */
let tell = "";
type Need = { kind: "walk" } | { kind: "key"; sign: string; code: string; at: () => Point } | { kind: "draw"; path: Point[] } | Ask;
let need: Need | null = null;

// ------------------------------------------------------------------ the level
const W = "./assets/worlds/cubs-land.webp";
const F = (id: string) => `./assets/forest/${id}.webp`;
/** the shady place under the thick crowns: nothing is swapped there, only the light of the same wood changes */
const SHADE = [5250, 7450];
/** Solid ground; between the pieces the way is open. */
const LEVEL = Number(/[?&]level=(\d)/.exec(location.search)?.[1] ?? 1);
/** walks made of scenes: the way home */
const GEOS: Geo[] = [];
const TWO = LEVEL === 2;
const MORE = LEVEL in WALKS;
/** The second walk: ten ways to get on, every one as long as a word. What was spelled comes out as a picture. */
const WORDS: [Kind, string, string][] = [["stumps", "ЛЕС", "1f332"], ["lilies", "УТКА", "1f986"], ["ladder", "ЛУНА", "1f319"], ["branches", "СОВА", "1f989"], ["logs", "РЫБА", "1f41f"], ["vines", "ЗАЯЦ", "1f430"], ["turtles", "ПАПА", "1f468"], ["rock", "БЕЛКА", "1f43f"], ["flowers", "ЦВЕТОК", "1f33b"], ["stones", "МАМА", "1f469"]];
const WHY: Record<Kind, string> = { stumps: "wStumps", lilies: "wLilies", ladder: "wLadder", branches: "wTree", logs: "wLogs", vines: "wVines", turtles: "wTurtles", rock: "wRock", flowers: "wBlooms", stones: "w4", mushrooms: "w1" };
const PLANS: Plan[] = [];
const LAND: [number, number, number][] = [];
if (TWO) {
  let [x, H, from] = [700, 0, -1800];
  for (const [kind, word] of WORDS) {
    const p = plan(kind, word.length, x, H);
    PLANS.push(p);
    LAND.push([from, p.near, H]);
    [from, H] = [p.far, p.H1];
    x = Math.max(p.land.x, p.far) + 760;
  }
  LAND.push([from, x + 2600, H]);
} else if (MORE) {
  let [x, H, from] = [900, 0, -1800];
  for (const kind of WALKS[LEVEL]) {
    const g = geo(kind, x, H);
    GEOS.push(g);
    // on level ground the land simply goes on
    if (g.near !== g.far || g.H1 !== g.H) LAND.push([from, g.near, H]), ([from, H] = [g.far, g.H1]);
    x = g.end + 800;
  }
  LAND.push([from, x + 2200, H]);
} else LAND.push(...([[-1800, 3500, 0], [2560, 3900, 400], [4800, 10250, 400], [9240, 10700, 800], [11540, 12700, 400], [13800, 17300, 600]] as [number, number, number][]));
/** Light of the hour along the way. */
type Tone = [number, number, number];
const HOURS: [number, Tone][] = [[-300, [1.05, 0.99, 0.9]], [2300, [1, 1, 1]], [4600, [0.97, 1, 0.97]], [5800, [0.64, 0.66, 0.94]], [6900, [0.64, 0.66, 0.94]], [8100, [1.06, 0.98, 0.86]], [10000, [1, 1, 1]], [12200, [1.02, 0.96, 0.9]], [13900, [1.02, 0.86, 0.82]], [15000, [0.84, 0.72, 0.9]]];
const LIT: Tone = [1.04, 0.97, 0.86];
const hour = (x: number, relit: number): Tone => {
  if (MORE) {
    // it gets later on the way home
    const k = clamp(x / (LAND.at(-1)![1] - 2200), 0, 1);
    return LEVEL === 5 ? [lerp(1.03, 1, k), lerp(0.97, 0.82, k), lerp(0.9, 0.84, k)] : LEVEL === 4 ? [1.02, lerp(1, 0.96, k), lerp(0.97, 0.88, k)] : [lerp(1.05, 1, k), 0.99, lerp(0.9, 0.99, k)];
  }
  if (TWO) return [1, 0.975 + 0.025 * Math.sin(x / 2100), 0.95 + 0.06 * Math.sin(x / 2900 + 1)];
  const i = Math.max(1, HOURS.findIndex(([a]) => a > x));
  const [[a, p], [b, q]] = x >= 15000 ? HOURS.slice(-2) : [HOURS[i - 1], HOURS[i]];
  const k = clamp((x - a) / (b - a), 0, 1);
  const e = k * k * (3 - 2 * k);
  const c = p.map((v, j) => lerp(v, q[j], e)) as Tone;
  return x > SHADE[0] - 900 && x < 8100 ? (c.map((v, j) => lerp(v, Math.max(v, LIT[j]), relit)) as Tone) : c;
};
/** height of the ground: where two pieces lie over each other, the upper one */
const base = (x: number) => LAND.reduce((m, [a, b, h]) => (x >= a && x <= b ? Math.max(m, h) : m), -2000);
/** the same, and over an open place the line from bank to bank: for the camera and the little ones */
const floor = (x: number) => {
  const h = base(x);
  if (h > -2000) return h;
  const i = LAND.findIndex(([a]) => a > x);
  return i < 1 ? 0 : lerp(LAND[i - 1][2], LAND[i][2], clamp((x - LAND[i - 1][1]) / (LAND[i][0] - LAND[i - 1][1]), 0, 1));
};

/** The glade with the house is one piece of the ground itself: the strip ends where its picture begins. */
const GLADE = has("home/home-1") ? GEOS.filter((g) => g.kind === "knock").map((g) => ({ a: glade(g.x0), b: glade(g.x0) + 2048 + (has("home/glade-more") ? 1848 : 0) }))[0] : undefined;

async function level() {
  let ayaPose = (): string | null => null;
  const s = new Stage();
  (window as never as { __d: () => unknown }).__d = () => {
    const px = (p: Point) => [((p.x - s.cx) * s.zoom / s.vw + 0.5) * innerWidth, (1 - ((p.y - s.low) * s.zoom) / s.vh) * innerHeight];
    const n = need;
    return { skill, t: s.t, pose: ayaPose(), x: Math.round(s.cx), end: (window as never as { __end?: boolean }).__end, need: !n ? null : n.kind === "key" ? { ...n, at: px(n.at()) } : n.kind === "draw" ? { kind: n.kind, path: n.path.map(px) } : n.kind === "walk" ? n : "ats" in n ? { ...n, ats: n.ats.map(px) } : n.kind === "drag" ? { kind: n.kind, from: px(n.from), to: px(n.to) } : "at" in n ? { ...n, at: px(n.at as Point), r: "r" in n ? (n.r * innerHeight) / s.vh : 0 } : n };
  };
  const fade = el("div", "fade on");
  const home = el("button", "home");
  home.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 12 12 4l9 8v8h-6v-6H9v6H3z" fill="#c05b45"/></svg>';
  home.addEventListener("click", () => (location.href = "./"));

  const canvas = s.gl.domElement;
  const ids = new Set<number>();
  let touched: (p: Point) => boolean = () => false;
  canvas.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    if (e.pointerType === "pen") pen = true;
    // once the pen is in her hand, the palm on the glass says nothing
    if (pen && e.pointerType === "touch" && e.width > 45) return;
    if (ids.size && !fingers) return;
    ids.add(e.pointerId);
    canvas.setPointerCapture(e.pointerId);
    const p = s.toWorld(e);
    if (onDown?.(p, e) || touched(p)) return;
    if (led) goal = p.x;
  });
  canvas.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse" && !ids.has(e.pointerId)) return;
    for (const c of e.getCoalescedEvents?.() ?? []) onMove?.(s.toWorld(c), e);
    if (led && goal !== null && ids.has(e.pointerId)) goal = s.toWorld(e).x;
    onMove?.(s.toWorld(e), e);
  });
  for (const n of ["pointerup", "pointercancel"] as const) canvas.addEventListener(n, (e) => ids.delete(e.pointerId) && onUp?.(s.toWorld(e), e));

  // ---------------------------------------------------------------- the picture
  let relit = 0;
  let relitAim = 0;
  // until the trees are painted in layers the old wood stays
  if (has("sky") && has("mid")) await s.layer(F("sky"), 0, 0.04, {});
  else await s.layer(W, 0, 0, { mist: 0.12 }); // stands still: a mirrored seam looked like a face
  if (has("far")) await s.layer(F("far"), 10, 0.16, { mist: 0.28 });
  else if (has("mid")) await s.layer(F("mid"), 10, 0.17, { mist: 0.6, shift: 0.37, tint: [1.1, 1.06, 0.9] });
  if (has("mid")) await s.layer(F("mid"), 20, 0.36, { mist: 0.04, sway: 1, tint: [1.12, 1.08, 0.88] });
  s.rays(30, () => 1);
  if (has("near")) await s.layer(F("near"), 40, 0.62, { sway: 1 });
  // the hollows are full of morning mist
  const mist = drawn(512, 256, (g) => {
    const v = g.createLinearGradient(0, 0, 0, 256);
    v.addColorStop(0, "#f3faf000");
    v.addColorStop(0.55, "#f3faf0cc");
    v.addColorStop(1, "#f3faf0");
    g.fillStyle = v;
    g.fillRect(0, 0, 512, 256);
    // no edge: the mist thins out to both sides
    g.globalCompositeOperation = "destination-in";
    const u = g.createLinearGradient(0, 0, 512, 0);
    for (const [k, c] of [[0, "#0000"], [0.14, "#000"], [0.86, "#000"], [1, "#0000"]] as const) u.addColorStop(k, c);
    g.fillStyle = u;
    g.fillRect(0, 0, 512, 256);
  });
  (MORE ? GEOS.filter((p) => p.bed === "drop").map((p) => [p.x0, p.far, p.H1]) : TWO ? PLANS.filter((p) => p.bed === "drop").map((p) => [p.x0, p.far, p.H1]) : [[3900, 4800, 400]]).forEach(([a, b, h]) => {
    const m = new Sprite(s, mist, (a + b) / 2, h - 300, b - a + 420, 340, 194, 0);
    const f = new Sprite(s, mist, (a + b) / 2, h - 300, b - a + 160, 210, 195, 0);
    s.on((t) => {
      f.alpha = 0.85;
      m.place(1, 1 + 0.05 * Math.sin(t * 0.5));
      f.place(1, 1 + 0.08 * Math.sin(t * 0.7 + 2));
    });
  });
  // the stream: one sheet behind the stones, a thin one in front of them
  const ponds = MORE ? GEOS.filter((p) => p.bed === "water").map((p) => [p.near, p.far, Math.min(p.H, p.H1) - 82]) : TWO ? PLANS.filter((p) => p.bed === "water").map((p) => [p.x0, p.far, Math.min(p.H, p.H1) - 82]) : [[10700, 11540, 318], [12700, 13800, 318]];
  for (const [a, b, h] of ponds) {
    await s.water(a - 190, b + 190, h, 700, 193, 1);
    await s.water(a + 4, b - 4, h - 26, 660, 215, 0.62);
    // reeds stand in the shallow water under both banks, other ones at every river
    for (const [j, [id, x, tall]] of ([[1 + (ponds.findIndex((q) => q[0] === a) % 3), a + 95, 250], [1 + ((ponds.findIndex((q) => q[0] === a) + 1) % 3), b - 105, 215]] as const).entries()) {
      if (!has(`reeds-${id}`)) continue;
      const m = (points as unknown as Record<string, { size: number[]; base: number }>)[`reeds-${id}`];
      const size = id === 2 ? tall * 0.66 : tall;
      const r = new Sprite(s, await s.tex(F(`reeds-${id}`)), x, h - 34, (size * m.size[0]) / m.size[1], size, 194, 1 - m.base / m.size[1]);
      s.on((time) => r.place(j ? -1 : 1, 1, windAt(time, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.06 + 0.012 * Math.sin(time * 1.1 + x)));
    }
  }
  // a cliff, some lengths of the strip, a cliff: all three continue each other, stretched a little to fit
  // the inside of a high bank: washes, pale roots and stones, darker with depth; its side is torn like the edge of the turf
  const inside = (w: number, h: number) =>
    drawn(w, h, (g) => {
      g.beginPath();
      g.moveTo(w / 2, 0);
      for (let y = 0; y <= h; y += 22) g.lineTo(9 + 9 * Math.sin(y * 0.031) + 6 * Math.sin(y * 0.11), y);
      for (let y = h; y >= 0; y -= 22) g.lineTo(w - 9 - 9 * Math.sin(y * 0.027 + 2) - 6 * Math.sin(y * 0.13), y);
      g.closePath();
      g.fillStyle = "#3f302a";
      g.fill();
      g.save();
      g.clip();
      const n = Math.round((w * h) / 9000);
      for (let i = 0; i < n; i++) {
        const [x, y] = [(i * 383) % w, (i * 211) % h];
        g.fillStyle = ["#5a453726", "#2c211e2e", "#7a5c4322", "#4f5a5624"][i % 4];
        g.beginPath();
        g.ellipse(x, y, 40 + ((i * 17) % 60), 20 + ((i * 23) % 34), i, 0, 7);
        g.fill();
      }
      g.lineCap = "round";
      for (let i = 0; i < n / 5; i++) {
        let [x, y] = [(i * 557) % w, (i * 307) % h];
        for (const [lw, c] of [[11, "#2a1f1c"], [7, "#6d5444"]] as const) {
          g.lineWidth = lw;
          g.strokeStyle = c;
          g.beginPath();
          g.moveTo(x, y);
          g.bezierCurveTo(x + 50, y + 34, x + 90 - ((i * 31) % 60), y + 70, x + 150 - ((i * 47) % 120), y + 120);
          g.stroke();
        }
        [x, y] = [(x + 211) % w, (y + 97) % h];
        g.fillStyle = "#7b7466";
        g.strokeStyle = "#2f2622";
        g.lineWidth = 4;
        g.beginPath();
        g.ellipse(x, y, 20 + (i % 3) * 7, 13 + (i % 2) * 6, 0.3, 0, 7);
        g.fill();
        g.stroke();
      }
      g.restore();
    });
  for (const [z, [a, z1, h]] of LAND.entries()) {
    const last = GLADE && z === LAND.length - 1;
    const b = last ? GLADE.a + 1 : z1;
    const order = z % 2 ? 196 : 200;
    // the earth goes on below the picture
    const wide = (last ? GLADE.b : b) - a - 60;
    new Sprite(s, inside(Math.min(2048, Math.round(wide * 0.7)), 630), a + 30 + wide / 2, h - 1210, wide, 900, order - 1, 0);
    if (!has("ground-top")) {
      new Sprite(s, soil(), (a + b) / 2, h, b - a, 420, order, 0.9);
      continue;
    }
    const [L, R, M] = [630, last ? 0 : 621, 2048];
    const n = Math.max(0, Math.round((b - a - L - R) / M));
    const k = (b - a) / (L + R + n * M);
    let x = a;
    for (const [id, w] of [["ground-left", L], ...Array.from({ length: n }, () => ["ground-top", M]), ["ground-right", R]] as [string, number][]) {
      if (!w) continue;
      new Sprite(s, await s.tex(F(id)), x + (w * k) / 2, h, w * k + 1, 420, order, 0.8);
      x += w * k;
    }
  }
  for (let i = 0; i < 34; i++) {
    const id = `bush-${(i % 5) + 1}`;
    const x = -500 + i * 505 + ((i * 131) % 170);
    if (!has(id) || !LAND.some(([a, b]) => x > a + 140 && x < b - 140)) continue;
    if (GLADE && x > GLADE.a - 120) continue;
    const t = await s.tex(F(id));
    const im = t.image as HTMLImageElement;
    const h = 150 + ((i * 37) % 90);
    const p = new Sprite(s, t, x, base(x) - 8, (h * im.width) / im.height, h, i % 3 ? 190 : 320, 0);
    s.on((time) => p.place(1, 1, windAt(time, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.05 + Math.sin(time + i) * 0.01));
  }
  const aya = await Aya.load(s, LEVEL === 4 ? ["ride-sit", "pull-2"] : []);
  ayaPose = () => aya.shows;
  // arrows of a keyboard, two round arrows on the glass, or simply a pen or a finger held where she should go
  const held2 = { l: false, r: false };
  let goal: number | null = null;
  /** the child leads her now */
  let led = false;
  const pads = (["l", "r"] as const).map((d) => {
    const b = el("button", `pad ${d} away`);
    b.innerHTML = `<svg viewBox="0 0 100 100" style="transform:scaleX(${d === "l" ? -1 : 1})"><path d="M14 50H80M54 22l28 28-28 28" fill="none" stroke="#6d3f86" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    const set = (on: boolean) => (e: Event) => {
      e.preventDefault();
      held2[d] = on;
      goal = null;
      b.classList.toggle("down", on);
    };
    b.addEventListener("pointerdown", set(true));
    for (const n of ["pointerup", "pointercancel", "pointerleave"]) b.addEventListener(n, set(false));
    return b;
  });
  addEventListener("keydown", (e) => {
    if (e.code === "ArrowLeft") held2.l = true;
    if (e.code === "ArrowRight") held2.r = true;
    if (/^Arrow/.test(e.code)) goal = null;
  });
  addEventListener("keyup", (e) => {
    if (e.code === "ArrowLeft") held2.l = false;
    if (e.code === "ArrowRight") held2.r = false;
  });
  addEventListener("blur", () => (held2.l = held2.r = false));
  const input = () => {
    if (held2.l !== held2.r) return held2.r ? 1 : -1;
    if (goal === null) return 0;
    const d = goal - aya.x;
    return Math.abs(d) < 14 ? ((goal = null), 0) : clamp(d / 60, -1, 1);
  };
  let [behind, limit] = [-900, MORE ? 900 : TWO ? 640 : 1640];
  /** what she says at the edge */
  let why = TWO ? WHY[WORDS[0][0]] : "w1";
  let idle = 0;
  aya.roam(() => (led ? input() : 0), () => [behind, limit], () => void (say(why), aya.doubt()));
  s.on((_, dt) => {
    idle = need?.kind !== "walk" || input() ? 0 : idle + dt;
    pads[1].classList.toggle("glow", idle > 3.5 && need?.kind === "walk");
    // with a keyboard the same hint lies in the row at the bottom
    const hint = led && keyboard && need?.kind === "walk" && idle > 1;
    if (hint && !keys.querySelector(".go")) {
      strip(["→"], () => {});
      cap(0)!.classList.add("go", "glow");
    } else if (!hint && keys.querySelector(".go") && !keys.classList.contains("away")) keys.classList.add("away"), cap(0)!.classList.remove("go");
  });
  /** The way is hers: done when she has come there, and she may go on. */
  async function walk(to: number) {
    led = true;
    need = { kind: "walk" };
    tell = "go";
    await new Promise<void>((ok) => s.on(() => {
      if (aya.x < to) return;
      ok();
      return true;
    }));
    need = null;
    tell = "";
  }
  /** The camera stops over a place where something is to be done; she stays free inside of the picture. */
  const stage = (x: number, low: number) => {
    follow = false;
    s.aim = x;
    s.lowAim = low;
    behind = Math.max(behind, x - 740);
  };
  const on = (to: number, line: string) => {
    follow = true;
    limit = to;
    why = line;
    Pal.edge = to + 20;
  };
  Pal.edge = limit;
  const bridges: { a: number; b: number; f: (x: number) => number }[] = [];
  const path = (x: number) => bridges.find((q) => x > q.a && x < q.b)?.f(x) ?? base(x);
  aya.ground = path;
  aya.x = -420;
  s.cx = s.aim = 250;
  let follow = true;
  s.on(() => {
    if (follow) (s.aim = aya.x + aya.side * 190), (s.lowAim = floor(aya.x) - 250);
    relit = lerp(relit, relitAim, 0.02);
    s.mood = hour(s.cx, relit);
    // her own light: small under the trees, the only one in the cave
    s.lights[0] = { x: aya.x, y: aya.y + 150, r: 250 };
  });

  /** Light behind a thing: the sign on it stays the clearest place of the picture. */
  // ---------------------------------------------------------------- what goes on around her
  const bird = await crane(s, aya);
  leaves(s);
  await butterflies(s, aya, MORE ? GEOS.filter((p) => !GLADE || p.kind !== "knock").map((p) => p.end + 380) : TWO ? PLANS.flatMap((p) => [p.land.x + 330]) : [620, 2950, 4980, 7900, 10150, 12100, 14250], base);
  await flowers(s, aya, MORE ? [60, 240, 410, 590, 740, ...GEOS.filter((p) => !GLADE || p.kind !== "knock").flatMap((p) => [150, 330, 470, 640].map((d) => p.end + d))] : TWO ? [60, 210, 380, 540, ...PLANS.filter((p) => p.kind === "stumps").flatMap((p) => Array.from({ length: Math.floor((p.far - p.x0) / 62) }, (_, i) => p.x0 + 40 + i * 62)), ...PLANS.flatMap((p) => [140, 250, 420, 590].map((d) => p.land.x + d))] : [60, 330, 420, 800, 980, 1210, 2760, 3070, 3300, 3420, 3660, 4960, 5080, 7560, 7700, 7930, 8060, 9560, 9800, 10080, 10250, 10420, 10600, 11720, 11900, 12230, 12380, 12560, 13960, 14130, 14420, 14610, 14840, 15240, 15480, 15700], base, GEOS.filter((g) => g.kind === "paint").flatMap((g) => ["1f337", "1f33b", "1fabb", "1f33c"].map((id) => ({ x: g.x0 + 640, id }))));
  // mushrooms and bridges are ground for the little ones too
  const held: { at(): Point; lit: boolean }[] = [];
  const under = (x: number) => {
    const g = path(x);
    return Math.max(g > -2000 ? g : floor(x) - 60, ...held.filter((h) => h.lit && Math.abs(h.at().x - x) < 125).map((h) => h.at().y));
  };
  const solid = (x: number) => path(x) > -2000 || held.some((h) => h.lit && Math.abs(h.at().x - x) < 125);
  // somebody is already on the way: seen ahead, then gone behind the trees, until they meet
  const chick = await Pal.load(s, aya, "chick", "1f425", TWO || MORE ? -700 : 1120, 100, under, -1);
  const duck = await Pal.load(s, aya, "duck", "1f986", TWO || MORE ? -600 : 5120, 125, under, 1);
  const hare = await Pal.load(s, aya, "bunny", "1f430", TWO || MORE ? -800 : 7860, 175, under, -1);

  // the cat waits beyond the edge of the picture until it is called by its name
  const cat = await Pal.load(s, aya, "kitten", "1f431", TWO || MORE ? -500 : 10560, 165, under, -1);
  for (const p of [chick, duck, hare, cat]) p.solid = solid;
  if (/[?&]test/.test(location.search)) Object.assign(window, { __pals: { chick, duck, hare, cat } });
  const say = (id: string) => void speak(id);
  // the sister tells the next step; when nothing is to be done, something about the wood
  const advise = () => say(tell && (tell !== "go" || asked++ % 3 === 2) ? tell : fact());
  sister.show(advise);
  // whatever has to be touched is never covered by her: she makes room
  s.on(() => {
    const n = need as { at?: Point | (() => Point); ats?: Point[]; path?: Point[]; from?: Point; to?: Point } | null;
    const all = !n ? [] : [typeof n.at === "function" ? n.at() : n.at, ...(n.ats ?? []), ...(n.path ?? []), n.from, n.to];
    sister.aside(all.some((q) => q && (q.x - s.cx) * s.zoom + s.vw / 2 > s.vw - 350 && (q.y - s.low) * s.zoom > s.vh - 390));
  });
  /** the cat comes under her hand, she kneels down and strokes it */
  const stroke = async () => {
    const [x, side] = [aya.x, cat.x > aya.x ? 1 : -1];
    cat.goal = x + side * 140;
    cat.face = -side;
    say("cat");
    for (let i = 0; i < 20 && Math.abs(cat.x - cat.goal) > 30; i++) await s.wait(0.08);
    if (Math.abs(aya.x - x) < 30 && aya.free) {
      aya.side = side;
      await s.wait(0.3);
      const pet = aya.act("pet");
      await s.wait(0.5);
      cat.touch("cat", "pet");
      s.burst(cat.x, cat.y + 130, 12, 130, 30, 60);
      await pet;
    }
    cat.goal = null;
    cat.face = 0;
  };
  touched = (p) => {
    if (cat.hit(p)) {
      if (aya.free && cat.goal === null && Math.abs(cat.x - aya.x) < 330 && (pets++ % 2 === 0)) {
        void stroke();
      } else cat.touch("cat");
      return true;
    }
    for (const [pal, kind] of [[chick, "chick"], [duck, "duck"], [hare, "hare"]] as const) if (pal.hit(p)) return pal.touch(kind), true;
    if (!aya.hit(p)) return false;
    advise();
    if (!need || need.kind === "walk") void aya.act();
    return true;
  };
  let pets = 0;
  (window as never as { __who: () => unknown }).__who = () => {
    const px = (o: { x: number; y: number }, up: number) => [((o.x - s.cx) * s.zoom / s.vw + 0.5) * innerWidth, (1 - ((o.y + up - s.low) * s.zoom) / s.vh) * innerHeight];
    return { aya: px(aya, 170), cat: px(cat, 70), duck: px(duck, 60) };
  };
  let asked = 0;

  const glowPulse = (x: number, y: number, r = 360) => {
    const l = s.light(x, y, r, 205);
    l.alpha = 0;
    return l;
  };

  // ---------------------------------------------------------------- a way with signs on it
  interface Way { p: Plan; word: string[]; list: Step[]; end: Sprite; shine: Sprite }
  const way = async (p: Plan, word: string[]): Promise<Way> => {
    const list = await build(s, p, word, held);
    // the last leap has its own mark on the far bank; on a keyboard it is the long key
    // where the way goes down the far bank is under the picture: then the mark hangs beside the last place, always within reach of a finger
    const last = p.stops[p.stops.length - 1];
    const below = p.land.y < last.y - 260;
    const end = new Sprite(s, star(true), below ? Math.min(p.land.x, last.x + 250) : p.land.x, below ? last.y - 40 : p.land.y + 92, 104, 104, 292);
    const shine = s.light(end.x, end.y, 380, 291);
    end.alpha = shine.alpha = 0;
    return { p, word, list, end, shine };
  };
  /** Camera for a way: all of it if it fits, otherwise it goes along with her. */
  const frame = (w: Way) => {
    const ys = [w.p.H, w.p.H1, ...w.p.stops.map((q) => q.y)];
    const [lo, hi] = [Math.min(...ys), Math.max(...ys) + 310];
    const [l, r2] = [w.p.x0 - 230, w.p.land.x + 200];
    const still = hi - lo < 940;
    const low = still ? lo - clamp(1000 - (hi - lo), 60, 230) : 0;
    follow = false;
    behind = Math.max(behind, w.p.x0 - 560);
    let on = true;
    s.on(() => {
      if (!on) return true;
      s.aim = r2 - l < 1480 ? (l + r2) / 2 : clamp(aya.x + 260, l + 740, r2 - 740);
      s.lowAim = still ? low : clamp(aya.y - 300, lo - 230, hi - 940);
      // the star of the last step must not come under the sister's corner
      if (w.end.alpha > 0 && w.end.y > s.lowAim + 600) s.aim = Math.max(s.aim, w.end.x - s.vw / 2 + 400);
    });
    return () => void (on = false);
  };

  /** The child finds the signs one after another, on the keyboard or on the things themselves; every right one is a step on. */
  async function typing(w: Way, next: number, line2: string) {
    const { list, p } = w;
    const word = [...w.word, "␣"];
    const hard = skill.keys;
    const free2 = frame(w);
    const began = s.t;
    let slips = 0;
    let moving = Promise.resolve();
    strip(word, (x) => onKey?.(CODE[x]));
    const show = () => keys.classList.toggle("away", !keyboard);
    show();
    for (const [i, ch] of word.entries()) {
      const st = list[i] as Step | undefined;
      let waited = 0;
      let miss = 0;
      const since = s.t;
      const c = cap(i)!;
      c.classList.add("glow");
      const at = () => (st ? { x: st.sign.x, y: st.sign.y } : { x: w.end.x, y: w.end.y });
      const stop = s.on((t, dt) => {
        waited += dt;
        show();
        // the next sign breathes; the longer she looks, the brighter it calls
        const call = clamp((waited - [0, 0.6, 1.5, 2.5, 3.5][hard]) / 2, 0, 1) + miss * 0.5;
        const g = st ? st.glow : w.shine;
        g.alpha = (0.2 + 0.5 * Math.min(1, call)) * (0.75 + 0.25 * Math.sin(t * 3.4));
        const z = 1 + 0.1 * Math.sin(t * 3.4) * Math.min(1, 0.4 + call);
        if (st) st.sign.mesh.scale.multiplyScalar(z);
        else (w.end.alpha = Math.min(1, waited * 4)), w.end.place(z, z, Math.sin(t * 1.7) * 0.12), w.shine.place();
      });
      await new Promise<void>((ok) => {
        const right = () => {
          onKey = onDown = null;
          ok();
        };
        const wrong = () => {
          slips++;
          miss++;
          sfx.wrong();
          aya.doubt();
        };
        onKey = (code) => {
          if (code === CODE[ch]) return right();
          // the arrows also lead her about; only between the stones they are signs
          if (!/^(Key|Digit|Arrow|Bracket|Semi|Quote|Comma|Period)/.test(code) || (/^Arrow/.test(code) && (!i || !(ch in ARROW))) || s.t - since < 0.15) return;
          wrong();
        };
        onDown = (q) => {
          if (st ? st.hit(q) : Math.hypot(q.x - w.end.x, q.y - w.end.y) < 190) return right(), true;
          const other = list.find((z, k) => k > i && z.hit(q));
          if (!other) return false;
          if (other.sign !== st?.sign) wrong();
          return true;
        };
        need = { kind: "key", sign: ch, code: CODE[ch], at };
        tell = line(ch);
      });
      need = null;
      stop();
      c.classList.remove("glow");
      c.classList.add("done");
      if (!i) (led = false), (goal = null);
      if (!st) {
        w.end.alpha = 0;
        w.shine.alpha = 0;
        s.burst(w.end.x, w.end.y, 22, 300);
        break;
      }
      sfx.note(i + 1);
      st.light();
      moving = moving.then(async () => {
        if (!i && Math.abs(aya.x - p.x0) > 240) await aya.runTo(p.x0 - 60, 620);
        list[i - 1]?.feel.leave();
        if (p.kind === "branches") await aya.grab(st.at);
        else if (p.climb) await aya.ladder(i, list.length, st.at, list[list.length - 1].at, p.H);
        else await aya.jump(st.at, p.high);
        st.feel.touch(2.2);
      });
      // she may type ahead: Aya keeps up
    }
    keys.classList.add("away");
    learn("keys", (s.t - began) / word.length, slips);
    await moving;
    list.at(-1)!.feel.leave();
    await aya.jump(() => p.land, 90);
    if (p.kind === "branches") s.burst(p.land.x, p.land.y + 40, 26, 420, 40);
    free2();
    behind = p.land.x - 60;
    on(next, line2);
    led = true;
    tell = "";
  }

  // ---------------------------------------------------------------- the bridge: her own line becomes the way
  const heads = new Map<number, [Point, Point]>();
  async function drawing(a: number, b: number, via: Point[] = []) {
    const began = s.t;
    let slips = 0;
    let pts: Point[] = [];
    let down = false;
    const [H, H1] = [base(a - 30), base(b + 30)];
    const from = { x: a - 20, y: H };
    const to = { x: b + 20, y: H1 };
    let bridge: ((x: number) => number) | null = null;
    const near = [280, 250, 220, 190, 170][skill.pen];
    // the way the spark shows: over the lights, or one soft arch
    const knots = [from, ...via, to];
    const arc = (k: number): Point => {
      if (!via.length) return { x: lerp(from.x, to.x, k), y: lerp(H, H1, k) + Math.sin(Math.PI * k) * 190 };
      const x = lerp(from.x, to.x, k);
      const i = Math.min(knots.length - 2, Math.max(0, knots.findIndex((q) => q.x > x) - 1));
      const e = clamp((x - knots[i].x) / (knots[i + 1].x - knots[i].x), 0, 1);
      return { x, y: lerp(knots[i].y, knots[i + 1].y, e * e * (3 - 2 * e)) };
    };
    const lights = via.map((q) => ({ ...q, sp: new Sprite(s, star(false), q.x, q.y, 92, 92, 242), g: glowPulse(q.x, q.y, 380), hit: false }));
    const ends = [from, to].map((p) => glowPulse(p.x, p.y + 10, 620));
    const round = new Sprite(s, ring(), from.x, from.y + 20, 300, 300, 241);
    const trail = Array.from({ length: 90 }, () => {
      const g = s.light(0, 0, 84, 240);
      g.alpha = 0;
      return g;
    });
    const guide = s.light(0, 0, 190, 241, 0xfff0b8);
    let quiet = 0;
    const stop = s.on((t, dt) => {
      quiet = down ? 0 : quiet + dt;
      const head = pts.at(-1) ?? from;
      Object.assign(round, { x: head.x, y: head.y + (pts.length ? 0 : 20) });
      round.alpha = down ? 0 : 0.95;
      round.place(1 + 0.07 * Math.sin(t * 3.4), 1 + 0.07 * Math.sin(t * 3.4), t * 0.5);
      lights.forEach((q) => ((q.g.alpha = q.hit ? 0.8 : 0.3 + 0.25 * Math.sin(t * 3.4)), q.sp.place(1 + 0.08 * Math.sin(t * 3.4 + q.x), 1 + 0.08 * Math.sin(t * 3.4 + q.x))));
      ends[0].alpha = pts.length ? 0.3 : 0.45 + 0.35 * Math.sin(t * 3.4);
      ends[1].alpha = pts.length ? 0.5 + 0.4 * Math.sin(t * 4) : 0.25;
      // a spark shows the way again and again until she begins
      const k = (t * 0.42) % 1.35;
      const p0 = pts.at(-1) ?? from;
      const on = !down && quiet > 0.6 && k < 1;
      guide.alpha = on ? Math.sin(Math.PI * k) * 0.95 : 0;
      const from0 = (p0.x - from.x) / (to.x - from.x);
      Object.assign(guide, arc(lerp(from0, 1, k)));
      guide.place();
      const n = pts.length;
      trail.forEach((g, i) => {
        const p = n > 1 ? pts[Math.floor((i / 89) * (n - 1))] : null;
        g.alpha = p ? 0.85 : 0;
        if (p) Object.assign(g, p), g.place();
      });
    });
    tell = via.length ? "hill" : "draw";
    need = { kind: "draw", path: Array.from({ length: 33 }, (_, i) => arc(i / 32)) };
    await new Promise<void>((ok) => {
      let first: Point | null = null;
      onDown = (p) => {
        const start = pts.at(-1) ?? from;
        // behind her back she is led, everywhere else it is the pen: no small place to aim at
        if (p.x < a - 330) return false;
        if (!pts.length && p.x > a + (b - a) * 0.45) {
          quiet = 1;
          s.burst(from.x, from.y + 20, 14, 240);
          return true;
        }
        if (pts.length && Math.hypot(p.x - start.x, p.y - start.y) > 480) {
          slips++;
          quiet = 1;
          s.burst(start.x, start.y, 14, 240);
          return true;
        }
        down = true;
        first = p;
        if (!pts.length) pts.push({ ...from });
        sfx.pop();
        return true;
      };
      onMove = (p, e) => {
        if (!down || (e.pointerType === "mouse" && !e.buttons)) return;
        const q = pts.at(-1)!;
        if (Math.hypot(p.x - q.x, p.y - q.y) < 12 || p.x < from.x) return;
        // going back takes the line back
        while (pts.length > 1 && pts.at(-1)!.x > p.x) pts.pop();
        const z = pts.at(-1)!;
        const y = clamp(p.y, Math.min(H, H1) - 150, Math.max(H, H1) + 470);
        // a quick hand gives few points: the gaps are filled
        const n = Math.ceil(Math.hypot(p.x - z.x, y - z.y) / 30);
        for (let i = 1; i <= n; i++) pts.push({ x: lerp(z.x, p.x, i / n), y: lerp(z.y, y, i / n) });
        if (Math.random() < 0.2) s.burst(p.x, p.y, 1, 60, 26, -120), sfx.draw((p.x - a) / (b - a));
        for (const v of lights) {
          const hit = pts.some((w) => Math.hypot(w.x - v.x, w.y - v.y) < 125);
          if (hit && !v.hit) sfx.chime(), s.burst(v.x, v.y, 16), (v.sp.mesh.material.map = star(true));
          v.hit = hit;
        }
        if (Math.hypot(p.x - to.x, p.y - to.y) < near && p.x > a + (b - a) * 0.7 && lights.every((v) => v.hit)) {
          down = false;
          ok();
        }
      };
      onUp = (p) => {
        down = false;
        // she was only touched, not drawn from
        if (first && Math.hypot(p.x - first.x, p.y - first.y) < 20 && pts.length < 3) (pts = []), touched(p);
      };
    });
    round.alpha = 0;
    need = null;
    onDown = onMove = onUp = null;
    pts.push({ ...to });
    // her line, made walkable: one height for every place, steep walls laid down a little
    const N = 60;
    let h = Array.from({ length: N + 1 }, (_, i) => {
      const x = lerp(from.x, to.x, i / N);
      const close = pts.map((p) => ({ d: Math.abs(p.x - x), y: p.y })).sort((m, n) => m.d - n.d).slice(0, 4);
      return close.reduce((m, c) => m + c.y / (c.d + 6), 0) / close.reduce((m, c) => m + 1 / (c.d + 6), 0);
    });
    h[0] = H;
    h[N] = H1;
    for (let r = 0; r < 6; r++) h = h.map((y, i) => (i && i < N ? (h[i - 1] + y * 2 + h[i + 1]) / 4 : y));
    // at both banks the planks lie flat, and nowhere is it steeper than she can walk
    const dx = (to.x - from.x) / N;
    const lim = (i: number) => dx * Math.min(0.9, 0.06 + 0.16 * Math.min(i, N - 1 - i));
    for (let i = 0; i < N; i++) h[i + 1] = clamp(h[i + 1], h[i] - lim(i), h[i] + lim(i));
    h[N] = H1;
    for (let i = N - 1; i >= 0; i--) h[i] = clamp(h[i], h[i + 1] - lim(i), h[i + 1] + lim(i));
    const way = h;
    bridge = (x) => {
      const k = clamp((x - from.x) / (to.x - from.x), 0, 1) * N;
      const i = Math.min(N - 1, Math.floor(k));
      return lerp(way[i], way[i + 1], k - i);
    };
    lights.forEach((q) => void s.tween(0.5, (k) => ((q.sp.alpha = 1 - k), (q.g.alpha = 0.8 * (1 - k)))));
    learn("pen", s.t - began, slips);
    stop();
    guide.alpha = 0;
    // the light draws itself even …
    trail.forEach((g, i) => {
      const x = lerp(from.x, to.x, i / 89);
      const [ox, oy] = [g.x, g.y];
      void s.tween(0.45, (k) => {
        g.x = lerp(ox, x, k);
        g.y = lerp(oy, bridge!(x) - 12, k);
        g.alpha = 0.85;
        g.place();
      });
    });
    await s.wait(0.5);
    // … and becomes a bridge: plank after plank flies in from both banks, knocks into its place, the light goes out behind it
    // every board is another one; the second time it comes with its other side to us
    const count = Math.round((b - a) / 104);
    const step = (to.x - from.x) / count;
    const kinds = [1, 3, 4, 5, 6, 2];
    const M = points as unknown as Record<string, { size: number[]; foot: number[] }>;
    const planks = await Promise.all(Array.from({ length: count }, async (_, i) => {
      const x = from.x + (i + 0.5) * step;
      const m = M[`plank-${kinds[(i * 5 + (via.length ? 1 : 0)) % kinds.length]}`];
      const map = await s.tex(F(`plank-${kinds[(i * 5 + (via.length ? 1 : 0)) % kinds.length]}`));
      const wide = step * 1.05;
      const p = new Sprite(s, map, x, 0, wide, (wide * m.size[1]) / m.size[0], 207, 1 - m.foot[1] / m.size[1]);
      p.alpha = 0;
      return { p, x, give: 0, v: 0, in: false, flip: Math.floor(i / kinds.length) % 2 ? -1 : 1 };
    }));
    const DIP = 3;
    s.on((t, dt) => planks.forEach((q, i) => {
      if (!q.in) return;
      // it bends a little under whoever is on it and swings back
      const load = Math.max(0, 1 - Math.abs(aya.x - q.x) / 190) * (Math.abs(aya.y - bridge!(aya.x)) < 30 ? 1 : 0);
      q.v += (-130 * (q.give - load * 13) - 9 * q.v) * dt;
      q.give += q.v * dt;
      q.p.y = bridge!(q.x) - DIP - q.give + Math.sin(t * 1.3 + i * 0.4) * 1.6;
      const rise = (bridge!(q.x + step / 2) - bridge!(q.x - step / 2)) / step;
      q.p.place(Math.hypot(1, rise) * q.flip, 1, Math.atan(rise));
    }));
    const put = (i: number) => {
      const q = planks[i];
      const [sx, sy] = [q.x < (from.x + to.x) / 2 ? from.x - 120 : to.x + 120, H + 330 + (i % 3) * 60];
      return s.tween(0.42, (k) => {
        const e = k * k * (3 - 2 * k);
        q.p.alpha = Math.min(1, k * 4);
        q.p.x = lerp(sx, q.x, e);
        q.p.y = lerp(sy, bridge!(q.x) - DIP, e) + Math.sin(Math.PI * k) * 120;
        q.p.place(q.flip, 1, (1 - e) * 3.2);
      }).then(() => {
        q.p.x = q.x;
        q.in = true;
        q.v = 190;
        sfx.plank();
        s.burst(q.x, bridge!(q.x), 3, 120, 22);
        trail.forEach((g) => Math.abs(g.x - q.x) < step * 0.7 && void s.tween(0.3, (k) => (g.alpha = 0.85 * (1 - k))));
      });
    };
    const all: Promise<void>[] = [];
    for (let i = 0; i < count / 2; i++) {
      all.push(put(i), put(count - 1 - i));
      await s.wait(0.17);
    }
    await Promise.all(all);
    // a rope runs from post to post along the bridge, and holds every board
    const [left, right] = heads.get(a)!;
    const RAIL = 92;
    const rail = Array.from({ length: 61 }, (_, i): Point => {
      const x = lerp(left.x, right.x, i / 60);
      const k = Math.min(1, i / 7, (60 - i) / 7);
      const sag = 7 * Math.abs(Math.sin(((x - from.x) / step) * Math.PI));
      return { x, y: lerp(x < (a + b) / 2 ? left.y : right.y, bridge!(clamp(x, from.x, to.x)) + RAIL - sag, k * k * (3 - 2 * k)) };
    });
    const cord = await s.rope(rail, 9, 206.5);
    const ties = await Promise.all(Array.from({ length: count - 1 }, async (_, i) => {
      const x = from.x + (i + 1) * step;
      const top = rail.reduce((m, q) => (Math.abs(q.x - x) < Math.abs(m.x - x) ? q : m));
      return s.rope([{ x, y: top.y }, { x: x + 1, y: bridge!(x) - 14 }], 6, 206.4);
    }));
    void s.tween(0.9, cord).then(() => ties.forEach((grow, i) => void s.wait(i * 0.05).then(() => (sfx.step(), s.tween(0.25, grow)))));
    sfx.chime();
    ends.forEach((e) => void s.tween(0.8, (k) => (e.alpha = 0.3 * (1 - k))));
    bridges.push({ a, b, f: bridge });
  }

  // ---------------------------------------------------------------- bell-flowers and lanterns: touched, they get fireflies out of her palms
  interface Lamp { x: number; cy: number; n: number; glow: Sprite; hover: number; share: number; on: boolean; reach: [number, number]; shift: number; parts: { at: Point; k: number }[]; draw: (z: number, t: number, call: number) => void }
  const wings = has("air/firefly-1") ? await s.tex("./assets/forest/air/firefly-1.webp") : wing();
  /** One, two or three bell-flowers on one stem, asleep; a firefly flies into each, it opens and shines. */
  const bells = async (x: number, y: number, n: number, h: number): Promise<Lamp> => {
    const m = (points as unknown as Record<string, { size: number[]; cups: number[][]; base: number }>)[`bells-${n}`];
    const [W, H] = m.size;
    const K = h / H;
    const [asleep, half, open] = (await Promise.all(["", "-half", "-lit"].map((l) => s.tex(`./assets/forest/bells-${n}${l}.webp`)))).map((t) => t.image as HTMLImageElement);
    const [wide, up, low] = [[210, 190, 200], [172, 165, 165], [146, 150, 145]][n - 1];
    const box = ([a, b]: number[]) => [a - wide, b - up, wide * 2, up + low] as const;
    const make = (order: number, draw: (g: CanvasRenderingContext2D) => void) => new Sprite(s, drawn(W, H, draw), x, y, W * K, H * K, order, 1 - m.base / H);
    const stem = (im: HTMLImageElement, order: number) => make(order, (g) => (g.drawImage(im, 0, 0), m.cups.forEach((c) => g.clearRect(...box(c)))));
    const cup = (im: HTMLImageElement, c: number[], order: number) => make(order, (g) => (g.beginPath(), g.rect(...box(c)), g.clip(), g.drawImage(im, 0, 0)));
    const body = [stem(asleep, 220), stem(open, 220.1)];
    const parts = m.cups.map((c) => ({ at: { x: x + (c[0] - W / 2) * K, y: y + (m.base - c[1]) * K }, k: 0, pics: [asleep, half, open].map((im, i) => cup(im, c, 220.2 + i * 0.1)) }));
    const cy = parts.reduce((t, q) => t + q.at.y, 0) / n;
    const c: Lamp = { x, cy, n, glow: s.light(x, cy, 440 + n * 90, 219, 0xffe0a0), hover: 0, share: 0, on: false, reach: [(W * K) / 2 + 10, h / 2 + 60], shift: 0, parts, draw: (z, t, call) => {
      const sway = windAt(t, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.03 + 0.012 * Math.sin(t * 1.1 + x) + call * 0.02 * Math.sin(t * 4);
      const put = (q: Sprite, a: number) => ((q.alpha = a), (q.x = x + c.shift), q.place(z, z, sway));
      put(body[0], 1);
      put(body[1], clamp(c.share * 3 - 2, 0, 1));
      for (const q of parts) {
        put(q.pics[0], q.k < 0.4 ? 1 : 0);
        put(q.pics[1], clamp(q.k / 0.4, 0, 1) * (1 - clamp(q.k * 5 - 4, 0, 1)));
        put(q.pics[2], clamp((q.k - 0.45) / 0.45, 0, 1));
      }
    } };
    c.glow.alpha = 0;
    // seen from afar before she comes: asleep
    c.draw(1, 0, 0);
    return c;
  };
  /** One, two or three painted lanterns on one rope: they are the number themselves, every one is lit by a firefly of its own. */
  const lamp = async (x: number, y: number, n: number): Promise<Lamp> => {
    const m = (points as unknown as Record<string, { size: number[]; tie: number[]; lights: number[][] }>)[`lamps-${n}`];
    const K = 0.5;
    const [W, H] = m.size;
    const [dark, warm] = await Promise.all(["", "-lit"].map((l) => s.tex(`./assets/forest/lamps-${n}${l}.webp`)));
    const mid = x + (W / 2 - m.tie[0]) * K;
    const make = (map: Texture, order: number) => new Sprite(s, map, mid, y, W * K, H * K, order, 1 - m.tie[1] / H);
    // the painted rope goes on up into the crowns
    const one = (await s.tex("./assets/forest/lamps-1.webp")).image as HTMLImageElement;
    new Sprite(s, drawn(40, 1000, (g) => {
      for (let i = 0; i < 5; i++) g.save(), g.translate(0, i % 2 ? (i + 1) * 200 : i * 200), g.scale(1, i % 2 ? -1 : 1), g.drawImage(one, 181, 80, 40, 201, 0, 0, 40, 201), g.restore();
    }), x, y - 6, 40 * K, 1000, 219.5, 0);
    const edge = [0, ...m.lights.slice(1).map((l, i) => (l[0] + m.lights[i][0]) / 2 + (n === 2 ? -43 : i ? 4 : -14)), W];
    const parts = m.lights.map(([a, b], j) => {
      // of the lit picture only this lantern
      const cut = drawn(W, H, (g) => g.drawImage(warm.image as HTMLImageElement, edge[j], 0, edge[j + 1] - edge[j], H, edge[j], 0, edge[j + 1] - edge[j], H));
      const q = { lit: make(cut, 220.2), at: { x: mid + (a - W / 2) * K, y: y - (b - m.tie[1]) * K }, k: 0 };
      q.lit.alpha = 0;
      return q;
    });
    const dull = make(dark, 220);
    const cy = parts.reduce((t, q) => t + q.at.y, 0) / n;
    const c: Lamp = { x: mid, cy, n, glow: s.light(mid, cy, 420 + n * 130, 219, 0xffc95a), hover: 0, share: 0, on: false, reach: [(W * K) / 2 + 24, 230], shift: 0, parts, draw: (z, t, call) => {
      const sway = 0.011 * Math.sin(t * 0.9 + mid) + call * 0.014 * Math.sin(t * 3);
      for (const q of [dull, ...parts.map((p) => p.lit)]) (q.x = mid + c.shift), q.place(z, z, sway);
      for (const q of parts) q.lit.alpha = q.k * (0.93 + 0.07 * Math.sin(t * 2.3 + q.at.x));
    } };
    c.glow.alpha = 0;
    return c;
  };
  async function kindle(list: Lamp[], ids: string[]) {
    const began = s.t;
    const order = [...list].sort((a, b) => a.n - b.n);
    let slips = 0;
    let next = 0;
    let quiet = 0;
    let ptr: Point = { x: 0, y: -9999 };
    const near = (p: Point, c: Lamp) => Math.abs(p.x - c.x) < c.reach[0] && Math.abs(p.y - c.cy) < c.reach[1];
    s.on((t, dt) => {
      quiet += dt;
      list.forEach((c, i) => {
        c.hover = lerp(c.hover, !c.on && near(ptr, c) ? 1 : 0, Math.min(1, dt * 9));
        const call = order[next] === c ? clamp((quiet - [0.5, 1.5, 3, 5, 6][skill.fly]) / 2, 0, 1) : 0;
        c.glow.alpha = Math.max(c.share * (0.62 + 0.08 * Math.sin(t * 2 + i)), call * (0.34 + 0.2 * Math.sin(t * 4)), c.hover * 0.3);
        c.draw(1 + c.hover * 0.025 + call * 0.02 * Math.sin(t * 4), t, call);
      });
    });
    // they sleep in the grass beside her, one for every light that will be needed: seen from the beginning, breathing softly
    const sleepers = Array.from({ length: list.reduce((m, c) => m + c.n, 0) }, (_, i) => {
      const x = Math.min(...list.map((c) => c.x)) - 290 + i * 68 + ((i * 37) % 23);
      const y = base(x) + 20 + ((i * 29) % 34);
      const bug = new Sprite(s, wings, x, y, 54, 50, 302);
      const halo = s.light(x, y, 120, 301);
      const q = { bug, halo, x, y, up: false };
      s.on((t) => {
        if (q.up) return true;
        halo.alpha = 0.3 + 0.2 * Math.sin(t * 1.3 + i * 1.7);
        bug.place(1, 1, 0.25 + 0.03 * Math.sin(t * 1.3 + i * 1.7));
      });
      return q;
    });
    const fly = async (c: Lamp, j: number) => {
      const q = sleepers.find((z) => !z.up)!;
      q.up = true;
      const { bug, halo } = q;
      bug.mesh.renderOrder = 330;
      halo.mesh.renderOrder = 329;
      // it wakes: the light grows, it shakes itself and rises out of the grass
      await s.tween(0.45, (k) => {
        halo.alpha = 0.3 + 0.6 * k;
        Object.assign(bug, { x: q.x + Math.sin(k * 40) * 3, y: q.y + k * k * 46 });
        Object.assign(halo, { x: bug.x, y: bug.y });
        bug.place(1, 1, 0.25 * (1 - k) + 0.12 * Math.sin(k * 34));
        halo.place();
      });
      // to her open hands, once round it, and from there where she sends it
      const palm = { x: aya.x + aya.side * 80, y: aya.y + 186 };
      const [sx, sy] = [bug.x, bug.y];
      await s.tween(0.75, (k) => {
        const e = k * k * (3 - 2 * k);
        const turn = (1 - e) * 1.2 + e * (Math.PI * 2);
        const r = 54 * Math.sin(Math.PI * Math.min(1, e * 1.05));
        Object.assign(bug, { x: lerp(sx, palm.x, e) + Math.cos(turn) * r, y: lerp(sy, palm.y, e) + Math.sin(turn) * r });
        Object.assign(halo, { x: bug.x, y: bug.y });
        bug.place(1, 1, 0.16 * Math.sin(k * 22));
        halo.place();
      });
      const [x0, y0] = [bug.x, bug.y];
      const own = c.parts[j];
      const rest = own.at;
      const up = 190 + j * 46;
      await s.tween(1.05, (k) => {
        const e = k * k * (3 - 2 * k);
        Object.assign(bug, { x: lerp(x0, rest.x, e), y: lerp(y0, rest.y, e) + Math.sin(Math.PI * k) * up + Math.sin(k * 17 + j) * 12 });
        Object.assign(halo, { x: bug.x, y: bug.y });
        bug.place(1, 1, 0.2 * Math.sin(k * 9));
        halo.place();
      });
      // a lantern or a flower takes the firefly in and shines with it: a light for every one of them
      sfx.note(j + 1);
      s.burst(rest.x, rest.y, 8, 160);
      const from = c.share;
      await s.tween(0.7, (k) => {
        own.k = k;
        c.share = lerp(from, (j + 1) / c.n, k);
        bug.alpha = 1 - k;
        halo.alpha = 0.9 - 0.4 * k;
      });
    };
    const ask = () => {
      tell = ids[next];
      need = { kind: "click", at: { x: order[next].x, y: order[next].cy } };
    };
    ask();
    const flights: Promise<unknown>[] = [];
    await new Promise<void>((ok) => {
      onMove = (p) => void (ptr = p);
      onDown = (p) => {
        ptr = p;
        const c = list.find((q) => near(p, q));
        if (!c) return false;
        if (c.on) return true;
        if (c !== order[next]) {
          slips++;
          quiet = 9;
          sfx.wrong();
          void s.tween(0.35, (k) => {
            c.shift = Math.sin(k * 19) * 11 * (1 - k);
          });
          return true;
        }
        c.on = true;
        quiet = 0;
        aya.halt();
        aya.side = c.x > aya.x ? 1 : -1;
        void aya.act("give", 1.45 + 0.24 * c.n);
        flights.push(...Array.from({ length: c.n }, (_, j) => s.wait(0.18 + j * 0.24).then(() => fly(c, j))));
        if (++next < order.length) ask();
        else ok();
        return true;
      };
    });
    need = null;
    onDown = onMove = null;
    tell = "";
    learn("fly", (s.t - began) / list.length, slips);
    await Promise.all(flights);
  }

  // ================================================================ everything stands in its place before the curtain opens
  const three = plan("mushrooms", 3, 1625, 0);
  // the painter's three mushrooms, up to the ledge that is already there
  Object.assign(three, { stops: [{ x: 1790, y: 135 }, { x: 2045, y: 255 }, { x: 2335, y: 365 }], land: { x: 2760, y: 400 }, H1: 400 });
  // mushrooms only once: the second height is taken by a ladder that leans against the bank
  const cats: Plan = { ...three, kind: "ladder", climb: true, mix: ["ladder-2"], x0: 8860, H: 400, H1: 800, stops: rungs(9120, 400, 0.5), land: { x: 9440, y: 800 } };
  const brook = plan("stones", 3, 10700, 800);
  Object.assign(brook, { far: 11540, H1: 400, land: { x: 11670, y: 400 }, stops: [{ x: 10850, y: 680 }, { x: 11100, y: 540 }, { x: 11350, y: 540 }] });
  const ways = TWO || MORE ? [] : [await way(three, ["1", "2", "3"]), await way(cats, ["К", "О", "Т"]), await way(brook, ["↓", "↓", "→"])];
  const words = await Promise.all(PLANS.map((p, i) => way(p, [...WORDS[i][1]])));
  const gems = TWO || MORE ? [] : await Promise.all([[5850, 2, 400], [6400, 1, 350], [6900, 3, 450]].map(([x, n, h]) => bells(x, 384, n, h)));
  const lamps = TWO || MORE ? [] : await Promise.all([[14700, 1385, 3], [15070, 1400, 1], [15400, 1390, 2]].map(([x, y, n]) => lamp(x, y, n)));
  const prizes = await Promise.all(TWO ? WORDS.map(([, , id]) => s.tex(`./assets/img/${id}.webp`)) : []);
  // of the old bridges only the posts are left on the banks
  if (LEVEL === 1) for (const [j, [a, b]] of [[3900, 4800], [12700, 13800]].entries()) {
    const M = points as unknown as Record<string, { size: number[]; tie: number[]; base: number }>;
    const ties = await Promise.all([a - 46, b + 46].map(async (x, i) => {
      const id = `post-${[[1, 3], [2, 1]][j][i]}`;
      const m = M[id];
      const k = (150 + i * 8) / m.base;
      const y = base(x) - 4;
      const side = i ? -1 : 1;
      const q = new Sprite(s, await s.tex(F(id)), x, y, m.size[0] * k, m.size[1] * k, 206.6, 1 - m.base / m.size[1]);
      q.place(side, 1);
      return { x: x + (m.tie[0] - m.size[0] / 2) * k * side, y: y + (m.base - m.tie[1]) * k };
    }));
    heads.set(a, [ties[0], ties[1]]);
  }
  // stones in the wide brook that the bridge will lie on
  const hills = [{ x: 13080, y: 640 }, { x: 13470, y: 470 }];
  if (LEVEL === 1) await Promise.all(hills.map(async (q, i) => {
    const t = await s.tex(`./assets/forest/stone-${i + 1}.webp`);
    const h = (q.y - 48 - 300) * 1.16;
    new Sprite(s, t, q.x, 300, (h * (t.image as HTMLImageElement).width) / (t.image as HTMLImageElement).height, h, 205, 0.05);
  }));

  const go = el("button", "start");
  go.append(document.createElement("i"));
  // heard from the first moment: a tap while the pictures are still coming is not lost
  const tapped = new Promise<void>((ok) => go.addEventListener("click", () => {
    unlockAudio();
    if (!/[?&]test/.test(location.search)) void document.documentElement.requestFullscreen?.({ navigationUI: "hide" }).catch(() => {});
    go.classList.add("down");
    ok();
  }, { once: true }));
  // the last places alone: for looking at them without the way
  const at = Number(/[?&]at=(\d+)/.exec(location.search)?.[1] ?? 0);
  const pals = [[chick, "chick", 150], [duck, "duck", 270], [hare, "hare", 400], [cat, "cat", 520]] as const;
  if (at) {
    Object.assign(aya, { x: at, y: base(at) });
    s.cx = s.aim = at;
    s.low = s.lowAim = base(at) - 250;
    behind = at - 400;
  }
  if (at && LEVEL === 1) limit = Math.max(limit, at + 300);
  if (LEVEL > 1) pals.forEach(([p, , lag]) => (p.lag = lag));
  const party = (...who: number[]) => {
    sister.glad();
    sfx.chime();
    who.forEach((i, n) => void s.wait(n * 0.16).then(() => pals[i][0].party(pals[i][1], 2)));
  };
  const io: World["io"] = { get key() { return onKey; }, set key(f) { onKey = f; }, get keyUp() { return onKeyUp; }, set keyUp(f) { onKeyUp = f; }, get down() { return onDown; }, set down(f) { onDown = f; }, get move() { return onMove; }, set move(f) { onMove = f; }, get up() { return onUp; }, set up(f) { onUp = f; }, get wheel() { return onWheel; }, set wheel(f) { onWheel = f; }, get fingers() { return fingers; }, set fingers(f) { fingers = f; } };
  const world: World = {
    s, aya, cat, chick, duck, hare, bird, input, code: CODE, held, say, strip, cap, io, party,
    keysAway: (on) => void keys.classList.toggle("away", on),
    keyboard: () => keyboard,
    ask: (a, id = "") => ((need = a), (tell = id)),
    free: (on) => ((led = on), (goal = null), on && (aya.ride = null)),
    over: (a, b, f) => void bridges.push({ a, b, f }),
    cut: async (f) => {
      fade.classList.add("on");
      await s.wait(1);
      f();
      await s.wait(0.25);
      fade.classList.remove("on");
      await s.wait(0.9);
    },
  };
  const scenes = await Promise.all(GEOS.map((g) => scene(world, g)));
  await s.prime(aya.pics);
  s.start();
  await s.wait(0.4);
  fade.classList.remove("on");
  await tapped;
  setMusic(true);
  void setTheme("path");
  go.remove();
  pads.forEach((p) => p.classList.remove("away"));

  // friends are not given: each sits in its own hiding place, moves the leaves and calls, and is found by the child
  // it sits between two layers of a bush; the front one parts like a curtain
  const DENS = [235, 250, 325];
  const dens = LEVEL !== 1 ? [] : await Promise.all(DENS.map(async (h, i) => {
    const p = pals[i][0];
    const m = (points as unknown as Record<string, { size: number[]; seat: number[]; base: number }>)[`hide-${i + 1}-back`];
    const k = h / m.size[1];
    const [x, y] = [p.x - (m.seat[0] - m.size[0] / 2) * k, base(p.x) - (m.base - m.seat[1]) * k];
    const [back, ...front] = await Promise.all(["back", "front", "half", "open"].map(async (n, j) => new Sprite(s, await s.tex(F(`hide-${i + 1}-${n}`)), x, y, m.size[0] * k, h, j ? 298 + j * 0.1 : 290, 1 - m.base / m.size[1])));
    for (const q of front) q.rooted(0.01, i === 2 ? 0.15 : 0.08);
    front[1].alpha = front[2].alpha = 0;
    return { back, front, stir: 0, open: 0, now: 0 };
  }));
  dens.forEach((d, i) => s.on((t, dt) => {
    d.stir = Math.max(0, d.stir - dt);
    const shake = Math.min(1, d.stir * 2);
    d.back.place(1, 1, 0.006 * Math.sin(t * 1.1 + i));
    // closed 0, half 1, open 2; while somebody stirs inside, the leaves come apart a little and close again
    d.now += clamp((d.open || (d.stir > 0.25 ? 0.9 : 0)) - d.now, -dt * 5, dt * 7);
    d.front.forEach((q, j) => {
      q.alpha = clamp(1.5 - Math.abs(d.now - j) * 1.5, 0, 1);
      q.place(1, 1, 0.008 * Math.sin(t * 1.1 + i) + 0.022 * shake * Math.sin(t * 21));
    });
  }));
  const seek = async (i: number) => {
    const [pal, kind] = pals[i];
    const d = dens[i];
    pal.side = -1;
    const [far, line] = [limit, why];
    limit = pal.x - 190;
    why = `seek${i}`;
    await walk(pal.x - 420);
    say(`seek${i}`);
    tell = `seek${i}`;
    need = { kind: "click", at: { x: pal.x, y: pal.y + pal.h * 0.6 } };
    let wait = 0;
    const stop = s.on((_, dt) => {
      if ((wait -= dt) > 0) return;
      wait = 2.6;
      d.stir = 0.8;
      pal.touch(kind, "peep");
    });
    await new Promise<void>((ok) => (onDown = (p) => Math.abs(p.x - pal.x) < 190 && p.y > pal.y - 60 && p.y < pal.y + 330 && (ok(), true)));
    stop();
    onDown = null;
    need = null;
    tell = "";
    [limit, why] = [far, line];
    d.stir = 1.1;
    d.open = 2;
    await s.wait(0.45);
    pal.sp.mesh.renderOrder = 299;
    s.burst(pal.x, pal.y + 90, 14, 220);
    say(`found${i}`);
    meet(i);
  };
  const meet = (i: number) => {
    const [pal, kind, lag] = pals[i];
    pal.touch(kind);
    party(i);
    void s.wait(1.5).then(() => (pal.lag = lag));
  };
  const leave = async (to: string) => {
    if (!GLADE) s.zoomAim = 1.12;
    await s.wait(2.6);
    fade.classList.add("on");
    await new Promise((r) => setTimeout(r, 1300));
    (window as never as { __end: boolean }).__end = true;
    if (!/[?&]test/.test(location.search)) location.href = to;
  };

  if (MORE) {
    for (const [i, c] of scenes.entries()) {
      const g = GEOS[i];
      if (g.end < at) continue;
      limit = Math.max(limit, c.edge);
      Pal.edge = limit + 20;
      const start = Math.min(c.edge - 20, g.x0 - 60);
      await walk(start);
      need = null;
      if (c.stage) stage(...c.stage);
      else follow = false;
      behind = Math.max(behind, g.x0 - 620);
      void s.wait(0.5).then(() => tell && say(tell));
      why = "go";
      const asks = s.on(() => void (tell && (why = tell)));
      await c.play();
      asks();
      behind = Math.max(behind, g.kind === "drag" || g.far === g.near ? g.x0 - 100 : g.end - 100);
      // at home the picture stays as it is: the whole house, and all of them in front of it
      if (GLADE && !scenes[i + 1]) break;
      on(scenes[i + 1]?.edge ?? g.end + 500, "go");
      led = true;
    }
    led = false;
    await s.wait(0.5);
    party(0, 1, 2, 3);
    return leave(LEVEL < 5 ? `./demo.html?level=${LEVEL + 1}` : "./demo.html");
  }
  if (TWO) {
    for (const [i, w] of words.entries()) {
      if (w.p.land.x < at) continue;
      const after = words[i + 1]?.p.x0;
      limit = Math.max(limit, w.p.x0 - 50);
      why = WHY[w.p.kind];
      Pal.edge = limit + 20;
      await walk(w.p.x0 - 330);
      await typing(w, after ? after - 50 : w.p.land.x + 700, after ? WHY[words[i + 1].p.kind] : "w4");
      // the word comes alive
      const pic = new Sprite(s, prizes[i], w.p.land.x + 40, w.p.land.y + 470, 190, 190, 340);
      const shine = s.light(pic.x, pic.y, 620, 339);
      void s.tween(4.2, (k) => {
        const z = Math.min(1, k * 7) * (1 + 0.25 * Math.sin(Math.min(1, k * 7) * Math.PI)) * Math.min(1, (1 - k) * 8);
        pic.y = shine.y = w.p.land.y + 470 + k * 60;
        pic.place(z, z, Math.sin(k * 14) * 0.07);
        shine.alpha = 0.7 * Math.min(1, z);
        shine.place();
      }).then(() => (pic.alpha = shine.alpha = 0));
      s.burst(pic.x, pic.y, 30, 380);
      sfx.done();
      party(i % 4, (i + 1) % 4);
    }
    await walk(words.at(-1)!.p.land.x + 420);
    led = false;
    await s.wait(0.2);
    sfx.lullaby();
    party(0, 1, 2, 3);
    return leave("./demo.html");
  }

  // 1. one, two, three: mushrooms grow like stairs, every number is a step up
  if (at < 1400) {
    await seek(0);
    on(1640, "w1");
    await walk(1430);
    await typing(ways[0], 3850, "w2");
    party(0);
  }
  // 2. the bridge is as she draws it
  if (at < 3800) {
    on(3850, "w2");
    await walk(3640);
    stage(4350, 150);
    bird.ahead = 760;
    await drawing(3900, 4800);
    bird.ahead = 430;
    on(7150, "bells");
    party(0);
    await seek(1);
    on(7150, "bells");
  }
  // 3. the shade under the thick crowns: with every flower that wakes the light comes back
  if (at < 5700) {
    on(7150, "bells");
    await walk(5700);
    stage(6430, 150);
    const back = s.on(() => {
      relitAim = gems.reduce((m, c) => m + c.share, 0) / gems.length;
    });
    // she comes to stand between the flowers and hides none of them
    goal = null;
    void aya.runTo(6140, 330).then(() => (aya.side = 1));
    await kindle(gems, ["bell1", "bell2", "bell3"]);
    relitAim = 1;
    void back;
    sfx.done();
    party(0, 1);
    on(8830, "wLadder");
    await seek(2);
  }
  // 4. the word is the way
  if (at < 8200) {
    on(8830, "wLadder");
    await walk(8600);
    await typing(ways[1], 10650, "w4");
    // what was spelled comes running
    cat.goal = 9760;
    party(0, 1, 2);
    void s.wait(1.6).then(() => {
      party(3);
      cat.goal = null;
      cat.lag = 520;
    });
  } else pals.forEach(([p, , lag]) => Object.assign(p, { x: aya.x - lag, y: aya.y, lag }));
  // 5. down to the brook over the stones
  if (at < 10600) {
    on(10650, "w4");
    await walk(10380);
    await typing(ways[2], 12650, "w5");
    party(0, 1, 2, 3);
  }
  // 6. a bridge with a hill: over the lights
  if (at < 12600) {
    on(12650, "w5");
    await walk(12440);
    stage(13250, 170);
    bird.ahead = 760;
    await drawing(12700, 13800, hills);
    bird.ahead = 430;
    party(0, 1, 2, 3);
  }
  // 7. the evening: three lanterns
  on(15640, "w6");
  await walk(14420);
  stage(15000, 350);
  void setTheme("evening");
  void s.tween(3, (k) => (s.dusk = k * 0.32));
  await kindle(lamps, ["lamp1", "lamp2", "lamp3"]);
  sfx.lullaby();
  // the little ones come to the light one by one, and it is they who dance
  led = false;
  goal = null;
  pals.forEach(([p], i) => void s.wait(i * 0.3).then(() => ((p.lag = null), (Pal.edge = Infinity), (p.goal = 14700 + i * 205))));
  await s.wait(1.9);
  pals.forEach(([p, kind], i) => void s.wait(i * 0.25).then(() => p.party(kind, 5)));
  await s.wait(3);
  await leave("./demo.html");
}
void document.fonts.load("700 190px Andika", "К1").then(level);
