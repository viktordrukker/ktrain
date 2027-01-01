/**
 * A painted figure that lives: it breathes, blinks, its hair and hems answer the wind and its own way through the air,
 * the end of the scarf is a layer that turns round its knot. walk3d.ts lets it jump; enliven() does the same for any picture of a hero on a page.
 * What is not painted yet for a hero (closed eyes, maps, scarf) is simply left out.
 */
import type * as T from "three";
import { content } from "./content";
import { Loose, windAt } from "./wind";
import { Motion, PULL, Poser } from "./motion";
import climbs from "./climb.json";

export type Three = typeof T;

/** A texture for something shown much smaller than it was painted: without the smaller copies its edges would be ragged. */
export async function smooth(THREE: Three, src: string): Promise<T.Texture> {
  const t = await new THREE.TextureLoader().loadAsync(src);
  t.colorSpace = THREE.SRGBColorSpace;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.anisotropy = 4;
  return t;
}

/** Painted poses of a jump: each has its own place for the knot, the middle of the body and the ground under the soles. */
type Spot = { knot: number[]; body: number[]; foot: number[]; hands?: number[] };
const pose = (src: string): (Spot & { who: string; tall: number }) | null => {
  // hanging and climbing: a higher picture, and in it the place where the hands hold
  const c = /\/climb\/(\w+)\/([\w-]+)\.webp$/.exec(src);
  if (c) {
    const q = (climbs as Record<string, Spot & { k: number }>)[c[2]];
    return q ? { who: c[1], tall: content.art.hopPoints[c[1]].tall * q.k, ...q } : null;
  }
  const m = /\/(?:hop|run)\/(\w+)\/((?:up-|down-)?\d\d)(?:-half)?\.webp$/.exec(src);
  const p = m && content.art.hopPoints[m[1]];
  return p ? { who: m[1], tall: p.tall, ...p.frames[m[2]] } : null;
};
const own = (src: string) => /\/heroes\/(\w+)-(\w+)\.webp$/.exec(src);
/** Where the end of the scarf comes out from under the ring, and how long it is: shares of the picture. */
const KNOT = [0.511, 0.712] as const;
const LONG = 0.275;

export class Figure {
  readonly mesh: T.Mesh<T.PlaneGeometry, T.ShaderMaterial>;
  readonly ratio: number;
  /** eyes closing: 0 open, 1 half, 2 shut */
  lid = 0;
  private src: string;
  /** a picture shown instead of all the others for a while: turning round, braking */
  over: string | null = null;
  private covered = false;
  /** how the picture lies round the figure: height of the figure in it, its middle, the ground under it (shares of the picture) */
  fit: { tall: number; x: number; ground: number; hands: [number, number] | null } = { tall: 1, x: 0.5, ground: 0, hands: null };
  private next = 1.6 + Math.random() * 2;
  /** poses go over into each other, when there are maps for it */
  private poser: Poser | null = null;
  private readonly cloth = { scarf: new Loose("scarf"), hair: new Loose("hair"), hem: new Loose("hem") };

