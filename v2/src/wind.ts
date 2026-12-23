/**
 * One wind for the whole picture. A gust enters on the left and travels to the right, so everything answers in its turn: sail, grass, scarf, smoke.
 * The numbers come from tools/world_physics.py; a loose thing is a damped pendulum with its own weight.
 */
import physics from "./data/physics.json";

const W = physics.world.wind;
let next = 2.5;
let from = -100;
let strong = 1;

/** How hard it blows at a place (x: 0 left … 1 right of the picture), in shares of a full gust. t in seconds. */
export function windAt(t: number, x: number): number {
  if (t > next) {
    from = next;
    strong = 0.65 + Math.random() * 0.45;
    next = t + W.every[0] + Math.random() * (W.every[1] - W.every[0]);
  }
  const s = t - from - (x * W.width) / W.gust;
  const calm = W.calm / W.gust;
  const breath = calm * (0.7 + 0.5 * Math.sin(t * 0.9 - x * 3) + 0.25 * Math.sin(t * 2.3 - x * 7));
  const g = s < 0 ? 0 : s < W.rise ? Math.sin((s / W.rise) * (Math.PI / 2)) : s < W.rise + W.hold ? 1 : Math.exp(-(s - W.rise - W.hold) / (W.fall * 0.4));
  // inside a gust the air is never even
  return breath + g * strong * (1 + 0.14 * Math.sin(t * 7.1) + 0.09 * Math.sin(t * 11.3));
}

type Kind = keyof typeof physics.loose;
/** Something loose on a moving body: it lags behind, swings and comes to rest by its own law. */
export class Loose {
  x = 0; // aside, 1 = as far as a full gust takes it
  y = 0; // up
  private vx = 0;
  private vy = 0;
  private k: (typeof physics.loose)[Kind];
  constructor(kind: Kind) {
    this.k = physics.loose[kind];
  }
  /** wind: at this place; bx, by: speed of the body in its own heights a second (right, up) */
  step(dt: number, wind: number, bx: number, by: number) {
    const { omega: w, zeta: z, catch: c } = this.k;
    const n = Math.max(1, Math.ceil(dt / 0.008));
    const h = dt / n;
    // what the cloth feels is the wind less its own way through the air
    const tx = c * wind - bx * 0.42;
    const ty = -by * 0.36;
    for (let i = 0; i < n; i++) {
      this.vx += (w * w * (tx - this.x) - 2 * z * w * this.vx) * h;
      this.vy += (w * w * 1.7 * (ty - this.y) - 2 * z * 1.6 * w * this.vy) * h;
      this.x += this.vx * h;
      this.y += this.vy * h;
    }
    this.x = Math.max(-1.7, Math.min(1.7, this.x));
    this.y = Math.max(-1.1, Math.min(1.4, this.y));
  }
}

/** A surface under the foot: a damped spring. depth in metres of the world. */
export class Ground {
  depth = 0;
  private v = 0;
  private load = 0;
  readonly s: (typeof physics.surfaces)["cloud"];
  constructor(kind: keyof typeof physics.surfaces) {
    this.s = physics.surfaces[kind] as (typeof physics.surfaces)["cloud"];
  }
  /** a foot comes down with this speed, m/s */
  touch(speed: number) {
    this.load = 1;
    this.v += speed;
  }
  leave() {
    this.load = 0;
  }
  step(dt: number) {
    const { omega: w, zeta: z, sag } = this.s;
    const n = Math.max(1, Math.ceil(dt * w * 6));
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      this.v += (w * w * ((sag / 1000) * this.load - this.depth) - 2 * z * w * this.v) * h;
      this.depth += this.v * h;
    }
  }
}
export const BODY = physics.world.height;
export const JUMPS = physics.jumps;
export const GRAVITY = physics.world.gravity;
