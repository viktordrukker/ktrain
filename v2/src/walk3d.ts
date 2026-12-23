/**
 * The way as one living picture. The painting is laid out in depth (sky, far clouds, houses, the way, the haze in front), the layers breathe and
 * shift a little when the tablet or the mouse moves, and the hero hops over the painted stones as in hopscotch.
 * Everything that is pressed stays ordinary HTML above the canvas; if there is no WebGL, the flat picture is simply left as it is.
 * The library is loaded only here, after the page is already shown.
 */
import type * as T from "three";
import { content } from "./content";
import { Figure } from "./figure";
import { living, livingPlace } from "./living";
import { heroPic, world, worldPath } from "./worlds";
import { sfx } from "./audio";
import { BODY, GRAVITY, Ground, JUMPS, windAt } from "./wind";

/** Hop frames, painted: which picture for which moment. Without them the four moods are squeezed and stretched. */
const FRAMES = { stand: "01", blink: "02", look: "03", crouch: "04", push: "05", rise: "06", top: "07", fall: "08", land: "09", both: "10", up: "11", joy: "12" } as const;
type Pose = keyof typeof FRAMES;

export interface Walk3d {
  /** One leap straight to a place, whatever lies between. */
  jump(to: number): Promise<void>;
  /** A pad comes up under its number, or goes pale again. */
  pad(i: number, on: boolean): void;
  /** Hop from where she stands to a stop; resolves when she has landed. */
  hop(to: number): Promise<void>;
  joy(): Promise<void>;
  /** Not that one: she starts, stops half way and waits again. */
  doubt(): void;
  stop(): void;
}

