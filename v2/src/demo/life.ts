/**
 * What happens on the way: friends who run after her with a weight of their own, a paper crane that knows where to go,
 * butterflies, flowers that wake up as she passes, somebody peeping out farther on.
 */
import points from "./points.json";
import { Aya, Sprite, Stage, clamp, drawn, has, lerp } from "./engine";
import { windAt } from "../wind";
import { sfx } from "../audio";
import * as THREE from "three";
import { Motion, Poser, soften } from "../motion";

import { voice } from "./voices";

const F = (id: string) => `./assets/forest/${id}.webp`;

interface Cup { size: number[]; foot: number[]; paw: number[] }
/** A small animal. It goes the way Aya went, a little later, and jumps where it has to, by the same law of falling. */
export class Pal {
  x: number;
  y = 0;
  side = 1;
  private vx = 0;
  private vy = 0;
  private air = false;
  private squash = 1;
  private vs = 0;
  private gait = 0;
  /** it walks: pictures of the step so far, −1 when it runs; they are counted by the way it went, so its paws do not slide */
  private pace = -1;
  private idle = 0;
  private frames = new Map<string, import("three").Texture>();
  private glad = 0;
  /** nobody runs past the place where the way is not open yet */
  static edge = Infinity;
  sp!: Sprite;
  /** place it keeps behind the leader; null: it stays where it is */
  lag: number | null = null;
  goal: number | null = null;
  /** where it is to look when it has come; 0: as it has come */
  face = 0;
  constructor(private s: Stage, private aya: Aya, x: number, readonly h: number, private ground: (x: number) => number, private heavy = 1) {
    this.x = x;
  }
  static async load(s: Stage, aya: Aya, id: string, flat: string, x: number, h: number, ground: (x: number) => number, looks: 1 | -1 = 1) {
    const p = new Pal(s, aya, x, h, ground);
    const set = ["run-1", "run-2", "run-3", "run-4", "run-5", "run-6", "crouch", "stand", "walk-1", "walk-2", "walk-3", "walk-4", "walk-5", "walk-6", "walk-7", "walk-8", "leap", "fly", "fly-1", "fly-2", "fly-3", "fly-4", "fly-5", "fly-6", "take-1", "take-2", "take-3", "down-1", "down-2", "down-3", "turn-1", "turn-2", "turn-3", "turn-4", "land", "sit", "blink", "joy-1", "joy-2", "joy-3", "joy-4", "joy-5", "joy-6", "hop-1", "hop-2", "hop-3", "hop-4", "scratch-1", "scratch-2", "wash-1", "wash-2", "meow", "pet", "flap-1", "flap-2", "flap-3", "quack", "preen", "peck", "peep", "listen"].filter((f) => has(`${id}/${f}`));
    await Promise.all(set.map(async (f) => p.frames.set(f, await s.tex(F(`${id}/${f}`)))));
    const tea = id === "kitten" ? "cat" : id;
    if (has(`${tea}/tea-1`)) await Promise.all(["tea-1", "tea-2"].map(async (f) => p.frames.set(f, await s.tex(F(`${tea}/${f}`)))));
    p.cup = (points as unknown as Record<string, { tea?: Cup }>)[tea]?.tea ?? null;
    const map = p.frames.get("sit") ?? (await s.tex(`./assets/img/${flat}.webp`));
    const im = map.image as HTMLImageElement;
    // painted frames have air around the body: the body keeps the height it had, the soles stand on the ground
    const m = (points as unknown as Record<string, { size: number[]; ground?: number }>)[id];
    const tall = p.frames.size ? h * 1.28 : h;
    p.sp = new Sprite(s, map, x, 0, (tall * im.width) / im.height, tall, 296, p.frames.size && m?.ground ? 1 - m.ground / m.size[1] : 0);
    while (p.frames.has(`run-${p.runs + 1}`)) p.runs++;
    while (p.frames.has(`fly-${p.beats + 1}`)) p.beats++;
    if (p.frames.size) {
      const turn = soften(p.sp.mesh.material);
      p.poser = new Poser(await Motion.load(THREE, id), "sit", (a, b, k, way) => turn(p.frames.get(a)!, p.frames.get(b)!, k, way));
    }
    p.looks = p.frames.size ? 1 : looks;
    s.on((t, dt) => p.step(t, dt));
    return p;
  }
  private looks: 1 | -1 = 1;
  private cup: Cup | null = null;
  private seat: { x: number; y: number; order: number; from: { x: number; y: number } | null; k: number } | null = null;
  /** To the table: its paw is to lie at this place. It runs up, leaps on its seat and drinks tea. Tells where the seat is. */
  tea(paw: { x: number; y: number }, order: number, run: number) {
    const c = this.cup;
    if (!c) return null;
    const q = (this.h * 1.28) / c.size[1];
    const at = { x: paw.x - (c.paw[0] - c.foot[0]) * q, y: paw.y - (c.foot[1] - c.paw[1]) * q };
    return { ...at, go: () => {
      this.goal = at.x - run;
      this.seat = { ...at, order, from: null, k: 0 };
      this.glad = 0;
      this.doing = null;
    } };
  }
  get seated() {
    return !this.cup || (this.seat?.k ?? 0) >= 1;
  }
  private drink(t: number, dt: number) {
    const z = this.seat!;
    const c = this.cup!;
    z.from ??= { x: this.x, y: this.y };
    const was = z.k;
    z.k = Math.min(1, z.k + dt / 0.55);
    const k = z.k;
    this.side = 1;
    this.x = lerp(z.from.x, z.x, k);
    this.y = lerp(z.from.y, z.y, k) + Math.sin(Math.PI * k) * 120;
    if (k > 0.4) this.sp.mesh.renderOrder = z.order;
    if (k < 1) this.show(...(k < 0.45 ? ["leap", "fly-1"] : k < 0.8 ? ["fly", "fly-3"] : ["land", "hop-3"]));
    else {
      if (was < 1) sfx.land(0.3), this.s.burst(this.x, this.y + 10, 5, 110, 22);
      this.poser?.show((t * 0.45 + this.h * 0.13) % 1 < 0.35 ? "tea-2" : "tea-1", 0.3);
    }
    this.poser?.step(dt);
    const q = (this.h * 1.28) / c.size[1];
    const on = k < 1 ? 0 : 1;
    const ground = (1 - this.sp.foot) * c.size[1];
    Object.assign(this.sp, { x: this.x + on * (c.size[0] / 2 - c.foot[0]) * q, y: this.y + on * (c.foot[1] - ground) * q });
    this.glad = Math.max(0, this.glad - dt);
    const sy = 1 + 0.012 * Math.sin(t * 2.6 + this.h) + (this.glad ? 0.035 * Math.sin(t * 13) : 0);
    this.sp.place(2 - sy, sy, 0);
  }
  private runs = 0;
  private beats = 0;
  /** seconds since it took off */
  private aloft = 0;
  /** it is turning round: first the head, then the body, its feet step over; 0…1, and nothing else meanwhile */
  private turning = -1;
  private poser: Poser | null = null;
  private show(...names: string[]) {
    const n = names.find((x) => this.frames.has(x));
    if (n) this.poser?.show(n);
  }
  /** a round of painted poses: run-1, run-2…; phase counts them */
  private round(name: string, n: number, phase: number) {
    const all = Array.from({ length: n }, (_, i) => `${name}-${i + 1}`).filter((x) => this.frames.has(x));
    if (all.length) this.poser?.round(all, phase);
    return all.length > 0;
  }
  /** a hare goes by leaps: it lands on its hands, gathers its legs, crouches and pushes off again */
  private rest = 9;
  private doing: { name: string; sec: number; t: number } | null = null;
  private n = 0;
  hit = (p: { x: number; y: number }) => Math.abs(p.x - this.x) < this.h * 0.62 && p.y > this.y - 20 && p.y < this.y + this.h + 24;
  /** Touched: every kind answers in its own way, and each time in another one. */
  touch(kind: "cat" | "duck" | "chick" | "hare", want?: string) {
    if (this.air) return;
    const can = { cat: ["meow", "wash", "pet"], duck: ["quack", "flap", "preen"], chick: ["peep", "flap", "peck"], hare: ["scratch", "listen", "wash"] }[kind];
    const name = want ?? can[this.n++ % can.length];
    this.doing = { name, sec: name === "pet" || (name === "wash" && kind === "cat") ? 2.6 : 1.3, t: 0 };
    if (name === "pet") voice.purr();
    else if (kind === "cat") name === "meow" && voice.meow();
    else if (kind === "duck") voice.quack();
    else if (kind === "chick") voice.peep();
    if (name === "scratch") voice.rub();
  }
  /** The little ones are glad for everybody: each in its own way, for so many seconds. */
  party(kind: "cat" | "duck" | "chick" | "hare", sec = 2.2) {
    this.glad = sec;
    this.doing = null;
    this.kind = kind;
    if (kind === "cat") voice.meow();
    else if (kind === "duck") voice.quack();
    else if (kind === "chick") voice.peep();
  }
  private kind: "cat" | "duck" | "chick" | "hare" = "chick";
  private jump(v: number) {
    this.vy = v;
    this.air = true;
    this.vs = 5;
    sfx.step();
  }
  /** is there anything to stand on */
  solid: (x: number) => boolean = () => true;
  private lost = 0;
  /**
   * Where it can really go: up to the edge of an open place it cannot leap over, and there it waits.
   * When she is far on the other side it has found its own way round, and catches up from behind the edge of the picture.
   */
  private firm(want: number, dt: number) {
    const d = Math.sign(want - this.x);
    let last = this.x;
    for (let x = this.x; d && (want - x) * d > 0; x += d * 30) {
      if (this.solid(x)) last = x;
      else if (Math.abs(x - last) > 330) {
        const off = this.aya.x - this.s.vw / 2 / this.s.zoom - 320;
        this.lost = this.aya.free && d > 0 && this.solid(off) && off > x ? this.lost + dt : 0;
        if (this.lost > 1.2 && Math.abs(this.x - this.s.cx) > this.s.vw / 2 + 160) Object.assign(this, { x: off, y: this.ground(off), vx: 0, lost: 0 });
        return last - d * 60;
      }
    }
    return want;
  }
  private step(t: number, dt: number) {
    if (this.seat && !this.air && (this.seat.from || Math.abs(this.x - this.goal!) < 45)) return this.drink(t, dt);
    const want = this.firm(this.goal ?? (this.lag === null ? this.x : Math.min(Pal.edge, this.aya.x - this.aya.side * this.lag)), dt);
    const d = want - this.x;
    const far = Math.abs(d);
    const walks = this.frames.has("walk-8");
    // from afar it runs, the last steps it walks
    const run = far > 26 ? (walks ? clamp(far < 110 ? far * 1.5 : 165 + (far - 110) * 4.6, 90, 620) : clamp(far * 3.2, 120, 620)) * Math.sign(d) : 0;
    const leaper = this.frames.has("crouch") && this.frames.has("hop-4");
    const turns = this.frames.has("turn-3");
    if (turns && this.turning < 0 && !this.air && (run ? Math.sign(run) : this.face || this.side) !== this.side) this.turning = 0;
    if (this.turning >= 0) {
      this.turning += dt / 0.4;
      this.vx = 0;
      if (this.turning >= 1) (this.side *= -1), (this.turning = -1), this.poser?.show("sit", 0.06);
    }
    const busy = this.turning >= 0;
    this.rest += dt;
    if (busy) this.vx = 0;
    else if (!leaper) this.vx = lerp(this.vx, run, Math.min(1, dt * (this.air ? 2 : 8)));
    else if (!this.air) this.vx = lerp(this.vx, run * 0.12, Math.min(1, dt * 14)); // on the ground it only gathers itself
    if (!turns && Math.abs(this.vx) > (leaper ? 8 : 30)) this.side = Math.sign(this.vx);
    this.x += this.vx * dt;
    const g = this.ground(this.x);
    this.aloft = this.air ? this.aloft + dt : 0;
    if (this.air) {
      this.vy -= 1700 * dt;
      this.y += this.vy * dt;
      // it does not fall into an open place: it bounces off what is there and flies on
      if (this.y <= g - 70 && this.vy < 0) this.vy = 760;
      if (this.y <= g && this.vy < 0 && this.y > g - 70) {
        this.y = g;
        this.air = false;
        this.rest = 0;
        this.vs = (leaper ? -3 : -6.5) * this.heavy;
        this.s.burst(this.x, g + 6, 3, 90, 20);
      }
    } else {
      this.y = g;
      // a step ahead: as much push as its height needs; the cat does not hop while it sits, it goes
      const next = this.ground(this.x + Math.sign(this.vx) * 105);
      if (leaper) {
        const ready = !busy && this.rest > (this.glad > 0 ? 0.2 : 0.24);
        if (ready && Math.abs(run) > 0) {
          const up = Math.max(0, next - g);
          this.jump(Math.sqrt(2 * 1700 * (up + 46 + Math.min(40, far * 0.12))));
          const sec = (2 * this.vy) / 1700;
          this.vx = Math.sign(run) * Math.min(far / sec, Math.abs(run) * 1.55);
        } else if (ready && this.glad > 0) (this.jump(720), this.s.burst(this.x, this.y + this.h, 5, 200, 26, -60));
      } else if (Math.abs(this.vx) > 60 && next > g + 50) this.jump(Math.sqrt(2 * 1700 * (next - g + 70)));
      else if (Math.abs(this.vx) > 60 && next < g - 50) this.jump(300);
      else if (!this.frames.has("run-1") && !this.frames.has("walk-1") && Math.abs(this.vx) > 60) this.jump(170 + Math.abs(this.vx) * 0.12);
      else if (this.glad > 0 && !busy && (this.rest > 1.1 || !this.frames.has("joy-4") || this.kind !== "cat")) {
        // the hare leaps high, the chick bounces quickly, the duck beats its wings, the cat springs to both sides
        this.jump({ hare: 720, chick: 400, duck: 360, cat: 540 }[this.kind]);
        this.s.burst(this.x, this.y + this.h, 5, 200, 26, -60);
      }
    }
    this.glad = Math.max(0, this.glad - dt);
    // a soft body: a spring between tall and flat
    this.vs += (-170 * (this.squash - 1) - 15 * this.vs) * dt;
    this.squash = clamp(this.squash + this.vs * dt, 0.72, 1.28);
    const going = Math.abs(this.vx) > 40;
    this.gait += (Math.abs(this.vx) * dt) / (this.h * 1.5);
    this.idle = going || this.air ? 0 : this.idle + dt;
    const walk = walks && going && !this.air && !busy && Math.abs(this.vx) < (this.pace < 0 ? 170 : 215);
    // the first step is the one that looks most like standing; a run begins from its first leap
    if (walk) this.pace = this.pace < 0 ? 2 : this.pace + (Math.abs(this.vx) * dt) / (17.7 * (this.sp.h / 700));
    else if (this.pace >= 0) (this.pace = -1), (this.gait = 0);
    if (busy) this.show(`turn-${Math.min(3, 1 + Math.floor(this.turning * 3))}`);
    else if (this.glad > 0 && this.frames.has("joy-5")) this.round("joy", 6, t * 9);
    // the kitten prances, stands up and waves, and leaps
    else if (this.glad > 0 && this.frames.has("joy-4")) this.poser?.show(this.air ? "joy-2" : ["joy-1", "joy-3", "joy-3", "joy-4"][Math.floor(t * 3.2) % 4], this.air ? 0.1 : 0.24);
    else if (this.glad > 0 && this.frames.has("joy-1")) this.show(this.air ? "joy-2" : "joy-1");
    else if (this.air && this.frames.has("take-1") && this.aloft < 0.16) this.poser?.show(`take-${Math.min(3, 1 + Math.floor(this.aloft / 0.054))}`, 0.05);
    else if (this.air && this.frames.has("down-1") && this.vy < -120 && this.y - g < 46) this.poser?.show(this.y - g > 20 ? "down-1" : "down-2", 0.05);
    else if (this.air && this.frames.has("fly-1")) this.round("fly", this.beats, t * 3.5 * this.beats); // wings beat as long as it is in the air
    else if (this.air) this.show(...(this.vy > 220 ? ["leap", "hop-2"] : this.vy > -210 ? ["fly", "hop-2"] : ["land", "hop-3"]));
    else if (leaper && (this.rest < 0.24 || Math.abs(run) > 0)) this.show(this.rest < 0.04 ? "land" : this.rest < 0.13 ? "hop-4" : "crouch");
    else if (walk && this.round("walk", 8, this.pace)) void 0;
    else if (going && this.round("run", this.runs, this.gait * 6)) void 0;
    else if (this.frames.has("stand") && this.idle < 0.3) this.show("stand"); // it stands still first, then sits down
    else this.show((this.idle * 0.37) % 1 < 0.04 ? "blink" : "sit", "sit");
    this.poser?.step(dt);
    Object.assign(this.sp, { x: this.x, y: this.y });
    const breath = going || this.air ? 0 : Math.sin(t * 2.6 + this.h) * 0.012;
    let sy = this.squash + breath;
    let roll = 0;
    // no painting is ever turned over or pressed flat for a turn: only the whole body leans in the leap
    if (this.glad > 0 && this.air && !this.frames.has("joy-1")) roll = 0.1 * Math.sin(t * 9 + this.h);
    if (this.doing) {
      const a = this.doing;
      a.t += dt;
      const k = a.t / a.sec;
      if (a.name === "scratch") (roll = -0.12 + 0.035 * Math.sin(a.t * 44)), (sy *= 0.97);
      else if (a.name === "wash") (roll = 0.05 * Math.sin(a.t * 9)), (sy *= 0.96 + 0.02 * Math.sin(a.t * 18));
      else if (a.name === "flap") (sy *= 1.02);
      else if (a.name === "pet") (sy *= 1 + 0.07 * Math.sin(a.t * 3.4)), (roll = 0.03 * Math.sin(a.t * 3.4));
      else sy *= 1 + 0.07 * Math.sin(k * Math.PI * 4) * (1 - k); // a voice shakes the whole small body
      // washing is unhurried; a voice opens the mouth twice
      const painted = this.frames.has(a.name) || this.frames.has(`${a.name}-2`);
      if (painted && a.name !== "flap") (roll *= 0.3), (sy = this.squash + breath + (sy - this.squash - breath) * 0.4);
      if (!this.round(a.name, 3, a.t * (a.name === "wash" ? 3.6 : 9))) this.show(...(a.name === "meow" && k > 0.35 && k < 0.5 ? ["sit"] : [a.name, "sit"]));
      if (k >= 1) this.doing = null;
    }
    this.sp.place((2 - sy) * this.side * this.looks, sy, roll * this.side + clamp(this.air ? this.vy * 0.00022 * this.side : 0, -0.3, 0.3));
  }
}

