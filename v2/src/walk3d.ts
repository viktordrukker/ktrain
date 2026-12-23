/**
 * The way as one living picture. The painting is laid out in depth (sky, far clouds, houses, the way, the haze in front), the layers breathe and
 * shift a little when the tablet or the mouse moves, and the hero hops over the painted stones as in hopscotch.
 * Everything that is pressed stays ordinary HTML above the canvas; if there is no WebGL, the flat picture is simply left as it is.
 * The library is loaded only here, after the page is already shown.
 */
import type * as T from "three";
import { content } from "./content";
import { heroPic, world, worldPath } from "./worlds";
import { sfx } from "./audio";
import { BODY, GRAVITY, Ground, JUMPS, Loose, windAt } from "./wind";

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

const ease = (t: number) => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** points: the stops in % of the screen, in order. */
export async function walk3d(host: HTMLElement, points: [number, number][], at: number, own?: { hero: string; size: number; quick: boolean; pads?: { src: string; x: number; y: number; w: number }[]; ride?: (pad: number, down: number, wide: number) => void }): Promise<Walk3d | null> {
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

  // ---------------------------------------------------------------- the hero
  const hopping = content.art.hop.includes(who);
  const pics = new Map<string, T.Texture>();
  const need = hopping ? Object.values(FRAMES).map((f) => `./assets/hop/${who}/${f}.webp`) : ["calm", "happy", "cheer"].map((m) => heroPic(m as "calm", who));
  // eyes that close: painted over the calm face
  const lids = !hopping && content.art.blink.includes(who) && /\/heroes\//.test(heroPic("calm", who)) ? ["half", "shut"].map((k) => heroPic("calm", who).replace(".webp", `-${k}.webp`)) : [];
  need.push(...lids);
  // the hanging end of the scarf is a layer of its own where it is painted: then the figure under it is the one without it
  const tail = !hopping && content.art.scarf.includes(who) && need.every((x) => /\/heroes\//.test(x)) ? await tex(`./assets/wind/${who}-scarf.webp`, true) : null;
  await Promise.all(need.map(async (src) => pics.set(src, await tex(tail ? src.replace(".webp", "-bare.webp") : src, true))));
  if (!host.isConnected) return (gl.dispose(), null);
  const srcOf = (p: Pose) => (hopping ? `./assets/hop/${who}/${FRAMES[p]}.webp` : heroPic(p === "joy" || p === "top" || p === "rise" ? "cheer" : p === "land" || p === "both" ? "happy" : "calm", who));
  // how freely the cloth of a picture moves: painted maps beside the heroes
  const maps = new Map<string, T.Texture>();
  const mapOf = (src: string) => /\/heroes\/(\w+-\w+)\.webp$/.exec(src)?.[1] ?? "";
  await Promise.all([...pics.keys()].filter((x) => content.art.wind.includes(mapOf(x))).map(async (x) => {
    const m = await loader.loadAsync(`./assets/wind/${mapOf(x)}.webp`);
    m.generateMipmaps = false;
    m.minFilter = THREE.LinearFilter;
    maps.set(x, m);
  }));
  const paint = (src: string) => {
    const u = (body.material as T.ShaderMaterial).uniforms;
    u.map.value = pics.get(src);
    const m = maps.get(src) ?? maps.get(src.replace(/-(half|shut)\.webp$/, ".webp"));
    u.free.value = m ?? null;
    u.live.value = m ? 1 : 0;
  };
  const first = pics.get(srcOf("stand"))!;
  const ratio = (first.image as HTMLImageElement).width / (first.image as HTMLImageElement).height;
  const body = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), new THREE.ShaderMaterial({
    transparent: true, depthTest: false,
    uniforms: { map: { value: first }, free: { value: null }, live: { value: 0 }, time: { value: 0 }, tail: { value: tail }, bend: { value: 0 }, hair: { value: new THREE.Vector2() }, hem: { value: new THREE.Vector2() } },
    vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    // map of freedom: green hair and strap, blue hems, the brighter the freer; red stays in front of the scarf.
    // The scarf turns round its knot, the farther from it the more: its length stays the same, so nothing stretches or tears
    fragmentShader: `uniform sampler2D map, free, tail; uniform float live, time, bend; uniform vec2 hair, hem; varying vec2 v;
      const vec2 KNOT = vec2(0.511, 0.712); const float SIDE = ${ratio.toFixed(4)}; const float LONG = 0.275;
      vec2 push(vec2 u) {
        vec3 f = texture2D(free, u).rgb * live;
        return f.g * f.g * (hair * vec2(0.075, 0.03) + vec2(sin(time * 5.0 + u.y * 26.0) * 0.0022 * (0.3 + abs(hair.x)), 0.0)) + f.b * f.b * hem * vec2(0.045, 0.012);
      }
      void main() {
        vec2 d = push(v); d = push(v - d); d = push(v - d);
        gl_FragColor = texture2D(map, v - d);
        ${tail ? `vec2 q = (v - KNOT) * vec2(SIDE, 1.0);
        float r = length(q) / LONG;
        if (r < 1.12) {
          float a = bend * pow(r, 1.35) + sin(time * 6.5 - r * 5.5) * 0.09 * r * r * (0.25 + abs(bend));
          q = mat2(cos(a), -sin(a), sin(a), cos(a)) * q;
          vec4 s = texture2D(tail, q / vec2(SIDE, 1.0) + KNOT);
          s.a *= 1.0 - texture2D(free, v).r * live;
          float over = s.a + gl_FragColor.a * (1.0 - s.a);
          gl_FragColor = vec4((s.rgb * s.a + gl_FragColor.rgb * gl_FragColor.a * (1.0 - s.a)) / max(over, 0.001), over);
        }` : ""}
        if (gl_FragColor.a < 0.004) discard;
        #include <colorspace_fragment>
      }`,
  }));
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
  (body.material as T.ShaderMaterial).uniforms.live.value = 0;

  // ---------------------------------------------------------------- what she stands on: it gives way right under the foot
  const pads = await Promise.all((own?.pads ?? []).map(async (p, i) => {
    const map = pics.get(p.src) ?? (pics.set(p.src, await tex(p.src)), pics.get(p.src)!);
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
  let turned = 1;
  let lid = 0; // 1 half closed, 2 closed
  const cloth = { scarf: new Loose("scarf"), hair: new Loose("hair"), hem: new Loose("hem") };
  const was = { x: 0, y: 0, t: 0 };
  let standing = -1; // the pad under her feet
  const show = (p: Pose) => {
    if (pose === p && !lid) return;
    pose = p;
    lid = 0;
    paint(srcOf(p));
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
      if (hopping && t > nextBlink) {
        show("blink");
        if (t > nextBlink + 0.14) (show("stand"), (nextBlink = t + 2.5 + Math.random() * 3));
      } else if (lids.length && t > nextBlink) {
        // 50 ms down, 100 closed, 90 up; sometimes twice, as people do
        const b = t - nextBlink;
        const want = b < 0.05 ? 1 : b < 0.15 ? 2 : b < 0.24 ? 1 : 0;
        if (want !== lid) paint(want ? lids[want - 1] : srcOf(pose));
        lid = want;
        if (b >= 0.24) nextBlink = t + (Math.random() < 0.18 ? 0.16 : 2.2 + Math.random() * 3.4);
      }
    }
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
    const air = windAt(t, here.x / W);
    const mat = (body.material as T.ShaderMaterial).uniforms;
    cloth.scarf.step(dt, air, bx, by);
    // aside with the wind; when she falls the end flies up behind her
    mat.bend.value = Math.max(-1.75, Math.min(1.1, cloth.scarf.x * turned * 0.5 - Math.max(0, cloth.scarf.y) * 0.8));
    for (const k of ["hair", "hem"] as const) {
      cloth[k].step(dt, air, bx, by);
      const calm = k === "hem" ? 0.55 : 1; // trousers are no flag
      mat[k].value.set(cloth[k].x * turned * calm, cloth[k].y * calm);
    }
    mat.time.value = t;
    body.position.set(here.x, -here.y - H * 0.004 + lift - under, 20);
    body.scale.set(h * ratio * turned * (2 - squash) ** 0.8, h * squash, 1);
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

  let now = at;
  return {
    pad(i, on) {
      if (pads[i]) pads[i].want = on ? 1 : 0;
    },
    async hop(to) {
      // one foot, one foot, two feet: that is how the game goes
      while (alive && now !== to) {
        now += to > now ? 1 : -1;
        await one(place(now), now % 3 === 2 || now === to);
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
      pics.forEach((x) => x.dispose());
      shreds.forEach((x) => x.dispose());
      tail?.dispose();
      maps.forEach((x) => x.dispose());
      pads.forEach((p) => (p.mesh.geometry.dispose(), p.mat.dispose()));
      bits.forEach((b) => (b.m.geometry.dispose(), b.m.material.dispose()));
      layers.forEach((l) => (l.mesh.geometry.dispose(), (l.mat.uniforms.map.value as T.Texture).dispose(), l.mat.dispose()));
      gl.dispose();
      gl.forceContextLoss();
      canvas.remove();
    },
  };
}
