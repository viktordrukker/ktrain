/**
 * The way as one living picture. The painting is laid out in depth (sky, far clouds, houses, the way, the haze in front), the layers breathe and
 * shift a little when the tablet or the mouse moves, and the hero hops over the painted stones as in hopscotch.
 * Everything that is pressed stays ordinary HTML above the canvas; if there is no WebGL, the flat picture is simply left as it is.
 * The library is loaded only here, after the page is already shown.
 */
import type * as T from "three";
import { content } from "./content";
import { heroPic, world, worldPath } from "./worlds";

/** Hop frames, painted: which picture for which moment. Without them the four moods are squeezed and stretched. */
const FRAMES = { stand: "01", blink: "02", look: "03", crouch: "04", push: "05", rise: "06", top: "07", fall: "08", land: "09", both: "10", up: "11", joy: "12" } as const;
type Pose = keyof typeof FRAMES;

export interface Walk3d {
  /** Hop from where she stands to a stop; resolves when she has landed. */
  hop(to: number): Promise<void>;
  joy(): Promise<void>;
  stop(): void;
}

const ease = (t: number) => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** points: the stops in % of the screen, in order. */
export async function walk3d(host: HTMLElement, points: [number, number][], at: number): Promise<Walk3d | null> {
  const way = worldPath();
  if (!way || matchMedia("(prefers-reduced-motion: reduce)").matches) return null;
  let THREE: typeof T;
  try {
    THREE = await import("three");
  } catch {
    return null; // no network yet: the flat picture stays
  }
  if (!host.isConnected) return null;
  const canvas = document.createElement("canvas");
  canvas.className = "walk3d";
  let gl: T.WebGLRenderer;
  try {
    gl = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "low-power" });
  } catch {
    return null;
  }
  const [W, H] = [innerWidth, innerHeight];
  gl.setPixelRatio(Math.min(2, devicePixelRatio));
  gl.setSize(W, H, false);
  gl.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const cam = new THREE.OrthographicCamera(0, W, 0, -H, -100, 100);
  const loader = new THREE.TextureLoader();
  const tex = async (src: string) => {
    const t = await loader.loadAsync(src);
    t.colorSpace = THREE.SRGBColorSpace;
    t.generateMipmaps = false;
    t.minFilter = THREE.LinearFilter;
    return t;
  };

  // ---------------------------------------------------------------- the painting, layer by layer
  const shape = H > W ? "port" : "land";
  const names = content.art.stages[`${world()}-${shape}`] ?? [];
  const layers: { mesh: T.Mesh; depth: number; mat: T.ShaderMaterial }[] = [];
  const plane = async (src: string, depth: number, sway: number, z: number) => {
    const map = await tex(src);
    // a slow swell runs through clouds and grass; the houses and the stones stand still
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: map }, time: { value: 0 }, sway: { value: sway } },
      vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform sampler2D map; uniform float time; uniform float sway; varying vec2 v;
        void main() {
          float a = sin(v.x * 7.0 + time * 0.35 + v.y * 4.0) + 0.6 * sin(v.x * 13.0 - time * 0.22 + v.y * 9.0);
          vec2 u = v + vec2(a * 0.0016, a * 0.0011) * sway;
          gl_FragColor = texture2D(map, clamp(u, 0.001, 0.999));
          #include <colorspace_fragment>
        }`,
    });
    // a little larger than the screen, so that a shifted layer never shows its edge
    const over = 1 + Math.abs(depth) * 0.03;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(W * over, H * over), mat);
    mesh.position.set(W / 2, -H / 2, z);
    mesh.renderOrder = z;
    scene.add(mesh);
    layers.push({ mesh, depth, mat });
  };
  const DEPTH: Record<string, [number, number]> = { "1-sky": [-0.6, 0.4], "2-far": [-0.4, 1.4], "3-houses": [-0.2, 0], "4-near": [0, 0], "5-front": [0.7, 1.6] };
  if (names.length) await Promise.all(names.map((n, i) => plane(`./assets/stages/${world()}-${shape}/${n}.webp`, DEPTH[n]?.[0] ?? 0, DEPTH[n]?.[1] ?? 0, i * 10 + (n === "5-front" ? 60 : 0))));

  // ---------------------------------------------------------------- the hero
  const hopping = content.art.hop.includes(world());
  const pics = new Map<string, T.Texture>();
  const need = hopping ? Object.values(FRAMES).map((f) => `./assets/hop/${world()}/${f}.webp`) : ["calm", "happy", "cheer"].map((m) => heroPic(m as "calm"));
  await Promise.all(need.map(async (src) => pics.set(src, await tex(src))));
  if (!host.isConnected) return (gl.dispose(), null);
  const srcOf = (p: Pose) => (hopping ? `./assets/hop/${world()}/${FRAMES[p]}.webp` : heroPic(p === "joy" || p === "top" || p === "rise" ? "cheer" : p === "land" || p === "both" ? "happy" : "calm"));
  const first = pics.get(srcOf("stand"))!;
  const ratio = (first.image as HTMLImageElement).width / (first.image as HTMLImageElement).height;
  const body = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ map: first, transparent: true, depthTest: false }));
  body.renderOrder = 50;
  const shade = new THREE.Mesh(new THREE.CircleGeometry(0.5, 32), new THREE.MeshBasicMaterial({ color: 0x3a3550, transparent: true, opacity: 0.24, depthTest: false }));
  shade.renderOrder = 49;
  scene.add(shade, body);
  const size = (y: number) => Math.min(W, H) * (H > W ? 0.2 : 0.26) * (0.86 + ((y - 66) / 30) * 0.2);
  // she stands at the back of the stone: what is carved into it stays in sight
  const place = (i: number) => ({ x: (points[i][0] / 100) * W, y: (points[i][1] / 100) * H - Math.min(W, H) * 0.034 });
  let here = place(at);
  let pose: Pose = "stand";
  let squash = 1;
  let lift = 0;
  let lean = 0;
  let turned = 1;
  const show = (p: Pose) => {
    if (pose === p) return;
    pose = p;
    (body.material as T.MeshBasicMaterial).map = pics.get(srcOf(p))!;
  };

  // ---------------------------------------------------------------- time
  let alive = true;
  let raf = 0;
  const look = { x: 0, y: 0, tx: 0, ty: 0 };
  const onMove = (e: PointerEvent) => ((look.tx = (e.clientX / W - 0.5) * 2), (look.ty = (e.clientY / H - 0.5) * 2));
  const onTilt = (e: DeviceOrientationEvent) => e.gamma !== null && ((look.tx = Math.max(-1, Math.min(1, e.gamma / 25))), (look.ty = Math.max(-1, Math.min(1, ((e.beta ?? 40) - 40) / 30))));
  addEventListener("pointermove", onMove);
  addEventListener("deviceorientation", onTilt);
  let act: ((t: number) => boolean) | null = null;
  let t0 = 0;
  let nextBlink = 3;
  const frame = (ms: number) => {
    if (!alive) return;
    raf = requestAnimationFrame(frame);
    if (document.hidden) return;
    const t = ms / 1000;
    look.x = lerp(look.x, look.tx, 0.04);
    look.y = lerp(look.y, look.ty, 0.04);
    for (const l of layers) {
      l.mat.uniforms.time.value = t;
      l.mesh.position.x = W / 2 - look.x * l.depth * W * 0.012;
      l.mesh.position.y = -H / 2 + look.y * l.depth * H * 0.008;
    }
    if (act) {
      if (!act(t - t0)) act = null;
    } else {
      // she breathes, and blinks now and then
      squash = 1 + Math.sin(t * 1.9) * 0.008;
      if (hopping && t > nextBlink) {
        show("blink");
        if (t > nextBlink + 0.14) (show("stand"), (nextBlink = t + 2.5 + Math.random() * 3));
      }
    }
    const h = size((here.y / H) * 100);
    body.position.set(here.x, -here.y - H * 0.004 + lift, 20);
    body.scale.set(h * ratio * turned * (2 - squash) ** 0.8, h * squash, 1);
    body.rotation.z = lean;
    const s = 1 - Math.min(0.55, lift / (h * 1.4));
    shade.position.set(here.x, -here.y, 10);
    shade.scale.set(h * 0.42 * s, h * 0.1 * s, 1);
    (shade.material as T.MeshBasicMaterial).opacity = 0.24 * s;
    gl.render(scene, cam);
  };
  host.prepend(canvas);
  raf = requestAnimationFrame((ms) => {
    frame(ms);
    // the canvas takes over only when there is something on it
    host.classList.add("alive");
    if (names.length) host.classList.add("layered");
  });

  const run = (fn: (t: number) => boolean) =>
    new Promise<void>((done) => {
      t0 = performance.now() / 1000;
      act = (t) => {
        const on = alive && fn(Math.max(0, t));
        if (!on) done();
        return on;
      };
      if (!alive) done();
    });

  /** One hop, drawn the way it is felt: breath, crouch, push, a high quiet moment, the landing that gives a little. */
  const one = (to: { x: number; y: number }, two: boolean) => {
    const from = { ...here };
    const dist = Math.hypot(to.x - from.x, to.y - from.y);
    const high = Math.min(W, H) * 0.09 + dist * 0.22;
    turned = to.x < from.x - 4 ? -1 : 1;
    const [A, B, C] = [0.26, 0.26 + 0.42 + dist / 2600, 0.24]; // crouch, end of flight, landing
    return run((t) => {
      if (t < A) {
        const k = ease(t / A);
        show(k < 0.35 ? "look" : "crouch");
        squash = 1 - 0.13 * k;
      } else if (t < B) {
        const k = (t - A) / (B - A);
        show(k < 0.14 ? "push" : k < 0.4 ? "rise" : k < 0.62 ? "top" : "fall");
        // it slows down at the top and falls a little faster than it rose
        lift = high * 4 * k * (1 - k) * (1 - 0.18 * k);
        here = { x: lerp(from.x, to.x, k), y: lerp(from.y, to.y, k) };
        squash = 1 + 0.1 * Math.sin(Math.PI * Math.min(1, k * 1.6)) - 0.03 * k;
        lean = -turned * 0.09 * Math.sin(Math.PI * k);
      } else {
        const k = Math.min(1, (t - B) / C);
        here = to;
        lift = lean = 0;
        show(k < 0.55 ? (two ? "both" : "land") : "up");
        squash = 1 - 0.15 * Math.sin(Math.PI * Math.min(1, k * 1.15)) * (1 - k * 0.4);
        if (k >= 1) {
          squash = 1;
          show("stand");
          return false;
        }
      }
      return true;
    });
  };

  let now = at;
  return {
    async hop(to) {
      // one foot, one foot, two feet: that is how the game goes
      while (alive && now !== to) {
        now += to > now ? 1 : -1;
        await one(place(now), now % 3 === 2 || now === to);
      }
    },
    joy: () =>
      run((t) => {
        show(t < 0.2 ? "crouch" : "joy");
        lift = t < 0.2 ? 0 : Math.abs(Math.sin((t - 0.2) * 5.2)) * Math.min(W, H) * 0.05;
        if (t < 1.4) return true;
        lift = 0;
        show("stand");
        return false;
      }),
    stop() {
      alive = false;
      cancelAnimationFrame(raf);
      removeEventListener("pointermove", onMove);
      removeEventListener("deviceorientation", onTilt);
      pics.forEach((x) => x.dispose());
      layers.forEach((l) => (l.mesh.geometry.dispose(), (l.mat.uniforms.map.value as T.Texture).dispose(), l.mat.dispose()));
      gl.dispose();
      gl.forceContextLoss();
      canvas.remove();
    },
  };
}