/** A painted animal of a scene: one size, soles on the ground, frames by name. Its height is that of the picture without the air around it. */
export async function actor(s: Stage, id: string, names: string[], x: number, y: number, h: number, order: number, other?: { size: number[]; ground: number }) {
  const m = other ?? (points as unknown as Record<string, { size: number[]; ground: number }>)[id];
  const pics = new Map(await Promise.all(names.map(async (n) => [n, await s.tex(F(`${id}/${n}`))] as const)));
  const tall = h * 1.5;
  const sp = new Sprite(s, pics.get(names[0])!, x, y, (tall * m.size[0]) / m.size[1], tall, order, 1 - m.ground / m.size[1]);
  const turn = soften(sp.mesh.material);
  const poser = new Poser(await Motion.load(THREE, id), names[0], (a, b, k, way) => turn(pics.get(a)!, pics.get(b)!, k, way));
  s.on((_, dt) => void poser.step(dt));
  return Object.assign(sp, {
    show: (n: string, sec?: number) => void (pics.has(n) && poser.show(n, sec)),
    round: (all: string[], phase: number) => poser.round(all, phase),
  });
}

/** The paper crane flies ahead with an invitation, waits where something is to be done, and comes back to look at her. */
export async function crane(s: Stage, aya: Aya) {
  const wings = await Promise.all([1, 2, 3, 4].map((i) => s.tex(`./assets/crane/0${i}.webp`)));
  const bank = await Promise.all([1, 2, 3].map((i) => s.tex(F(`crane/turn-${i}`))));
  // a paper bird does not flip over: it banks and comes round in a curve
  let side = 1;
  let curve = 0;
  const im = wings[0].image as HTMLImageElement;
  const c = new Sprite(s, wings[0], aya.x + 900, 640, (120 * im.width) / im.height, 120, 300);
  // the big one with a little stick in its feet: for holding on to
  const P = (points as unknown as Record<string, { size: number[]; hold: number[] }>).crane;
  const strong = await Promise.all([1, 2, 3, 4].map((i) => s.tex(F(`crane/crane-big-${i}`))));
  const big = new Sprite(s, strong[0], 0, 0, (470 * P.size[0]) / P.size[1], 470, 299, 1 - P.hold[1] / P.size[1]);
  big.alpha = 0;
  const turnBig = soften(big.mesh.material);
  const ways = await Motion.load(THREE, "crane");
  const beatOf = new Poser(ways, "crane-big-1", (a, b, k, way) => turnBig(strong[+a.slice(-1) - 1], strong[+b.slice(-1) - 1], k, way));
  const me = { ahead: 430, high: 520, x: c.x, y: c.y, pin: null as null | { x: number; y: number; size: number; beat: boolean } };
  s.on((t, dt) => {
    if (me.pin) {
      // called for work: it is where it is needed, and as big as it is needed
      const q = me.pin;
      const grown = clamp((q.size - 1.6) / 1.2, 0, 1);
      big.alpha = grown;
      c.alpha = 1 - grown;
      beatOf.round([1, 2, 3, 4].map((i) => `crane-big-${i}`), t * 6);
      const z = q.size / 4.2;
      Object.assign(big, { x: q.x + (0.5 - P.hold[0] / P.size[0]) * big.w * z, y: q.y });
      big.place(z, z, 0);
      c.mesh.material.map = wings[Math.floor(t * 7) % 4];
      Object.assign(c, { x: (me.x = q.x), y: (me.y = q.y) });
      c.place(q.size, q.size, 0.04 * Math.sin(t * 2));
      return;
    }
    big.alpha = 0;
    c.alpha = 1;
    const wx = aya.x + me.ahead + Math.sin(t * 0.5) * 90;
    const wy = s.low + 250 + me.high + Math.sin(t * 0.9) * 46;
    const ox = me.x;
    me.x = lerp(me.x, wx, 1 - Math.exp(-dt * 1.3));
    me.y = lerp(me.y, wy, 1 - Math.exp(-dt * 1.6));
    const v = (me.x - ox) / dt;
    // it beats its wings when it climbs or hurries, and glides in between
    const beat = Math.abs(v) > 150 || Math.sin(t * 0.7) > 0.3;
    c.mesh.material.map = wings[beat ? Math.floor(t * 9) % 4 : 1];
    Object.assign(c, { x: me.x, y: me.y });
    if (!curve && (side > 0 ? v < -70 : v > 30)) curve = 0.001;
    if (curve && (curve += dt) > 0.39) (curve = 0), (side = -side);
    if (curve) c.mesh.material.map = bank[Math.min(2, Math.floor(curve / 0.13))];
    c.place(side, 1, clamp(v * -0.0006, -0.22, 0.22) * (curve ? 0.4 : 1) + Math.sin(t * 1.4) * 0.05);
    if (Math.random() < dt * 3) s.burst(me.x - 30, me.y, 1, 30, 20, -60);
  });
  return me;
}

