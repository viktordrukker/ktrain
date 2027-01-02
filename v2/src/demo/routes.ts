/**
 * Ways to get on, one for every stretch of the wood. Each takes a row of signs of any length, up to a whole word, and lays it out as places to step on:
 * the child reads the sign, presses it (or taps it), and she is there. What differs is the body: a cap that gives way, a log that rolls, a rope that swings, a wall to climb.
 */
import type * as THREE from "three";
import { Sprite, Stage, clamp, drawn, ease, has, lerp } from "./engine";
import { Ground } from "../wind";
import marks from "./points.json";

export type Point = { x: number; y: number };
export type Kind = "mushrooms" | "stones" | "stumps" | "turtles" | "lilies" | "logs" | "ladder" | "rock" | "branches" | "vines" | "flowers";
type Bed = "ground" | "water" | "drop";
/** Where the stops are, how the ground goes on after them. lower: how far the near ground reaches under the way; high: where the far ground begins. */
/** painted things with their places marked on them: the ladder stands by its rungs, the rock by its ledges, the tree by its boughs */
const PAINTED = marks as unknown as Record<string, { size: number[]; base: number; top: number[]; rungs: number[][]; letterRadius: number; holds: number[][]; boughs: number[][] }>;
const ROCK = 0.94;
const TREE = 1.25;
/** from the middle of a board to its upper edge, where soles stand */
const lift = (id: string) => PAINTED[id].rungs.at(-1)![1] - PAINTED[id].top[1];
const RUNGS = (p: Plan) => {
  const r = p.mix?.[0].startsWith("ladder") && PAINTED[p.mix[0]]?.rungs;
  return r ? (p.stops.at(-1)!.y - p.stops[0].y) / (r[0][1] - r.at(-1)![1]) : 0;
};
export const rungs = (x: number, H: number, k: number, id = "ladder-2"): Point[] => {
  const m = PAINTED[id];
  return m.rungs.map(([px, py]) => ({ x: x + (px - m.size[0] / 2) * k, y: H - 8 + (m.base - py + lift(id)) * k }));
};
export interface Plan { kind: Kind; x0: number; H: number; H1: number; stops: Point[]; near: number; far: number; land: Point; bed: Bed; climb?: boolean; high?: number; /** what stands at each place: on one screen nothing is met twice */ mix?: string[]; /** what she lands in */ heap?: Ground }

export function plan(kind: Kind, n: number, x0: number, H: number): Plan {
  const row = (d: number, y: (i: number) => number, a = 165) => Array.from({ length: n }, (_, i) => ({ x: x0 + a + i * d, y: y(i) }));
  const over = (d: number, dy: number, drop = 0, a = 165) => {
    const stops = row(d, (i) => H + dy - (drop * (i + 1)) / (n + 1), a);
    const far = stops[n - 1].x + d * 0.72;
    return { kind, x0, H, H1: H - drop, stops, near: x0, far, land: { x: far + 130, y: H - drop }, bed: "water" as Bed };
  };
  switch (kind) {
    case "stumps": {
      // on dry ground among flowers: she hops over so as not to tread on them
      const q = over(300, 112, 0, 190);
      const mix = ["stump-2", "stone-2", "stump-3", "stone-3", "mushroom-2", "stone-1"];
      const up = [170, 128, 110, 120, 160, 210];
      return { ...q, near: q.far, bed: "ground", mix, stops: q.stops.map((z, i) => ({ x: z.x, y: H + up[i % 6] })) };
    }
    case "turtles": return over(290, -6, 0, 190);
    case "lilies": return over(235, -76);
    case "logs": return over(250, -44);
    case "stones": return over(250, 0, Math.min(440, 100 * (n + 1)), 150);
    case "vines": return { ...over(265, 46, 120), bed: "drop", high: 130 };
    case "mushrooms": {
      const stops = row(265, (i) => H + 135 + i * 115);
      const far = stops[n - 1].x + 30;
      const H1 = stops[n - 1].y + 35;
      return { kind, x0, H, H1, stops, near: far + 700, far, land: { x: far + 200, y: H1 }, bed: "ground" };
    }
    case "flowers": {
      const stops = row(240, (i) => H + 120 + i * 42);
      const far = stops[n - 1].x + 60;
      const H1 = stops[n - 1].y + 75;
      return { kind, x0, H, H1, stops, near: far + 700, far, land: { x: far + 190, y: H1 }, bed: "ground", high: 190 };
    }
    case "ladder": {
      const id = `ladder-${n}`;
      const stops = PAINTED[id] ? rungs(x0 + 190, H, 0.64, id) : Array.from({ length: n }, (_, i) => ({ x: x0 + 190 + i * 7, y: H + 120 + i * 128 }));
      const H1 = stops[n - 1].y + 70;
      return { kind, x0, H, H1, stops, near: x0 + 950, far: x0 + 250, land: { x: x0 + 450, y: H1 }, bed: "ground", climb: true, mix: PAINTED[id] ? [id] : undefined };
    }
    case "rock": {
      const m = PAINTED["rock-wall"];
      const stops = m.holds.slice(0, n).map(([px, py]) => ({ x: x0 + 250 + (px - m.size[0] / 2) * ROCK, y: H - 8 + (m.base - py) * ROCK }));
      const H1 = stops[n - 1].y + 80;
      return { kind, x0, H, H1, stops, near: x0 + 1050, far: x0 + 330, land: { x: x0 + 540, y: H1 }, bed: "ground", climb: true };
    }
    case "branches": {
      // the tree is turned round, so that the last bough looks the way she goes
      const m = PAINTED["climb-tree"];
      const stops = m.boughs.slice(0, n).map(([px, py]) => ({ x: x0 + 330 - (px - 303) * TREE, y: H - 8 + (m.base - py) * TREE }));
      const far = x0 + 420;
      return { kind, x0, H, H1: H - 330, stops, near: x0 + 620, far, land: { x: x0 + 860, y: H - 330 }, bed: "ground", high: 90 };
    }
  }
}

