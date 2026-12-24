/**
 * A painted place that lives. The painting is taken apart (tools/art/living.py): sky, far clouds, houses, sails, propellers, paper birds, mist in front,
 * and the way with its bridges. One wind (wind.ts) goes through all of it from left to right: a sail fills, a propeller speeds up, the mist gives way.
 * The houses float: slowly, heavily, and what hangs on them goes with them.
 */
import type * as T from "three";
import { content } from "./content";
import { Loose, windAt } from "./wind";

export interface Piece {
  id: string;
  /** has a map of what the wind bends */
  free?: number;
  x: number;
  y: number;
  w: number;
  h: number;
}
export interface Place {
  size: [number, number];
  pieces: Piece[];
  way?: Piece;
  sails: (Piece & { house: string; line: [number, number][] })[];
  props: (Piece & { house: string; hub: [number, number]; r: number })[];
  birds: Piece[];
  lights?: { at: [number, number]; r: number }[];
  /** it stands on the ground: nothing floats */
  still?: number;
  snow?: number;
}
export const livingPlace = (world: string, shape: string): Place | undefined => content.art.living[world]?.[shape];

const VERT = "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }";

export async function living(THREE: typeof T, scene: T.Scene, world: string, shape: string, W: number, H: number, way: boolean, fill: boolean, tex: (src: string, small?: boolean) => Promise<T.Texture>) {
  const P = livingPlace(world, shape)!;
  const at = (id: string) => `./assets/living/${world}-${shape}/${id}.webp`;
  // laid out like the flat picture: covers the screen and stands on its lower edge, or is stretched a little to fit (fill)
  const [pw, ph] = P.size;
  const k = Math.max(W / pw, H / ph);
  const [sw, sh] = fill ? [W, H] : [pw * k, ph * k];
  const X = (x: number) => (W - sw) / 2 + x * sw;
  const Y = (y: number) => -(H - sh + y * sh);
  const used: T.Texture[] = [];
  const meshes: T.Mesh<T.PlaneGeometry, T.Material>[] = [];
  const groups = new Map<string, T.Group>();
  const put = (m: T.Mesh<T.PlaneGeometry, T.Material>, order: number, into: T.Object3D = scene) => {
    m.renderOrder = order;
    meshes.push(m);
    into.add(m);
    return m;
  };
  const flat = (p: Piece, map: T.Texture, grow = 1) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(p.w * sw * grow, p.h * sh * grow), new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false }));
    m.position.set(X(p.x + p.w / 2), Y(p.y + p.h / 2), 0);
    return m;
  };
  const load = async (id: string, small = false) => {
    const t = await tex(at(id), small);
    used.push(t);
    return t;
  };
  const all = [...P.pieces, ...P.sails, ...P.props, ...P.birds, ...(way && P.way ? [P.way] : [])];
  const maps = new Map(await Promise.all(all.map(async (p) => [p.id, await load(p.id, !/^[125w]/.test(p.id))] as const)));

  // trees: the tips give way to the wind, the trunks do not
  const bent: { mat: T.ShaderMaterial; x: number; body: Loose }[] = [];
  const tree = async (p: Piece, map: T.Texture) => {
    const free = await load(`${p.id}-wind`);
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: map }, free: { value: free }, time: { value: 0 }, blow: { value: 0 }, side: { value: (p.w * pw) / (p.h * ph) } },
      vertexShader: VERT,
      fragmentShader: `uniform sampler2D map, free; uniform float time, blow, side; varying vec2 v;
        float bend(vec2 u) { float f = texture2D(free, u).r; return f * f * (blow * 0.02 + sin(time * 1.3 + u.x * 23.0) * 0.0026 * (0.5 + blow)); }
        void main() {
          float d = bend(v); d = bend(vec2(v.x - d / side, v.y));
          gl_FragColor = texture2D(map, vec2(v.x - d / side, v.y));
          if (gl_FragColor.a < 0.004) discard;
          #include <colorspace_fragment>
        }`,
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(p.w * sw, p.h * sh), mat);
    m.position.set(X(p.x + p.w / 2), Y(p.y + p.h / 2), 0);
    bent.push({ mat, x: X(p.x + p.w / 2) / W, body: new Loose("leaf") });
    return m;
  };
  // ---------------------------------------------------------------- what drifts and what floats
  const drift: { m: T.Mesh; x: number; far: number }[] = [];
  const houses: { g: T.Group; y: number; t: number; w: number }[] = [];
  for (const p of P.pieces) {
    const map = maps.get(p.id)!;
    if (/^3/.test(p.id)) {
      const g = new THREE.Group();
      scene.add(g);
      groups.set(p.id.slice(2), g);
      put(p.free ? await tree(p, map) : flat(p, map), -20, g);
      houses.push({ g, y: 0, t: houses.length * 2.1, w: p.w });
      continue;
    }
    const m = put(flat(p, map, p.id[0] === "1" || P.still ? 1 : 1.05), p.id[0] === "1" ? -40 : p.id[0] === "2" ? -30 : -8);
    if (p.id[0] !== "1" && !P.still) drift.push({ m, x: m.position.x, far: p.id[0] === "2" ? 0.4 : 1 });
  }
  if (way && P.way) put(flat(P.way, maps.get("way")!), -6);

  // ---------------------------------------------------------------- sails: tied along one edge, the rest belongs to the wind
  const sails = P.sails.map((p, i) => {
    const line = [0, 1, 2, 3].map((j) => p.line[Math.min(j, p.line.length - 1)]).map(([x, y]) => new THREE.Vector2((x - p.x) / p.w, 1 - (y - p.y) / p.h));
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false,
      uniforms: { map: { value: maps.get(p.id) }, tied: { value: line }, side: { value: (p.w * pw) / (p.h * ph) }, time: { value: 0 }, full: { value: 0 }, seed: { value: i * 1.9 } },
      vertexShader: VERT,
      fragmentShader: `uniform sampler2D map; uniform vec2 tied[4]; uniform float side, time, full, seed; varying vec2 v;
        float seg(vec2 p, vec2 a, vec2 b) { vec2 s = vec2(side, 1.0); p *= s; a *= s; b *= s; vec2 d = b - a; float l = dot(d, d); float t = l > 0.0 ? clamp(dot(p - a, d) / l, 0.0, 1.0) : 0.0; return length(p - a - d * t); }
        void main() {
          vec2 u = (v - 0.5) * 1.36 + 0.5;
          float d = min(seg(u, tied[0], tied[1]), min(seg(u, tied[1], tied[2]), seg(u, tied[2], tied[3])));
          float far = smoothstep(0.0, 0.85, d);
          // the belly fills away from the wind, small waves run from the tied edge to the free one
          float wave = sin(d * 9.0 - time * (2.2 + full * 2.6) + seed);
          vec2 push = vec2(0.02 + full * 0.085, full * 0.03) * far + vec2(0.012, 0.009) * wave * far * (0.35 + full);
          vec2 q = u - push / vec2(side, 1.0);
          if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) discard;
          vec4 c = texture2D(map, q);
          c.rgb *= 1.0 + 0.055 * wave * far * (0.4 + full);
          if (c.a < 0.004) discard;
          gl_FragColor = c;
          #include <colorspace_fragment>
        }`,
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(p.w * sw * 1.36, p.h * sh * 1.36), mat);
    m.position.set(X(p.x + p.w / 2), Y(p.y + p.h / 2), 0);
    put(m, -16, groups.get(p.house) ?? scene);
    return { mat, body: new Loose("sail"), x: X(p.x + p.w / 2) / W };
  });
  // ---------------------------------------------------------------- propellers: heavy, they gather speed and lose it slowly
  const props = P.props.map((p) => {
    const m = flat(p, maps.get(p.id)!);
    // on a stretched picture a propeller stays round
    const round = Math.sqrt((sw / pw) * (sh / ph));
    m.geometry.dispose();
    m.geometry = new THREE.PlaneGeometry(p.w * pw * round, p.h * ph * round);
    m.geometry.translate((p.x + p.w / 2 - p.hub[0]) * pw * round, -(p.y + p.h / 2 - p.hub[1]) * ph * round, 0);
    m.position.set(X(p.hub[0]), Y(p.hub[1]), 0);
    put(m, -15, groups.get(p.house) ?? scene);
    return { m, v: 0.6, x: X(p.hub[0]) / W };
  });
  // ---------------------------------------------------------------- paper birds: they glide, and now and then beat their wings
  const birds = P.birds.map((p, i) => {
    const m = put(flat(p, maps.get(p.id)!), -12);
    return { m, x: m.position.x, y: m.position.y, v: (6 + p.w * 420) * (W / 1400), t: i * 2.7, w: p.w * sw };
  });

  // ---------------------------------------------------------------- lanterns and windows: the flame breathes, a gust makes it duck
  const glow = (P.lights ?? []).map((l, i) => {
    const r = l.r * sw * 3.4;
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 } }, vertexShader: VERT,
      fragmentShader: "uniform float a; varying vec2 v; void main() { float r = length(v - 0.5) * 2.0; gl_FragColor = vec4(vec3(1.0, 0.72, 0.36) * a * pow(max(0.0, 1.0 - r), 2.2), 1.0); }",
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), mat);
    m.position.set(X(l.at[0]), Y(l.at[1]), 0);
    put(m, -14);
    return { mat, x: X(l.at[0]) / W, t: i * 1.7 };
  });
  // ---------------------------------------------------------------- snow: three distances, every flake with its own swing
  const flakes = P.snow ? 150 : 0;
  const fall = new THREE.BufferGeometry();
  const place = new Float32Array(flakes * 3);
  const flake = Array.from({ length: flakes }, (_, i) => ({ x: Math.random() * W, y: Math.random() * H, d: 0.35 + 0.65 * ((i * 0.618) % 1), t: Math.random() * 6 }));
  let snow: T.Points<T.BufferGeometry, T.ShaderMaterial> | null = null;
  if (flakes) {
    fall.setAttribute("position", new THREE.BufferAttribute(place, 3));
    fall.setAttribute("d", new THREE.BufferAttribute(Float32Array.from(flake, (f) => f.d), 1));
    const px = Math.min(2, devicePixelRatio) * Math.min(W, H) * 0.013;
    snow = new THREE.Points(fall, new THREE.ShaderMaterial({
      transparent: true, depthTest: false, uniforms: { px: { value: px } },
      vertexShader: "attribute float d; uniform float px; varying float a; void main() { a = d; gl_PointSize = px * d; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: "varying float a; void main() { float r = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(1.0, 1.0, 1.0, a * 0.85 * smoothstep(1.0, 0.25, r)); }",
    }));
    snow.frustumCulled = false;
    snow.renderOrder = 60;
    scene.add(snow);
  }

  return {
    /** look: where the eye is, -1…1 */
    step(t: number, dt: number, look: { x: number; y: number }) {
      for (const d of drift) {
        // the mist in front is nearer: it goes farther and feels the gust
        d.m.position.x = d.x + (Math.sin(t * 0.045 * (1 + d.far)) * 0.011 + (d.far === 1 ? windAt(t, 0.5) * 0.004 : 0)) * W - look.x * d.far * W * 0.007;
      }
      for (const h of houses) {
        if (P.still) continue;
        h.g.position.set(-look.x * W * 0.003, Math.sin(t * 0.5 + h.t) * H * 0.0032 + Math.sin(t * 0.21 + h.t) * H * 0.002, 0);
      }
      for (const s of sails) {
        s.body.step(dt, windAt(t, s.x), 0, 0);
        s.mat.uniforms.time.value = t;
        s.mat.uniforms.full.value = Math.max(0, s.body.x);
      }
      for (const b of bent) {
        b.body.step(dt, windAt(t, b.x), 0, 0);
        b.mat.uniforms.time.value = t;
        b.mat.uniforms.blow.value = b.body.x;
      }
      for (const g of glow) {
        const w = windAt(t, g.x);
        g.mat.uniforms.a.value = 0.2 + 0.035 * Math.sin(t * 2.3 + g.t) + 0.02 * Math.sin(t * 7.1 + g.t * 3) - 0.07 * Math.max(0, w - 0.4);
      }
      flake.forEach((f, i) => {
        f.y += f.d * H * 0.055 * dt;
        f.x += (windAt(t, f.x / W) * W * 0.16 * f.d + Math.sin(t * 1.1 + f.t) * W * 0.006) * dt;
        if (f.y > H + 9) (f.y = -9), (f.x = Math.random() * W);
        if (f.x > W + 9) f.x = -9;
        place[i * 3] = f.x;
        place[i * 3 + 1] = -f.y;
      });
      if (snow) fall.attributes.position.needsUpdate = true;
      for (const p of props) {
        p.v += (0.5 + windAt(t, p.x) * 7 - p.v) * Math.min(1, dt / 1.6);
        p.m.rotation.z -= p.v * dt;
      }
      for (const b of birds) {
        b.x += b.v * dt * (0.6 + windAt(t, b.x / W) * 0.9);
        if (b.x > W + b.w * 2) b.x = -b.w * 2;
        const beat = Math.sin(t * 0.55 + b.t) > 0.55 ? Math.sin(t * 9 + b.t) : 0;
        b.m.position.set(b.x, b.y + Math.sin(t * 0.7 + b.t) * H * 0.008 + beat * H * 0.0015, 0);
        b.m.scale.y = 1 + beat * 0.16;
        b.m.rotation.z = Math.sin(t * 0.5 + b.t) * 0.05;
      }
    },
    /** the flat picture under the canvas takes over */
    hide() {
      meshes.forEach((m) => (m.visible = false));
      if (snow) snow.visible = false;
    },
    dispose() {
      meshes.forEach((m) => (m.geometry.dispose(), m.material.dispose()));
      used.forEach((x) => x.dispose());
      fall.dispose();
      snow?.material.dispose();
    },
  };
}
