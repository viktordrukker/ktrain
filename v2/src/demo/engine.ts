/**
 * A small painted platformer engine on three.js. World units: a screen is 1000 high, y grows upwards, 0 is the line her feet stand on.
 * The picture is made of layers that slide against each other; light is added on top of it, darkness is taken away by lights.
 */
import * as THREE from "three";
import { Figure } from "../figure";
import { windAt } from "../wind";
import { sfx } from "../audio";
import art from "./art.json";

export const has = (id: string) => (art as string[]).includes(id);
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export const ease = (k: number) => (k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2);
const VERT = "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }";

/** A picture drawn by code: letters, glows, and stand-ins for what is not painted yet. */
export function drawn(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) {
  const c = document.createElement("canvas");
  [c.width, c.height] = [w, h];
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
export const letter = (s: string, color = "#fffaf0", edge = "#4a2b57") =>
  drawn(256, 256, (g) => {
    g.font = "700 190px Andika";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.lineJoin = "round";
    g.lineWidth = 22;
    g.strokeStyle = edge;
    g.strokeText(s, 128, 138);
    g.fillStyle = color;
    g.fillText(s, 128, 138);
  });
const GLOW = drawn(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  for (const [k, a] of [[0, 1], [0.15, 0.62], [0.4, 0.2], [0.7, 0.05], [1, 0]]) r.addColorStop(k, `rgba(255,255,255,${a})`);
  g.fillStyle = r;
  g.fillRect(0, 0, 256, 256);
});