/** This device draws too slowly for a living place: remembered until the page is opened again. */
let weak = false;
const ease = (t: number) => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** points: the stops in % of the screen, in order. */
export async function walk3d(host: HTMLElement, points: [number, number][], at: number, own?: { hero: string; size: number; quick: boolean; pads?: { src: string; x: number; y: number; w: number }[]; ride?: (pad: number, down: number, wide: number) => void }, fill = false): Promise<Walk3d | null> {
  const way = own ? true : worldPath();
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
  const [W, H] = own ? [host.clientWidth, host.clientHeight] : [innerWidth, innerHeight];
  gl.setPixelRatio(Math.min(2, devicePixelRatio));
  gl.setSize(W, H, false);
  gl.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const cam = new THREE.OrthographicCamera(0, W, 0, -H, -100, 100);
  const loader = new THREE.TextureLoader();
  const tex = async (src: string, small = false) => {
    const t = await loader.loadAsync(src);
    t.colorSpace = THREE.SRGBColorSpace;
    // a figure is shown much smaller than it was painted: without the smaller copies its edges would be ragged
    t.generateMipmaps = small;
    t.minFilter = small ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
    t.anisotropy = small ? 4 : 1;
    return t;
  };

  // ---------------------------------------------------------------- the painting, layer by layer
  const shape = H > W ? "port" : "land";
  const who = own?.hero ?? world();
  const names = own ? [] : (content.art.stages[`${world()}-${shape}`] ?? []);
  const layers: { mesh: T.Mesh; depth: number; mat: T.ShaderMaterial }[] = [];
  const plane = async (src: string, depth: number, sway: number, z: number) => {
    const map = await tex(src);
    // a slow swell runs through clouds and grass; the houses and the stones stand still
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: map }, time: { value: 0 }, sway: { value: sway }, gust: { value: 0 } },
      vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform sampler2D map; uniform float time; uniform float sway; uniform float gust; varying vec2 v;
        void main() {
          float a = gust * 2.0 * sin(v.y * 11.0 - time * 1.4) + sin(v.x * 7.0 + time * 0.35 + v.y * 4.0) + 0.6 * sin(v.x * 13.0 - time * 0.22 + v.y * 9.0);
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

  // the same place taken apart: it lives by itself (living.ts)
  const live = !weak && !names.length && livingPlace(own ? "sky" : world(), shape) ? await living(THREE, scene, own ? "sky" : world(), shape, W, H, !own, fill, tex).catch(() => null) : null;
  if (!host.isConnected) return (gl.dispose(), null);

  // ---------------------------------------------------------------- the hero
  const hopping = content.art.hop.includes(who);
  const srcOf = (p: Pose) => (hopping ? `./assets/hop/${who}/${FRAMES[p]}.webp` : heroPic(p === "joy" || p === "top" || p === "rise" ? "cheer" : p === "land" || p === "both" ? "happy" : "calm", who));
  // on the way there are bridges between the clouds: where the run is painted, she runs over them
  const running = !own && hopping && content.art.run.includes(who);
  const step = (d: "up" | "down", i: number) => `./assets/run/${who}/${d}-0${i}.webp`;
  const fig = await Figure.load(THREE, [...(Object.keys(FRAMES) as Pose[]).map(srcOf), ...(running ? [1, 2, 3, 4, 5, 6, 7, 8].flatMap((i) => [step("up", i), step("down", i)]) : [])]);
  if (!host.isConnected) return (gl.dispose(), null);
  const body = fig.mesh;
  const ratio = fig.ratio;
  body.renderOrder = 50;
  const shade = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.ShaderMaterial({
    // darkest right under the soles, and gone before it has an edge
    transparent: true, depthTest: false, uniforms: { opacity: { value: 0.24 } },
    vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform float opacity; varying vec2 v; void main() { float r = length(v - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - r), 1.6); gl_FragColor = vec4(vec3(0.27, 0.23, 0.38), a * opacity * 1.9);
        #include <colorspace_fragment>
      }`,
  }));
  shade.renderOrder = 49;
  scene.add(shade, body);

  // ---------------------------------------------------------------- what she stands on: it gives way right under the foot
  const clouds: T.Texture[] = [];
  const pads = await Promise.all((own?.pads ?? []).map(async (p, i) => {
    const map = await tex(p.src);
    clouds.push(map);
    const im = map.image as HTMLImageElement;
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: map }, foot: { value: 0.5 }, deep: { value: 0 }, seen: { value: 0.36 }, time: { value: 0 }, seed: { value: i * 1.7 } },
      vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform sampler2D map; uniform float foot, deep, seen, time, seed; varying vec2 v;
        void main() {
          vec2 u = (v - 0.5) * 1.3 + 0.5;
          float near = exp(-pow((u.x - foot) / 0.17, 2.0));
          float wide = exp(-pow((u.x - foot) / 0.42, 2.0));
          float top = smoothstep(0.12, 0.95, u.y);
          u.y += deep * near * top - deep * 0.34 * (wide - near) * top;
          u.x += deep * 0.22 * (u.x - foot) * wide * top;
          // the cloud itself breathes a little at its edges
          u += vec2(sin(time * 0.8 + u.y * 9.0 + seed), cos(time * 0.7 + u.x * 8.0 + seed)) * 0.004;
          if (u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0) discard;
          vec4 c = texture2D(map, u);
          c.rgb = mix(vec3(dot(c.rgb, vec3(0.33))), c.rgb, 0.45 + 0.55 * smoothstep(0.36, 1.0, seen));
          gl_FragColor = vec4(c.rgb, c.a * seen);
          #include <colorspace_fragment>
        }`,
    });
    const w = p.w * 1.3;
    const h = (p.w * im.height * 1.3) / im.width;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    mesh.renderOrder = 30;
    scene.add(mesh);
    return { mesh, mat, x: (p.x / 100) * W, y: (p.y / 100) * H + (p.w * im.height) / im.width * 0.38, h: (p.w * im.height) / im.width, on: 0, want: 0, up: 0, vup: 0, ground: new Ground("cloud") };
  }));
  // shreds that fly from under the sole: six painted moments, shown as in a drawn film
  const shreds = own?.pads?.length ? await Promise.all([1, 2, 3, 4, 5, 6].map((i) => tex(`./assets/puff/${i}.webp`, true))) : [];
  if (!host.isConnected) return (gl.dispose(), null);
  const bits: { m: T.Mesh<T.PlaneGeometry, T.MeshBasicMaterial>; t: number }[] = [];
  const puff = (x: number, y: number, hard: number) => {
    if (!shreds.length) return;
    const w = size((y / H) * 100) * 0.62 * hard;
    // the boot stands in the middle of the lower edge of the picture; the shreds stay behind it
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w / 2).translate(0, w / 2 * 0.42, 0), new THREE.MeshBasicMaterial({ map: shreds[0], transparent: true, depthTest: false }));
    m.position.set(x, -y - H * 0.004, 15);
    m.renderOrder = 48;
    scene.add(m);
    bits.push({ m, t: 0 });
  };
  const size = (y: number) => own ? Math.min(W, H) * own.size : Math.min(W, H) * (H > W ? 0.2 : 0.26) * (0.86 + ((y - 66) / 30) * 0.2);
  // she stands at the back of the stone: what is carved into it stays in sight
  const place = (i: number) => ({ x: (points[i][0] / 100) * W, y: (points[i][1] / 100) * H - Math.min(W, H) * (own ? 0.012 : 0.034) });
  let here = place(at);
  let pose: Pose = "stand";
  let squash = 1;
  let lift = 0;
  let lean = 0;
  // she looks the way she is about to go
  let turned = own?.pads?.length && own.pads.every((p) => (p.x / 100) * W < here.x) ? -1 : 1;
  const was = { x: 0, y: 0, t: 0 };
  let standing = -1; // the pad under her feet
  const show = (p: Pose) => {
    pose = p;
    fig.show(srcOf(p));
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
  let before = 0;
  let mean = 16;
  let count = 0;
  let poor = 0; // 1: fewer pixels, 2: the place stands still
  const frame = (ms: number) => {
    if (!alive) return;
    raf = requestAnimationFrame(frame);
    if (document.hidden) return;
    // while nobody jumps, half of the pictures are enough: the battery lasts longer
    if (!act && live && poor < 2 && ms - before < 25) return;
    // where drawing is slow the beauty gives way first, never the answer to a touch
    if (before && ms - before < 400) mean += (ms - before - mean) * 0.14;
    before = ms;
    if (live && poor < 2 && ++count > 14 && mean > 52) {
      poor = mean > 95 ? 2 : poor + 1;
      count = 0;
      mean = 30;
      if (poor === 1) gl.setPixelRatio(1), gl.setSize(W, H, false);
      else live.hide(), (weak = true);
    }
    const t = ms / 1000;
    look.x = lerp(look.x, look.tx, 0.04);
    look.y = lerp(look.y, look.ty, 0.04);
    for (const l of layers) {
      l.mat.uniforms.time.value = t;
      l.mat.uniforms.gust.value = windAt(t, 0.5);
      l.mesh.position.x = W / 2 - look.x * l.depth * W * 0.012;
      l.mesh.position.y = -H / 2 + look.y * l.depth * H * 0.008;
    }
    if (act) {
      if (!act(t - t0)) act = null;
    } else {
      // she breathes, and blinks now and then
      squash = 1 + Math.sin(t * 1.9) * 0.008;
      // and shifts her weight from one foot to the other
      lean = Math.sin(t * 0.62) * Math.sin(t * 0.23 + 1) * 0.012;
      if (pose !== "stand") show("stand");
      fig.blink(t);
    }
    if (poor < 2) live?.step(t, Math.min(0.05, Math.max(0.001, t - was.t)), look);
    const h = size((here.y / H) * 100);
    const metre = h / BODY;
    const dt = Math.min(0.05, Math.max(0.001, t - was.t));
    for (const [i, p] of pads.entries()) {
      p.ground.step(dt);
      p.on += (p.want - p.on) * Math.min(1, dt * 9);
      // a cloud that is called comes up a little too far and settles
      p.vup += (150 * (p.want - p.up) - 15 * p.vup) * dt;
      p.up += p.vup * dt;
      const u = p.mat.uniforms;
      u.time.value = t;
      u.seen.value = 0.36 + 0.64 * p.on;
      u.deep.value = (p.ground.depth * metre) / p.h;
      const k = 0.8 + 0.2 * p.up;
      p.mesh.scale.set(k, k, 1);
      const sway = Math.sin(t * 0.5 + i * 2) * 1.5;
      p.mesh.position.set(p.x + sway, -p.y - (1 - p.up) * H * 0.05 - p.ground.depth * metre * 0.18, 5);
      // what is written on it goes down and widens together with it
      own?.ride?.(i, p.ground.depth * metre * 0.5, 1 + (p.ground.depth * metre * 0.35) / p.h);
    }
    for (let i = bits.length - 1; i >= 0; i--) {
      const b = bits[i];
      b.t += dt;
      const k = b.t / 0.46;
      b.m.material.map = shreds[Math.min(5, Math.floor(k * 6))];
      b.m.material.opacity = Math.min(1, (1 - k) * 2.2);
      if (k >= 1) {
        scene.remove(b.m);
        b.m.geometry.dispose();
        b.m.material.dispose();
        bits.splice(i, 1);
      }
    }
    const under = standing >= 0 && lift < 1 ? (pads[standing]?.ground.depth ?? 0) * metre * 0.92 : 0;
    // the cloth feels the wind and her own speed
    const top = here.y - lift + under;
    const [bx, by] = was.t ? [(here.x - was.x) / dt / h, -(top - was.y) / dt / h] : [0, 0];
    Object.assign(was, { x: here.x, y: top, t });
    fig.step(t, dt, here.x / W, bx, by, turned);
    // painted poses crouch and stretch by themselves: only a breath of the squash is left for them
    const give = hopping ? 1 + (squash - 1) * 0.3 : squash;
    const full = (h / fig.fit.tall) * give;
    const wide = (h / fig.fit.tall) * ratio * (2 - give) ** 0.8;
    body.position.set(here.x + turned * (0.5 - fig.fit.x) * wide, -here.y - H * 0.004 + lift - under - fig.fit.ground * full, 20);
    body.scale.set(wide * turned, full, 1);
    body.rotation.z = lean;
    const s = 1 - Math.min(0.55, lift / (h * 1.4));
    shade.position.set(here.x, -here.y, 10);
    shade.scale.set(h * 0.42 * s, h * 0.1 * s, 1);
    shade.material.uniforms.opacity.value = 0.24 * s;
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
    turned = to.x < from.x - 4 ? -1 : 1;
    const f = own?.quick ? 0.52 : 1; // running up the steps there is no time to stand and breathe
    const J = to.y > from.y + 8 ? JUMPS.down : dist > size((to.y / H) * 100) * 1.3 ? JUMPS.far : JUMPS.near;
    let touched = false;
    if (standing >= 0 && pads[standing]) pads[standing].ground.touch(0.5); // she sinks in as she crouches
    // the farther, the longer she is in the air; how high follows from the time by the gravity of this world, and so does the speed of the landing
    const metre = size((to.y / H) * 100) / BODY;
    const fly = Math.max(J.fly / 1000, Math.min(0.92, Math.sqrt((8 * 0.2 * (dist / metre)) / GRAVITY))) * (own?.quick ? 0.86 : 1);
    const drop = (to.y - from.y) / metre; // metres down, less than 0 when she goes up
    const v1 = Math.max(0.6, drop / fly + (GRAVITY * fly) / 2);
    const [A, B, C] = [((J.crouch + J.push) / 1000) * f, ((J.crouch + J.push) / 1000) * f + fly, 0.3 * (own?.quick ? 0.7 : 1)]; // crouch, end of flight, landing
    return run((t) => {
      if (t < A) {
        const k = ease(t / A);
        show(k < 0.35 ? "look" : "crouch");
        squash = 1 - 0.13 * k;
      } else if (t < B) {
        const k = (t - A) / (B - A);
        show(k < 0.14 ? "push" : k < 0.4 ? "rise" : k < 0.62 ? "top" : "fall");
        if (standing >= 0) (pads[standing]?.ground.leave(), (standing = -1));
        lift = (GRAVITY / 2) * fly * fly * k * (1 - k) * metre;
        here = { x: lerp(from.x, to.x, k), y: lerp(from.y, to.y, k) };
        squash = 1 + 0.1 * Math.sin(Math.PI * Math.min(1, k * 1.6)) - 0.03 * k;
        lean = -turned * 0.09 * Math.sin(Math.PI * k);
      } else {
        const k = Math.min(1, (t - B) / C);
        here = to;
        lift = lean = 0;
        if (!touched) {
          touched = true;
          landed(to, v1);
        }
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

  /** The sole meets the ground. */
  const landed = (to: { x: number; y: number }, speed: number) => {
    sfx.land(speed / 2.2);
    standing = pads.findIndex((p) => Math.abs(p.x - to.x) < p.h * 0.6 && Math.abs(p.y - to.y) < p.h * 1.4);
    const p = pads[standing];
    if (!p) return;
    p.mat.uniforms.foot.value = 0.5 + (to.x - p.x) / (p.h * 1.5);
    p.ground.touch(speed);
    puff(to.x, to.y, Math.min(1.4, speed / 1.8));
  };

  /** Over a bridge: the picture follows the ground she has covered, so her soles do not slide. */
  const cross = (to: { x: number; y: number }) => {
    const from = { ...here };
    const dist = Math.hypot(to.x - from.x, to.y - from.y);
    const h = size((to.y / H) * 100);
    const d = to.y > from.y + 2 ? "down" : "up";
    const frames = content.art.hopPoints[who].frames;
    // two steps make 1.15 of her height; a whole number of steps fits into the bridge
    const steps = Math.max(2, Math.round(dist / (h * 0.575)));
    const all = steps * 0.34;
    let last = -1;
    turned = to.x < from.x - 4 ? -1 : 1;
    return run((t) => {
      const k = Math.min(1, t / all);
      // she gets going and comes to a stop, she does not switch on and off
      const s = k < 0.18 ? (k * k) / 0.36 : k > 0.82 ? 1 - ((1 - k) * (1 - k)) / 0.36 : k;
      const g = k < 0.18 || k > 0.82 ? s : 0.09 + ((k - 0.18) * 0.82) / 0.64;
      const i = Math.floor(g * steps * 4) % 8;
      if (i !== last) {
        fig.show(step(d, i + 1));
        if (i % 4 === 0) sfx.plank();
        last = i;
      }
      here = { x: lerp(from.x, to.x, g), y: lerp(from.y, to.y, g) };
      lift = (frames[`${d}-0${i + 1}`]?.air ? 0.028 : 0) * h;
      squash = 1;
      lean = 0.05 * turned * -1 * Math.sin(Math.PI * k);
      if (k < 1) return true;
      lift = lean = 0;
      here = to;
      pose = "up";
      show("stand");
      return false;
    });
  };

  let now = at;
  return {
    pad(i, on) {
      if (pads[i]) pads[i].want = on ? 1 : 0;
    },
    async hop(to) {
      // one foot, one foot, two feet: that is how the game goes
      while (alive && now !== to) {
        now += to > now ? 1 : -1;
        if (running) await cross(place(now));
        else await one(place(now), now % 3 === 2 || now === to);
      }
    },
    async jump(to) {
      if (!alive || now === to) return;
      now = to;
      await one(place(to), false);
    },
    doubt() {
      if (!alive || act) return;
      void run((t) => {
        // 60 ms: she has already leaned to go; 220: stops; 700: calm again
        const k = t < 0.06 ? 0 : t < 0.22 ? ease((t - 0.06) / 0.16) : t < 0.7 ? 1 - ease((t - 0.22) / 0.48) : 0;
        lean = -0.055 * k;
        squash = 1 - 0.05 * k;
        return t < 0.7;
      });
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
      fig.dispose();
      live?.dispose();
      clouds.forEach((x) => x.dispose());
      shreds.forEach((x) => x.dispose());
      pads.forEach((p) => (p.mesh.geometry.dispose(), p.mat.dispose()));
      bits.forEach((b) => (b.m.geometry.dispose(), b.m.material.dispose()));
      layers.forEach((l) => (l.mesh.geometry.dispose(), (l.mat.uniforms.map.value as T.Texture).dispose(), l.mat.dispose()));
      gl.dispose();
      gl.forceContextLoss();
      canvas.remove();
    },
  };
}