/** Butterflies sit in the grass and rise when somebody comes near. */
export async function butterflies(s: Stage, aya: Aya, spots: number[], base: (x: number) => number) {
  // four painted kinds, one of each in a company
  const kinds = await Promise.all(["a", "b", "c", "d"].map((k) => Promise.all([1, 2, 3].map((i) => s.tex(`./assets/forest/air/butterfly-${k}-${i}.webp`)))));
  for (const [n, at] of spots.entries())
    for (const [i, pics] of kinds.entries()) {
      const size = 104 + ((i * 2 + n) % 3) * 12;
      const b = new Sprite(s, pics[0], at + ((i * 3 + n) % 4) * 74 - 110, base(at) + 52 + ((i * 29) % 40), size, size, 305);
      const home = { x: b.x, y: b.y };
      let up = 0;
      let px = b.x;
      let side = i % 2 ? -1 : 1;
      s.on((t, dt) => {
        if (Math.abs(aya.x - home.x) < 330) up = Math.min(1, up + dt * 0.8);
        const k = up * up * (3 - 2 * up);
        b.x = home.x + Math.sin(t * 1.1 + i * 2) * 130 * k + k * 90;
        b.y = home.y + k * (230 + i * 46) + Math.sin(t * 2.3 + i) * 34 * k;
        // at rest the wings breathe, in the air they beat
        const f = up ? [2, 1, 0, 1][Math.floor(t * 15 + i * 1.7) % 4] : Math.sin(t * 1.3 + i * 2) > 0.6 ? 1 : 0;
        b.mesh.material.map = pics[f];
        if (up && Math.abs(b.x - px) > dt * 25) side = b.x > px ? 1 : -1;
        px = b.x;
        b.place(side, 1, side * (0.25 + 0.3 * k + Math.sin(t * 2 + i) * 0.2 * k));
      });
    }
}

