/**
 * Demo level, the wood. Aya runs by herself; where the way ends the child opens it: presses a sign, draws a bridge, leads a firefly.
 * Nothing is written and nothing is marked: every next place is laid out a little easier or a little harder than the last one.
 */
import "@fontsource/andika/cyrillic-700.css";
import "@fontsource/andika/latin-700.css";
import "./demo.css";
import { Aya, Sprite, Stage, clamp, drawn, has, lerp, letter } from "./engine";
import { Pal, butterflies, crane, flowers, leaves } from "./life";
import { setMusic, setTheme, sfx, unlockAudio } from "../audio";
import marks from "./points.json";
import { Ground, windAt } from "../wind";

const el = <K extends keyof HTMLElementTagNameMap>(t: K, c = "") => {
  const e = document.createElement(t);
  e.className = c;
  document.body.append(e);
  return e;
};
/** Where a sign lives on the keyboard, and which hand takes it. */
const CODE: Record<string, [string, "l" | "r"]> = {
  1: ["Digit1", "l"], 2: ["Digit2", "l"], 3: ["Digit3", "l"], 4: ["Digit4", "l"], 5: ["Digit5", "l"], 6: ["Digit6", "r"], 7: ["Digit7", "r"],
  А: ["KeyF", "l"], М: ["KeyV", "l"], К: ["KeyR", "l"], О: ["KeyJ", "r"], Т: ["KeyN", "r"], Л: ["KeyK", "r"], С: ["KeyC", "l"], И: ["KeyB", "l"],
};
const ROW = ["1", "2", "3", "4", "5", "6", "7", "К", "А", "О", "Л", "С", "М", "И", "Т"]; // from left to right, as on a real keyboard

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
let onDown: ((p: Point, e: PointerEvent) => void) | null = null;
let onMove: ((p: Point, e: PointerEvent) => void) | null = null;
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
    keys.classList.add("away");
  }
  onKey?.(e.code);
});
addEventListener("contextmenu", (e) => e.preventDefault());

function caps(signs: string[], press: (s: string) => void) {
  keys.replaceChildren();
  for (const s of ROW.filter((x) => signs.includes(x))) {
    const b = document.createElement("button");
    b.className = "cap";
    b.textContent = s;
    b.dataset.s = s;
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      press(s);
    });
    keys.append(b);
  }
  keys.classList.toggle("away", keyboard);
}
const cap = (s: string) => keys.querySelector<HTMLElement>(`[data-s="${s}"]`);