  private constructor(
    THREE: Three,
    private readonly pics: Map<string, T.Texture>,
    private readonly maps: Map<string, T.Texture>,
    private readonly lids: Map<string, [string, string]>,
    private readonly tail: T.Texture | null,
    first: string,
  ) {
    this.src = first;
    const im = pics.get(first)!.image as HTMLImageElement;
    this.ratio = im.width / im.height;
    const t = tail?.image as HTMLImageElement | undefined;
    const side = t ? t.width / t.height : 1;
    const body = pose(first)?.tall ?? 1; // the scarf was cut from a picture that the figure fills
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: null }, free: { value: null }, mapA: { value: null }, freeA: { value: null }, flow: { value: null }, mk: { value: 1 }, turn: { value: 0 }, live: { value: 0 }, time: { value: 0 }, tail: { value: tail }, bend: { value: 0 }, knot: { value: new THREE.Vector2(KNOT[0], KNOT[1]) }, hair: { value: new THREE.Vector2() }, hem: { value: new THREE.Vector2() } },
      vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      // map of freedom: green hair and strap, blue hems, the brighter the freer; red stays in front of the scarf.
      // The scarf turns round its knot, the farther from it the more: its length stays the same, so nothing stretches or tears
      fragmentShader: `${PULL}uniform sampler2D map, free, freeA, tail; uniform float live, time, bend; uniform vec2 hair, hem, knot; varying vec2 v;
        const vec2 KNOT = vec2(${KNOT.join(", ")}); const float SIDE = ${this.ratio.toFixed(4)}; const float LONG = ${LONG}; const float TSIDE = ${side.toFixed(4)}; const float BODY = ${body.toFixed(4)};
        vec2 push(sampler2D loose, vec2 u) {
          vec3 f = texture2D(loose, u).rgb * live;
          // a group is wide and its heads are small: the same wind takes a smaller share of the picture
          return (f.g * f.g * (hair * vec2(0.075, 0.03) + vec2(sin(time * 5.0 + u.y * 26.0) * 0.0022 * (0.3 + abs(hair.x)), 0.0)) + f.b * f.b * hem * vec2(0.045, 0.012)) * vec2(min(1.0, 0.4867 / SIDE), 1.0);
        }
        void main() {
          vec2 w = mk < 1.0 ? onB(v) : v;
          vec2 d = push(free, w); d = push(free, w - d); d = push(free, w - d);
          gl_FragColor = texture2D(map, w - d);
          float before = texture2D(free, w).r;
          if (mk < 1.0) {
            vec2 z = onA(v);
            d = push(freeA, z); d = push(freeA, z - d); d = push(freeA, z - d);
            gl_FragColor = blend2(texture2D(mapA, z - d), gl_FragColor);
            before = mix(texture2D(freeA, z).r, before, mk);
          }
          ${tail ? `vec2 q = (v - knot) * vec2(SIDE, 1.0) / BODY;
          float r = length(q) / LONG;
          if (r < 1.12) {
            float a = bend * pow(r, 1.35) + sin(time * 6.5 - r * 5.5) * 0.09 * r * r * (0.25 + abs(bend));
            q = mat2(cos(a), -sin(a), sin(a), cos(a)) * q;
            vec4 s = texture2D(tail, q / vec2(TSIDE, 1.0) + KNOT);
            s.a *= 1.0 - before * live;
            float over = s.a + gl_FragColor.a * (1.0 - s.a);
            gl_FragColor = vec4((s.rgb * s.a + gl_FragColor.rgb * gl_FragColor.a * (1.0 - s.a)) / max(over, 0.001), over);
          }` : ""}
          if (gl_FragColor.a < 0.004) discard;
          #include <colorspace_fragment>
        }`,
    }));
    this.paint(first);
  }

  /** All pictures the figure will need; the first one is shown. */
  static async load(THREE: Three, srcs: string[]): Promise<Figure> {
    const all = [...new Set(srcs)];
    const who = own(all[0])?.[1] ?? pose(all[0])?.who ?? "";
    const plain = all.every((x) => own(x));
    const jumps = all.every((x) => pose(x));
    const lids = new Map<string, [string, string]>();
    if (jumps && content.art.hopPoints[who].lids) for (const x of all) if (/\/0[13]\.webp$/.test(x)) lids.set(x, [x.replace(".webp", "-half.webp"), x.replace(/\d\d\.webp$/, "02.webp")]);
    if (plain && content.art.blink.includes(who)) for (const x of all) if (own(x)![2] === "calm") lids.set(x, [x.replace(".webp", "-half.webp"), x.replace(".webp", "-shut.webp")]);
    const bare = plain && content.art.scarf.includes(who);
    const pics = new Map<string, T.Texture>();
    const maps = new Map<string, T.Texture>();
    const load = async (x: string) => void pics.set(x, await smooth(THREE, bare ? x.replace(".webp", "-bare.webp") : x));
    const map = async (x: string) => {
      const m = own(x);
      if (/\/climb\//.test(x)) return;
      if (!jumps && (!m || !content.art.wind.includes(`${m[1]}-${m[2]}`))) return;
      const t = await new THREE.TextureLoader().loadAsync(jumps ? x.replace(".webp", "-wind.webp") : `./assets/wind/${m![1]}-${m![2]}.webp`);
      t.generateMipmaps = false;
      t.minFilter = THREE.LinearFilter;
      maps.set(x, t);
      for (const l of lids.get(x) ?? []) maps.set(l, t);
    };
    const [tail] = await Promise.all([bare || (jumps && content.art.scarf.includes(who)) ? smooth(THREE, `./assets/wind/${who}-scarf.webp`) : null, ...all.map(load), ...all.map(map), ...[...lids.values()].flat().map(load)]);
    return new Figure(THREE, pics, maps, lids, tail, all[0]);
  }

  private paint(src: string) {
    const u = this.mesh.material.uniforms;
    u.map.value = this.pics.get(src);
    u.free.value = this.maps.get(src) ?? null;
    u.live.value = this.maps.has(src) ? 1 : 0;
    const p = pose(src);
    if (p) {
      u.knot.value.set(p.knot[0], 1 - p.knot[1]);
      this.fit = { tall: p.tall, x: p.body[0], ground: 1 - p.foot[1], hands: p.hands ? [p.hands[0], 1 - p.hands[1]] : null };
    }
  }
  has = (src: string) => this.pics.has(src);
  private static key = (src: string) => /([\w-]+)\.webp$/.exec(src)![1];
  /** Maps of the ways between the poses. */
  async flow(THREE: Three, who: string) {
    const m = await Motion.load(THREE, who);
    if (!m) return;
    const byKey = new Map([...this.pics.keys()].map((x) => [Figure.key(x), x]));
    this.poser = new Poser(m, Figure.key(this.src), (a, b, k, way) => {
      const [x, y] = [byKey.get(a)!, byKey.get(b)!];
      this.lid = 0;
      this.src = y;
      this.paint(x);
      const u = this.mesh.material.uniforms;
      const [fit, knot] = [this.fit, u.knot.value.clone()];
      this.paint(y);
      u.mk.value = way ? k : 1;
      if (!way) return;
      Object.assign(u.mapA, { value: this.pics.get(x) });
      Object.assign(u.freeA, { value: this.maps.get(x) ?? null });
      Object.assign(u.flow, { value: way.flow });
      u.turn.value = way.turn;
      // the place of the body in the picture goes along
      u.knot.value.lerpVectors(knot, u.knot.value.clone(), k);
      const l = (p: number, q: number) => p + (q - p) * k;
      this.fit = { tall: l(fit.tall, this.fit.tall), x: l(fit.x, this.fit.x), ground: l(fit.ground, this.fit.ground), hands: fit.hands && this.fit.hands ? [l(fit.hands[0], this.fit.hands[0]), l(fit.hands[1], this.fit.hands[1])] : this.fit.hands ?? fit.hands };
    });
  }
  /** a round of poses; phase counts them, its fraction is the way from one to the next */
  round(srcs: string[], phase: number) {
    if (this.poser) this.poser.round(srcs.map(Figure.key), phase);
    else this.show(srcs[Math.floor(phase) % srcs.length]);
  }
  show(src: string, sec = 0.09) {
    if (this.poser && this.pics.has(src)) {
      if (this.lid) this.paint(this.src), (this.lid = 0);
      return this.poser.show(Figure.key(src), sec);
    }
    if (!this.pics.has(src) || (this.src === src && !this.lid)) return;
    this.src = src;
    this.lid = 0;
    this.paint(src);
  }
  /** Eyes: 50 ms down, 100 closed, 90 up; sometimes twice, as people do. */
  blink(t: number) {
    const l = this.lids.get(this.src);
    if (!l || t < this.next || (this.poser && this.poser.k < 1)) return;
    const b = t - this.next;
    const want = b < 0.05 ? 1 : b < 0.15 ? 2 : b < 0.24 ? 1 : 0;
    if (want !== this.lid) this.paint(want ? l[want - 1] : this.src);
    this.lid = want;
    if (b >= 0.24) this.next = t + (Math.random() < 0.18 ? 0.16 : 2.2 + Math.random() * 3.4);
  }
  /** x: place in the picture 0…1; bx, by: her own speed in heights a second; side: 1 looks right, -1 left. */
  step(t: number, dt: number, x: number, bx = 0, by = 0, side = 1) {
    this.poser?.step(dt);
    const u = this.mesh.material.uniforms;
    if (this.over) this.paint(this.over), (u.mk.value = 1);
    else if (this.covered) this.poser ? this.poser.again() : this.paint(this.src);
    this.covered = !!this.over;
    const air = windAt(t, x);
    const { scarf, hair, hem } = this.cloth;
    scarf.step(dt, air, bx, by);
    // aside with the wind; when she falls the end flies up behind her
    u.bend.value = Math.max(-1.75, Math.min(1.1, scarf.x * side * 0.5 - Math.max(0, scarf.y) * 0.8));
    hair.step(dt, air, bx, by);
    const soft = this.fit.tall < 1 ? 0.3 : 1; // in the poses of a jump the hair is already painted flying
    u.hair.value.set(hair.x * side * soft, hair.y * soft);
    hem.step(dt, air, bx, by);
    u.hem.value.set(hem.x * side * 0.55 * soft, hem.y * 0.55 * soft); // trousers are no flag
    u.time.value = t;
  }
  dispose() {
    new Set([...this.pics.values(), ...this.maps.values(), ...(this.tail ? [this.tail] : [])]).forEach((x) => x.dispose());
    this.mesh.geometry.dispose();
    this.mesh.material.dispose();
  }
}