// ------------------------------------------------------------------ painted by code, in the ink and washes of the wood, until the painter's ones come
const INK = "#4a3a30";
type G = CanvasRenderingContext2D;
const shape = (g: G, fill: string | CanvasGradient, d: () => void, ink = INK, w = 5) => {
  g.lineJoin = g.lineCap = "round";
  g.fillStyle = fill;
  g.beginPath();
  d();
  g.fill();
  if (w) (g.strokeStyle = ink), (g.lineWidth = w), g.stroke();
};
const grad = (g: G, y0: number, y1: number, a: string, b: string) => {
  const c = g.createLinearGradient(0, y0, 0, y1);
  c.addColorStop(0, a);
  c.addColorStop(1, b);
  return c;
};
export const ARROW: Record<string, number> = { "→": 0, "↓": 90, "←": 180, "↑": -90 };
/** How many it is: a child who does not know the digit yet counts the stars under it. */
export const many = (s: string) => (/^[1-5]$/.test(s) ? Number(s) : 0);
const star5 = (g: G, x: number, y: number, r: number) => {
  for (let i = 0; i < 10; i++) {
    const [a, q] = [(i * Math.PI) / 5 - Math.PI / 2, i % 2 ? r * 0.48 : r];
    g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q);
  }
  g.closePath();
};
/**
 * A sign is never laid on a thing, it belongs to it: cut into wood, grown of moss on a stone, a pattern on a cap or a shell.
 * Each material has its own pigment, a thin line of the same ink as the picture, and light on the edge where the cut or the swelling is.
 */