// ------------------------------------------------------------------ pictures that stand in until the painted ones come
const mush = (lit: boolean, hue: number) =>
  drawn(640, 520, (g) => {
    const grad = g.createLinearGradient(0, 40, 0, 300);
    grad.addColorStop(0, lit ? "#ffd777" : `hsl(${hue} 42% 52%)`);
    grad.addColorStop(1, lit ? "#f08c3a" : `hsl(${hue} 46% 34%)`);
    g.fillStyle = "#efe0c4";
    g.beginPath();
    g.moveTo(250, 250);
    g.quadraticCurveTo(290, 400, 236, 516);
    g.lineTo(410, 516);
    g.quadraticCurveTo(350, 400, 392, 250);
    g.fill();
    g.fillStyle = grad;
    g.beginPath();
    g.moveTo(20, 280);
    g.bezierCurveTo(30, 40, 610, 40, 620, 280);
    g.quadraticCurveTo(320, 345, 20, 280);
    g.fill();
    g.fillStyle = "#fff6e01f";
    for (const [x, y, r] of [[130, 190, 30], [500, 180, 36], [420, 90, 20], [215, 100, 22]]) g.beginPath(), g.ellipse(x, y, r, r * 0.7, 0, 0, 7), g.fill();
  });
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
const gem = (hue: number) =>
  drawn(256, 320, (g) => {
    const s = g.createLinearGradient(40, 0, 220, 320);
    s.addColorStop(0, `hsl(${hue} 80% 84%)`);
    s.addColorStop(1, `hsl(${hue} 55% 42%)`);
    g.fillStyle = s;
    g.beginPath();
    for (const [x, y] of [[128, 6], [222, 92], [196, 250], [128, 314], [60, 250], [34, 92]]) g.lineTo(x, y);
    g.fill();
    g.fillStyle = "#ffffff55";
    g.beginPath();
    for (const [x, y] of [[128, 6], [150, 110], [128, 314], [60, 250], [34, 92]]) g.lineTo(x, y);
    g.fill();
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
type Need = { kind: "key"; sign: string; code: string } | { kind: "draw"; path: Point[] } | { kind: "click" | "lead"; at: Point };
let need: Need | null = null;

// ------------------------------------------------------------------ the level
const W = "./assets/worlds/cubs-land.webp";
const F = (id: string) => `./assets/forest/${id}.webp`;
const CAVE = [5250, 7450];
/** Solid ground; between the pieces the way is open. */
const LAND: [number, number][] = [[-1800, 1500], [2560, 3900], [4800, 8250], [9420, 13000]];

async function level() {
  const s = new Stage();
  (window as never as { __d: () => unknown }).__d = () => {
    const px = (p: Point) => [((p.x - s.cx) * s.zoom / s.vw + 0.5) * innerWidth, (1 - ((p.y - s.low) * s.zoom) / s.vh) * innerHeight];
    const n = need;
    return { skill, x: Math.round(s.cx), end: (window as never as { __end?: boolean }).__end, need: !n ? null : n.kind === "key" ? n : n.kind === "draw" ? { kind: n.kind, path: n.path.map(px) } : { kind: n.kind, at: px(n.at) } };
  };
  const fade = el("div", "fade on");
  const home = el("button", "home");
  home.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 12 12 4l9 8v8h-6v-6H9v6H3z" fill="#c05b45"/></svg>';
  home.addEventListener("click", () => (location.href = "./"));

  const canvas = s.gl.domElement;
  const ids = new Set<number>();
  canvas.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    if (e.pointerType === "pen") pen = true;
    // once the pen is in her hand, the palm on the glass says nothing
    if (pen && e.pointerType === "touch" && e.width > 45) return;
    if (ids.size) return;
    ids.add(e.pointerId);
    canvas.setPointerCapture(e.pointerId);
    onDown?.(s.toWorld(e), e);
  });
  canvas.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse" && !ids.has(e.pointerId)) return;
    for (const c of e.getCoalescedEvents?.() ?? []) onMove?.(s.toWorld(c), e);
    onMove?.(s.toWorld(e), e);
  });
  for (const n of ["pointerup", "pointercancel"] as const) canvas.addEventListener(n, (e) => ids.delete(e.pointerId) && onUp?.(s.toWorld(e), e));

  // ---------------------------------------------------------------- the picture
  const inCave = () => clamp(Math.min((s.cx - CAVE[0]) / 420, (CAVE[1] - s.cx) / 420), 0, 1);
  const out = () => 1 - inCave();
  // until the trees are painted in layers the old wood stays
  if (has("sky") && has("mid")) await s.layer(F("sky"), 0, 0.04, { show: out });
  else await s.layer(W, 0, 0, { mist: 0.12, show: out }); // stands still: a mirrored seam looked like a face
  if (has("far")) await s.layer(F("far"), 10, 0.16, { show: out, mist: 0.28 });
  else if (has("mid")) await s.layer(F("mid"), 10, 0.17, { show: out, mist: 0.6, shift: 0.37, tint: [1.1, 1.06, 0.9] });
  if (has("mid")) await s.layer(F("mid"), 20, 0.36, { show: out, mist: 0.04, sway: 1, tint: [1.12, 1.08, 0.88] });
  s.rays(30, out);
  if (has("near")) await s.layer(F("near"), 40, 0.62, { show: out, sway: 1 });
  if (has("cave-back")) await s.layer(F("cave-back"), 50, 0.4, { show: inCave });
  else await s.layer(W, 50, 0, { tint: [0.62, 0.62, 0.95], show: inCave });

  // the hollows are full of morning mist
  const mist = drawn(512, 256, (g) => {
    const v = g.createLinearGradient(0, 0, 0, 256);
    v.addColorStop(0, "#f3faf000");
    v.addColorStop(0.55, "#f3faf0cc");
    v.addColorStop(1, "#f3faf0");
    g.fillStyle = v;
    g.fillRect(0, 0, 512, 256);
  });
  LAND.slice(1).forEach(([b], i) => {
    const a = LAND[i][1];
    const m = new Sprite(s, mist, (a + b) / 2, -300, b - a + 120, 300, 199, 0);
    const f = new Sprite(s, mist, (a + b) / 2, -300, b - a + 120, 210, 235, 0);
    s.on((t) => {
      f.alpha = 0.85;
      m.place(1, 1 + 0.05 * Math.sin(t * 0.5));
      f.place(1, 1 + 0.08 * Math.sin(t * 0.7 + 2));
    });
  });
  // a cliff, some lengths of the strip, a cliff: all three continue each other, stretched a little to fit
  for (const [a, b] of LAND) {
    if (!has("ground-top")) {
      new Sprite(s, soil(), (a + b) / 2, 0, b - a, 420, 200, 0.9);
      continue;
    }
    const [L, R, M] = [630, 621, 2048];
    const n = Math.max(0, Math.round((b - a - L - R) / M));
    const k = (b - a) / (L + R + n * M);
    let x = a;
    for (const [id, w] of [["ground-left", L], ...Array.from({ length: n }, () => ["ground-top", M]), ["ground-right", R]] as [string, number][]) {
      new Sprite(s, await s.tex(F(id)), x + (w * k) / 2, 0, w * k + 1, 420, 200, 0.8);
      x += w * k;
    }
  }
  for (let i = 0; i < 26; i++) {
    const id = `bush-${(i % 5) + 1}`;
    const x = -500 + i * 505 + ((i * 131) % 170);
    if (!has(id) || !LAND.some(([a, b]) => x > a + 140 && x < b - 140) || (x > CAVE[0] && x < CAVE[1])) continue;
    const t = await s.tex(F(id));
    const im = t.image as HTMLImageElement;
    const h = 150 + ((i * 37) % 90);
    const p = new Sprite(s, t, x, -8, (h * im.width) / im.height, h, i % 3 ? 190 : 320, 0);
    s.on((time) => p.place(1, 1, windAt(time, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.05 + Math.sin(time + i) * 0.01));
  }
  for (let i = 0; i < 14; i++) {
    const id = `front-${(i % 6) + 1}`;
    if (!has(id)) continue;
    const t = await s.tex(F(id));
    const im = t.image as HTMLImageElement;
    const h = 330 + ((i * 53) % 160);
    const p = new Sprite(s, t, 0, -290, (h * im.width) / im.height, h, 400, 0);
    const at = -600 + i * 1150;
    s.on((time) => {
      // nearer than the ground: it goes by faster
      p.x = at - (s.cx - at) * 0.35;
      p.place(1, 1, Math.sin(time * 0.8 + i) * 0.012 - windAt(time, 0.5) * 0.02);
    });
  }

  const aya = await Aya.load(s);
  let bridge: ((x: number) => number) | null = null;
  const flat = (x: number) => (LAND.some(([a, b]) => x >= a - 30 && x <= b + 30) ? 0 : -400);
  aya.ground = (x) => (x > 3900 && x < 4800 && bridge ? bridge(x) : flat(x));
  aya.x = -420;
  s.cx = s.aim = 250;
  let follow = true;
  s.on(() => {
    if (follow) s.aim = aya.x + aya.side * 190;
    // her own light: small under the trees, the only one in the cave
    s.lights[0] = { x: aya.x, y: aya.y + 150, r: 250 };
  });

  /** Light behind a thing: the sign on it stays the clearest place of the picture. */
  // ---------------------------------------------------------------- what goes on around her
  const bird = await crane(s, aya);
  leaves(s);
  butterflies(s, aya, [620, 2950, 4980, 7900, 10150]);
  await flowers(s, aya, [60, 330, 420, 800, 980, 1210, 2760, 3050, 3300, 3420, 3660, 4960, 5080, 7560, 7700, 7930, 8060, 9560, 9800, 10080, 10250, 10420, 10600]);
  // mushrooms and bridges are ground for the little ones too
  const held: { at(): Point; lit: boolean }[] = [];
  const under = (x: number) => {
    const g = aya.ground(x);
    return g > -200 ? g : Math.max(g, ...held.filter((h) => h.lit && Math.abs(h.at().x - x) < 125).map((h) => h.at().y));
  };
  // somebody is already on the way: seen ahead, then gone behind the trees, until they meet
  const chick = await Pal.load(s, aya, "chick", "1f425", 1120, 100, under, -1);
  const duck = await Pal.load(s, aya, "duck", "1f986", 5120, 125, under, 1);
  const hare = await Pal.load(s, aya, "bunny", "1f430", 7860, 175, under, -1);

  const glowPulse = (x: number, y: number, r = 360) => {
    const l = s.light(x, y, r, 205);
    l.alpha = 0;
    return l;
  };

  // ---------------------------------------------------------------- stones of the way that carry a sign
  interface Step { sp: Sprite; sign: Sprite; glow: Sprite; x: number; y: number; feel: Ground; lit: boolean; drift: number; at(): Point }
  async function steps(word: string[], x0: number, gap: number, high: number[], drift: number) {
    const list: Step[] = [];
    for (const [i, ch] of word.entries()) {
      const n = (i % 3) + 1;
      const dull = has(`mushroom-${n}`) ? await s.tex(F(`mushroom-${n}`)) : mush(false, [8, 340, 24][i % 3]);
      const im = dull.image as { width: number; height: number };
      const w = 345;
      const h = (w * im.height) / im.width;
      // where soles stand and where the sign lies were marked by the painter
      const pt = (marks as unknown as Record<string, { size: number[]; foot: number[]; letter: number[] }>)[has(`mushroom-${n}`) ? `mushroom-${n}` : ""];
      const foot = pt ? 1 - (pt.foot[1] + 16) / pt.size[1] : 0.8;
      const off = pt ? { x: ((pt.letter[0] - pt.foot[0]) / pt.size[0]) * w, y: ((pt.foot[1] + 16 - pt.letter[1]) / pt.size[1]) * h } : { x: 0, y: -h * 0.16 };
      const big = pt ? (n === 2 ? 128 : 104) : 150;
      const x = x0 + i * gap;
      const sp = new Sprite(s, dull, x, high[i % high.length], w, h, 210 + i, foot);
      const sign = new Sprite(s, pt ? letter(ch, "#5a3277", "#fffaf0") : letter(ch), x, 0, big, big, 230 + i);
      const glow = glowPulse(x, 0, 520);
      const st: Step = { sp, sign, glow, x, y: high[i % high.length], feel: new Ground("cloud"), lit: false, drift: 0, at: () => ({ x: st.sp.x, y: st.sp.y }) };
      s.on((t, dt) => {
        st.feel.step(dt);
        const sway = drift * Math.sin(t * 0.8 + i * 1.9);
        sp.x = x + sway * 46;
        sp.y = st.y + Math.sin(t * 0.9 + i * 1.3) * (5 + drift * 20) - st.feel.depth * 210;
        const k = clamp(st.feel.depth * 1.3, -0.2, 0.3);
        sp.place(1 + k * 0.5, 1 - k);
        Object.assign(sign, { x: sp.x + off.x, y: sp.y + off.y * (1 - k) });
        sign.place(1 + k * 0.5, 1 - k);
        Object.assign(glow, { x: sp.x, y: sp.y - 40 });
        glow.place();
      });
      list.push(st);
      held.push(st);
    }
    return list;
  }
  async function light(st: Step, i: number) {
    st.lit = true;
    const n = (i % 3) + 1;
    st.sp.mesh.material.map = has(`mushroom-${n}-lit`) ? await s.tex(F(`mushroom-${n}-lit`)) : mush(true, 0);
    st.sp.mesh.material.needsUpdate = true;
    s.burst(st.sp.x, st.sp.y, 16);
    void s.tween(0.3, (k) => (st.glow.alpha = lerp(st.glow.alpha, 0.75, k)));
  }

  /** The child finds the signs one after another; every right key is a jump. */
  async function typing(word: string[], list: Step[], beyond: string[], land: Point) {
    const hard = skill.keys;
    // on the glass: as many caps as she can search through now
    const more = beyond.filter((x) => !word.includes(x)).slice(0, [0, 1, 2, 4, 5][hard]);
    const began = s.t;
    let slips = 0;
    let moving = Promise.resolve();
    for (const [i, ch] of word.entries()) {
      const st = list[i];
      let waited = 0;
      let miss = 0;
      const since = s.t;
      const stop = s.on((t, dt) => {
        waited += dt;
        // the next sign breathes; the longer she looks, the brighter it calls
        const call = clamp((waited - [0, 1, 3, 5, 6][hard]) / 3, 0, 1) + miss * 0.5;
        st.glow.alpha = (0.18 + 0.5 * Math.min(1, call)) * (0.75 + 0.25 * Math.sin(t * 3.4));
        const z = 1 + 0.07 * Math.sin(t * 3.4) * Math.min(1, 0.4 + call);
        st.sign.mesh.scale.multiplyScalar(z);
        cap(ch)?.classList.toggle("glow", call >= 1);
      });
      await new Promise<void>((ok) => {
        const press = (code: string, tap?: string) => {
          if (code === CODE[ch][0]) {
            cap(ch)?.classList.add("down");
            setTimeout(() => cap(ch)?.classList.remove("down"), 130);
            onKey = null;
            return ok();
          }
          if (!/^(Key|Digit)/.test(code) || s.t - since < 0.15) return;
          slips++;
          miss++;
          sfx.wrong();
          aya.doubt();
          const c = tap && cap(tap);
          if (c) c.classList.remove("no"), void c.offsetWidth, c.classList.add("no");
          // after the second slip what is not needed goes away
          if (miss === 2 && more.length) keys.querySelectorAll<HTMLElement>(".cap").forEach((b) => !word.includes(b.dataset.s!) && b.remove());
        };
        caps([...word, ...more], (x) => press(CODE[x][0], x));
        onKey = press;
        need = { kind: "key", sign: ch, code: CODE[ch][0] };
      });
      need = null;
      stop();
      cap(ch)?.classList.remove("glow");
      sfx.note(i + 1);
      void light(st, i);
      moving = moving.then(async () => {
        await aya.jump(st.at);
        st.feel.touch(2.2);
      });
      // she may type ahead: Aya keeps up
    }
    keys.classList.add("away");
    learn("keys", (s.t - began) / word.length, slips);
    await moving;
    list.at(-1)!.feel.leave();
    await aya.jump(() => land, 130);
  }

  // ---------------------------------------------------------------- the bridge: her own line becomes the way
  async function drawing(a: number, b: number) {
    const began = s.t;
    let slips = 0;
    let pts: Point[] = [];
    let down = false;
    const from = { x: a - 20, y: 0 };
    const to = { x: b + 20, y: 0 };
    const near = [260, 210, 170, 140, 120][skill.pen];
    const ends = [from, to].map((p) => glowPulse(p.x, p.y + 10, 420));
    const trail = Array.from({ length: 90 }, () => {
      const g = s.light(0, 0, 84, 240);
      g.alpha = 0;
      return g;
    });
    const guide = s.light(0, 0, 190, 241, 0xfff0b8);
    let quiet = 0;
    const stop = s.on((t, dt) => {
      quiet = down ? 0 : quiet + dt;
      ends[0].alpha = pts.length ? 0.3 : 0.45 + 0.35 * Math.sin(t * 3.4);
      ends[1].alpha = pts.length ? 0.5 + 0.4 * Math.sin(t * 4) : 0.25;
      // a spark shows the way again and again until she begins
      const k = (t * 0.42) % 1.35;
      const p0 = pts.at(-1) ?? from;
      const on = !down && quiet > 0.6 && k < 1;
      guide.alpha = on ? Math.sin(Math.PI * k) * 0.95 : 0;
      guide.x = lerp(p0.x, to.x, k);
      guide.y = lerp(p0.y, to.y, k) + Math.sin(Math.PI * k) * 190 * ((to.x - p0.x) / (to.x - from.x));
      guide.place();
      const n = pts.length;
      trail.forEach((g, i) => {
        const p = n > 1 ? pts[Math.floor((i / 89) * (n - 1))] : null;
        g.alpha = p ? 0.85 : 0;
        if (p) Object.assign(g, p), g.place();
      });
    });
    need = { kind: "draw", path: Array.from({ length: 25 }, (_, i) => ({ x: lerp(from.x, to.x, i / 24), y: Math.sin((Math.PI * i) / 24) * 200 })) };
    await new Promise<void>((ok) => {
      const far = (p: Point, q: Point) => Math.hypot(p.x - q.x, p.y - q.y);
      onDown = (p) => {
        const start = pts.at(-1) ?? from;
        if (far(p, start) > near + 60) {
          slips++;
          quiet = 1;
          s.burst(start.x, start.y, 8, 160);
          return;
        }
        down = true;
        if (!pts.length) pts.push({ ...from });
        sfx.pop();
      };
      onMove = (p, e) => {
        if (!down || (e.pointerType === "mouse" && !e.buttons)) return;
        const q = pts.at(-1)!;
        if (far(p, q) < 12) return;
        pts.push({ x: p.x, y: clamp(p.y, -210, 560) });
        if (pts.length % 9 === 0) s.burst(p.x, p.y, 1, 60, 26, -120), sfx.draw((p.x - a) / (b - a));
        if (far(p, to) < near && p.x > a + (b - a) * 0.7) {
          down = false;
          ok();
        }
      };
      onUp = () => (down = false);
    });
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
    h[0] = h[N] = 0;
    for (let r = 0; r < 5; r++) h = h.map((y, i) => (i && i < N ? (h[i - 1] + y * 2 + h[i + 1]) / 4 : 0));
    const way = h.map((y) => y);
    bridge = (x) => {
      const k = clamp((x - from.x) / (to.x - from.x), 0, 1) * N;
      const i = Math.min(N - 1, Math.floor(k));
      return lerp(way[i], way[i + 1], k - i);
    };
    learn("pen", s.t - began, slips);
    stop();
    guide.alpha = 0;
    sfx.chime();
    const wood = planks(way.length);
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
    await s.tween(0.5, (k) => wood(k));
    ends.forEach((e) => (e.alpha = 0.3));
    s.on((t) => trail.forEach((g, i) => (g.alpha = 0.34 + 0.16 * Math.sin(t * 2 + i * 0.35))));
    function planks(n: number) {
      const one = drawn(64, 40, (g) => {
        g.fillStyle = "#c99a5c";
        g.beginPath();
        g.roundRect(3, 4, 58, 30, 9);
        g.fill();
        g.strokeStyle = "#6b4526";
        g.lineWidth = 4;
        g.stroke();
      });
      const all = Array.from({ length: n - 1 }, (_, i) => new Sprite(s, one, 0, 0, 17, 30, 198));
      return (k: number) => all.forEach((p, i) => {
        const x = lerp(from.x, to.x, (i + 0.5) / (n - 1));
        p.x = x;
        p.y = bridge!(x) - 16 - (1 - k) * 60;
        p.alpha = k;
        p.place(1, 1, Math.atan2(bridge!(x + 8) - bridge!(x - 8), 16));
      });
    }
  }

  // ---------------------------------------------------------------- the firefly: the pointer itself is a light
  const fly = new Sprite(s, wing(), 0, 0, 92, 92, 510);
  const halo = s.light(0, 0, 430, 509);
  const bug = { on: false, x: 0, y: 0, tx: 0, ty: 0 };
  fly.alpha = halo.alpha = 0;
  s.on((t, dt) => {
    const a = bug.on ? 1 : 0;
    fly.alpha = lerp(fly.alpha, a, dt * 5);
    halo.alpha = lerp(halo.alpha, a * 0.5, dt * 5);
    // it is a little late and catches up: alive, but never far from the hand
    bug.x = lerp(bug.x, bug.tx, 1 - Math.exp(-dt * 16));
    bug.y = lerp(bug.y, bug.ty, 1 - Math.exp(-dt * 16));
    Object.assign(fly, { x: bug.x, y: bug.y + Math.sin(t * 5) * 5 });
    Object.assign(halo, { x: bug.x, y: bug.y });
    fly.place(1 + 0.12 * Math.sin(t * 46), 1, clamp((bug.tx - bug.x) * -0.004, -0.5, 0.5));
    halo.place();
    s.lights[1] = { x: bug.x, y: bug.y, r: fly.alpha * 330 };
  });
  const lead = (p: Point) => ((bug.tx = p.x), (bug.ty = p.y));

  async function crystals(places: Point[]) {
    const began = s.t;
    let slips = 0;
    const size = [200, 180, 160, 140, 125][skill.fly];
    const list = places.map((p, i) => {
      const g = new Sprite(s, gem(186 + i * 26), p.x, p.y, size, size * 1.25, 220);
      const n = new Sprite(s, letter(String(i + 1), "#ffffff", "#25465e"), p.x, p.y, size * 0.82, size * 0.82, 221);
      const l = s.light(p.x, p.y, 460, 219, 0x8fe6ff);
      l.alpha = 0;
      return { ...p, g, n, l, on: false, hover: 0 };
    });
    let next = 0;
    let quiet = 0;
    const stop = s.on((t, dt) => {
      quiet += dt;
      list.forEach((c, i) => {
        const near = Math.hypot(bug.x - c.x, bug.y - c.y) < size * 0.8;
        c.hover = lerp(c.hover, near ? 1 : 0, dt * 9);
        const call = i === next ? clamp((quiet - [1, 3, 5, 7, 8][skill.fly]) / 2, 0, 1) : 0;
        c.l.alpha = c.on ? 0.7 + 0.12 * Math.sin(t * 2 + i) : call * (0.4 + 0.3 * Math.sin(t * 4)) + c.hover * 0.3;
        const z = 1 + c.hover * 0.12 + (c.on ? 0.06 * Math.sin(t * 2 + i) : 0);
        c.g.place(z, z);
        c.n.place(z, z);
        s.lights[2 + i] = { x: c.x, y: c.y, r: c.on ? 300 : 95 + call * 90 + c.hover * 40 };
      });
    });
    need = { kind: "click", at: list[0] };
    await new Promise<void>((ok) => {
      onMove = lead;
      onDown = (p) => {
        lead(p);
        const hit = list.map((c, i) => ({ i, d: Math.hypot(p.x - c.x, p.y - c.y) })).sort((a, b) => a.d - b.d)[0];
        if (hit.d > size || list[hit.i].on) return;
        if (hit.i !== next) {
          slips++;
          quiet = 9;
          sfx.wrong();
          const c = list[hit.i];
          void s.tween(0.35, (k) => ((c.g.x = c.n.x = c.x + Math.sin(k * 19) * 12 * (1 - k))));
          return;
        }
        quiet = 0;
        list[next].on = true;
        s.burst(list[next].x, list[next].y, 20, 300);
        sfx.bell(next);
        need = ++next < list.length ? { kind: "click", at: list[next] } : null;
        if (!need) ok();
      };
    });
    onDown = null;
    learn("fly", (s.t - began) / list.length, slips);
    await s.wait(0.5);
    return { list, stop };
  }

  // ================================================================ the walk
  const go = el("button", "start");
  go.append(document.createElement("i"));
  s.start();
  await s.wait(0.4);
  fade.classList.remove("on");
  await new Promise<void>((ok) => go.addEventListener("click", () => ok(), { once: true }));
  unlockAudio();
  if (!/[?&]test/.test(location.search)) void document.documentElement.requestFullscreen?.({ navigationUI: "hide" }).catch(() => {});
  setMusic(true);
  void setTheme("path");
  go.remove();

  // 1. one, two, three: every number is a jump
  const ones = await steps(["1", "2", "3"], 1735, 290, [70, 150, 90], 0);
  await aya.runTo(940);
  chick.joy();
  sfx.chime();
  await aya.joy(0.9);
  chick.lag = 150;
  await aya.runTo(1400);
  follow = false;
  s.aim = 2030;
  await s.wait(0.5);
  await typing(["1", "2", "3"], ones, ["5", "4", "6", "7"], { x: 2650, y: 0 });
  follow = true;
  await aya.runTo(3800);

  // 2. the bridge is as she draws it
  follow = false;
  bird.ahead = 760;
  bird.high = 430;
  s.aim = 4350;
  await s.wait(0.5);
  await drawing(3900, 4800);
  follow = true;
  bird.ahead = 430;
  bird.high = 520;
  await aya.runTo(4960, 380);
  duck.joy();
  sfx.chime();
  await aya.joy(0.9);
  duck.lag = 270;
  await aya.runTo(5750, 380);

  // 3. the cave: a light in her hand
  follow = false;
  s.aim = 6350;
  await s.tween(1.1, (k) => (s.dark = k * 0.55)); // dusk, never black: she must see everything around her
  bug.x = bug.tx = aya.x + 120;
  bug.y = bug.ty = 420;
  bug.on = true;
  const spots: Point[] = [{ x: 5960, y: 530 }, { x: 6570, y: 330 }, { x: 6270, y: 560 }, { x: 6860, y: 545 }, { x: 6230, y: 290 }];
  const cave = await crystals(spots.slice(0, [3, 3, 4, 5, 5][skill.fly]));
  sfx.done();
  await s.tween(1.3, (k) => (s.dark = 0.55 - k * 0.37));
  await aya.joy(1.1);
  onMove = null;
  follow = true;
  const walk = aya.runTo(7690);
  await s.wait(2.4);
  bug.on = false;
  await s.tween(1.2, (k) => (s.dark = 0.18 * (1 - k)));
  cave.stop();
  s.lights.length = 2;
  await walk;
  hare.joy();
  sfx.chime();
  await aya.joy(0.9);
  hare.lag = 400;
  await aya.runTo(8130);

  // 4. the word is the way, and now the way floats
  const word = ["К", "О", "Т"];
  const turn = await steps(word, 8520, 290, [110, 190, 120], skill.keys > 1 ? 1 : 0.45);
  follow = false;
  s.aim = 8830;
  await s.wait(0.5);
  await typing(word, turn, ["А", "М", "Л", "С", "И"], { x: 9540, y: 0 });
  // what was spelled comes out of the bushes
  const cat = await Pal.load(s, aya, "kitten", "1f431", 9900, 165, under, -1);
  s.burst(9900, 90, 26, 320);
  sfx.chime();
  cat.joy();
  await aya.joy();
  cat.lag = 190;
  chick.lag = 320;
  duck.lag = 430;
  hare.lag = 550;
  follow = true;

  // 5. the big moment: three lanterns, three hands
  await aya.runTo(10750);
  follow = false;
  s.aim = 11150;
  s.zoomAim = 0.97;
  void s.tween(3, (k) => (s.dusk = k * 0.6));
  void setTheme("evening");
  const lamps = [{ x: 10980, y: 430 }, { x: 11300, y: 560 }, { x: 11620, y: 430 }].map((p) => {
    const body = new Sprite(s, drawn(200, 260, (g) => {
      g.strokeStyle = "#3b2a22";
      g.lineWidth = 9;
      g.beginPath();
      g.moveTo(100, 0);
      g.lineTo(100, 46);
      g.stroke();
      g.fillStyle = "#fff1cf66";
      g.beginPath();
      g.roundRect(34, 62, 132, 160, 40);
      g.fill();
      g.stroke();
      g.fillStyle = "#3b2a22";
      g.beginPath();
      g.roundRect(44, 40, 112, 28, 12);
      g.roundRect(44, 216, 112, 26, 12);
      g.fill();
    }), p.x, p.y, 170, 221, 221, 0.5);
    const rope = new Sprite(s, drawn(8, 8, (g) => ((g.fillStyle = "#3b2a22"), g.fillRect(0, 0, 8, 8))), p.x, p.y + 110, 6, 900, 220, 0);
    const l = s.light(p.x, p.y - 10, 760, 219);
    l.alpha = 0;
    s.on((t) => {
      const r = Math.sin(t * 1.1 + p.x) * 0.03 + windAt(t, 0.5) * 0.04;
      body.place(1, 1, r);
      rope.place();
    });
    return { ...p, l, lit: false };
  });
  const kindle = (i: number) => {
    const p = lamps[i];
    p.lit = true;
    s.burst(p.x, p.y, 30, 380);
    sfx.bell(i * 2);
    void s.tween(0.7, (k) => {
      p.l.alpha = 0.9 * k;
      s.lights[2 + i] = { x: p.x, y: p.y, r: 480 * k };
    });
  };
  await s.wait(1.2);
  // … a key
  const A = new Sprite(s, letter("А"), lamps[0].x, lamps[0].y - 10, 135, 135, 230);
  await new Promise<void>((ok) => {
    const press = (c: string) => {
      if (c === CODE["А"][0]) return (onKey = null), ok();
      if (/^(Key|Digit)/.test(c)) sfx.wrong();
    };
    const stop = s.on((t) => {
      A.place(1 + 0.08 * Math.sin(t * 3.4), 1 + 0.08 * Math.sin(t * 3.4));
      return lamps[0].lit;
    });
    void stop;
    caps(["К", "А", "О", ...(skill.keys > 1 ? ["М", "Т"] : [])], (x) => press(CODE[x][0]));
    onKey = press;
    need = { kind: "key", sign: "А", code: CODE["А"][0] };
  });
  need = null;
  keys.classList.add("away");
  A.alpha = 0;
  kindle(0);
  await s.wait(0.9);
  // … a stroke: an arrow of light from the ground up to the second one
  {
    const g = s.light(0, 0, 210, 241, 0xfff0b8);
    const tail = Array.from({ length: 40 }, () => {
      const q = s.light(0, 0, 90, 240);
      q.alpha = 0;
      return q;
    });
    const [a, b] = [{ x: lamps[1].x, y: 60 }, lamps[1]];
    let pts: Point[] = [];
    let down = false;
    const stop = s.on((t) => {
      const k = (t * 0.55) % 1.3;
      g.alpha = !down && k < 1 ? Math.sin(Math.PI * k) : 0;
      Object.assign(g, { x: a.x, y: lerp(a.y, b.y, k) });
      g.place();
      tail.forEach((q, i) => {
        const p = pts.length > 1 ? pts[Math.floor((i / 39) * (pts.length - 1))] : null;
        q.alpha = p ? 0.85 : 0;
        if (p) Object.assign(q, p), q.place();
      });
    });
    need = { kind: "draw", path: Array.from({ length: 16 }, (_, i) => ({ x: a.x, y: lerp(a.y, b.y, i / 15) })) };
    await new Promise<void>((ok) => {
      onDown = (p) => {
        pts = [p];
        down = true;
      };
      onMove = (p, e) => {
        if (!down || (e.pointerType === "mouse" && !e.buttons)) return;
        pts.push(p);
        if (pts.length % 8 === 0) sfx.draw(p.y / 600);
        if (Math.hypot(p.x - b.x, p.y - b.y) < 130 && pts[0].y < b.y - 180) ok();
      };
      onUp = () => {
        down = false;
        pts = [];
      };
    });
    need = null;
    onDown = onMove = onUp = null;
    stop();
    g.alpha = 0;
    tail.forEach((q) => void s.tween(0.5, (k) => (q.alpha = 0.85 * (1 - k))));
  }
  kindle(1);
  await s.wait(0.9);
  // … and the firefly carries the last spark home
  bug.x = bug.tx = aya.x + 90;
  bug.y = bug.ty = 300;
  bug.on = true;
  need = { kind: "lead", at: lamps[2] };
  await new Promise<void>((ok) => {
    const call = s.on((t) => {
      if (!lamps[2].lit) lamps[2].l.alpha = 0.16 + 0.12 * Math.sin(t * 4);
      return lamps[2].lit;
    });
    void call;
    onMove = lead;
    onDown = lead;
    s.on(() => {
      if (Math.hypot(bug.x - lamps[2].x, bug.y - lamps[2].y) > 90) return;
      ok();
      return true;
    });
  });
  need = null;
  onMove = onDown = null;
  bug.on = false;
  kindle(2);
  await s.wait(0.5);
  sfx.lullaby();

  // the little ones come to the light one by one
  const all = [cat, chick, duck, hare];
  all.forEach((p, i) => void s.wait(i * 0.5).then(() => ((p.lag = null), (p.goal = 11270 + i * 135))));
  await s.wait(2.6);
  await aya.runTo(11080, 300);
  all.forEach((p) => p.joy());
  await aya.joy(2.2);
  s.zoomAim = 1.12;
  await s.wait(2.6);
  fade.classList.add("on");
  await new Promise((r) => setTimeout(r, 1300));
  (window as never as { __end: boolean }).__end = true;
  location.reload();
}
void document.fonts.load("700 190px Andika", "К1").then(level);