// ------------------------------------------------------------------ pictures on a page

interface Living {
  img: HTMLImageElement;
  canvas: HTMLCanvasElement;
  pen: CanvasRenderingContext2D;
  fig: Figure;
  watch: MutationObserver;
  phase: number;
}
const living = new Set<Living>();
let stage: { THREE: Three; gl: T.WebGLRenderer; scene: T.Scene; cam: T.OrthographicCamera } | null = null;
let raf = 0;
let last = 0;
let slow = 0;
let tired = false;
let rest = 30; // ms between pictures; grows where drawing is slow, so that a weak tablet stays quick
const [BW, BH] = [640, 1100]; // one drawing board for all of them: a page may have many heroes, but a tablet allows few live canvases

function close(l: Living) {
  living.delete(l);
  l.watch.disconnect();
  l.canvas.remove();
  l.img.classList.remove("has-life");
  l.fig.dispose();
}
function frame(ms: number) {
  raf = living.size ? requestAnimationFrame(frame) : 0;
  if (!raf && stage) {
    stage.gl.dispose();
    stage.gl.forceContextLoss();
    stage = null;
    return;
  }
  // breathing and cloth are slow: thirty pictures a second are enough and spare the battery
  if (document.hidden || ms - last < rest) return;
  const dt = Math.min(0.12, (ms - last) / 1000);
  const began = performance.now();
  last = ms;
  const t = ms / 1000;
  const { gl, scene, cam } = stage!;
  for (const l of living) {
    if (!l.img.isConnected) {
      close(l);
      continue;
    }
    const w = l.canvas.clientWidth;
    if (!w) continue;
    const h = l.canvas.clientHeight;
    const k = Math.min(2, devicePixelRatio, BH / h, BW / w);
    const [pw, ph] = [Math.round(w * k), Math.round(h * k)];
    if (l.canvas.width !== pw || l.canvas.height !== ph) Object.assign(l.canvas, { width: pw, height: ph });
    const r = l.canvas.getBoundingClientRect();
    l.fig.blink(t);
    l.fig.step(t, dt, (r.left + r.width / 2) / innerWidth);
    const breath = 1 + Math.sin(t * 1.8 + l.phase) * 0.006;
    // the picture keeps its shape inside whatever box the page gives it, standing on its lower edge
    const tall = Math.min(ph, pw / l.fig.ratio);
    const m = l.fig.mesh;
    m.position.set(pw / 2, 0, 0);
    m.rotation.z = Math.sin(t * 0.62 + l.phase) * Math.sin(t * 0.23) * 0.01;
    m.scale.set(tall * l.fig.ratio * (2 - breath), tall * 0.992 * breath, 1);
    scene.add(m);
    cam.right = pw;
    cam.top = ph;
    cam.updateProjectionMatrix();
    gl.setViewport(0, 0, pw, ph);
    gl.setScissor(0, 0, pw, ph);
    gl.clear();
    gl.render(scene, cam);
    scene.remove(m);
    l.pen.clearRect(0, 0, pw, ph);
    l.pen.drawImage(gl.domElement, 0, BH - ph, pw, ph, 0, 0, pw, ph);
  }
  const cost = performance.now() - began;
  rest = Math.max(30, Math.min(160, rest * 0.9 + cost * 5 * 0.1));
  // a device without a real graphics chip: the pictures stay still, the keys stay quick
  slow = cost > 45 ? slow + 1 : Math.max(0, slow - 1);
  if (slow === 12) console.info("still pictures: drawing takes", Math.round(cost), "ms");
  if (slow > 12) (living.forEach(close), (tired = true));
}

