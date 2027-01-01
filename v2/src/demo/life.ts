/**
 * What happens on the way: friends who run after her with a weight of their own, a paper crane that knows where to go,
 * butterflies, flowers that wake up as she passes, somebody peeping out farther on.
 */
import { Aya, Sprite, Stage, clamp, drawn, has, lerp } from "./engine";
import { windAt } from "../wind";
import { sfx } from "../audio";

import { voice } from "./voices";

const F = (id: string) => `./assets/forest/${id}.webp`;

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
  private idle = 0;
  private frames = new Map<string, import("three").Texture>();
  private glad = 0;
  private spin = 0;
  /** nobody runs past the place where the way is not open yet */
  static edge = Infinity;
  sp!: Sprite;
  /** place it keeps behind the leader; null: it stays where it is */
  lag: number | null = null;
  goal: number | null = null;
  constructor(private s: Stage, private aya: Aya, x: number, readonly h: number, private ground: (x: number) => number, private heavy = 1) {
    this.x = x;
  }
  static async load(s: Stage, aya: Aya, id: string, flat: string, x: number, h: number, ground: (x: number) => number, looks: 1 | -1 = 1) {
    const p = new Pal(s, aya, x, h, ground);
    const set = ["run-1", "run-2", "run-3", "run-4", "run-5", "run-6", "crouch", "leap", "fly", "land", "sit", "blink", "joy-1", "joy-2", "joy-3", "joy-4", "joy-5", "joy-6", "hop-1", "hop-2", "hop-3", "scratch-1", "scratch-2", "wash-1", "wash-2", "meow", "pet", "flap-1", "flap-2", "flap-3", "quack", "preen", "peck", "peep", "listen"].filter((f) => has(`${id}/${f}`));
    await Promise.all(set.map(async (f) => p.frames.set(f, await s.tex(F(`${id}/${f}`)))));
    const map = p.frames.get("sit") ?? (await s.tex(`./assets/img/${flat}.webp`));
    const im = map.image as HTMLImageElement;
    p.sp = new Sprite(s, map, x, 0, (h * im.width) / im.height, h, 296, 0);
    p.looks = p.frames.size ? 1 : looks;
    s.on((t, dt) => p.step(t, dt));
    return p;
  }
  private looks: 1 | -1 = 1;
  private show(...names: string[]) {
    const m = names.map((n) => this.frames.get(n)).find(Boolean);
    if (m && this.sp.mesh.material.map !== m) this.sp.mesh.material.map = m;
  }
  private doing: { name: string; sec: number; t: number } | null = null;
  private n = 0;
  hit = (p: { x: number; y: number }) => Math.abs(p.x - this.x) < this.h * 0.62 && p.y > this.y - 20 && p.y < this.y + this.h + 24;
  /** Touched: every kind answers in its own way, and each time in another one. */
  touch(kind: "cat" | "duck" | "chick" | "hare", want?: string) {
    if (this.air) return;
    const can = { cat: ["meow", "scratch", "wash"], duck: ["quack", "flap", "preen"], chick: ["peep", "flap", "peck"], hare: ["scratch", "listen", "wash"] }[kind];
    const name = want ?? can[this.n++ % can.length];
    this.doing = { name, sec: name === "pet" ? 2.6 : 1.3, t: 0 };
    if (name === "pet") voice.purr();
    else if (kind === "cat") name === "meow" && voice.meow();
    else if (kind === "duck") voice.quack();
    else if (kind === "chick") voice.peep();
    if (name === "scratch") voice.rub();
  }
  /** The little ones are glad for everybody: each in its own way, for so many seconds. */
  party(kind: "cat" | "duck" | "chick" | "hare", sec = 2.2) {
    this.glad = sec;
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
  private step(t: number, dt: number) {
    const want = this.goal ?? (this.lag === null ? this.x : Math.min(Pal.edge, this.aya.x - this.aya.side * this.lag));
    const d = want - this.x;
    const far = Math.abs(d);
    const run = far > 26 ? clamp(far * 3.2, 120, 620) * Math.sign(d) : 0;
    this.vx = lerp(this.vx, run, Math.min(1, dt * (this.air ? 2 : 8)));
    if (Math.abs(this.vx) > 30) this.side = Math.sign(this.vx);
    this.x += this.vx * dt;
    const g = this.ground(this.x);
    if (this.air) {
      this.vy -= 1700 * dt;
      this.y += this.vy * dt;
      // it does not fall into an open place: it bounces off what is there and flies on
      if (this.y <= g - 70 && this.vy < 0) this.vy = 760;
      if (this.y <= g && this.vy < 0 && this.y > g - 70) {
        this.y = g;
        this.air = false;
        this.vs = -6.5 * this.heavy;
        this.s.burst(this.x, g + 6, 3, 90, 20);
      }
    } else {
      this.y = g;
      // a step ahead: as much push as its height needs; the cat does not hop while it sits, it goes
      const next = this.ground(this.x + Math.sign(this.vx) * 105);
      if (Math.abs(this.vx) > 60 && next > g + 50) this.jump(Math.sqrt(2 * 1700 * (next - g + 70)));
      else if (Math.abs(this.vx) > 60 && next < g - 50) this.jump(300);
      else if (!this.frames.has("run-1") && !this.frames.has("walk-1") && Math.abs(this.vx) > 60) this.jump(170 + Math.abs(this.vx) * 0.12);
      else if (this.glad > 0) {
        // the hare leaps high and turns in the air, the chick bounces quickly, the duck beats its wings, the cat springs to both sides
        this.jump({ hare: 720, chick: 400, duck: 360, cat: 540 }[this.kind]);
        this.spin = this.kind === "hare" || this.kind === "cat" ? 1 : 0;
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
    if (this.glad > 0 && this.frames.has("joy-1")) this.show(`joy-${(Math.floor(t * 9) % 6) + 1}`, `joy-${(Math.floor(t * 9) % 4) + 1}`, "joy-1");
    else if (this.air) this.show(...(this.vy > 220 ? ["leap", "hop-2"] : this.vy > -260 ? ["fly", "hop-2"] : ["land", "hop-3"]));
    else if (going) this.show(`run-${(Math.floor(this.gait * 6) % 6) + 1}`, "hop-1");
    else this.show((this.idle * 0.37) % 1 < 0.04 ? "blink" : "sit", "sit");
    Object.assign(this.sp, { x: this.x, y: this.y });
    const breath = going || this.air ? 0 : Math.sin(t * 2.6 + this.h) * 0.012;
    let sy = this.squash + breath;
    let wide = 1;
    let roll = 0;
    let turn = 1;
    if (this.glad > 0 || this.spin > 0) {
      if (this.air && this.spin > 0) turn = Math.cos(clamp((this.vy + 560) / 1120, 0, 1) * Math.PI * 2);
      else if (!this.air) this.spin = 0;
      if (this.air && !this.frames.has("joy-1")) {
        if (this.kind === "chick" || this.kind === "duck") wide = 1 + 0.17 * Math.abs(Math.sin(t * 19));
        roll = 0.16 * Math.sin(t * 9 + this.h);
      }
      if (Math.abs(turn) < 0.12) turn = 0.12 * (Math.sign(turn) || 1);
    }
    if (this.doing) {
      const a = this.doing;
      a.t += dt;
      const k = a.t / a.sec;
      if (a.name === "scratch") (roll = -0.12 + 0.035 * Math.sin(a.t * 44)), (sy *= 0.97);
      else if (a.name === "wash") (roll = 0.05 * Math.sin(a.t * 9)), (sy *= 0.96 + 0.02 * Math.sin(a.t * 18));
      else if (a.name === "flap") (wide = 1 + 0.2 * Math.abs(Math.sin(a.t * 17))), (sy *= 1.06);
      else if (a.name === "pet") (sy *= 1 + 0.07 * Math.sin(a.t * 3.4)), (roll = 0.03 * Math.sin(a.t * 3.4));
      else sy *= 1 + 0.07 * Math.sin(k * Math.PI * 4) * (1 - k); // a voice shakes the whole small body
      this.show(`${a.name}-${(Math.floor(a.t * 9) % 3) + 1}`, `${a.name}-${(Math.floor(a.t * 9) % 2) + 1}`, a.name, "sit");
      if (k >= 1) this.doing = null;
    }
    this.sp.place((2 - sy) * wide * turn * this.side * this.looks, sy, roll * this.side + clamp(this.air ? this.vy * 0.00022 * this.side : 0, -0.3, 0.3));
  }
}

/** The paper crane flies ahead with an invitation, waits where something is to be done, and comes back to look at her. */
export async function crane(s: Stage, aya: Aya) {
  const wings = await Promise.all([1, 2, 3, 4].map((i) => s.tex(`./assets/crane/0${i}.webp`)));
  const im = wings[0].image as HTMLImageElement;
  const c = new Sprite(s, wings[0], aya.x + 900, 640, (120 * im.width) / im.height, 120, 300);
  const me = { ahead: 430, high: 520, x: c.x, y: c.y };
  s.on((t, dt) => {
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
    c.place(v < -60 ? -1 : 1, 1, clamp(v * -0.0006, -0.22, 0.22) + Math.sin(t * 1.4) * 0.05);
    if (Math.random() < dt * 3) s.burst(me.x - 30, me.y, 1, 30, 20, -60);
  });
  return me;
}

/** Butterflies sit in the grass and rise when somebody comes near. */
export function butterflies(s: Stage, aya: Aya, spots: number[], base: (x: number) => number) {
  const pic = (hue: number, open: boolean) =>
    drawn(128, 96, (g) => {
      for (const d of [-1, 1]) {
        g.fillStyle = `hsl(${hue} 78% ${open ? 72 : 62}%)`;
        g.beginPath();
        g.ellipse(64 + d * (open ? 28 : 9), 36, open ? 27 : 9, 27, d * 0.5, 0, 7);
        g.ellipse(64 + d * (open ? 20 : 7), 66, open ? 17 : 6, 18, d * -0.4, 0, 7);
        g.fill();
        g.fillStyle = "#fff9";
        g.beginPath();
        g.arc(64 + d * (open ? 30 : 9), 32, open ? 8 : 3, 0, 7);
        g.fill();
      }
      g.fillStyle = "#5a4030";
      g.beginPath();
      g.ellipse(64, 50, 4, 24, 0, 0, 7);
      g.fill();
    });
  const kinds = [42, 200, 330].map((h) => [pic(h, true), pic(h, false)]);
  for (const [n, at] of spots.entries())
    for (let i = 0; i < 4; i++) {
      const [open, shut] = kinds[(n + i) % 3];
      const b = new Sprite(s, shut, at + i * 62 - 90, base(at) + 42 + ((i * 29) % 40), 62, 46, 305);
      const home = { x: b.x, y: b.y };
      let up = 0;
      s.on((t, dt) => {
        if (Math.abs(aya.x - home.x) < 330) up = Math.min(1, up + dt * 0.8);
        const k = up * up * (3 - 2 * up);
        b.x = home.x + Math.sin(t * 1.1 + i * 2) * 130 * k + k * 90;
        b.y = home.y + k * (230 + i * 46) + Math.sin(t * 2.3 + i) * 34 * k;
        b.mesh.material.map = (up ? Math.sin(t * 17 + i) : Math.sin(t * 1.4 + i)) > 0 ? open : shut;
        b.place(1, 1, Math.sin(t * 2 + i) * 0.25 * k);
      });
    }
}

/** Flowers open when she comes: the way behind her is not the same any more. */
export async function flowers(s: Stage, aya: Aya, places: number[], base: (x: number) => number) {
  const art = has("flower-3") ? await Promise.all([1, 2, 3].map((i) => s.tex(F(`flower-${i}`)))) : null;
  const made = (hue: number, k: number) =>
    drawn(160, 220, (g) => {
      g.strokeStyle = "#5f8f4e";
      g.lineWidth = 8;
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(80, 218);
      g.quadraticCurveTo(70, 150, 80, 78);
      g.stroke();
      const n = 6;
      for (let i = 0; i < n; i++) {
        g.save();
        g.translate(80, 74);
        g.rotate(lerp((i - 2.5) * 0.13, (i / n) * Math.PI * 2, k));
        g.fillStyle = `hsl(${hue} 76% ${74 + (i % 2) * 6}%)`;
        g.beginPath();
        g.ellipse(0, -30 * (0.7 + k * 0.3), 15 + k * 5, 30, 0, 0, 7);
        g.fill();
        g.restore();
      }
      if (k > 0.5) (g.fillStyle = "#ffd76b"), g.beginPath(), g.arc(80, 74, 17, 0, 7), g.fill();
    });
  const sets = art ? [art] : [338, 268, 40, 205].map((h) => [0, 0.5, 1].map((k) => made(h, k)));
  for (const [i, x] of places.entries()) {
    const set = sets[i % sets.length];
    const im = set[0].image as { width: number; height: number };
    const h = 92 + ((i * 41) % 62);
    const f = new Sprite(s, set[0], x, base(x) - 6, (h * im.width) / im.height, h, i % 4 ? 194 : 322, 0);
    let k = 0;
    let rung = false;
    s.on((t, dt) => {
      if (aya.x > x - 110) k = Math.min(1, k + dt * 2.1);
      if (k && !rung) (rung = true), s.burst(x, base(x) + h * 0.8, 4, 110, 22), i % 2 || sfx.note(i % 7);
      f.mesh.material.map = set[k < 0.3 ? 0 : k < 0.65 ? 1 : 2];
      const pop = 1 + Math.sin(Math.min(1, k) * Math.PI) * 0.22;
      f.place(pop, pop, windAt(t, clamp((x - s.cx) / s.vw + 0.5, 0, 1)) * -0.09 + Math.sin(t * 1.3 + i) * 0.02);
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