/** Flowers open when she comes: the way behind her is not the same any more. */
export async function flowers(s: Stage, aya: Aya, places: number[], base: (x: number) => number, taken: { x: number; id: string }[] = []) {
  // never the same flower twice on one screen: a place for which nothing new is left stays grass
  const KINDS: [string, number][] = [["1f33c", 150], ["1f337", 128], ["1fabb", 146], ["1f33f", 118], ["1f339", 190], ["1f33b", 205], ["1f33e", 150]];
  const pics = new Map(await Promise.all(KINDS.map(async ([id]) => [id, await s.tex(`./assets/img/${id}.webp`)] as const)));
  const used = taken.slice();
  let turn = 0;
  for (const [i, x] of places.slice().sort((a, b) => a - b).entries()) {
    const kind = KINDS.map((_, n) => KINDS[(turn + n) % KINDS.length]).find(([id]) => !used.some((u) => u.id === id && Math.abs(u.x - x) < 1900));
    if (!kind) continue;
    turn = KINDS.indexOf(kind) + 1;
    used.push({ x, id: kind[0] });
    const pic = pics.get(kind[0])!;
    const im = pic.image as { width: number; height: number };
    const h = kind[1];
    const f = new Sprite(s, pic, x, base(x) - 8, (h * im.width) / im.height, h, 194, 0.02);
    let k = 0;
    let rung = false;
    s.on((t, dt) => {
      if (aya.x > x - 110) k = Math.min(1, k + dt * 2.1);
      if (k && !rung) (rung = true), s.burst(x, base(x) + h * 0.8, 4, 110, 22), i % 2 || sfx.note(i % 7);
      // it stands bowed and small until she comes by, then it stretches up
      const grown = 0.72 + 0.28 * k + Math.sin(k * Math.PI) * 0.16;
      f.place(grown, grown, windAt(t, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.09 + Math.sin(t * 1.3 + i) * 0.02 + (1 - k) * 0.16);
    });
  }
}

/** Leaves let go of the branches one by one and lie down on the ground. */
export function leaves(s: Stage) {
  const pic = [88, 46, 62].map((h) =>
    drawn(64, 40, (g) => {
      g.fillStyle = `hsl(${h} 58% 56%)`;
      g.beginPath();
      g.moveTo(2, 20);
      g.quadraticCurveTo(30, -12, 62, 20);
      g.quadraticCurveTo(30, 50, 2, 20);
      g.fill();
    }));
  for (let i = 0; i < 12; i++) {
    const l = new Sprite(s, pic[i % 3], 0, -500, 30 + (i % 3) * 7, 20 + (i % 3) * 4, 306);
    const p = { x: 0, y: -999, t: i * 7 };
    s.on((t, dt) => {
      p.y -= (62 + (i % 4) * 14) * dt;
      p.x += (Math.sin(t * 1.5 + i) * 70 + windAt(t, 0.5) * 150) * dt;
      if (p.y < s.low + 254 - (i % 3) * 3 || Math.abs(p.x - s.cx) > s.vw * 0.8) Object.assign(p, { x: s.cx + (Math.random() - 0.5) * s.vw * 1.3, y: s.low + 1000 + Math.random() * 300 });
      Object.assign(l, { x: p.x, y: p.y });
      l.place(Math.cos(t * 2.1 + i), 1, Math.sin(t * 1.5 + i) * 0.7);
    });
  }
}