/** The picture of a hero comes alive in its own place. The <img> stays the master: change its src or class and the living one follows. moods: it will change its face. */
export async function enliven(img: HTMLImageElement, moods = false): Promise<void> {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const rel = () => img.getAttribute("src") ?? "";
  try {
    const first = own(rel());
    if (!first || tired || img.classList.contains("has-life")) return;
    const THREE = await import("three");
    if (!img.isConnected || img.classList.contains("has-life")) return;
    const fig = await Figure.load(THREE, [rel(), ...(moods ? ["calm", "happy", "cheer", "think"].map((m) => `./assets/heroes/${first[1]}-${m}.webp`) : [])]);
    const canvas = document.createElement("canvas");
    const pen = canvas.getContext("2d");
    if (!img.isConnected || !pen || img.classList.contains("has-life") || !own(rel()) || !fig.has(rel())) return fig.dispose();
    if (!stage) {
      const gl = new THREE.WebGLRenderer({ alpha: true, antialias: false, powerPreference: "low-power" });
      gl.setSize(BW, BH, false);
      gl.setScissorTest(true);
      gl.outputColorSpace = THREE.SRGBColorSpace;
      stage = { THREE, gl, scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(0, 1, 1, 0, -10, 10) };
    }
    // the size of the picture is the size of the canvas, so the rules for the picture fit both
    canvas.width = img.naturalWidth || 438;
    canvas.height = img.naturalHeight || 900;
    const follow = () => {
      canvas.className = img.className.replace("has-life", "life");
      canvas.style.cssText = img.style.cssText;
      const s = rel();
      if (fig.has(s)) fig.show(s);
      else {
        // another hero, or an outfit without its maps
        close(l);
        void enliven(img, moods);
      }
    };
    const l: Living = { img, canvas, pen, fig, phase: Math.random() * 6, watch: new MutationObserver(follow) };
    img.classList.add("has-life");
    canvas.className = img.className.replace("has-life", "life");
    canvas.style.cssText = img.style.cssText;
    img.after(canvas);
    l.watch.observe(img, { attributes: true, attributeFilter: ["src", "class", "style"] });
    living.add(l);
    if (!raf) raf = requestAnimationFrame(frame);
  } catch {
    // no WebGL or no network yet: the picture stays as it is
  }
}