export class Sprite {
  readonly mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>;
  constructor(readonly s: Stage, map: THREE.Texture, public x: number, public y: number, public w: number, public h: number, order: number, readonly foot = 0.5, add = false) {
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5 - foot, 0), new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending }));
    this.mesh.renderOrder = order;
    this.place();
    s.scene.add(this.mesh);
  }
  place(sx = 1, sy = 1, rot = 0) {
    this.mesh.position.set(this.x, this.y, 0);
    this.mesh.scale.set(this.w * sx, this.h * sy, 1);
    this.mesh.rotation.z = rot;
  }
  /** its foot goes into the grass blade by blade, not in a straight line; from, to: shares of the height */
  rooted(from: number, to: number) {
    const m = this.mesh.material;
    m.onBeforeCompile = (s) => void (s.fragmentShader = s.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
      float blade = 0.5 + 0.25 * sin(vMapUv.x * 131.0) + 0.25 * sin(vMapUv.x * 57.0 + 1.7);
      diffuseColor.a *= smoothstep(${from.toFixed(3)}, ${to.toFixed(3)}, vMapUv.y + blade * ${((to - from) * 0.6).toFixed(3)} - ${((to - from) * 0.3).toFixed(3)});`));
    m.customProgramCacheKey = () => `rooted ${from} ${to}`;
    return this;
  }
  /** It hangs on lianas that go on upwards past the edge of their painting: tall: how many heights of the painting there are, rope: the share of it from the top where there is nothing but them. */
  hung(tall: number, rope: number) {
    const m = this.mesh.material;
    m.onBeforeCompile = (s) => void (s.fragmentShader = s.fragmentShader.replace("#include <map_fragment>", `vec2 q = vec2(vMapUv.x, vMapUv.y * ${tall.toFixed(4)});
      if (q.y > 0.998) q.y = 0.998 - abs(mod(q.y - 0.998 + ${rope.toFixed(4)}, ${(rope * 2).toFixed(4)}) - ${rope.toFixed(4)});
      diffuseColor *= textureGrad(map, q, dFdx(vMapUv) * vec2(1.0, ${tall.toFixed(4)}), dFdy(vMapUv) * vec2(1.0, ${tall.toFixed(4)}));`));
    m.customProgramCacheKey = () => `hung ${tall} ${rope}`;
    return this;
  }
  /**
   * A bud that opens: closed, half open and open are three paintings of one plant. The petals part from the calyx (cx, cy: shares from the left and from below),
   * the stem and its leaves stay where they are. Returns the hand that opens it, 0…1.
   */
  opens(half: THREE.Texture, open: THREE.Texture, cx: number, cy: number) {
    const u = { half0: { value: half }, full: { value: open }, petals: { value: 0 } };
    const m = this.mesh.material;
    const c = `vec2(${cx.toFixed(4)}, ${cy.toFixed(4)})`;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.fragmentShader = s.fragmentShader
        .replace("void main() {", `uniform sampler2D half0, full; uniform float petals;
          vec4 petal(sampler2D p, float wide) {
            vec2 q = vMapUv - ${c};
            q.x /= mix(1.0, wide, smoothstep(-0.01, 0.07, q.y));
            q.y /= q.y > 0.0 ? mix(1.0, 1.0 / wide, 0.3) : 1.0;
            vec4 t = texture2D(p, q + ${c});
            return vec4(t.rgb * t.a, t.a);
          }
          void main() {`)
        .replace("#include <map_fragment>", `float a1 = clamp(petals * 2.0, 0.0, 1.0), a2 = clamp(petals * 2.0 - 1.0, 0.0, 1.0);
          vec4 bud = petals < 0.5
            ? mix(petal(map, 1.0 + 0.5 * a1), petal(half0, 0.66 + 0.34 * a1), smoothstep(0.3, 0.7, a1))
            : mix(petal(half0, 1.0 + 0.35 * a2), petal(full, 0.74 + 0.26 * a2), smoothstep(0.3, 0.7, a2));
          diffuseColor *= vec4(bud.rgb / max(bud.a, 0.001), bud.a);`);
    };
    m.customProgramCacheKey = () => `opens ${c}`;
    return (k: number) => void (u.petals.value = k);
  }
  get alpha() {
    return this.mesh.material.opacity;
  }
  set alpha(a: number) {
    this.mesh.material.opacity = a;
    this.mesh.visible = a > 0.003;
  }
}

interface Spark { x: number; y: number; vx: number; vy: number; t: number; life: number; size: number; lift: number }

export class Stage {
  readonly scene = new THREE.Scene();
  readonly cam = new THREE.OrthographicCamera(0, 1, 1, 0, -10, 10);
  readonly gl = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  /** the middle of the view, its width and height, the lower edge */
  cx = 0;
  vw = 1600;
  vh = 1000;
  low = -250;
  lowAim = -250;
  aim = 0;
  zoom = 1;
  zoomAim = 1;
  t = 0;
  /** light of the hour: the same wood is seen in the morning, in the shade, in the evening; it changes continuously with the way */
  mood: [number, number, number] = [1, 1, 1];
  private speed = { x: 0, y: 0 };
  private wash!: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>;
  dark = 0;
  dusk = 0;
  lights: { x: number; y: number; r: number }[] = [];
  private every: ((t: number, dt: number) => boolean | void)[] = [];
  private layers: { mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>; f: number; span: number; shift?: number; fixed: boolean; show: () => number }[] = [];
  private night: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>;
  private sparks: Spark[] = [];
  private cloud: THREE.Points<THREE.BufferGeometry, THREE.ShaderMaterial>;
  private last = 0;
  private cache = new Map<string, Promise<THREE.Texture>>();
  slow = 0;
  private ratio = Math.min(2, devicePixelRatio);

  constructor() {
    document.body.append(this.gl.domElement);
    this.gl.outputColorSpace = THREE.SRGBColorSpace;
    // darkness with holes where the lights are, and the colour of the evening
    this.night = this.sheet(500, `uniform float dark, dusk, W, H, X, Y; uniform vec3 lamp[8]; varying vec2 v;
      void main() {
        vec2 p = vec2(X + v.x * W, Y + v.y * H);
        float lit = 0.0;
        for (int i = 0; i < 8; i++) { float d = distance(p, lamp[i].xy) / max(lamp[i].z, 1.0); lit += lamp[i].z > 1.0 ? exp(-d * d * 1.9) : 0.0; }
        lit = min(1.0, lit);
        vec2 e = v - 0.5;
        float edge = smoothstep(0.42, 0.98, length(e * vec2(1.0, 0.92)) * 1.25);
        float a = max(dark * (1.0 - lit) * 0.93, max(dusk * 0.6 * (1.0 - lit * 0.85), edge * 0.34));
        vec3 c = vec3(0.17, 0.15, 0.36);
        gl_FragColor = vec4(c, a);
      }`, { dark: { value: 0 }, dusk: { value: 0 }, W: { value: 1 }, H: { value: 1 }, X: { value: 0 }, Y: { value: 0 }, lamp: { value: Array.from({ length: 8 }, () => new THREE.Vector3()) } });
    this.wash = this.sheet(450, "uniform vec3 mood; varying vec2 v; void main() { gl_FragColor = vec4(mix(vec3(1.0), mood, 0.55), 1.0); }", { mood: { value: new THREE.Vector3(1, 1, 1) } });
    Object.assign(this.wash.material, { blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor });
    const N = 260;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    geo.setAttribute("a", new THREE.BufferAttribute(new Float32Array(N * 2), 2));
    this.cloud = new THREE.Points(geo, new THREE.ShaderMaterial({
      transparent: true, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 1 }, map: { value: GLOW } },
      vertexShader: "attribute vec2 a; uniform float k; varying float o; void main() { o = a.y; gl_PointSize = a.x * k; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: "uniform sampler2D map; varying float o; void main() { float g = texture2D(map, gl_PointCoord).a; gl_FragColor = vec4(vec3(1.0, 0.84, 0.46) * g * o, 1.0); }",
    }));
    this.cloud.frustumCulled = false;
    this.cloud.renderOrder = 520;
    this.scene.add(this.cloud);
    addEventListener("resize", () => this.fit());
    this.fit();
  }
  fit() {
    const [w, h] = [innerWidth, innerHeight];
    this.gl.setPixelRatio(this.ratio);
    this.gl.setSize(w, h, false);
    // every task is 1560 wide: a tall screen simply sees more sky
    this.vh = Math.max(1000, 1560 / (w / h));
    this.vw = (this.vh * w) / h;
  }
  tex(src: string, wrap?: "repeat" | "mirror"): Promise<THREE.Texture> {
    let p = this.cache.get(src);
    if (!p) this.cache.set(src, (p = new THREE.TextureLoader().loadAsync(src).then((t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter;
      t.anisotropy = 4;
      if (wrap) t.wrapS = wrap === "repeat" ? THREE.RepeatWrapping : THREE.MirroredRepeatWrapping;
      return t;
    })));
    return p;
  }
  /** A sheet as large as the view. */
  private sheet(order: number, frag: string, uniforms: Record<string, THREE.IUniform>, add = false) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0.5, 0), new THREE.ShaderMaterial({ transparent: true, depthTest: false, uniforms, vertexShader: VERT, fragmentShader: frag, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending }));
    m.renderOrder = order;
    m.frustumCulled = false;
    this.scene.add(m);
    return m;
  }
  /** A painted layer. f: how much of the camera's way it goes along (0 far away, 1 with the ground). crop: lower part of the picture that is used. */
  async layer(src: string, order: number, f: number, o: { wrap?: "repeat" | "mirror"; mist?: number; tint?: [number, number, number]; sway?: number; show?: () => number; shift?: number; size?: number } = {}) {
    const map = await this.tex(src, o.wrap ?? "repeat");
    const im = map.image as HTMLImageElement;
    const mesh = this.sheet(order, `uniform sampler2D map; uniform float off, wide, time, blow, mist, sway, alpha, tall; uniform vec3 tint, mood; varying vec2 v;
      void main() {
        float b = sway * v.y * v.y * (blow * 0.0035 + sin(time * 0.7 + v.x * 9.0) * 0.0008);
        vec4 c = texture2D(map, vec2(off + v.x * wide + b, v.y * 0.985 * tall));
        // the air between the layers: cool and light, thicker near the ground
        c.rgb = mix(c.rgb * tint, vec3(0.72, 0.86, 0.80), mist * (0.35 + 0.65 * (1.0 - v.y)));
        gl_FragColor = vec4(c.rgb * mood, c.a * alpha * step(v.y * tall, 1.0));
        #include <colorspace_fragment>
      }`, { map: { value: map }, tall: { value: 1 / (o.size ?? 1) }, off: { value: 0 }, wide: { value: 1 }, time: { value: 0 }, blow: { value: 0 }, mist: { value: o.mist ?? 0 }, sway: { value: o.sway ?? 0 }, alpha: { value: 1 }, tint: { value: new THREE.Vector3(...(o.tint ?? [1, 1, 1])) }, mood: { value: new THREE.Vector3(1, 1, 1) } });
    this.layers.push({ mesh, f, span: (im.width / im.height) * (o.size ?? 1), shift: o.shift ?? 0, fixed: f === 0, show: o.show ?? (() => 1) });
  }
  /** Long soft beams through the crowns. */
  rays(order: number, show: () => number) {
    const m = this.sheet(order, `uniform float time, off, alpha; varying vec2 v;
      float n(float x) { return 0.5 + 0.5 * sin(x) * sin(x * 2.3 + 1.7) ; }
      void main() {
        float x = v.x * 1.6 + v.y * 0.62 + off;
        float a = pow(n(x * 7.0 + time * 0.05), 3.0) * 0.6 + pow(n(x * 17.0 - time * 0.07), 4.0) * 0.4;
        a *= smoothstep(0.0, 0.75, v.y) * alpha;
        gl_FragColor = vec4(vec3(1.0, 0.93, 0.68) * a * 0.2, 1.0);
      }`, { time: { value: 0 }, off: { value: 0 }, alpha: { value: 1 } }, true);
    this.layers.push({ mesh: m, f: 0.35, span: 0, fixed: false, show });
  }
  /** The inside of a high bank, from its roots down into the dark. Every second length is turned round; the sides are torn, as earth is. */
  async earth(a: number, b: number, top: number, deep: number, order: number) {
    const map = await this.tex("./assets/forest/bank-deep.webp", "mirror");
    map.wrapT = THREE.ClampToEdgeWrapping;
    const m = this.sheet(order, `uniform sampler2D map; uniform float W, H, X; varying vec2 v;
      void main() {
        float x = v.x * W, d = (1.0 - v.y) * H;
        float l = 14.0 + 9.0 * sin(d * 0.045) + 6.0 * sin(d * 0.16), r = 14.0 + 9.0 * sin(d * 0.039 + 2.0) + 6.0 * sin(d * 0.19);
        float side = min(x - l, W - x - r);
        vec4 c = texture2D(map, vec2((x + X) / 1536.0, 1.0 - min(d, 612.0) / 618.0));
        // the same cool earth as under the turf, darker with the depth
        float grey = dot(c.rgb, vec3(0.3, 0.59, 0.11));
        c.rgb = mix(vec3(grey), c.rgb, 0.5) * mix(vec3(0.74, 0.66, 0.70), vec3(0.95, 0.88, 0.90), smoothstep(120.0, 420.0, d));
        // the torn side is darker, as the edge of a drawing
        c.rgb *= 0.55 + 0.45 * smoothstep(3.0, 26.0, side);
        c.a *= smoothstep(-1.5, 1.5, side);
        gl_FragColor = vec4(c.rgb, c.a);
        #include <colorspace_fragment>
      }`, { map: { value: map }, W: { value: b - a }, H: { value: deep }, X: { value: 60000 + a * 1.37 } });
    m.position.set(a, top - deep, 0);
    m.scale.set(b - a, deep, 1);
    m.frustumCulled = true;
  }
  /** A stream, its edge is never still. Painted water: two lengths of the same painting go over each other against the stream, so the strokes flow and the glints come and go. */
  async water(a: number, b: number, top: number, deep: number, order: number, alpha: number) {
    const [skin, body] = await Promise.all(["water-top", "water-deep"].map((n) => this.tex(`./assets/forest/${n}.webp`, "repeat")));
    body.wrapT = THREE.RepeatWrapping;
    body.needsUpdate = true;
    const m = this.sheet(order, `uniform sampler2D skin, body; uniform float time, W, H, X, alpha; varying vec2 v;
      // the surface lies in row 17 of the upper picture, 203 rows lower the other one goes on
      vec3 paint(float x, float d) {
        vec3 s = texture2D(skin, vec2(x / 2048.0, 1.0 - (17.0 + min(d, 202.0)) / 220.0)).rgb;
        vec3 u = texture2D(body, vec2(x / 1024.0, 1.0 - (d - 203.0) / 1024.0)).rgb;
        return mix(s, u, smoothstep(160.0, 200.0, d));
      }
      void main() {
        vec2 p = vec2(v.x * W, (1.0 - v.y) * H);
        float x = p.x + X;
        float d = p.y - 9.0 - 4.5 * sin(x * 0.014 + time * 1.3) - 2.5 * sin(x * 0.037 - time * 1.9);
        float w = sin(d * 0.05 - time * 1.1 + x * 0.006) * 7.0;
        float q = max(0.0, d + sin(x * 0.011 + time * 0.9) * 3.0 * smoothstep(8.0, 60.0, d));
        float k = 0.5 + 0.5 * sin(x * 0.006 + d * 0.021 + time * 0.8);
        vec3 c = mix(paint(x + time * 16.0 + w, q), paint(x + 730.0 - time * 9.0 - w, q), k);
        c *= mix(vec3(1.0), vec3(0.62, 0.74, 0.80), smoothstep(30.0, 420.0, d));
        float side = smoothstep(0.0, 50.0, p.x) * smoothstep(0.0, 50.0, W - p.x);
        gl_FragColor = vec4(c, alpha * smoothstep(-1.5, 1.0, d) * side);
        #include <colorspace_fragment>
      }`, { skin: { value: skin }, body: { value: body }, time: { value: 0 }, W: { value: b - a }, H: { value: deep }, X: { value: a + 60000 }, alpha: { value: alpha } });
    m.position.set(a, top - deep, 0);
    m.scale.set(b - a, deep, 1);
    this.on((t) => void (m.material.uniforms.time.value = t));
  }
  /** Everything goes to the graphics card before the curtain opens: nothing may appear or stutter on the way. */
  async prime(more: Iterable<THREE.Texture> = []) {
    const all = new Set<THREE.Texture>(more);
    for (const p of this.cache.values()) all.add(await p);
    const shown: THREE.Object3D[] = [];
    this.scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as (THREE.MeshBasicMaterial & THREE.ShaderMaterial) | undefined;
      if (!m) return;
      if (m.map) all.add(m.map);
      for (const u of Object.values(m.uniforms ?? {})) if ((u.value as THREE.Texture)?.isTexture) all.add(u.value);
      if (!o.visible) (o.visible = true), shown.push(o);
    });
    for (const t of all) this.gl.initTexture(t);
    this.gl.compile(this.scene, this.cam);
    shown.forEach((o) => (o.visible = false));
  }
  /** A painted rope laid along points; the answer lets it grow from its beginning to its end. */
  async rope(way: { x: number; y: number }[], thick: number, order: number) {
    const map = await this.tex("./assets/forest/rope-1.webp", "repeat");
    const im = map.image as HTMLImageElement;
    const turn = (thick * im.width) / im.height;
    const at: number[] = [];
    const uv: number[] = [];
    const ix: number[] = [];
    let gone = 0;
    way.forEach((p, i) => {
      const [a, b] = [way[Math.max(0, i - 1)], way[Math.min(way.length - 1, i + 1)]];
      const l = Math.hypot(b.x - a.x, b.y - a.y) || 1;
      const [nx, ny] = [(-(b.y - a.y) / l) * thick * 0.5, ((b.x - a.x) / l) * thick * 0.5];
      if (i) gone += Math.hypot(p.x - way[i - 1].x, p.y - way[i - 1].y);
      at.push(p.x + nx, p.y + ny, 0, p.x - nx, p.y - ny, 0);
      uv.push(gone / turn, 1, gone / turn, 0);
      if (i) ix.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1);
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(at, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(ix);
    g.setDrawRange(0, 0);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false, side: THREE.DoubleSide }));
    m.renderOrder = order;
    m.frustumCulled = false;
    this.scene.add(m);
    return (k: number) => g.setDrawRange(0, Math.ceil((way.length - 1) * k) * 6);
  }
  light(x: number, y: number, size: number, order: number, color = 0xffc95a) {
    const s = new Sprite(this, GLOW, x, y, size, size, order, 0.5, true);
    s.mesh.material.color.set(color);
    return s;
  }
  burst(x: number, y: number, n = 14, speed = 260, size = 34, lift = -260) {
    for (let i = 0; i < n && this.sparks.length < 190; i++) {
      const a = Math.random() * Math.PI * 2;
      const v = speed * (0.3 + Math.random() * 0.7);
      this.sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v + 90, t: 0, life: 0.5 + Math.random() * 0.5, size: size * (0.4 + Math.random() * 0.8), lift });
    }
  }
  /** Called at every picture until it returns true. */
  on(f: (t: number, dt: number) => boolean | void) {
    this.every.push(f);
    return () => void (this.every = this.every.filter((x) => x !== f));
  }
  /** k goes 0…1 in so many seconds. */
  tween(sec: number, f: (k: number) => void) {
    return new Promise<void>((done) => {
      let t = 0;
      this.on((_, dt) => {
        t += dt;
        f(Math.min(1, t / sec));
        if (t < sec) return;
        done();
        return true;
      });
    });
  }
  wait = (sec: number) => this.tween(sec, () => {});
  toWorld(e: { clientX: number; clientY: number }) {
    const [w, h] = [this.vw / this.zoom, this.vh / this.zoom];
    return { x: this.cx - w / 2 + (e.clientX / innerWidth) * w, y: this.low + (1 - e.clientY / innerHeight) * h };
  }
  start() {
    const frame = (ms: number) => {
      requestAnimationFrame(frame);
      if (document.hidden) return void (this.last = ms);
      const real = this.last ? (ms - this.last) / 1000 : 0.016;
      this.last = ms;
      const dt = clamp(real, 0.001, 0.05);
      this.t += dt;
      // a device that cannot keep up gets fewer pixels, never fewer answers
      this.slow = this.slow * 0.97 + real * 0.03;
      if (this.slow > 0.03 && this.ratio > 1 && this.t > 4) {
        this.ratio = Math.max(1, this.ratio - 0.5);
        this.slow = 0.016;
        this.fit();
      }
      // a heavy camera on a spring: it starts and stops softly and never jerks
      const [wx, wy] = [3.6, 3];
      this.speed.x += (wx * wx * (this.aim - this.cx) - 2 * wx * this.speed.x) * dt;
      this.speed.y += (wy * wy * (this.lowAim - this.low) - 2 * wy * this.speed.y) * dt;
      this.cx += this.speed.x * dt;
      this.low += this.speed.y * dt;
      this.zoom = lerp(this.zoom, this.zoomAim, 1 - Math.exp(-dt * 1.6));
      for (const f of this.every.slice()) if (f(this.t, dt)) this.every = this.every.filter((x) => x !== f);
      this.draw(dt);
    };
    requestAnimationFrame(frame);
  }
  private draw(dt: number) {
    const [w, h] = [this.vw / this.zoom, this.vh / this.zoom];
    const x0 = this.cx - w / 2;
    Object.assign(this.cam, { left: x0, right: x0 + w, bottom: this.low, top: this.low + h });
    this.cam.updateProjectionMatrix();
    for (const l of this.layers) {
      const a = l.show();
      l.mesh.visible = a > 0.004;
      l.mesh.position.set(x0, this.low, 0);
      l.mesh.scale.set(w, h, 1);
      const u = l.mesh.material.uniforms;
      u.alpha.value = l.span ? a : a * clamp((this.mood[0] + this.mood[1]) * 1.4 - 1.8, 0, 1);
      u.mood?.value.set(...this.mood);
      u.time.value = this.t;
      if (l.span) {
        u.wide.value = w / h / l.span;
        u.off.value = (x0 * l.f) / (h * l.span) + (l.shift ?? 0);
        u.blow.value = windAt(this.t, 0.5);
      } else u.off.value = (x0 * l.f) / h;
    }
    this.wash.position.set(x0, this.low, 0);
    this.wash.scale.set(w, h, 1);
    this.wash.material.uniforms.mood.value.set(...this.mood);
    const n = this.night.material.uniforms;
    this.night.position.set(x0, this.low, 0);
    this.night.scale.set(w, h, 1);
    Object.assign(n.dark, { value: this.dark });
    n.dusk.value = this.dusk;
    [n.W.value, n.H.value, n.X.value, n.Y.value] = [w, h, x0, this.low];
    (n.lamp.value as THREE.Vector3[]).forEach((p, i) => (this.lights[i] ? p.set(this.lights[i].x, this.lights[i].y, this.lights[i].r) : p.set(0, 0, 0)));
    // pollen always hangs in the air; sparks live shortly
    const pos = this.cloud.geometry.attributes.position as THREE.BufferAttribute;
    const at = this.cloud.geometry.attributes.a as THREE.BufferAttribute;
    this.cloud.material.uniforms.k.value = (innerHeight * this.ratio) / h;
    let i = 0;
    for (; i < 60; i++) {
      const s = i * 77.7;
      const px = x0 + ((((s * 13 + this.t * (8 + (i % 7) * 5) - x0 * (0.7 + (i % 5) * 0.12)) % w) + w) % w);
      pos.setXYZ(i, px, this.low + ((s * 7) % h) + Math.sin(this.t * 0.5 + i) * 22, 0);
      at.setXY(i, 12 + (i % 6) * 5, 0.22 + 0.2 * Math.sin(this.t * 1.3 + i * 2));
    }
    this.sparks = this.sparks.filter((p) => (p.t += dt) < p.life);
    for (const p of this.sparks) {
      p.vx *= 1 - 2.2 * dt;
      p.vy += p.lift * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      pos.setXYZ(i, p.x, p.y, 0);
      at.setXY(i++, p.size, 1 - p.t / p.life);
    }
    for (; i < 260; i++) at.setXY(i, 0, 0);
    pos.needsUpdate = at.needsUpdate = true;
    this.gl.render(this.scene, this.cam);
  }
}

// ------------------------------------------------------------------ Aya
const HOP = ["stand", "blink", "look", "crouch", "push", "rise", "top", "fall", "land", "both", "up", "joy"] as const;
type Pose = (typeof HOP)[number];
const hop = (p: Pose) => `./assets/hop/sky/${String(HOP.indexOf(p) + 1).padStart(2, "0")}.webp`;
const TALL = 285;
const G = 1500;

/** slow careful steps, for a log over the water */
const UP = [1, 2, 3, 4, 5, 6, 7, 8].map((i) => `./assets/climb/sky/beam-${i}.webp`);
/** the run: she lands, sinks, pushes off from her toes and flies, twice; the flight is in the paintings. One painting is 30 units of the way, so the foot stays where it stands */
const GO = [1, 2, 3, 4, 5, 6, 7, 8].map((i) => `./assets/climb/sky/go-${i}.webp`);
const STRIDE = 242;
/** she looks back, steps round and stands the other way; at full speed she brakes first */
const TURN = [1, 2, 3, 4].map((i) => `./assets/climb/sky/turn-${i}.webp`);
const [SKID, STOP, START] = ["skid", "stop", "start"].map((n) => `./assets/climb/sky/${n}.webp`);
const AWAY = [1, 2, 3].map((i) => `./assets/climb/sky/away-${i}.webp`);
const OVER = [1, 2, 3, 4].map((i) => `./assets/climb/sky/over-${i}.webp`);
const FRAME = 0.062;
/** what she does with her hands: painted poses and how long each is seen */
const ACT = (n: string) => `./assets/climb/sky/act-${n}.webp`;
const DO: Record<string, [string, number][]> = {
  give: [["give", 0.95]],
  wave: [["wave-1", 0.24], ["wave-2", 0.2], ["wave-1", 0.2], ["wave-2", 0.2], ["wave-1", 0.2], ["wave-2", 0.3]],
  pet: [["kneel", 0.4], ["pet-1", 0.36], ["pet-2", 0.3], ["pet-1", 0.3], ["pet-2", 0.3], ["pet-1", 0.3], ["pet-2", 0.3], ["kneel", 0.35]],
  knock: [["knock-1", 0.13], ["knock-2", 0.13], ["knock-1", 0.12], ["knock-2", 0.16]],
};
const HOLD = ["grab-1", "hang-1", "hang-2"].map((n) => `./assets/climb/sky/${n}.webp`);
const [REACH, SWING, HANG] = HOLD;
/** seen from behind: hand over hand, one round is two holds; the hands stay where they are and the body goes up past them */
const CLIMB = [1, 2, 3, 4, 5, 6, 7, 8].map((i) => `./assets/climb/sky/climb-${i}.webp`);
const HOLDS = 94;
/** from her soles to the higher hand, when she climbs */
const REACHES = 283;
/** from the soles to the hands over her head, in heights of her */
const ARM = 1.14;
export class Aya {
  x = 0;
  y = 0;
  /** where she is going; the painting follows it by turning round */
  side = 1;
  private facing = 1;
  private spin: { t: number; all: string[] } | null = null;
  private brake: string | null = null;
  private off = 0;
  private squash = 1;
  private lean = 0;
  private busy = false;
  private was = { x: 0, y: 0 };
  /** the place her hands hold: then the whole body hangs from it, and not one pixel of the grip slides */
  private grip: { x: number; y: number } | null = null;
  /** she is on a ladder with her back to us */
  private back = false;
  private rung = 0;
  private shade: Sprite;
  /** height of the ground under a place */
  ground: (x: number) => number = () => 0;
  /** she rides on something that moves */
  ride: (() => { x: number; y: number }) | null = null;
  private constructor(readonly s: Stage, private fig: Figure) {
    fig.mesh.renderOrder = 300;
    s.scene.add(fig.mesh);
    this.shade = new Sprite(s, GLOW, 0, 0, 190, 40, 299);
    this.shade.mesh.material.color.set(0x10241a);
    s.on((t, dt) => this.step(t, dt));
  }
  /** more: poses that only some of the ways need */
  static async load(s: Stage, more: string[] = []) {
    const fig = await Figure.load(THREE, [...HOP.map(hop), ...UP, ...GO, ...HOLD, ...CLIMB, ...TURN, ...AWAY, ...OVER, SKID, STOP, START, ...["give", "wave-1", "wave-2", "kneel", "pet-1", "pet-2", ...more].map(ACT)]);
    await fig.flow(THREE, "aya");
    return new Aya(s, fig);
  }
  private step(t: number, dt: number) {
    if (this.ride && !this.busy) Object.assign(this, this.ride());
    if (!this.busy) {
      this.squash = 1 + Math.sin(t * 1.9) * 0.008;
      this.lean = Math.sin(t * 0.62) * Math.sin(t * 0.23 + 1) * 0.012;
      this.fig.blink(t);
    }
    if (this.side !== this.facing && !this.spin) {
      const g = this.ride ? this.y : this.ground(this.x);
      if (this.back || this.grip || !this.shown || Math.abs(this.y - g) > 12) this.facing = this.side;
      else this.spin = { t: 0, all: this.brake === SKID ? TURN.slice(1, 3) : TURN };
    }
    if (this.spin) {
      const i = Math.floor((this.spin.t += dt) / FRAME);
      if (i < this.spin.all.length) this.fig.over = this.spin.all[i];
      else {
        this.spin = null;
        this.facing = this.side;
        this.off = this.going ? 0.1 : 0;
      }
    }
    if (!this.spin) this.fig.over = (this.off -= dt) > 0 ? START : this.brake;
    const h = TALL;
    this.fig.step(t, dt, clamp((this.x - this.s.cx) / this.s.vw + 0.5, 0, 1), (this.x - this.was.x) / dt / h, (this.y - this.was.y) / dt / h, this.facing);
    this.was = { x: this.x, y: this.y };
    const give = 1 + (this.squash - 1) * 0.4;
    const full = (h / this.fig.fit.tall) * give;
    const wide = (h / this.fig.fit.tall) * this.fig.ratio * (2 - give) ** 0.8;
    const m = this.fig.mesh;
    m.position.set(this.x + this.facing * (0.5 - this.fig.fit.x) * wide, this.y - this.fig.fit.ground * full, 0);
    m.scale.set(wide * this.facing, full, 1);
    m.rotation.z = this.lean;
    const hands = this.fig.fit.hands;
    if (this.grip && hands) {
      const [hx, hy] = [(hands[0] - 0.5) * wide * this.facing, hands[1] * full];
      const [c, n] = [Math.cos(this.lean), Math.sin(this.lean)];
      m.position.set(this.grip.x - (hx * c - hy * n), this.grip.y - (hx * n + hy * c), 0);
      const fy = (hands[1] - this.fig.fit.ground) * full;
      [this.x, this.y] = [this.grip.x + fy * n, this.grip.y - fy * c];
    }
    const g = this.ride ? this.y : this.ground(this.x);
    const high = clamp((this.y - g) / 320, 0, 1);
    Object.assign(this.shade, { x: this.x, y: g + 4, w: 190 * (1 - high * 0.5) });
    this.shade.alpha = g < -200 ? 0 : 0.5 * (1 - high);
    if (!this.shown) this.shade.alpha = 0;
    this.shade.place();
  }
  /** The picture follows the ground she has covered, so her soles do not slide. */
  runTo(x: number, speed = 430, beam?: { y: () => number; sway: number; go?: () => boolean }) {
    this.halt();
    const from = this.x;
    const way = Math.abs(x - from);
    if (way < 4) return Promise.resolve();
    this.side = x > from ? 1 : -1;
    this.ride = null;
    this.busy = true;
    const stride = beam ? 118 : STRIDE;
    // she starts with the push
    const first = beam ? 0 : 2;
    let went = 0;
    let v = 90;
    let last = -1;
    if (!beam && this.side === this.facing) this.off = 0.1;
    return new Promise<void>((done) => {
      this.s.on((_, dt) => {
        if (this.spin || this.side !== this.facing) return;
        const left = way - went;
        this.brake = !beam && left < 42 ? STOP : null;
        if (beam?.go && !beam.go()) {
          // led no more: she stops where she is and keeps her balance
          if (last >= 0) this.fig.show(hop("stand"));
          last = -1;
          v = 0;
          this.y = beam.y();
          this.lean = beam.sway * 0.5 * Math.sin(this.s.t * 2.2);
          return;
        }
        v += (Math.min(speed, 110 + left * 2.4) - v) * Math.min(1, dt * 7);
        went = Math.min(way, went + v * dt);
        this.x = from + this.side * went;
        // on a narrow thing she goes slowly and sways
        const y = beam ? beam.y() : this.ground(this.x);
        const phase = ((went / stride) * 8 + first) % 8;
        const i = Math.floor(phase);
        this.fig.round(beam ? UP : GO, phase);
        if (i !== last) {
          if (i % 4 === 0) sfx.step();
          last = i;
        }
        this.y = y;
        this.lean = (beam ? beam.sway * Math.sin(went / 21) : 0);
        this.squash = 1;
        if (went < way) return;
        this.brake = null;
        this.y = y;
        this.lean = 0;
        this.busy = false;
        this.fig.show(hop("stand"));
        done();
        return true;
      });
    });
  }
  /** to the other side before a leap */
  private async turnTo(side: number) {
    if (side === this.facing) return void (this.side = side);
    this.side = side;
    const on = this.ride;
    await this.s.tween(FRAME * TURN.length + 0.03, () => void (on && Object.assign(this, on())));
  }
  /** for the checks: what she is doing with her feet now */
  get shows() {
    return this.fig.over;
  }
  get pics() {
    return (this.fig as unknown as { pics: Map<string, THREE.Texture> }).pics.values();
  }
  get free() {
    return !this.busy;
  }
  private going = false;
  /**
   * The child leads her all the time: input gives -1…1. Before a place where the way is not open yet she slows down by herself
   * and stops softly at its very edge; pushed on, she says why (wall).
   */
  roam(input: () => number, limits: () => [number, number], wall: () => void) {
    const stride = STRIDE;
    let went = 0;
    let v = 0;
    let last = -1;
    let push = 0;
    let quiet = 0;
    this.s.on((_, dt) => {
      quiet -= dt;
      if (this.busy && !this.going) return void (v = 0);
      const [from, to] = limits();
      const ask = input();
      if (ask) this.ride = null;
      else if (this.ride) return void (v = 0);
      if (this.spin) return void (v = 0);
      const want = clamp(ask * 440, Math.min(0, (from - this.x) * 4.5), Math.max(0, (to - this.x) * 4.5));
      v += (want - v) * Math.min(1, dt * (Math.abs(want) > Math.abs(v) ? 6 : 11));
      const x = this.x + v * dt;
      const moved = Math.abs(x - this.x);
      this.x = x;
      this.y = this.ground(x);
      push = ask > 0.3 && to - x < 30 ? push + dt : 0;
      if (push > 0.25 && quiet <= 0) (quiet = 7), wall();
      if (Math.abs(v) > 38) {
        if (!this.going) (went = STRIDE / 4), (this.off = 0.1); // she starts with the push
        this.brake = want * v < 0 ? SKID : Math.abs(want) < Math.abs(v) && Math.abs(v) < 210 ? STOP : null;
        this.busy = this.going = true;
        this.side = Math.sign(v);
        went += moved;
        const phase = ((went / stride) * 8) % 8;
        const i = Math.floor(phase);
        this.fig.round(GO, phase);
        if (i !== last) {
          if (i % 4 === 0) sfx.step();
          last = i;
        }
        this.lean = 0;
        this.squash = 1;
      } else if (this.going) {
        this.busy = this.going = false;
        this.brake = null;
        last = -1;
        this.fig.show(hop("stand"));
      }
    });
  }
  /** a script takes her over from the child */
  halt() {
    if (this.going) this.fig.show(hop("stand"));
    this.busy = this.going = false;
    this.brake = null;
    this.off = 0;
  }
  acting = false;
  private turn = 0;
  /** Something she does by herself when she is touched. What is painted is used; the rest is played with the poses she has. */
  async act(name?: string, hold?: number) {
    if (name && this.going) this.halt();
    if (this.busy || this.acting) return;
    const plays: Record<string, [Pose, number, (k: number) => void]> = {
      look: ["look", 1.1, (k) => (this.lean = 0.05 * Math.sin(k * 6.3))],
      bow: ["crouch", 0.9, (k) => (this.squash = 1 - 0.07 * Math.sin(Math.PI * k))],
      dance: ["up", 1.5, (k) => ((this.lean = 0.09 * Math.sin(k * 19)), (this.squash = 1 + 0.05 * Math.sin(k * 38)))],
      balance: ["land", 1.2, (k) => (this.lean = 0.06 * Math.sin(k * 15))],
    };
    const names = ["wave", ...Object.keys(plays)];
    const what = name ?? names[this.turn++ % names.length];
    if (DO[what]) {
      this.acting = this.busy = true;
      Object.assign(this, { lean: 0, squash: 1 });
      for (const [n, sec] of DO[what]) {
        this.fig.show(ACT(n), 0.14);
        await this.s.wait(hold ?? sec);
      }
      this.fig.show(hop("stand"), 0.16);
      this.acting = this.busy = false;
      return;
    }
    const [pose, sec, move] = plays[what];
    const [base, side] = [this.y, this.side];
    this.acting = this.busy = true;
    this.fig.show(hop(pose));
    await this.s.tween(sec, move);
    Object.assign(this, { y: base, side, lean: 0, squash: 1 });
    this.fig.show(hop("stand"));
    this.acting = this.busy = false;
  }
  hit = (p: { x: number; y: number }) => Math.abs(p.x - this.x) < 105 && p.y > this.y - 30 && p.y < this.y + TALL + 30;
  /** to: where she lands; it may move while she is in the air. */
  async jump(to: () => { x: number; y: number }, high = 110) {
    this.halt();
    this.busy = true;
    if (!this.grip) await this.turnTo(to().x >= this.x ? 1 : -1);
    const a = { x: this.x, y: this.y };
    this.side = to().x >= a.x ? 1 : -1;
    if (this.grip) {
      // from hanging: she opens her hands, there is nothing to push off from
      Object.assign(a, { x: this.x, y: this.y });
      this.grip = null;
      this.fig.show(hop("joy"), 0.16);
    } else {
      // the crouch is short: the answer to the key is seen at once
      this.fig.show(hop("crouch"));
      await this.s.tween(0.1, (k) => (this.squash = 1 - 0.14 * ease(k)));
    }
    const drop = this.squash > 1;
    this.ride = null;
    const top = Math.max(a.y, to().y) + high;
    const fly = Math.sqrt((2 * (top - a.y)) / G) + Math.sqrt((2 * (top - to().y)) / G);
    const v0 = Math.sqrt(2 * G * (top - a.y));
    sfx.leap();
    await this.s.tween(fly, (k) => {
      const t = k * fly;
      const b = to();
      // the law of falling, and a little correction if the landing place has moved
      const end = a.y + v0 * fly - (G / 2) * fly * fly;
      this.x = lerp(a.x, b.x, k);
      this.y = a.y + v0 * t - (G / 2) * t * t + (b.y - end) * k;
      if (!drop || k > 0.3) this.fig.show(hop(k < 0.13 && !drop ? "push" : k < 0.38 && !drop ? "rise" : k < 0.62 && !drop ? "top" : "fall"));
      this.squash = 1 + 0.12 * Math.sin(Math.PI * Math.min(1, k * 1.5));
      this.lean = -this.side * 0.07 * Math.sin(Math.PI * k);
    });
    this.lean = 0;
    sfx.land(1);
    this.fig.show(hop("land"));
    this.ride = to;
    await this.s.tween(0.2, (k) => {
      Object.assign(this, to());
      this.squash = 1 - 0.17 * Math.sin(Math.PI * k);
      if (k > 0.7) this.fig.show(hop("up"));
    });
    this.fig.show(hop("stand"));
    this.busy = false;
  }
  private async move(sec: number, x: number, y: number, pose: Pose, f: (k: number) => void = () => {}) {
    const a = { x: this.x, y: this.y };
    this.fig.show(hop(pose));
    await this.s.tween(sec, (k) => {
      const e = ease(k);
      this.x = lerp(a.x, x, e);
      this.y = lerp(a.y, y, e);
      f(k);
    });
  }
  /** Up to a bough: she leaps, takes hold of it with both hands, swings once, pulls herself up and stands on it. */
  async grab(to: () => { x: number; y: number }) {
    this.halt();
    this.busy = true;
    await this.turnTo(to().x >= this.x ? 1 : -1);
    this.ride = null;
    this.fig.show(hop("crouch"));
    await this.s.tween(0.1, (k) => (this.squash = 1 - 0.14 * ease(k)));
    sfx.leap();
    // the hands go to the bough, the body follows them
    const bough = () => ({ x: to().x - this.side * 10, y: to().y - 12 });
    const from = { x: this.x, y: this.y };
    this.fig.show(hop("joy"), 0.1);
    await this.s.tween(0.3, (k) => {
      const e = ease(k);
      const b = bough();
      if (k > 0.35) this.fig.show(REACH, 0.12);
      this.x = lerp(from.x, b.x, e);
      this.y = lerp(from.y, b.y - TALL * ARM, e);
      this.squash = 1 + 0.06 * Math.sin(Math.PI * k);
    });
    this.squash = 1;
    sfx.plank();
    this.s.burst(bough().x, bough().y, 4, 90, 18);
    // she hangs, and the weight of the body swings under the hands
    this.fig.show(SWING, 0.1);
    await this.s.tween(0.75, (k) => {
      this.grip = bough();
      if (k > 0.45) this.fig.show(HANG, 0.25);
      this.lean = this.side * 0.24 * Math.sin(k * Math.PI * 2) * (1 - k * 0.7);
    });
    this.lean = 0;
    this.grip = null;
    await this.move(0.32, to().x, to().y - TALL * 0.42, "joy", (k) => (this.squash = 1 - 0.1 * k));
    await this.move(0.18, to().x, to().y, "both");
    sfx.land(0.4);
    await this.s.tween(0.14, (k) => (this.squash = 0.93 + 0.07 * k));
    this.fig.show(hop("stand"));
    this.ride = to;
    this.busy = false;
  }
  /** One rung or ledge higher: hand over hand, the body goes from side to side. */
  async climb(to: () => { x: number; y: number }) {
    this.halt();
    this.busy = true;
    this.ride = null;
    const mid = { x: this.x, y: (this.y + to().y) / 2 };
    if (Math.abs(to().x - this.x) > 60) await this.turnTo(to().x > this.x ? 1 : -1);
    await this.move(0.15, lerp(mid.x, to().x, 0.35), mid.y, "joy", (k) => (this.lean = 0.07 * Math.sin(Math.PI * k)));
    sfx.step();
    await this.move(0.16, to().x, to().y, "rise", (k) => (this.lean = -0.07 * Math.sin(Math.PI * k)));
    sfx.land(0.3);
    this.lean = 0;
    this.fig.show(hop("stand"));
    this.ride = to;
    this.busy = false;
  }
  /**
   * Up a ladder or a rock with her back to us: every hold is taken and kept until the body has gone past it, and she stays there, holding on.
   * Her hands never go over the top: with the last of the n steps she pulls herself up and stands on it.
   */
  async ladder(i: number, n: number, at: () => { x: number; y: number }, top: () => { x: number; y: number }, low: number) {
    this.halt();
    this.busy = true;
    this.ride = null;
    if (!this.back) {
      // she comes up to it and lifts her hands
      const x = this.x;
      if (Math.abs(at().x - x) > 20) await this.turnTo(at().x > x ? 1 : -1);
      const y = this.y;
      await this.s.tween(0.27, (k) => {
        this.fig.show(AWAY[Math.min(2, Math.floor(k * 3))]);
        this.x = lerp(x, at().x, ease(k) * 0.8);
        this.y = y;
      });
      this.back = true;
      this.rung = 0;
      this.side = 1;
    }
    if (i === n - 1) {
      // hands on the edge, a knee, both knees, and up: the edge keeps its place, she goes over it
      const x = this.x;
      await this.s.tween(0.46, (k) => {
        this.fig.show(OVER[Math.min(3, Math.floor(k * 4))]);
        this.x = lerp(x, top().x, ease(k));
        this.y = top().y;
      });
      this.back = false;
      sfx.land(0.4);
      this.fig.show(hop("stand"));
      this.ride = top;
      this.busy = false;
      return;
    }
    const up = low + Math.max(44, top().y - REACHES - low) * ((i + 1) / (n - 1));
    const to = () => ({ x: at().x, y: up });
    const a = { x: this.x, y: this.y };
    const way = Math.max(1, to().y - a.y);
    // whole holds only: she stops with one hand high and both hands closed
    const turns = Math.max(1, Math.round(way / (HOLDS / 2))) * 4;
    const first = this.rung;
    let last = first;
    await this.s.tween(turns * 0.062, (k) => {
      const e = k < 1 ? k + 0.12 * Math.sin(Math.PI * 2 * k) * -0.5 : 1;
      this.rung = first + turns * e;
      this.fig.round(CLIMB, this.rung);
      if (Math.floor(this.rung / 4) !== Math.floor(last / 4)) sfx.step();
      last = this.rung;
      this.x = lerp(a.x, to().x, e);
      this.y = lerp(a.y, to().y, e);
      // the weight goes over from side to side
      this.lean = 0.03 * Math.sin((this.rung / 4) * Math.PI);
    });
    this.rung = first + turns;
    this.lean = 0;
    this.ride = to;
    this.busy = false;
  }
  /** in some pictures she is painted together with somebody: then she herself is not shown */
  seen(on: boolean) {
    this.fig.mesh.visible = this.shade.mesh.visible = on;
    this.shown = on;
  }
  private shown = true;
  /** before or behind the things of a place */
  depth(order: number) {
    this.fig.mesh.renderOrder = order;
    this.shade.mesh.renderOrder = order - 0.5;
  }
  /** She hangs by her hands from a place that moves. */
  hang(x: number, y: number, lean: number) {
    this.busy = true;
    // legs forward when she is carried fast, straight down when the bird glides
    this.fig.show(Math.abs(lean) > 0.07 ? SWING : HANG, 0.35);
    this.lean = lean;
    this.squash = 1.01;
    this.grip = { x, y };
    this.ride = () => ({ x: this.x, y: this.y });
  }
  /** Something to hold on to has come over her head: she stands and lifts her hands to it. */
  async reach() {
    this.halt();
    this.busy = true;
    this.fig.show(hop("joy"), 0.2);
    await this.s.wait(0.22);
    this.fig.show(HANG, 0.28);
    await this.s.wait(0.3);
  }
  /** She sits down on what carries her; down: how much lower than her soles stood */
  sit(at: () => { x: number; y: number }, down: number) {
    const t0 = this.s.t;
    this.fig.show(ACT("ride-sit"), 0.2);
    this.ride = () => {
      const p = at();
      return { x: p.x, y: p.y - down * ease(clamp((this.s.t - t0) / 0.25, 0, 1)) };
    };
  }
  private tug: number | null = null;
  /** She pulls with all her weight, leaning back; 0: she stands again. */
  pull(k: number, t: number) {
    if (k) {
      this.busy = true;
      // she bends down and takes hold of it, then leans back with all her weight; now and then she takes a new hold
      this.tug ??= t;
      const q = (t - this.tug) % 1.3;
      if (q < 0.3) this.fig.show(ACT("pull-1"), 0.2), (this.lean = lerp(this.lean, 0, 0.2));
      else this.fig.show(ACT("pull-2"), 0.24), (this.lean = lerp(this.lean, 0.03 + 0.02 * Math.sin(t * 9), 0.2));
      this.squash = 1 + 0.012 * Math.sin(t * 12);
    } else if (this.busy && !this.going && !this.acting) {
      this.tug = null;
      this.busy = false;
      this.lean = 0;
      this.fig.show(hop("stand"));
    }
  }
  /** Not that one: she starts and stops. */
  doubt() {
    if (this.busy) return;
    this.busy = true;
    void this.s.tween(0.45, (k) => (this.lean = -0.06 * this.side * Math.sin(Math.PI * k))).then(() => (this.busy = false));
  }
}