interface Look { a: string; b: string; ink: string; edge: string; cut?: boolean; moss?: boolean }
export const LOOK: Record<string, Look> = {
  pale: { a: "#b4567a", b: "#7c3459", ink: "#4b2b3b", edge: "#fff8ec" },
  dark: { a: "#fff6dc", b: "#f0cfa0", ink: "#33424d", edge: "#ffffff" },
  wood: { a: "#6b3f22", b: "#8b5730", ink: "#452813", edge: "#ffeabf", cut: true },
  bark: { a: "#ffe9bd", b: "#e9bf83", ink: "#4a2f20", edge: "#3a2418", cut: true },
  shell: { a: "#a5613c", b: "#70402b", ink: "#4a2a20", edge: "#fff3da" },
  leaf: { a: "#2f6a48", b: "#1d4a35", ink: "#163a2b", edge: "#fbffe4" },
  petal: { a: "#8f3a66", b: "#5f234a", ink: "#4a1c3a", edge: "#fffaf0" },
  moss: { a: "#5f8f3c", b: "#3f6b2e", ink: "#2c4826", edge: "#e9efcf", moss: true },
};
export const sign = (s: string, look: Look, flat = 1) => drawn(512, 256, (g) => {
  const n = many(s);
  const size = 196;
  g.lineJoin = g.lineCap = "round";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.font = `700 ${size}px Andika`;
  // it lies on a surface that is seen a little from above
  g.translate(256, 128);
  g.scale(1, flat);
  const put = (dx: number, dy: number, fill: string | CanvasGradient, line = 0) => {
    g.save();
    g.translate(dx, dy);
    if (s in ARROW) {
      g.rotate((ARROW[s] * Math.PI) / 180);
      g.strokeStyle = fill;
      g.lineWidth = 36 + line;
      g.beginPath();
      g.moveTo(-74, 0), g.lineTo(70, 0), g.moveTo(14, -58), g.lineTo(72, 0), g.lineTo(14, 58);
      g.stroke();
    } else {
      if (line) (g.strokeStyle = fill), (g.lineWidth = line), g.strokeText(s, 0, 8);
      g.fillStyle = fill;
      g.fillText(s, 0, 8);
    }
    // as many spots as it means, on the same surface beside it
    for (let k = 0; k < n; k++) {
      g.beginPath();
      star5(g, 96 + (k % 2) * 46 + (n === 3 ? 0 : 0), (k - (n - 1) / 2) * 46 + 6, 23);
      g.fillStyle = fill;
      if (line) (g.strokeStyle = fill), (g.lineWidth = line), g.stroke();
      g.fill();
    }
    g.restore();
  };
  if (!look.cut) put(0, 0, look.edge + "b0", 24), put(0, 0, look.ink, 12);
  else put(4, 5, look.edge, 9), put(0, 0, look.ink, 9);
  put(0, 0, grad(g, -90, 100, look.a, look.b), look.cut ? 0 : 2);
  // the brush leaves its traces; moss has little cushions of its own
  g.globalCompositeOperation = "source-atop";
  for (let i = 0; i < (look.moss ? 260 : 46); i++) {
    const [x, y] = [-150 + ((i * 89) % 380), -100 + ((i * 53) % 210)];
    g.fillStyle = look.moss ? `hsla(${78 + ((i * 7) % 30)} 46% ${36 + ((i * 11) % 30)}% / .8)` : i % 2 ? "#ffffff24" : "#00000014";
    g.beginPath();
    if (look.moss) g.ellipse(x, y, 8 + (i % 3) * 2, 5 + (i % 2) * 2, 0, 0, 7);
    else g.ellipse(x, y, 34 + (i % 5) * 7, 7 + (i % 4) * 3, 0.25, 0, 7);
    g.fill();
  }
});
export const star = (lit: boolean) => drawn(128, 128, (g) => shape(g, lit ? "#ffd44f" : "#f6f4ff", () => star5(g, 64, 68, 52), lit ? "#b8741c" : "#6a6c9c", 12));

// ------------------------------------------------------------------ the places themselves
export interface Step { x: number; y: number; /** the whole thing is somewhere else now */ move(x: number, y?: number): void; feel: Ground; lit: boolean; near: Sprite; glow: Sprite; sign: Sprite; big: number; rot: number; /** pressed down by a held key, 0…1 */ squeeze: number; /** how deep it has gone under */ sink: number; at(): Point; hit(p: Point): boolean; light(): void }
interface Spec { map: THREE.Texture; lit?: THREE.Texture; w: number; h: number; foot: number; sx?: number; sy: number; /** three paintings: bud, half open, open; bud: where the letter is while it is closed; end: how big it is in the heart of the flower */ opens?: { half: THREE.Texture; open: THREE.Texture; cx: number; cy: number; bud: number; end: number }; big?: number; order?: number; sway?: number; up?: number; bob?: number; sink?: number; hang?: number; /** how the lianas go on upwards */ rope?: [number, number]; flip?: boolean; /** it does not give under her */ hard?: boolean; look?: keyof typeof LOOK; flat?: number }

