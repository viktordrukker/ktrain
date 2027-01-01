/**
 * From pose to pose without a jump: a painting is pulled into the next one along a map of the way every part of the body goes
 * (tools/motion.py makes the maps), so there is a new picture on every frame of the screen, and not only as many as were painted.
 */
import type * as T from "three";
import index from "./demo/motion.json";

type Index = Record<string, { w: number; h: number; pairs: string[] }>;

/** Shader: two paintings, each pulled along its way to the same moment; the change from one to the other is short and in the middle. */
export const PULL = `uniform sampler2D mapA, flow; uniform float mk, turn;
  vec2 onA(vec2 u) { vec2 x = u; for (int i = 0; i < 4; i++) { vec4 f = texture2D(flow, x); x = u - mk * (turn > 0.5 ? f.zw : f.xy); } return x; }
  vec2 onB(vec2 u) { vec2 x = u; for (int i = 0; i < 4; i++) { vec4 f = texture2D(flow, x); x = u - (1.0 - mk) * (turn > 0.5 ? f.xy : f.zw); } return x; }
  vec4 blend2(vec4 a, vec4 b) { float m = smoothstep(0.3, 0.7, mk); float o = mix(a.a, b.a, m); return vec4((a.rgb * a.a * (1.0 - m) + b.rgb * b.a * m) / max(o, 0.001), o); }
`;

export class Motion {
  private ways = new Map<string, T.DataTexture>();
  static async load(THREE: typeof T, who: string): Promise<Motion | null> {
    const at = (index as Index)[who];
    if (!at) return null;
    const m = new Motion();
    try {
      const all = new Uint16Array(await (await fetch(`./assets/motion/${who}.bin`)).arrayBuffer());
      const size = at.w * at.h * 4;
      at.pairs.forEach((p, i) => {
        const t = new THREE.DataTexture(all.slice(i * size, (i + 1) * size), at.w, at.h, THREE.RGBAFormat, THREE.HalfFloatType);
        t.minFilter = t.magFilter = THREE.LinearFilter;
        t.needsUpdate = true;
        m.ways.set(p, t);
      });
    } catch {
      return null; // without the maps the poses simply change, as before
    }
    return m;
  }
  get(a: string, b: string): { flow: T.DataTexture; turn: number } | null {
    const on = this.ways.get(`${a}>${b}`);
    if (on) return { flow: on, turn: 0 };
    const back = this.ways.get(`${b}>${a}`);
    return back ? { flow: back, turn: 1 } : null;
  }
}

/** Which two paintings are on the way into each other, and how far. */
export class Poser {
  a: string;
  b: string;
  k = 1;
  private sec = 0.09;
  constructor(private motion: Motion | null, first: string, private paint: (a: string, b: string, k: number, way: { flow: T.DataTexture; turn: number } | null) => void) {
    this.a = this.b = first;
  }
  get now() {
    return this.k < 0.5 ? this.a : this.b;
  }
  private put(a: string, b: string, k: number) {
    const way = a === b ? null : (this.motion?.get(a, b) ?? null);
    Object.assign(this, { a, b, k: way ? k : 1 });
    this.paint(a, b, this.k, way);
  }
  /** the same once more, after something else was shown instead */
  again() {
    this.put(this.a, this.b, this.k);
  }
  /** a pose to come to, in so many seconds */
  show(name: string, sec = 0.09) {
    if (this.b === name) return;
    this.sec = sec;
    this.put(this.now, name, 0);
  }
  /** a round of poses: phase counts them */
  round(names: string[], phase: number) {
    const i = Math.floor(phase);
    const n = names.length;
    const [a, b] = [names[((i % n) + n) % n], names[(((i + 1) % n) + n) % n]];
    // the first step leads into the round
    if (!names.includes(this.b)) return this.show(a, 0.08);
    if (this.k < 1 && !names.includes(this.a)) return;
    this.sec = 0;
    // two paintings without a way between them change in the middle of their time, so that each is seen as long as the others
    if (a !== b && !this.motion?.get(a, b)) return phase - i < 0.5 ? this.put(a, a, 1) : this.put(b, b, 1);
    this.put(a, b, phase - i);
  }
  step(dt: number) {
    if (this.k >= 1 || !this.sec) return;
    this.put(this.a, this.b, Math.min(1, this.k + dt / this.sec));
  }
}

/** Gives a flat material two maps. */
export function soften(mat: T.MeshBasicMaterial) {
  const u = { mapA: { value: mat.map }, flow: { value: null as T.Texture | null }, mk: { value: 1 }, turn: { value: 0 } };
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\n${PULL}`)
      .replace("#include <map_fragment>", "vec4 two = mk >= 1.0 ? texture2D(map, vMapUv) : blend2(texture2D(mapA, onA(vMapUv)), texture2D(map, onB(vMapUv)));\n diffuseColor *= two;");
  };
  mat.customProgramCacheKey = () => "soft";
  mat.needsUpdate = true;
  return (a: T.Texture, b: T.Texture, k: number, way: { flow: T.DataTexture; turn: number } | null) => {
    mat.map = b;
    u.mapA.value = a;
    u.mk.value = way ? k : 1;
    if (way) (u.flow.value = way.flow), (u.turn.value = way.turn);
  };
}