export async function build(s: Stage, p: Plan, word: string[], held: { at(): Point; lit: boolean }[]): Promise<Step[]> {
  const F = (id: string) => s.tex(`./assets/forest/${id}.webp`);
  const M = marks as unknown as Record<string, { size: number[]; foot: number[]; letter: number[]; base: number; top?: number[]; letterRadius?: number }>;
  /** something the painter made: soles, sign and root are marked on it */
  const painted = async (id: string, other: string, tall: number, root: number): Promise<Spec> => {
    const m = M[id];
    const k = tall / (m.base - m.foot[1] - 16);
    return { map: await F(id), lit: has(other) ? await F(other) : undefined, w: m.size[0] * k, h: m.size[1] * k, foot: 1 - (m.foot[1] + 16) / m.size[1], sx: (m.letter[0] - m.foot[0]) * k, sy: (m.foot[1] + 16 - m.letter[1]) * k, up: tall, sink: root };
  };
  /** a painted thing of this height to stand on, with its own kind of sign */
  const thing = async (id: string, tall: number, i: number, flip = false): Promise<Spec> => {
    const kind = id.split("-")[0];
    const c = await painted(id, kind === "turtle" ? "turtle-awake" : `${id}-lit`, tall, { mushroom: 0.5, turtle: 0.3, stone: 0.03 }[kind] ?? 0.1);
    const order = 206 + (i % 5);
    const sx = flip ? -(c.sx ?? 0) : c.sx;
    if (kind === "mushroom") return { ...c, sway: 0.02, look: id === "mushroom-2" ? "dark" : "pale", flat: 0.82, big: clamp(tall * (id === "mushroom-1" ? 0.78 : 0.6), 92, 150), order };
    if (kind === "turtle") return { ...c, look: "shell", flat: 0.9, big: 138, bob: p.bed === "water" ? 5 : 0, order };
    if (kind === "stone") return { ...c, sx, flip, look: "moss", big: Math.min(150, c.w * 0.62), order, hard: true };
    if (kind === "log") return { ...c, sx, flip, look: "bark", big: c.h * 1.02, order, hard: true };
    return { ...c, look: "wood", big: tall * 0.96, order, hard: true };
  };
  const top = Math.min(p.H, p.H1) - 82;
  const specs: Spec[] = [];
  for (const [i, q] of p.stops.entries()) {
    const up = q.y - p.H;
    if (p.mix && p.kind !== "ladder") specs.push(await thing(p.mix[i % p.mix.length], up, i, i >= p.mix.length));
    else if (p.kind === "mushrooms") {
      const c = await painted(`mushroom-${(i % 3) + 1}`, `mushroom-${(i % 3) + 1}-lit`, up, 0.5);
      specs.push({ ...c, w: c.w * (i ? 1 : 1.3), sway: 0.02, look: i % 3 === 1 ? "dark" : "pale", flat: 0.82, big: [106, 150, 150][i % 3], order: 212 - (i % 6) });
    } else if (p.kind === "stumps") specs.push({ ...(await painted("stump", "-", 112, 0.1)), look: "wood", big: 108, order: 206 });
    else if (p.kind === "turtles") specs.push({ ...(await painted("turtle", "turtle-awake", 158, 0.3)), look: "shell", flat: 0.9, big: 138, bob: 5, order: 206 });
    else if (p.kind === "lilies") {
      // every leaf is another one
      const id = `lily-${(i % 5) + 1}`;
      const m = M[id];
      const k = [0.31, 0.33, 0.29, 0.32, 0.3][i % 5];
      specs.push({ map: await F(id), w: m.size[0] * k, h: m.size[1] * k, foot: 1 - m.foot[1] / m.size[1], sx: (m.foot[0] - m.size[0] / 2) * k, sy: -4, look: "leaf", flat: 0.6, big: 128, bob: 5, sway: 0.03, sink: 2.2 });
    }
    else if (p.kind === "logs") specs.push({ ...(await thing("log-1", [84, 100, 74, 92][i % 4], i, i % 2 > 0)), up: undefined, bob: 8, sway: 0.05, sink: 1.5 });
    else if (p.kind === "stones") {
      // the tallest place has the tall one; the broad ones stand lower, and the second time they are turned round
      const tall = q.y - top;
      specs.push(await thing(i ? `stone-${3 - (i % 2)}` : "stone-1", tall, i, i > 2));
    } else if (p.kind === "ladder" && RUNGS(p)) specs.push({ map: drawn(4, 4, () => {}), w: 150, h: 60, foot: 0.5, sy: -lift(p.mix![0]) * RUNGS(p), look: "wood", big: Math.max(76, PAINTED[p.mix![0]].letterRadius * 2.1 * RUNGS(p)), order: 226, sink: 0, hard: true });
    else if (p.kind === "rock") {
      // the letter is on the bare stone beside the ledge
      const px = PAINTED["rock-wall"].holds[i][0];
      specs.push({ map: drawn(4, 4, () => {}), w: 150, h: 60, foot: 0.5, sx: ((px < 288 ? 372 : 208) - px) * ROCK, sy: 14, look: "moss", big: 100, order: 226, sink: 0, hard: true });
    }
    else if (p.kind === "branches") {
      // the letter is cut into the trunk, where the bough grows out of it
      specs.push({ map: drawn(4, 4, () => {}), w: 150, h: 60, foot: 0.5, sx: p.x0 + 330 - q.x, sy: -6, look: "bark", big: 98, order: 207, sink: 0, hard: true });
    } else if (p.kind === "vines") {
      const ids = [1, 2, 3, 4].map((n) => `swing-${n}`).filter(has);
      const id = ids[i % ids.length];
      const m = M[id];
      const k = Math.min(0.4, 236 / m.size[0]);
      const tall = 1 + 900 / (m.size[1] * k);
      specs.push({ map: await F(id), w: m.size[0] * k, h: m.size[1] * k * tall, foot: (1 - m.foot[1] / m.size[1]) / tall, sx: (m.letter[0] - m.foot[0]) * k, sy: (m.foot[1] - m.letter[1]) * k, look: "wood", big: clamp(m.letterRadius! * 1.7 * k, 84, 130), order: 212, hang: 900, sink: 0, rope: [tall, (m.foot[1] * 0.6) / m.size[1]] });
    } else {
      // low broad flowers first, tall ones on the way up
      const ids = [1, 2, 3, 4, 5, 6].map((n) => `bloom-${n}`).filter(has).sort((a, b) => M[a].base - M[a].foot[1] - M[b].base + M[b].foot[1]);
      const id = ids[i % ids.length];
      const m = M[id];
      const c = await painted(id, "-", up, 1.1);
      const k = c.w / m.size[0];
      const cup = 540; // the calyx: the petals part from here
      const bud = m.foot[1] + 16 - (m.top![1] + 430) / 2;
      specs.push({ ...c, look: "petal", flat: 0.9, big: clamp(m.letterRadius! * 2 * k, 84, 120), order: 212 - (i % 6), sway: 0.03, opens: { half: await F(`${id}-half`), open: await F(`${id}-lit`), cx: m.foot[0] / m.size[0], cy: 1 - cup / m.size[1], bud: bud * k, end: (m.letterRadius! * 2 * k) / clamp(m.letterRadius! * 2 * k, 84, 120) } });
    }
  }

  // what the places belong to
  if (p.kind === "ladder" && RUNGS(p)) {
    const id = p.mix![0];
    const m = PAINTED[id];
    const k = RUNGS(p);
    new Sprite(s, await F(id), p.stops[0].x - (m.rungs[0][0] - m.size[0] / 2) * k, p.H - 8, m.size[0] * k, m.size[1] * k, 224, 1 - m.base / m.size[1]);
  } else if (p.kind === "rock") {
    const m = PAINTED["rock-wall"];
    new Sprite(s, await F("rock-wall"), p.x0 + 250, p.H - 8, m.size[0] * ROCK, m.size[1] * ROCK, 224, 1 - m.base / m.size[1]).rooted(0.012, 0.05);
  } else if (p.kind === "branches") {
    const m = PAINTED["climb-tree"];
    new Sprite(s, await F("climb-tree"), p.x0 + 330 - (m.size[0] / 2 - 303) * TREE, p.H - 8, m.size[0] * TREE, m.size[1] * TREE, 205, 1 - m.base / m.size[1]).place(-1, 1);
    // a heap of leaves: she falls into it softly, it gives way and swells again
    const q = M["leaf-heap"];
    const pile = new Sprite(s, await F("leaf-heap"), p.land.x, p.H1 - 10, q.size[0] * 0.46, q.size[1] * 0.46, 320, 1 - q.base / q.size[1]);
    const soft = (p.heap = new Ground("cloud"));
    s.on((_, dt) => {
      soft.step(dt);
      const d = clamp(soft.depth, -0.12, 0.3);
      pile.place(1 + d * 0.5, 1 - d * 1.3);
    });
  }

  return specs.map((c, i) => {
    const q = p.stops[i];
    const order = c.order ?? 208;
    const sp = new Sprite(s, c.map, q.x, q.y, c.w, c.h, order, c.foot);
    // the lit state lies over the dull one and grows out of it: nothing is swapped
    const over = c.lit ? new Sprite(s, c.lit, q.x, q.y, c.w, c.h, order + 0.2, c.foot) : null;
    if (over) over.alpha = 0;
    const petals = c.opens && sp.opens(c.opens.half, c.opens.open, c.opens.cx, c.opens.cy);
    let wide = 0;
    if (c.rope) sp.hung(...c.rope);
    const big = c.big ?? 124;
    const mark = new Sprite(s, sign(word[i], LOOK[c.look ?? "wood"], c.flat ?? 1), q.x, 0, big * 2, big, order + 0.5);
    const glow = s.light(q.x, q.y, 480, 203);
    glow.alpha = 0;
    const flip = c.flip ? -1 : 1;
    const st: Step = {
      move: (x) => void (st.x = q.x = x),
      x: q.x, y: q.y, feel: new Ground("cloud"), lit: false, near: sp, glow, sign: mark, big, rot: 0, squeeze: 0, sink: 0,
      at: () => ({ x: sp.x, y: sp.y }),
      hit: (a) => (Math.abs(a.x - mark.x) < 110 && Math.abs(a.y - mark.y) < 105) || (Math.abs(a.x - sp.x) < Math.min(120, c.w / 2) && a.y < sp.y + 30 && a.y > sp.y - 130),
      light() {
        st.lit = true;
        s.burst(sp.x, sp.y, 16);
        // the flower opens as she leaps, and is ready when she comes down on it
        if (petals) void s.tween(0.6, (k) => petals((wide = ease(k))));
        void s.tween(0.35, (k) => ((glow.alpha = Math.max(glow.alpha, 0.6 * k)), over && (over.alpha = k)));
      },
    };
    s.on((t, dt) => {
      st.feel.step(dt);
      const k = clamp(st.feel.depth, -0.15, 0.24) + st.squeeze * 0.42;
      const a = (c.sway ?? 0) * Math.sin(t * 1.1 + i * 1.9);
      if (c.hang) {
        // a seat on two long ropes: the whole of it turns round the bough far above
        const turn = 0.05 * Math.sin(t * 1.25 + i * 1.3);
        sp.x = q.x + Math.sin(turn) * c.hang;
        sp.y = q.y + (1 - Math.cos(turn)) * c.hang - k * 60;
        st.rot = turn;
      } else {
        sp.x = q.x - Math.sin(a) * (c.up ?? 0);
        sp.y = q.y + (c.bob ?? 0) * Math.sin(t * 1.5 + i * 2.1) - k * (c.up ?? 34) * (c.sink ?? 1) * 0.9 - st.sink;
        st.rot = a;
      }
      const soft = c.up && !c.hard ? k : 0;
      sp.place((1 + soft * 0.35) * flip, 1 - soft * 0.5, st.rot);
      if (over) Object.assign(over, { x: sp.x, y: sp.y }), over.place(1 + soft * 0.35, 1 - soft * 0.5, st.rot);
      Object.assign(mark, { x: sp.x + (c.sx ?? 0), y: sp.y + (c.opens ? lerp(c.opens.bud, c.sy, wide) : c.sy) * (1 - soft) });
      const z = c.opens ? lerp(1, c.opens.end, wide) : 1;
      mark.place((1 + soft * 0.35) * z, (1 - soft * 0.5) * z, st.rot);
      Object.assign(glow, { x: mark.x, y: mark.y });
      glow.place();
    });
    held.push(st);
    return st;
  });
}
