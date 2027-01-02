import points from "./points.json";
/**
 * Scenes "in breadth": every one asks the hand (or the head) for a movement the others do not. Nobody hurries her, nothing can be lost:
 * what is done stays done, what went wrong is simply tried again. Things are the painted ones of the game.
 */
import { sister } from "./talk";
import * as THREE from "three";
import { Aya, Sprite, Stage, clamp, lerp } from "./engine";
import { Pal, actor } from "./life";
import { build, plan, sign, LOOK, type Plan, type Point, type Step } from "./routes";
import { isQuest, quest, questGeo, type QuestKind } from "./quests";
import { sfx } from "../audio";

export type SceneKind = "hold" | "drag" | "trace" | "arrows" | "chord" | "press" | "wheel" | "echo" | "hands" | "erase" | "maze" | "spin" | "paint" | "knock" | QuestKind;
/** The way home: what each walk is made of. */
export const WALKS: Record<number, SceneKind[]> = {
  3: ["drag", "rescue", "trace", "arrows"],
  4: ["chord", "echo", "ferry", "press", "spin"],
  5: ["over", "erase", "paint", "maze", "knock"],
};
export interface Geo { kind: SceneKind; x0: number; H: number; H1: number; near: number; far: number; end: number; bed: "ground" | "water" | "drop"; plan?: Plan }
/** left edge of the painted glade: its door stands 740 from where the scene begins */
export const glade = (x0: number) => x0 + 740 - 984;
export function geo(kind: SceneKind, x0: number, H: number): Geo {
  if (isQuest(kind)) return questGeo(kind, x0, H);
  const flat = (w: number): Geo => ({ kind, x0, H, H1: H, near: x0 + w, far: x0 + w, end: x0 + w, bed: "ground" });
  const climb = (far: number, up: number, p?: Plan): Geo => ({ kind, x0, H, H1: H + up, near: far + 800, far, end: far + 190, bed: "ground", plan: p });
  if (kind === "hold") return climb(x0 + 520, 410);
  if (kind === "wheel") return climb(x0 + 560, 560);
  if (kind === "trace") return { ...flat(820), near: x0, far: x0 + 820, end: x0 + 940, bed: "drop" };
  if (kind === "arrows") {
    const p = plan("mushrooms", 4, x0, H);
    const ys = [135, 135, 255, 255];
    p.stops = ys.map((y, i) => ({ x: x0 + 180 + i * 275, y: H + y }));
    Object.assign(p, { mix: ["mushroom-1", "stone-3", "mushroom-2", "stone-1"], far: x0 + 1130, H1: H + 300, land: { x: x0 + 1320, y: H + 300 } });
    return climb(x0 + 1130, 300, p);
  }
  if (kind === "erase") {
    const p = plan("logs", 4, x0, H);
    return { kind, x0, H, H1: p.H1, near: p.near, far: p.far, end: p.land.x, bed: "water", plan: p };
  }
  if (kind === "hands") return flat(2330);
  if (kind === "knock") return flat(1700);
  return flat(1350);
}

export type Ask =
  | { kind: "hold"; code: string; at: Point; sec: number } | { kind: "drag"; from: Point; to: Point } | { kind: "draw"; path: Point[] } | { kind: "caps"; list: string[] }
  | { kind: "chord"; codes: string[]; ats: Point[] } | { kind: "wheel"; at: Point } | { kind: "spin"; at: Point; r: number } | { kind: "scrub"; at: Point; r: number } | { kind: "double"; at: Point }
  | { kind: "key"; sign: string; code: string; at: () => Point } | { kind: "click"; at: Point } | { kind: "walk" };
export interface World {
  s: Stage; aya: Aya; cat: Pal; chick: Pal; duck: Pal; hare: Pal;
  code: Record<string, string>;
  held: { at(): Point; lit: boolean }[];
  /** -1…1: where the arrows lead */
  input(): number;
  bird: { pin: null | { x: number; y: number; size: number; beat: boolean } };
  say(id: string): void;
  strip(signs: string[], press: (s: string) => void): void;
  cap(i: number): HTMLElement | null;
  keysAway(on: boolean): void;
  keyboard(): boolean;
  io: { key: ((c: string) => void) | null; keyUp: ((c: string) => void) | null; down: ((p: Point, e: PointerEvent) => boolean | void) | null; move: ((p: Point, e: PointerEvent) => void) | null; up: ((p: Point, e: PointerEvent) => void) | null; wheel: ((d: number) => void) | null; fingers: boolean };
  ask(a: Ask | null, tell?: string): void;
  free(on: boolean): void;
  over(a: number, b: number, f: (x: number) => number): void;
  party(...who: number[]): void;
  /** the picture goes dark for a moment, as between two shots of a film */
  cut(f: () => void): Promise<void>;
}
/** the butterfly as she has coloured it, wings open and half open: it is kept for the album */
let hers: THREE.Texture[] = [];
const far = (a: Point, b: Point) => Math.hypot(a.x - b.x, a.y - b.y);
const soft = (k: number) => k * k * (3 - 2 * k);

export async function scene(w: World, g: Geo): Promise<{ stage: [number, number] | null; edge: number; play: () => Promise<void> }> {
  const { s, aya, io } = w;
  const { x0, H } = g;
  const pic = async (id: string, x: number, y: number, h: number, order = 215, foot = 0.03) => {
    const t = await s.tex(`./assets/img/${id}.webp`);
    const im = t.image as HTMLImageElement;
    return new Sprite(s, t, x, y, (h * im.width) / im.height, h, order, foot);
  };
  const quiet = () => {
    Object.assign(io, { key: null, keyUp: null, down: null, move: null, up: null, wheel: null, fingers: false });
    w.ask(null);
    w.keysAway(true);
  };
  const shake = (q: Sprite, x = q.x) => void s.tween(0.35, (k) => ((q.x = x + Math.sin(k * 19) * 12 * (1 - k)), q.place()));
  const caps4 = (signs: string[], press: (x: string) => void, on = w.keyboard()) => (w.strip(signs, press), w.keysAway(!on));
  /** different things of different height, standing where they are wanted */
  const row = (...q: [x: number, up: number, id: string][]): Plan => ({ ...plan("stumps", q.length, x0, H), stops: q.map(([x, up]) => ({ x, y: H + up })), mix: q.map((z) => z[2]) });

  if (isQuest(g.kind)) return quest(w, g);
  switch (g.kind) {
    // ---------------------------------------------------------------- mouse: take, carry, let go
    case "drag": {
      const hedge = await actor(s, "hedgehog", ["sit", "blink", "happy", "turn-1", "turn-2", "turn-3", "run-1", "run-2", "run-3", "run-4"], x0 + 930, H, 190, 296);
      const from = [250, 430, 610].map((d, i) => ({ x: x0 + d, y: H + [14, 20, 10][i] }));
      const apples = await Promise.all(from.map((q, i) => pic(["1f34e", "1f350", "1f353"][i], q.x, q.y, [104, 122, 92][i], 302)));
      const back = [[-92, 128], [-34, 146], [20, 128]];
      return { stage: [x0 + 560, H - 250], edge: x0 + 120, play: async () => {
        let left = apples.map((_, i) => i);
        let got: { i: number; dx: number; dy: number } | null = null;
        const stop = s.on((t) => {
          hedge.show((t * 0.31) % 1 < 0.05 ? "blink" : "sit");
          hedge.place(-1, 1 + 0.015 * Math.sin(t * 2.4));
          left.forEach((i) => got?.i !== i && apples[i].place(1, 1, 0.06 * Math.sin(t * 2 + i)));
        });
        const next = () => w.ask(left.length ? { kind: "drag", from: { x: apples[left[0]].x, y: apples[left[0]].y + 50 }, to: { x: hedge.x, y: H + 140 } } : null, "drag");
        next();
        await new Promise<void>((ok) => {
          io.down = (p) => {
            const i = left.find((k) => far(p, { x: apples[k].x, y: apples[k].y + 50 }) < 105);
            if (i === undefined) return false;
            got = { i, dx: apples[i].x - p.x, dy: apples[i].y - p.y };
            sfx.pop();
            return true;
          };
          io.move = (p) => {
            if (!got) return;
            const a = apples[got.i];
            const tilt = clamp((p.x + got.dx - a.x) * -0.02, -0.5, 0.5);
            [a.x, a.y] = [p.x + got.dx, Math.max(H, p.y + got.dy)];
            a.place(1.08, 1.08, tilt);
          };
          io.up = () => {
            if (!got) return;
            const i = got.i;
            const a = apples[i];
            got = null;
            const [ax, ay] = [a.x, a.y];
            if (Math.abs(a.x - hedge.x) < 230 && a.y < H + 520) {
              const n = apples.length - left.length;
              left = left.filter((k) => k !== i);
              const [bx, by] = [hedge.x - back[n][0], H + back[n][1]];
              void s.tween(0.35, (k) => ((a.x = lerp(ax, bx, k)), (a.y = lerp(ay, by, k) + Math.sin(Math.PI * k) * 50), a.place(0.86, 0.86))).then(() => {
                sfx.note(n + 2);
                s.burst(bx, by + 40, 10, 180);
                if (!left.length) ok();
              });
              next();
            } else {
              // dropped on the way: it falls into the grass and waits there
              void s.tween(0.3 + (ay - H) / 1600, (k) => ((a.y = lerp(ay, H + 8, k * k)), a.place()));
              next();
            }
          };
        });
        stop();
        quiet();
        sfx.done();
        w.say("thanks");
        void s.tween(4.9, (q) => {
          // glad, then it turns round on its feet, and off it goes
          const glad = q < 0.14;
          const turn = clamp((q - 0.14) / 0.1, 0, 1);
          const k = clamp((q - 0.24) / 0.76, 0, 1);
          const e = k;
          const x = x0 + 930 + e * 1900;
          const hop = Math.abs(Math.sin(k * 40)) * 5;
          hedge.show(glad ? "happy" : turn < 1 ? `turn-${Math.floor(turn * 3) + 1}` : `run-${(Math.floor(k * 46) % 4) + 1}`);
          hedge.x = x;
          hedge.y = H + hop;
          hedge.place(turn < 1 ? -1 : 1, 1, 0.03 * Math.sin(k * 40));
          apples.forEach((a, n) => ((a.x = x + back[n][0] * (2 * turn - 1)), (a.y = H + back[n][1] + hop), a.place(0.86, 0.86)));
        }).then(() => [hedge, ...apples].forEach((q) => (q.alpha = 0)));
      } };
    }

    // ---------------------------------------------------------------- keyboard: hold it down, let it go in time
    case "hold": {
      const p = row([x0 + 250, 150, "mushroom-1"]);
      const [st] = await build(s, p, [" "], w.held);
      const goal = [0.32, 0.66];
      const top = (k: number) => H + 200 + k * 340;
      const stars = await Promise.all(goal.map((k, i) => pic("2b50", st.x, top(k) + 215, [76, 108][i], 290, 0.5)));
      const mark = s.light(st.x, 0, 200, 289);
      mark.alpha = 0;
      return { stage: [x0 + 300, H - 235], edge: x0 + 60, play: async () => {
        w.free(false);
        if (Math.abs(aya.x - st.x) > 300) await aya.runTo(x0 + 40, 560);
        await aya.jump(st.at);
        st.feel.touch(2.2);
        st.light();
        const open = [true, true];
        let t0 = -1;
        let k = 0;
        let fly = false;
        const stop = s.on((t) => {
          k = t0 < 0 ? 0 : clamp((s.t - t0) / 1.5, 0, 1);
          st.squeeze = lerp(st.squeeze, k, 0.3);
          // the light on the way up shows how high it will throw her
          mark.alpha = t0 < 0 ? 0 : 0.9;
          mark.y = top(k) + 215;
          mark.place();
          stars.forEach((q, i) => open[i] && q.place(1 + 0.08 * Math.sin(t * 3.4 + i), 1 + 0.08 * Math.sin(t * 3.4 + i)));
        });
        caps4(["␣"], () => {});
        w.cap(0)?.classList.add("glow");
        await new Promise<void>((ok) => {
          const ask = () => {
            const i = open.indexOf(true);
            w.ask({ kind: "hold", code: "Space", at: { x: st.x, y: st.y - 30 }, sec: (i < 0 ? 1 : goal[i]) * 1.5 }, i < 0 ? "hold3" : "hold");
          };
          ask();
          const press = () => void (!fly && t0 < 0 && ((t0 = s.t), sfx.pop(), w.cap(0)?.classList.add("down")));
          const loose = async () => {
            if (t0 < 0 || fly) return;
            const q = clamp((s.t - t0) / 1.5, 0, 1);
            t0 = -1;
            w.cap(0)?.classList.remove("down");
            if (q < 0.08) return;
            fly = true;
            st.feel.leave();
            const last = !open.some(Boolean) && q > 0.72;
            const seen = s.on(() => {
              open.forEach((o, i) => {
                // a star is caught by whoever flies as high as it hangs, or higher
                if (!o || q < goal[i] - 0.17 || aya.y < Math.min(top(q), top(goal[i])) - 40) return;
                open[i] = false;
                sfx.bell(i * 2);
                s.burst(stars[i].x, stars[i].y, 20, 260);
                const sy = stars[i].y;
                void s.tween(0.5, (e) => ((stars[i].alpha = 1 - e), (stars[i].y = sy + e * 70), stars[i].place(1 + e, 1 + e)));
              });
            });
            if (last) {
              await aya.jump(() => ({ x: g.end, y: g.H1 }), top(1) - g.H1);
              seen();
              return ok();
            }
            await aya.jump(st.at, top(q) - st.y);
            seen();
            st.feel.touch(2.6);
            fly = false;
            ask();
          };
          io.key = (c) => c === "Space" && press();
          io.keyUp = (c) => void (c === "Space" && loose());
          io.down = () => (press(), true);
          io.up = () => void loose();
        });
        stop();
        st.squeeze = 0;
        mark.alpha = 0;
        quiet();
        w.free(true);
        w.party(0, 3);
      } };
    }

    // ---------------------------------------------------------------- pen: round a big letter; its light becomes the way
    case "trace": {
      const M: [number, number][] = [[0, 0], [0.1, 1], [0.5, 0.22], [0.9, 1], [1, 0]];
      const [ox, oy, W, T] = [x0 + 165, H + 130, 490, 430];
      const pts: Point[] = [];
      M.slice(1).forEach((b, i) => {
        const a = M[i];
        const n = Math.round(Math.hypot((b[0] - a[0]) * W, (b[1] - a[1]) * T) / 26);
        for (let k = i ? 1 : 0; k <= n; k++) pts.push({ x: ox + lerp(a[0], b[0], k / n) * W, y: oy + lerp(a[1], b[1], k / n) * T });
      });
      const dots = pts.map((p) => {
        const l = s.light(p.x, p.y, 74, 240, 0xcfe7ff);
        l.alpha = 0;
        return l;
      });
      const snail = await actor(s, "snail", ["crawl-1", "crawl-2", "crawl-3", "hide"], pts[0].x, pts[0].y, 110, 250);
      snail.alpha = 0;
      return { stage: [x0 + 400, H - 260], edge: x0 - 55, play: async () => {
        let n = 0;
        let down = false;
        void s.tween(0.8, (k) => (snail.alpha = k));
        const stop = s.on((t) => {
          dots.forEach((l, i) => {
            const on = i < n;
            l.mesh.material.color.set(on ? 0xffc95a : 0xcfe7ff);
            [l.w, l.h] = on ? [130, 130] : [70, 70];
            l.alpha = on ? 0.95 : 0.4 + (!down && i < n + 7 ? 0.45 * Math.max(0, Math.sin(t * 5 - (i - n) * 0.7)) : 0);
            l.place();
          });
          const a = pts[Math.min(n, pts.length - 1)];
          const b = pts[Math.min(n + 2, pts.length - 1)];
          snail.x = lerp(snail.x, a.x, 0.25);
          snail.y = lerp(snail.y, a.y, 0.25);
          snail.show(`crawl-${(Math.floor(t * 4) % 3) + 1}`);
          snail.place(b.x >= a.x ? 1 : -1, 1 + 0.04 * Math.sin(t * 6), clamp((b.y - a.y) * 0.004, -0.3, 0.3));
        });
        w.ask({ kind: "draw", path: pts }, "trace");
        await new Promise<void>((ok) => {
          const go = (p: Point) => {
            // only forward along the stroke, never by a short cut; wide enough for a small hand
            for (let i = Math.min(pts.length - 1, n + 7); i >= n; i--) {
              if (far(p, pts[i]) > 78) continue;
              if (i % 5 === 0) sfx.draw(i / pts.length);
              n = i + 1;
              if (n >= pts.length) ok();
              return;
            }
          };
          io.down = (p) => {
            if (p.x < x0 - 250) return false;
            down = far(p, pts[Math.min(n, pts.length - 1)]) < 260;
            if (down) go(p);
            else s.burst(snail.x, snail.y, 12, 220);
            return true;
          };
          io.move = (p, e) => void (down && (e.pointerType !== "mouse" || e.buttons) && n < pts.length && go(p));
          io.up = () => (down = false);
        });
        stop();
        quiet();
        sfx.chime();
        w.say("trace2");
        await s.tween(1.1, (k) => dots.forEach((l) => ([l.w, l.h] = [130 + 46 * Math.sin(k * 12), 130 + 46 * Math.sin(k * 12)], l.place())));
        // the letter lies down over the hollow: a path of lights
        const f = (x: number) => H + Math.sin(clamp((x - x0) / (g.far - x0), 0, 1) * Math.PI) * 46;
        await Promise.all(dots.map((l, i) => {
          const x = lerp(x0 - 10, g.far + 10, i / (dots.length - 1));
          return s.wait(i * 0.012).then(() => s.tween(0.9, (k) => ((l.x = lerp(pts[i].x, x, soft(k))), (l.y = lerp(pts[i].y, f(x) - 14, soft(k)) + Math.sin(Math.PI * k) * 70), l.place())));
        }));
        s.on((t) => dots.forEach((l, i) => ((l.alpha = 0.8 + 0.2 * Math.sin(t * 3 + i * 0.5)), ([l.w, l.h] = [122, 92]), l.place(1, 1))));
        void s.tween(1, (k) => ((snail.x = lerp(pts.at(-1)!.x, g.far + 330, k)), (snail.y = lerp(pts.at(-1)!.y, H, k)), snail.place()));
        w.over(x0, g.far, f);
      } };
    }

    // ---------------------------------------------------------------- head: first think the way out, then go
    case "arrows": {
      const list = await build(s, g.plan!, [" ", " ", " ", " "], w.held);
      const right = list.map((q, i) => (q.y > (i ? list[i - 1].y : H) + 20 ? "↑" : q.y < (i ? list[i - 1].y : H) - 20 ? "↓" : "→"));
      const blank = list.map((q) => q.sign.mesh.material.map);
      const look = (i: number) => LOOK[i % 3 === 1 ? "dark" : "pale"];
      return { stage: [x0 + 590, H - 235], edge: x0 + 30, play: async () => {
        w.free(false);
        if (Math.abs(aya.x - x0) > 200) await aya.runTo(x0 - 30, 560);
        const way: string[] = [];
        let done = 0;
        const put = (i: number, c: string | null) => {
          list[i].sign.mesh.material.map = c ? sign(c, look(i), 0.85) : blank[i];
          if (c) s.burst(list[i].sign.x, list[i].sign.y, 8, 150), sfx.note(i + 1);
        };
        const stop = s.on((t) => list.forEach((q, i) => !q.lit && (q.glow.alpha = i === way.length ? 0.35 + 0.25 * Math.sin(t * 3.4) : 0)));
        const ask = () => w.ask({ kind: "caps", list: [...right.slice(way.length), "␣"] }, way.length < 4 ? "plan" : "sp2");
        await new Promise<void>((ok) => {
          let busy = false;
          const press = async (c: string) => {
            if (busy) return;
            if (c === "⌫") {
              if (way.length > done) way.pop(), put(way.length, null), sfx.pop();
            } else if (c === "␣") {
              if (way.length <= done) return sfx.wrong();
              busy = true;
              while (done < way.length && way[done] === right[done]) {
                list[done].light();
                await aya.jump(list[done].at);
                list[done].feel.touch(2);
                done++;
              }
              if (done < way.length) {
                // here the plan was different from the way: she looks at it, the arrow comes off
                aya.doubt();
                sfx.wrong();
                w.say("plan2");
                await s.wait(0.5);
                while (way.length > done) way.pop(), put(way.length, null);
              }
              busy = false;
              if (done === 4) return ok();
            } else if (way.length < 4) way.push(c), put(way.length - 1, c);
            ask();
          };
          caps4(["↑", "→", "↓", "⌫", "␣"], (x) => void press(x), true);
          io.key = (c) => {
            const x = { ArrowUp: "↑", ArrowRight: "→", ArrowDown: "↓", Backspace: "⌫", Space: "␣" }[c];
            if (x) void press(x);
          };
          ask();
        });
        stop();
        quiet();
        await aya.jump(() => g.plan!.land, 90);
        w.free(true);
        sfx.done();
        w.party(0, 1);
      } };
    }

    // ---------------------------------------------------------------- keyboard: two keys, two hands, at the same time
    case "chord": {
      const root = await pic("1f955", x0 + 330, H - 300, 420, 194, 0);
      const list = await build(s, row([x0 + 640, 112, "stump"], [x0 + 950, 156, "stone-2"]), ["А", "О"], []);
      return { stage: [x0 + 480, H - 250], edge: x0 + 190, play: async () => {
        w.free(false);
        await aya.runTo(x0 + 245, 430);
        aya.side = 1;
        // everyone has a place of his own behind her
        [w.chick, w.cat, w.duck, w.hare].forEach((p, i) => (p.goal = x0 + [135, 15, -115, -240][i]));
        const codes = ["А", "О"].map((c) => w.code[c]);
        const on = [false, false];
        const touch = new Map<number, number>();
        let k = 0;
        let step = 0;
        caps4(["А", "О"], () => {});
        w.ask({ kind: "chord", codes, ats: list.map((q) => ({ x: q.sign.x, y: q.sign.y })) }, "chord");
        io.fingers = true;
        io.key = (c) => codes.includes(c) && ((on[codes.indexOf(c)] = true), sfx.pop());
        io.keyUp = (c) => codes.includes(c) && (on[codes.indexOf(c)] = false);
        io.down = (p, e) => {
          const i = list.findIndex((q) => q.hit(p));
          if (i < 0) return false;
          touch.set(e.pointerId, i);
          on[i] = true;
          sfx.pop();
          return true;
        };
        io.up = (_, e) => {
          const i = touch.get(e.pointerId);
          touch.delete(e.pointerId);
          if (i === undefined) return;
          // a mouse or a pen is alone: what it has pressed stays down long enough to press the other one as well
          if (e.pointerType === "touch") on[i] = false;
          else void s.wait(4).then(() => (on[i] = false));
        };
        await new Promise<void>((ok) => s.on((t, dt) => {
          const both = on[0] && on[1];
          // a mouse has one finger: with it the stumps are pressed in turn and stay pressed for a while
          k = Math.min(1, k + (both ? dt / 2.6 : 0));
          list.forEach((q, i) => ((q.glow.alpha = on[i] ? 0.8 : 0.3 + 0.2 * Math.sin(t * 3.4)), (q.sign.mesh.scale.multiplyScalar(on[i] ? 0.92 : 1 + 0.05 * Math.sin(t * 3.4))), w.cap(i)?.classList.toggle("down", on[i]), w.cap(i)?.classList.toggle("glow", !on[i])));
          aya.pull(both ? 1 : 0, t);
          root.y = H - 300 + k * 190 + (both ? Math.sin(t * 24) * 4 : 0);
          root.place(1, 1 + (both ? 0.03 * Math.sin(t * 12) : 0), both ? 0.05 * Math.sin(t * 9) : 0);
          if (k > (step + 1) / 4) step++, sfx.note(step), s.burst(root.x, H + 20, 10, 200);
          if (k < 1) return;
          ok();
          return true;
        }));
        quiet();
        aya.pull(0, 0);
        sfx.leap();
        s.burst(root.x, H + 60, 30, 420, 40);
        root.mesh.renderOrder = 305;
        const y = root.y;
        await s.tween(1, (e) => ((root.x = x0 + 330 + e * 250), (root.y = lerp(y, H - 10, e) + Math.sin(Math.PI * e) * 420), root.place(1, 1, -e * 7.85)));
        sfx.land(1);
        root.y = H + 60;
        w.chick.goal = w.duck.goal = w.cat.goal = null;
        w.party(2, 0, 1);
        w.say("chord2");
        // it is the hare's carrot now: it runs up, sniffs at it, leaps for joy and catches up with us; the carrot stays where it lies
        w.hare.goal = x0 + 425;
        w.hare.face = 1;
        void (async () => {
          for (let i = 0; i < 20 && Math.abs(w.hare.x - x0 - 425) > 40; i++) await s.wait(0.2);
          w.hare.touch("hare", "listen");
          await s.wait(1.3);
          w.party(3);
          await s.wait(2.4);
          w.hare.goal = null;
          w.hare.face = 0;
        })();
        w.free(true);
      } };
    }

    // ---------------------------------------------------------------- memory: listen, then play it again
    case "echo": {
      const word = ["А", "О", "У"];
      const list = await build(s, row([x0 + 330, 128, "mushroom-1"], [x0 + 660, 178, "mushroom-3"], [x0 + 990, 232, "mushroom-2"]), word, []);
      const bird = await pic("1f54a", x0 + 660, H + 560, 190, 291, 0.5);
      return { stage: [x0 + 520, H - 240], edge: x0 + 60, play: async () => {
        let hop = 0;
        const stop = s.on((t, dt) => {
          hop = Math.max(0, hop - dt * 3);
          bird.place(1, 1 + 0.03 * Math.sin(t * 2.6) + 0.12 * hop, 0.05 * Math.sin(t * 1.7));
          bird.y = H + 560 + Math.sin(t * 1.3) * 14;
        });
        const ring = async (i: number, sec = 0.5) => {
          sfx.bell(i * 2);
          list[i].feel.touch(1.4);
          await s.tween(sec, (k) => (list[i].glow.alpha = Math.sin(Math.PI * k)));
          list[i].feel.leave();
        };
        caps4(word, (x) => io.key?.(w.code[x]));
        for (const tune of [[0, 1], [2, 0, 1], [0, 2, 1, 0]]) {
          let good = false;
          while (!good) {
            w.ask(null, "echo");
            io.key = io.down = null;
            await s.wait(0.7);
            for (const i of tune) (hop = 1), await ring(i, 0.62), await s.wait(0.08);
            good = true;
            for (const i of tune) {
              const got = await new Promise<number>((ok) => {
                w.ask({ kind: "key", sign: word[i], code: w.code[word[i]], at: () => ({ x: list[i].sign.x, y: list[i].sign.y }) }, "echo");
                io.key = (c) => {
                  const q = word.findIndex((x) => w.code[x] === c);
                  if (q >= 0) ok(q);
                };
                io.down = (p) => {
                  const q = list.findIndex((z) => z.hit(p));
                  return q >= 0 && (ok(q), true);
                };
              });
              void ring(got, 0.4);
              if (got === i) continue;
              // not that one: the bird simply sings it once more
              good = false;
              await s.wait(0.5);
              aya.doubt();
              break;
            }
          }
          s.burst(bird.x, bird.y, 16, 260);
          w.party(0);
          await s.wait(0.6);
        }
        quiet();
        list.forEach((q) => q.light());
        sfx.lullaby();
        void s.tween(3, (k) => ((bird.x = x0 + 660 + k * 1300), (bird.y = H + 560 + k * 500))).then(stop);
      } };
    }

    // ---------------------------------------------------------------- mouse wheel (or a finger that turns): wind the basket up
    case "wheel": {
      const X = x0 + 330;
      const rope = new Sprite(s, await s.tex("./assets/img/1fab5.webp"), X, H, 10, 2200, 214, 0);
      rope.alpha = 0;
      const basket = await pic("1f9fa", X, H - 6, 330, 310, 0.06);
      return { stage: null, edge: x0 + 120, play: async () => {
        w.free(false);
        await aya.runTo(x0 + 130, 430);
        await aya.jump(() => ({ x: X, y: H + 62 }), 200);
        let up = 0;
        let to = 0;
        aya.ride = () => ({ x: X, y: H + 62 + up });
        const bed = s.on((t, dt) => {
          up = lerp(up, to, 1 - Math.exp(-dt * 6));
          basket.y = H - 6 + up;
          basket.place(1, 1, 0.02 * Math.sin(t * 2));
          s.aim = X + 120;
          s.lowAim = H - 240 + up * 0.8;
        });
        w.ask({ kind: "wheel", at: { x: X, y: H + 200 } }, "wheel");
        let click = 0;
        const turn = (d: number) => {
          to = Math.min(g.H1 - H + 30, to + Math.min(60, Math.abs(d)));
          if (to - click > 45) (click = to), sfx.plank();
        };
        await new Promise<void>((ok) => {
          let last: Point | null = null;
          io.wheel = (d) => turn(d * 0.5);
          io.down = (p) => ((last = p), true);
          // on the glass: any round or up-and-down movement winds it
          io.move = (p) => {
            if (!last) return;
            turn(Math.hypot(p.x - last.x, p.y - s.low - (last.y - s.low)) * 0.4);
            last = p;
          };
          io.up = () => (last = null);
          s.on(() => up > g.H1 - H + 22 && (ok(), true));
        });
        quiet();
        await aya.jump(() => ({ x: g.end, y: g.H1 }), 120);
        bed();
        w.free(true);
        w.party(1, 0);
      } };
    }

    // ---------------------------------------------------------------- pen: press softly, press hard
    case "press": {
      const from = { x: x0 + 90, y: H + 190 };
      const at = [{ x: x0 + 360, y: H + 380, big: false }, { x: x0 + 640, y: H + 300, big: true }, { x: x0 + 920, y: H + 430, big: false }, { x: x0 + 1170, y: H + 560, big: true }];
      const kite = await pic("1fa81", from.x, from.y, 210, 300, 0.5);
      const stars = await Promise.all(at.map((q) => pic("2b50", q.x, q.y, [76, 150, 92, 176][at.indexOf(q)], 290, 0.5)));
      const trail = Array.from({ length: 150 }, () => {
        const l = s.light(0, 0, 60, 280, 0xbfe6ff);
        l.alpha = 0;
        return l;
      });
      return { stage: [x0 + 600, H - 240], edge: x0 + 10, play: async () => {
        const hit = at.map(() => false);
        let pts: (Point & { r: number })[] = [];
        let wide = 0.4;
        let down = false;
        const stop = s.on((t) => {
          stars.forEach((q, i) => !hit[i] && q.place(1 + 0.07 * Math.sin(t * (at[i].big ? 2 : 5)), 1 + 0.07 * Math.sin(t * (at[i].big ? 2 : 5))));
          trail.forEach((l, i) => {
            const p = pts[pts.length - 1 - i];
            l.alpha = p ? 0.75 * (1 - i / 150) : 0;
            if (p) Object.assign(l, { x: p.x, y: p.y, w: p.r, h: p.r }), l.place();
          });
          const e = pts.at(-1) ?? from;
          kite.x = lerp(kite.x, e.x, 0.16);
          kite.y = lerp(kite.y, e.y + 30, 0.16);
          kite.place(0.8 + wide * 0.5, 0.8 + wide * 0.5, clamp((e.x - kite.x) * -0.004, -0.5, 0.5) + 0.06 * Math.sin(t * 3));
        });
        w.ask({ kind: "draw", path: [from, ...at].flatMap((a, i, l) => (i ? Array.from({ length: 9 }, (_, k) => ({ x: lerp(l[i - 1].x, a.x, (k + 1) / 9), y: lerp(l[i - 1].y, a.y, (k + 1) / 9) })) : [a])) }, "press");
        await new Promise<void>((ok) => {
          let was = { x: 0, y: 0, t: 0 };
          io.down = (p) => {
            if (p.x < x0 - 200) return false;
            down = true;
            was = { ...p, t: performance.now() };
            return true;
          };
          io.move = (p, e) => {
            if (!down || (e.pointerType === "mouse" && !e.buttons)) return;
            const now = performance.now();
            const v = far(p, was) / Math.max(8, now - was.t);
            was = { ...p, t: now };
            // the pen knows how hard it is pressed; a finger and a mouse do not: there slow means strong
            wide = lerp(wide, e.pointerType === "pen" ? clamp(e.pressure * 1.25, 0.05, 1) : clamp(1.1 - v * 0.45, 0.1, 1), 0.25);
            if (far(p, pts.at(-1) ?? { x: -1e9, y: 0 }) > 9) pts.push({ ...p, r: 40 + wide * 190 });
            at.forEach((q, i) => {
              if (hit[i] || far(p, q) > 105) return;
              hit[i] = true;
              // the right strength makes it ring fuller; the other one is good too
              const fits = q.big === wide > 0.5;
              sfx.bell(i);
              if (fits) sfx.chime();
              s.burst(q.x, q.y, fits ? 30 : 10, fits ? 380 : 180);
              void s.tween(0.6, (k) => ((stars[i].alpha = 1 - k), stars[i].place(1 + k, 1 + k, k * 2)));
              if (hit.every(Boolean)) ok();
            });
          };
          io.up = () => (down = false);
        });
        quiet();
        sfx.done();
        w.party(0, 1, 2, 3);
        pts = pts.slice(-60);
        const [kx, ky] = [kite.x, kite.y];
        stop();
        void s.tween(3.2, (k) => {
          Object.assign(kite, { x: kx + k * 900, y: ky + k * 620 + Math.sin(k * 14) * 30 });
          kite.place(1 - k * 0.4, 1 - k * 0.4, Math.sin(k * 12) * 0.2);
          trail.forEach((l) => (l.alpha *= 0.94));
        }).then(() => ((kite.alpha = 0), trail.forEach((l) => (l.alpha = 0))));
      } };
    }

    // ---------------------------------------------------------------- pen: round and round, the hand learns circles
    case "spin": {
      const C = { x: x0 + 560, y: H + 190 };
      const ball = await pic("1fa80", C.x, C.y, 360, 300, 0.5);
      ball.place(0.45, 0.45);
      const trail = Array.from({ length: 60 }, () => {
        const l = s.light(0, 0, 80, 299, 0xffb0a0);
        l.alpha = 0;
        return l;
      });
      return { stage: [x0 + 520, H - 240], edge: x0 + 160, play: async () => {
        w.cat.goal = x0 + 330;
        let sum = 0;
        let last: number | null = null;
        let pts: Point[] = [];
        const TURNS = Math.PI * 2 * 4;
        const stop = s.on((t) => {
          const k = Math.min(1, Math.abs(sum) / TURNS);
          const z = 0.45 + 0.55 * k + 0.02 * Math.sin(t * 3);
          ball.place(z, z, sum);
          trail.forEach((l, i) => {
            // until she begins a light shows the circle
            const p = pts.length ? pts[pts.length - 1 - i] : sum ? undefined : { x: C.x + Math.cos(-t * 3 + i * 0.05) * 230, y: C.y + Math.sin(-t * 3 + i * 0.05) * 230 };
            l.alpha = p && p.y > H - 40 ? 0.8 * (1 - i / 60) : 0;
            if (p) Object.assign(l, p), l.place();
          });
        });
        w.ask({ kind: "spin", at: C, r: 180 }, "spin");
        await new Promise<void>((ok) => {
          let note = 0;
          io.down = (p) => {
            if (far(p, C) > 420) return false;
            last = Math.atan2(p.y - C.y, p.x - C.x);
            pts = [p];
            return true;
          };
          io.move = (p, e) => {
            if (last === null || (e.pointerType === "mouse" && !e.buttons)) return;
            if (far(p, C) < 36) return;
            const a = Math.atan2(p.y - C.y, p.x - C.x);
            let d = a - last;
            if (d > Math.PI) d -= Math.PI * 2;
            if (d < -Math.PI) d += Math.PI * 2;
            last = a;
            sum += d;
            pts.push(p);
            if (Math.abs(sum) > (note + 1) * 2.1) note++, sfx.note(note % 8);
            if (Math.abs(sum) >= TURNS) ok();
          };
          io.up = () => ((last = null), (pts = []));
        });
        stop();
        trail.forEach((l) => (l.alpha = 0));
        quiet();
        sfx.done();
        w.say("spin2");
        w.cat.goal = null;
        // it rolls away and the cat has something to run after
        const r = sum;
        void s.tween(2.6, (k) => {
          const e = 1 - (1 - k) ** 2;
          Object.assign(ball, { x: C.x + e * 1300, y: H + 168 + Math.abs(Math.sin(k * 9)) * 40 * (1 - k) });
          ball.place(1, 1, r - e * 8);
          w.cat.goal = ball.x - 200;
        }).then(() => ((w.cat.goal = null), w.party(3)));
      } };
    }

    // ---------------------------------------------------------------- keyboard: left hand, right hand; an obstacle course, every thing is passed in its own way
    case "hands": {
      const word = ["А", "О", "В", "Л", "С", "Т"];
      const p = row([x0 + 190, 112, "stump"], [x0 + 530, 92, "log-1"], [x0 + 880, 150, "mushroom-2"], [x0 + 1170, 290, "stone-1"], [x0 + 1470, 158, "turtle"], [x0 + 2060, 128, "stone-3"]);
      const list = await build(s, p, word, w.held);
      const gift = await pic("1f370", g.end + 130, H, 170, 297);
      const along = { y: () => list[1].at().y, sway: 0.13 };
      const ways: (() => Promise<void>)[] = [
        () => aya.jump(list[0].at),
        // along the trunk, heel to toe
        async () => {
          await aya.jump(() => ({ x: list[1].x - 130, y: along.y() }), 80);
          await aya.runTo(list[1].x + 120, 150, along);
          aya.ride = () => ({ x: list[1].x + 120, y: along.y() });
        },
        // the cap throws her up once more
        async () => {
          await aya.jump(list[2].at);
          list[2].feel.touch(4);
          await aya.jump(list[2].at, 250);
          list[2].feel.touch(3);
        },
        // too high for a leap: hands first
        () => aya.grab(list[3].at),
        // down on the back of the turtle, and it carries her on
        async () => {
          await aya.jump(list[4].at, 70);
          const q = p.stops[4];
          const x = q.x;
          await s.tween(2.8, (k) => {
            q.x = x + 330 * soft(k);
            q.y = H + 158 + Math.abs(Math.sin(k * 16)) * 7;
          });
        },
        async () => {
          await aya.jump(list[5].at, 120);
          await aya.act("dance");
        },
      ];
      return { stage: null, edge: x0 - 20, play: async () => {
        w.free(false);
        caps4(word, (x) => io.key?.(w.code[x]));
        const eye = s.on((t) => {
          s.aim = aya.x + 260;
          s.lowAim = H - 240;
          gift.place(1 + 0.02 * Math.sin(t * 3), 1 + 0.02 * Math.sin(t * 3));
        });
        for (const [i, st] of list.entries()) {
          const since = s.t;
          const beat = s.on((t) => void ((st.glow.alpha = 0.4 + 0.25 * Math.sin(t * 3.4)), st.sign.mesh.scale.multiplyScalar(1 + 0.07 * Math.sin(t * 3.4))));
          w.cap(i)?.classList.add("glow");
          await new Promise<void>((ok) => {
            w.ask({ kind: "key", sign: word[i], code: w.code[word[i]], at: () => ({ x: st.sign.x, y: st.sign.y }) }, i % 2 ? "handR" : "handL");
            io.key = (c) => {
              if (c === w.code[word[i]]) ok();
              else if (/^Key/.test(c) && s.t - since > 0.15) sfx.wrong();
            };
            io.down = (q) => st.hit(q) && (ok(), true);
          });
          w.ask(null);
          io.key = io.down = null;
          beat();
          w.cap(i)?.classList.remove("glow");
          w.cap(i)?.classList.add("done");
          st.light();
          sfx.note(i + 1);
          await ways[i]();
          st.feel.touch(2);
        }
        quiet();
        await aya.jump(() => ({ x: g.end - 30, y: H }), 90);
        aya.ride = null;
        eye();
        w.say("hands2");
        w.free(true);
        w.party(3, 1, 0, 2);
      } };
    }

    // ---------------------------------------------------------------- keyboard: take away what is wrong and put the right one
    case "erase": {
      const want = ["У", "Т", "К", "А"];
      const list = await build(s, g.plan!, ["У", "Т", "О", "М"], w.held);
      const duck = await pic("1f986", g.end + 230, g.H1, 215, 297);
      return { stage: [x0 + 600, H - 395], edge: x0 - 55, play: async () => {
        let have = 4;
        const good = () => Math.min(have, [0, 1].filter((i) => i < have).length);
        const fixed = [true, true, false, false];
        const put = (i: number, on: boolean, c?: string) => {
          const q = list[i];
          if (c) q.sign.mesh.material.map = sign(c, LOOK.bark);
          void s.tween(0.45, (k) => {
            const e = on ? k : 1 - k;
            q.near.alpha = q.sign.alpha = e;
            q.sink = (1 - e) * 120;
          });
          if (on) s.burst(q.x, q.y, 12, 200);
          else s.burst(q.x, q.y - 40, 8, 160);
        };
        const stop = s.on((t) => {
          duck.place(1, 1 + 0.02 * Math.sin(t * 2), 0.04 * Math.sin(t * 1.4));
          // what is right shines, what does not belong there is softly red, and the last of these trembles
          list.forEach((q, i) => {
            const on = i < have;
            q.glow.mesh.material.color.set(fixed[i] ? 0xa8e05a : 0xff6a55);
            q.glow.alpha = !on ? 0 : fixed[i] ? 0.34 : i === have - 1 ? 0.62 + 0.25 * Math.sin(t * 4) : 0.5;
            q.sign.mesh.material.color.set(fixed[i] ? 0xffffff : 0xff8f7d);
            if (on && !fixed[i] && i === have - 1) q.sign.mesh.rotation.z += 0.07 * Math.sin(t * 16);
          });
        });
        void good;
        w.strip([...want, "⌫"], (x) => io.key?.(x === "⌫" ? "Backspace" : w.code[x]));
        w.keysAway(false);
        await new Promise<void>((ok) => {
          const ask = () => {
            const bad = have && !fixed[have - 1];
            [0, 1, 2, 3].forEach((i) => (w.cap(i)?.classList.toggle("done", i < have && fixed[i]), w.cap(i)?.classList.toggle("glow", !bad && i === have)));
            // as long as something is to be rubbed out, only one key is asked for
            [2, 3].forEach((i) => w.cap(i)?.classList.toggle("rest", !!bad));
            w.cap(4)?.classList.toggle("glow", !!bad);
            w.ask({ kind: "caps", list: [bad ? "⌫" : want[have]] }, bad ? "erase" : "erase2");
          };
          ask();
          io.key = (c) => {
            if (c === "Backspace") {
              if (!have || fixed[have - 1]) return;
              put(--have, false);
              sfx.pop();
            } else if (/^(Key|Bracket|Semi|Quote|Comma|Period)/.test(c)) {
              // not yet: no sound of a mistake, the key that helps shows itself once more
              if (have && !fixed[have - 1]) return w.cap(4)?.animate([{ transform: "scale(1)" }, { transform: "scale(1.16)" }, { transform: "scale(1)" }], 320), undefined;
              if (c !== w.code[want[have]]) return w.cap(have)?.animate([{ transform: "scale(1)" }, { transform: "scale(1.16)" }, { transform: "scale(1)" }], 320), undefined;
              fixed[have] = true;
              put(have, true, want[have]);
              sfx.note(++have);
              if (have === 4) return ok();
            } else return;
            ask();
          };
          io.down = (p) => {
            if (!have || fixed[have - 1] || !list[have - 1].hit(p)) return false;
            io.key?.("Backspace");
            return true;
          };
        });
        quiet();
        w.free(false);
        await s.wait(0.6);
        if (Math.abs(aya.x - x0) > 240) await aya.runTo(x0 - 60, 600);
        for (const q of list) q.light(), await aya.jump(q.at), q.feel.touch(2);
        await aya.jump(() => g.plan!.land, 90);
        stop();
        w.free(true);
        sfx.done();
        // the duck from the word walks off ahead of her
        const x = duck.x;
        void s.tween(4, (k) => ((duck.x = x + k * 1500), (duck.y = g.H1 + Math.abs(Math.sin(k * 40)) * 9), duck.place(1, 1, 0.06 * Math.sin(k * 40)))).then(() => (duck.alpha = 0));
        w.party(1, 0);
      } };
    }

    // ---------------------------------------------------------------- pen or mouse: fill a wing with colour
    case "paint": {
      // painted white, with a mask that knows its four wings
      const N = 448;
      const read = async (id: string) => {
        const k = Object.assign(document.createElement("canvas"), { width: N, height: N });
        const q = k.getContext("2d", { willReadFrequently: true })!;
        q.imageSmoothingEnabled = !id.startsWith("mask");
        q.drawImage((await s.tex(`./assets/forest/butterfly-big/${id}.webp`)).image as HTMLImageElement, 0, 0, N, N);
        return [k, q, q.getImageData(0, 0, N, N)] as const;
      };
      const wings = (d: ImageData) => Int8Array.from({ length: N * N }, (_, i) => {
        const [r, g2, bl, al] = [d.data[i * 4] > 127, d.data[i * 4 + 1] > 127, d.data[i * 4 + 2] > 127, d.data[i * 4 + 3] > 127];
        return !al ? -1 : r && g2 ? 3 : r ? 0 : g2 ? 1 : bl ? 2 : -1;
      });
      const [cv, c, now] = await read("blank-open");
      const which = wings((await read("mask-open"))[2]);
      const px = new Uint8ClampedArray(now.data);
      const others = await Promise.all(["half", "shut"].map(async (m) => ({ pic: await read(`blank-${m}`), which: wings((await read(`mask-${m}`))[2]) })));
      const map = new THREE.CanvasTexture(cv);
      map.colorSpace = THREE.SRGBColorSpace;
      const C = { x: x0 + 640, y: H + 420 };
      const S = 690;
      const fly = new Sprite(s, map, C.x, C.y, S, S, 300, 0.5);
      // four flowers for four wings, and every choice is right
      const pots = await Promise.all(([[1, 165, "#f0503f", 262], [2, 315, "#ffd23c", 236], [4, 965, "#a98be6", 270], [3, 1120, "#62b4f0", 246]] as const).map(async ([id, d, col, h]) => {
        const t = await s.tex(`./assets/forest/petals-pot-${id}.webp`);
        const m = (points as unknown as Record<string, { size: number[]; base: number }>)[`petals-pot-${id}`];
        return { sp: new Sprite(s, t, x0 + d, H - 8, (h * m.size[0]) / m.size[1], h, 302, 1 - m.base / m.size[1]), col: new THREE.Color(col).convertLinearToSRGB() };
      }));
      const cells = new Set<number>();
      for (let y = 8; y < N; y += 16) for (let x = 8; x < N; x += 16) if (which[y * N + x] >= 0) cells.add((y >> 4) * 28 + (x >> 4));
      const all = cells.size;
      const wing = (x: number, y: number) => (x < 0 || y < 0 || x >= N || y >= N ? -1 : which[(y | 0) * N + (x | 0)]);
      const ofWing = (c: number) => wing((c % 28) * 16 + 8, ((c / 28) | 0) * 16 + 8);
      const sizes = [0, 1, 2, 3].map((n) => [...cells].filter((c) => ofWing(c) === n).length);
      return { stage: [x0 + 640, H - 200], edge: x0 + 90, play: async () => {
        let col = pots[0].col;
        let pot = 0;
        const stop = s.on((t) => {
          fly.place(1 + 0.012 * Math.sin(t * 2.2), 1);
          pots.forEach((q, i) => q.sp.place(i === pot ? 1.1 + 0.04 * Math.sin(t * 4) : 1, i === pot ? 1.1 + 0.04 * Math.sin(t * 4) : 1, 0.04 * Math.sin(t * 1.5 + i)));
        });
        w.ask({ kind: "scrub", at: { x: C.x - 160, y: C.y + 130 }, r: S * 0.2 }, "paint");
        const done = [false, false, false, false];
        const used = new Set<number>();
        const tint: THREE.Color[] = [];
        const dab = (p: Point, only: number, r = 38) => {
          if (only < 0) return;
          const [cx, cy] = [((p.x - C.x) / S + 0.5) * N, (0.5 - (p.y - C.y) / S) * N];
          const [ax, ay, bx, by] = [Math.max(0, cx - r) | 0, Math.max(0, cy - r) | 0, Math.min(N - 1, cx + r) | 0, Math.min(N - 1, cy + r) | 0];
          if (bx <= ax || by <= ay) return;
          for (let y = ay; y <= by; y++) for (let x = ax; x <= bx; x++) {
            const d = Math.hypot(x - cx, y - cy) / r;
            const i = (y * N + x) * 4;
            if (d > 1 || wing(x, y) !== only) continue;
            const a = Math.min(1, (1 - d) * 2.4);
            const l = px[i] / 240;
            for (const [j, v] of [col.r, col.g, col.b].entries()) now.data[i + j] = lerp(now.data[i + j], Math.min(255, v * 255 * l), a);
            if (d < 0.9) cells.delete((y >> 4) * 28 + (x >> 4));
          }
          c.putImageData(now, 0, 0, ax, ay, bx - ax + 1, by - ay + 1);
          map.needsUpdate = true;
        };
        await new Promise<void>((ok) => {
          let last: Point | null = null;
          let mine = -1;
          let picked = false;
          const at = (p: Point) => wing(((p.x - C.x) / S + 0.5) * N, (0.5 - (p.y - C.y) / S) * N);
          const take = (i: number) => ((pot = i), (col = pots[i].col), s.burst(pots[i].sp.x, H + 190, 10, 180));
          // the whole wing takes the colour when most of it is done: it is not about patience
          const check = () => {
            const left = [...cells].filter((c) => ofWing(c) === mine);
            if (mine < 0) return;
            tint[mine] = col;
            if (done[mine] || left.length > sizes[mine] * 0.3) return;
            done[mine] = true;
            used.add(pot);
            for (const q of left) dab({ x: C.x + (((q % 28) * 16 + 8) / N - 0.5) * S, y: C.y - (((q / 28) | 0) * 16 + 8 - N / 2) / N * S }, mine, 30);
            sfx.note(done.filter(Boolean).length);
            s.burst(C.x + (mine % 2 ? 150 : -150), C.y + (mine < 2 ? 130 : -130), 18, 260);
            // the same stroke may go on into the next wing
            mine = -1;
            picked = false;
            if (done.every(Boolean)) return ok();
            const next = pots.findIndex((_, i) => !used.has(i));
            if (next >= 0) take(next);
            const w0 = done.indexOf(false);
            w.ask({ kind: "scrub", at: { x: C.x + (w0 % 2 ? 160 : -160), y: C.y + (w0 < 2 ? 130 : -120) }, r: S * 0.2 }, "paint");
          };
          io.down = (p) => {
            const i = at(p) >= 0 ? -1 : pots.findIndex((q) => Math.abs(p.x - q.sp.x) < 75 && p.y < H + 250 && p.y > H - 40);
            if (i >= 0) return take(i), (picked = true), sfx.pop(), true;
            if (far(p, C) > S * 0.85) return false;
            last = p;
            // a finished wing keeps its colour, unless she has taken another one on purpose
            mine = at(p);
            if (mine >= 0 && done[mine] && !picked) mine = -1;
            dab(p, mine);
            check();
            return true;
          };
          io.move = (p, e) => {
            if (!last || (e.pointerType === "mouse" && !e.buttons)) return;
            if (mine < 0) {
              const on = at(p);
              if (on >= 0 && !done[on]) mine = on;
            }
            const n = Math.ceil(far(p, last) / 24);
            for (let i = 1; i <= n; i++) dab({ x: lerp(last.x, p.x, i / n), y: lerp(last.y, p.y, i / n) }, mine);
            if (Math.random() < 0.12) sfx.draw(1 - cells.size / all);
            last = p;
            check();
          };
          io.up = () => (last = null);
        });
        quiet();
        stop();
        sfx.done();
        s.burst(C.x, C.y, 40, 480);
        w.say("paint2");
        // the other two positions of its wings get the same colours
        const maps = [map, ...others.map(({ pic: [k, q, d], which: m }) => {
          for (let i = 0; i < N * N; i++) if (m[i] >= 0) {
            const l = d.data[i * 4] / 240;
            const v = tint[m[i]];
            d.data[i * 4] = v.r * 255 * l, d.data[i * 4 + 1] = v.g * 255 * l, d.data[i * 4 + 2] = v.b * 255 * l;
          }
          q.putImageData(d, 0, 0);
          const x = new THREE.CanvasTexture(k);
          x.colorSpace = THREE.SRGBColorSpace;
          return x;
        })];
        hers = [maps[0], maps[1]];
        const beat = (t: number) => void (fly.mesh.material.map = maps[[0, 1, 2, 1][Math.floor(t * 13) % 4]]);
        // alive: it beats its wings, shrinks to its own size and goes with her
        void s.tween(2.4, (k) => {
          Object.assign(fly, { x: lerp(C.x, aya.x + 190, soft(k)), y: lerp(C.y, aya.y + 400, soft(k)) + Math.sin(k * 9) * 60 });
          const z = lerp(1, 0.22, soft(k));
          beat(k * 2.4);
          fly.place(z, z, 0.2 * Math.sin(k * 8));
        }).then(() => s.on((t, dt) => {
          fly.x = lerp(fly.x, aya.x + 190 * aya.side + Math.sin(t * 1.1) * 60, 1 - Math.exp(-dt * 2));
          fly.y = lerp(fly.y, aya.y + 400 + Math.sin(t * 1.9) * 40, 1 - Math.exp(-dt * 2));
          beat(t);
          fly.place(0.22, 0.22, 0.15 * Math.sin(t * 2));
        }));
        w.party(0, 2);
      } };
    }

    // ---------------------------------------------------------------- mouse or pen: lead steadily along a winding way
    case "maze": {
      const pts: Point[] = Array.from({ length: 90 }, (_, i) => ({ x: x0 + 190 + (i / 89) * 900, y: H + 330 + Math.sin((i / 89) * Math.PI * 3) * 190 }));
      const dots = pts.map((p) => {
        const l = s.light(p.x, p.y, 64, 240, 0xcfe7ff);
        l.alpha = 0;
        return l;
      });
      const end = { x: x0 + 1210, y: H + 330 };
      const lamp = await pic("1f3ee", end.x, end.y, 270, 241, 0.5);
      const shine = s.light(end.x, end.y, 620, 239);
      shine.alpha = 0;
      const bee = s.light(pts[0].x, pts[0].y, 230, 300, 0xffd76a);
      bee.alpha = 0;
      return { stage: [x0 + 620, H - 240], edge: x0 + 20, play: async () => {
        let n = 0;
        let ptr: Point | null = null;
        await s.tween(0.6, (k) => (bee.alpha = k));
        w.ask({ kind: "draw", path: [...pts, end] }, "maze");
        await new Promise<void>((ok) => {
          io.down = (p) => (p.x < x0 - 200 ? false : ((ptr = p), true));
          io.move = (p) => (ptr = p);
          let d = { x: 0, y: 0 };
          s.on((t, dt) => {
            lamp.place(1, 1, 0.03 * Math.sin(t * 1.3));
            dots.forEach((l, i) => {
              const on = i < n;
              l.mesh.material.color.set(on ? 0xffc95a : 0xcfe7ff);
              l.alpha = on ? 0.8 : 0.4 + 0.4 * Math.max(0, Math.sin(t * 4 - (i - n) * 0.35)) * (i < n + 18 ? 1 : 0);
              l.place();
            });
            if (ptr) {
              // it keeps to the way; the farther the hand is from it, the slower it goes, but it is never thrown back
              const near = pts.slice(n, n + 9).map((p, i) => ({ i: n + i, d: far(p, ptr!) })).sort((a, b) => a.d - b.d)[0];
              if (near && near.d < 130 && near.i > n) {
                n = Math.min(near.i, n + Math.ceil(dt * 70));
                if (n % 11 === 0) sfx.note(Math.floor(n / 11));
              }
              d = { x: clamp(ptr.x - pts[n].x, -44, 44), y: clamp(ptr.y - pts[n].y, -44, 44) };
            }
            bee.x = lerp(bee.x, pts[n].x + d.x, 1 - Math.exp(-dt * 12));
            bee.y = lerp(bee.y, pts[n].y + d.y + Math.sin(t * 5) * 5, 1 - Math.exp(-dt * 12));
            bee.place(1 + 0.08 * Math.sin(t * 9), 1 + 0.08 * Math.sin(t * 9));
            if (n < pts.length - 3) return;
            ok();
            return true;
          });
        });
        quiet();
        const [bx, by] = [bee.x, bee.y];
        await s.tween(0.5, (k) => ((bee.x = lerp(bx, end.x, k)), (bee.y = lerp(by, end.y, k)), bee.place()));
        sfx.bell(4);
        s.burst(end.x, end.y, 34, 420);
        void s.tween(0.8, (k) => ((shine.alpha = 0.9 * k), (bee.alpha = 1 - k)));
        s.on((t) => lamp.place(1, 1, 0.03 * Math.sin(t * 1.3)));
        w.party(0, 1);
      } };
    }

    // ---------------------------------------------------------------- mouse: knock twice; home
    case "knock": {
            const M = (points as unknown as { home: Record<string, { size: number[]; top: number; door: number[]; step: number[] }> }).home["home-1"];
      // one picture: the forest turf under her feet, the glade going back from it, the house in its depth;
      // it continues the strip of the ground, so its soles' line is the one of the strip
      const line = M.top + 84;
      const X = glade(x0) + M.size[0] / 2;
      const spot = (px: number, py: number): Point => ({ x: glade(x0) + px, y: H + line - py });
      const [shut, open] = await Promise.all(["home-1", "home-1-open"].map(async (id, i) => {
        const q = new Sprite(s, await s.tex(`./assets/forest/home/${id}.webp`), X, H, M.size[0], M.size[1], 200 + i * 0.1, 1 - line / M.size[1]);
        q.place();
        return q;
      }));
      open.alpha = 0;
      const door = spot((M.door[0] + M.door[2]) / 2, (M.door[1] + M.door[3]) / 2);
      const call = s.light(door.x, door.y, 420, 202);
      const shine = s.light(door.x, door.y, 1100, 202.1);
      call.alpha = shine.alpha = 0;
      const S = (points as unknown as { sister: { tall: number; stride: number[] } }).sister;
      const steps = Array.from({ length: 8 }, (_, i) => `walk-${i + 1}`);
      const TALL = 400;
      const sis = await actor(s, "sister", ["stand", ...steps], door.x, H, (TALL * 880) / S.tall / 1.5, 203);
      sis.alpha = 0;

      // to the right of the house the same glade goes on: the table, five seats, each of another stump
      const B = (points as unknown as { home: Record<string, { size: number[]; base: number; seat: number[]; top: number[]; back: number; pie: number[] }> }).home;
      const more = B["glade-more"];
      const end = glade(x0) + M.size[0];
      new Sprite(s, await s.tex("./assets/forest/home/glade-more.webp"), end + more.size[0] / 2 - 1, H, more.size[0], more.size[1], 200.2, 1 - line / more.size[1]).place();
      const T = end + 380;
      const SIZE = 0.7;
      const tb = B["tea-table"];
      const low = H + 20;
      const [bare, laid] = await Promise.all(["tea-table", "tea-table-pie"].map(async (id, i) => {
        const q = new Sprite(s, await s.tex(`./assets/forest/home/${id}.webp`), T, low, tb.size[0] * SIZE, tb.size[1] * SIZE, 210 + i * 0.1, 1 - tb.base / tb.size[1]);
        q.place();
        return q;
      }));
      laid.alpha = 0;
      const back = low + (tb.base - tb.back) * SIZE;
      const DEEP = 150;
      // where every paw lies, and the stump under everyone
      const places = [
        { pal: w.hare, paw: { x: T - 352, y: low + 160 }, base: H + 30, order: 211, run: 70, id: 1 },
        { pal: w.cat, paw: { x: T - 212, y: back + 8 }, base: H + DEEP, order: 208, run: 120, id: 2 },
        { pal: w.chick, paw: { x: T - 14, y: back + 8 }, base: H + DEEP, order: 208.2, run: 120, id: 3 },
        { pal: w.duck, paw: { x: T + 300, y: back + 8 }, base: H + DEEP, order: 208.4, run: 120, id: 5 },
      ];
      const seats = await Promise.all(places.map(async (p) => {
        const at = p.pal.tea(p.paw, p.order, p.run)!;
        const m = B[`stool-${p.id}`];
        const k = (at.y - p.base) / (m.base - m.seat[1]);
        new Sprite(s, await s.tex(`./assets/forest/home/stool-${p.id}.webp`), at.x + (m.size[0] / 2 - m.seat[0]) * k, p.base, m.size[0] * k, m.size[1] * k, p.order - 0.1, 1 - m.base / m.size[1]).place();
        return at;
      }));
      const wider = (points as unknown as { sister: { more: Record<string, { size: number[]; foot: number[]; ground: number }> } }).sister.more;
      const tall = (TALL * 880) / S.tall / 1.5;
      const px = TALL / S.tall;
      const giving = await actor(s, "sister", ["put-1", "put-2", "put-3", "put-4"], 0, H, tall, 295, wider["put-1"]);
      // the album in which the sister has drawn the whole tale
      const A = (points as unknown as { album: { size: number[]; pages: Record<string, { at: number[]; size: number[] }>; butterflies: { at: number[]; size: number; turn: number; pose: string }[] } }).album;
      const book = async (T0: number, L0: number) => {
        const k = Math.min((s.vw * 0.94) / A.size[0], (s.vh * 0.93) / A.size[1]);
        const at = ([px, py]: number[]): Point => ({ x: T0 + (px - A.size[0] / 2) * k, y: L0 + (A.size[1] / 2 - py) * k });
        const put = (t: THREE.Texture, c: number[], wd: number, ht: number, order: number) => {
          const p = at(c);
          const q = new Sprite(s, t, p.x, p.y, wd * k, ht * k, order, 0.5);
          q.alpha = 0;
          return q;
        };
        const img = (n: string) => s.tex(`./assets/forest/album/${n}.webp`);
        const open0 = put(await img("open"), [A.size[0] / 2, A.size[1] / 2], A.size[0], A.size[1], 505);
        const tales = await Promise.all(Object.entries(A.pages).map(async ([id, p]) => {
          const mid = [p.at[0] + p.size[0] / 2, p.at[1] + p.size[1] / 2];
          const [lead, full] = await Promise.all([img(`${id}-pencil`), img(id)]);
          return { id, mid: at(mid), w: p.size[0] * k, h: p.size[1] * k, lead: put(lead, mid, p.size[0], p.size[1], 506), full: put(full, mid, p.size[0], p.size[1], 507), done: false };
        }));
        const wings = await Promise.all(["open", "half"].map((n) => s.tex(`./assets/forest/butterfly-big/blank-${n}.webp`)));
        const flies = A.butterflies.map((b) => ({ b, sp: put(wings[b.pose === "open" ? 0 : 1], b.at, b.size, b.size, 508) }));
        return { open0, tales, flies };
      };
      // loaded beforehand, so that nothing stutters when it is opened
      const album = await book(T, H - 200 + s.vh / 2);
      const strides = Array.from({ length: 8 }, (_, i) => `free-${i + 1}`);
      const light = await actor(s, "sister", ["free", ...strides], 0, H, tall, 295);
      const SEAT = { x: T + 505, y: H + 4 };
      const sitting = await actor(s, "sister", ["down-1", "down-2", "sit"], SEAT.x, SEAT.y, tall, 211.5, wider.sit);
      // her own stool waits for her at the table
      const stool = await actor(s, "sister", ["stool"], SEAT.x, SEAT.y, tall, 211.4, wider.sit);
      stool.place(-1, 1);
      // Aya's place is behind the table, between the chick and the duck: a light stool, and later her own cup
      const girl = { size: [900, 1100], ground: 1040 };
      const HIGH = (1100 * 285) / (0.838 * 1100) / 1.5;
      const perch = await actor(s, "aya/tea", ["stool"], T + 92, H + DEEP, HIGH, 208.25, girl);
      const sips = await actor(s, "aya/tea", ["sit-1", "sit-2"], T + 92, H + DEEP, HIGH, 208.3, girl);
      sips.alpha = 0;
      perch.place();
      const hug = await actor(s, "sister", ["hug-1", "hug-2"], 0, H, tall, 300, wider["hug-1"]);
      light.alpha = giving.alpha = sitting.alpha = hug.alpha = 0;

      return { stage: [x0 + 640, H - 200], edge: x0 + 110, play: async () => {
        w.ask({ kind: "click", at: door }, "knock");
        const beat = s.on((t) => ((call.alpha = 0.55 + 0.3 * Math.sin(t * 3.2)), call.place(1 + 0.06 * Math.sin(t * 3.2), 1.3 + 0.06 * Math.sin(t * 3.2))));
        await new Promise<void>((ok) => {
          io.down = (p) => {
            if (Math.abs(p.x - door.x) > 190 || Math.abs(p.y - door.y) > 260) return false;
            s.burst(p.x, p.y, 8, 160);
            ok();
            return true;
          };
        });
        beat();
        quiet();
        w.free(false);
        Pal.edge = Infinity;
        sfx.plank();
        void s.tween(0.5, (e) => (call.alpha = 0.6 * (1 - e)));
        // the door opens, and the light of the house falls on the path
        await s.tween(0.7, (e) => ((open.alpha = soft(e)), (shine.alpha = 0.5 * e), (s.dusk = 0.16 * e)));
        sfx.chime();
        sister.away();
        /** she walks: nearer and nearer she grows, and her feet stay where she has put them */
        let phase = 0;
        const pie = sis;
        const walk = async (to: Point, z0: number, z1: number, speed: number, sis = pie, all = steps, rest = "stand") => {
          const from = { x: sis.x, y: sis.y };
          const way = Math.hypot(to.x - from.x, to.y - from.y);
          let was = 0;
          await s.tween(way / speed, (e) => {
            const z = lerp(z0, z1, Math.min(1, e * 1.5));
            Object.assign(sis, { x: lerp(from.x, to.x, e), y: lerp(from.y, to.y, Math.min(1, e * 1.5)) });
            phase += ((e - was) * way) / ((S.stride[0] / S.tall) * TALL * z / 8);
            was = e;
            sis.alpha = Math.min(1, sis.alpha + 0.1);
            if (e > 0.55) sis.mesh.renderOrder = 295;
            sis.round(all, phase);
            sis.place(z, z);
          });
          sis.show(rest, 0.25);
        };
        // Aya runs to meet her at the path, the friends are around
        void aya.runTo(door.x + 420, 330).then(async () => {
          aya.side = -1;
          await s.wait(0.3);
          await aya.act("wave");
        });
        Object.assign(sis, spot(M.step[0], M.step[1] - 8));
        await walk({ x: door.x + 130, y: H - 4 }, ((M.door[3] - M.door[1]) * 0.9) / TALL, 1, 92);
        w.say("home");
        sfx.lullaby();
        const still = s.on((t) => sis.place(1, 1 + 0.006 * Math.sin(t * 2), 0.006 * Math.sin(t * 1.1)));
        await s.wait(0.8);
        w.party(0, 1, 2, 3);
        await s.wait(3.2);
        still();
        // all go to the table: behind it the glade rises a little
        w.over(T - 1000, T + 900, (x) => H + DEEP * soft(clamp((x - T + 1000) / 420, 0, 1)) * (1 - soft(clamp((x - T - 350) / 130, 0, 1))));
        s.aim = T;
        aya.depth(208.3);
        places.forEach((p, i) => void s.wait(0.3 + i * 0.55).then(seats[i].go));
        void aya.runTo(T + 92, 330);
        await walk({ x: T - 50, y: H - 46 }, 1, 1, 165);
        // the pie goes on the table under her own hands
        const m1 = wider["put-1"];
        Object.assign(giving, { x: sis.x + (m1.size[0] / 2 - m1.foot[0]) * px, y: sis.y });
        giving.place();
        giving.alpha = 1;
        sis.alpha = 0;
        await s.wait(0.25);
        giving.show("put-2", 0.7);
        await s.wait(0.9);
        sfx.plank();
        // from this picture on the pie belongs to the table, and her hands are empty
        giving.show("put-3", 0.35);
        void s.tween(0.35, (e) => (laid.alpha = e));
        s.burst(T + 24, back, 14, 200);
        await s.wait(0.9);
        bare.alpha = 0;
        giving.show("put-4", 0.6);
        await s.wait(0.9);
        for (let i = 0; i < 40 && !places.every((p) => p.pal.seated); i++) await s.wait(0.25);
        w.party(0, 1, 2, 3);
        await s.wait(0.7);
        // she goes round the table to the girl, and the girl runs out to her
        Object.assign(light, { x: sis.x, y: sis.y });
        light.place();
        light.alpha = 1;
        giving.alpha = 0;
        void aya.runTo(T + 530, 300).then(() => (aya.side = -1));
        s.on(() => aya.x > T + 365 && (aya.depth(300), true));
        await walk({ x: T + 380, y: H - 40 }, 1, 1, 175, light, strides, "free");
        await s.wait(0.5);
        // the next picture of the tale: the pie is on the table, and the two sisters have found each other
        await w.cut(() => {
          light.alpha = 0;
          aya.seen(false);
          Object.assign(hug, { x: T + 470, y: H - 30 });
          hug.alpha = 1;
          hug.place(-1, 1);
        });
        const warm = s.on((t) => hug.place(-1, 1 + 0.005 * Math.sin(t * 1.9), 0.008 * Math.sin(t * 1.1)));
        await s.wait(1.2);
        hug.show("hug-2", 0.5);
        s.burst(hug.x + 40, H + 330, 12, 150);
        await s.wait(3);
        // and the last one: everybody at the table
        await w.cut(() => {
          warm();
          hug.alpha = 0;
          sips.alpha = 1;
          Object.assign(light, { x: SEAT.x - 120 * px, y: SEAT.y });
          light.mesh.renderOrder = 211.5;
          light.show("free");
          light.place(-1, 1);
          light.alpha = 1;
        });
        // she sits down on her stool, and then she takes her cup
        await s.wait(0.7);
        light.alpha = stool.alpha = 0;
        sitting.alpha = 1;
        sitting.place(-1, 1);
        s.on((t) => sitting.place(-1, 1 + 0.005 * Math.sin(t * 1.9)));
        await s.wait(0.3);
        sitting.show("down-2", 0.4);
        await s.wait(0.9);
        sitting.show("sit", 0.6);
        // she drinks, puts the cup lower, looks at her sister, drinks again
        s.on((t) => (sips.show(t % 5.2 < 1.3 ? "sit-2" : "sit-1", 0.25), sips.place(1, 1 + 0.005 * Math.sin(t * 2.1))));
        w.party(0, 1, 2, 3);
        await s.wait(5.5);
        // the last page: the whole tale was drawn by the two of them together
        await w.cut(() => void (album.open0.alpha = 1));
        w.say("al0");
        for (const q of album.tales) {
          await s.tween(0.45, (e) => (q.lead.alpha = e));
          sfx.draw(0.5);
        }
        // she touches a story, it takes its colours, and the sister remembers it in one sentence
        let idle = 0;
        const next = () => album.tales.find((q) => !q.done);
        const ask = () => (next() ? w.ask({ kind: "click", at: next()!.mid }, "al") : w.ask(null));
        const paint = (q: (typeof album.tales)[number]) => {
          q.done = true;
          idle = 0;
          sfx.note(album.tales.filter((z) => z.done).length);
          s.burst(q.mid.x, q.mid.y, 20, 300);
          w.say(q.id.replace("pic-", "al"));
          void s.tween(1.3, (e) => (q.full.alpha = soft(e)));
          ask();
        };
        ask();
        await new Promise<void>((ok) => {
          io.down = (p) => {
            const q = album.tales.find((z) => !z.done && Math.abs(p.x - z.mid.x) < z.w / 2 && Math.abs(p.y - z.mid.y) < z.h / 2);
            if (q) paint(q);
            return true;
          };
          io.key = (c) => void ((c === "Space" || c === "Enter") && next() && paint(next()!));
          s.on((t, dt) => {
            idle += dt;
            const n = next();
            // the one that waits breathes; if nobody touches it, the sister colours it herself
            album.tales.forEach((q) => q.lead.place(q === n ? 1 + 0.012 * Math.sin(t * 3.2) : 1, q === n ? 1 + 0.012 * Math.sin(t * 3.2) : 1));
            if (n && idle > 14) paint(n);
            if (n || idle < 3.4) return;
            ok();
            return true;
          });
        });
        quiet();
        // her own butterflies come and sit down on the pages
        for (const [i, { b, sp }] of album.flies.entries()) {
          if (hers.length) sp.mesh.material.map = hers[b.pose === "open" ? 0 : 1];
          const end = { x: sp.x, y: sp.y };
          void s.wait(i * 0.5).then(() => s.tween(1.5, (e) => {
            const k = soft(e);
            sp.alpha = 0.84 * Math.min(1, e * 4);
            Object.assign(sp, { x: end.x + (1 - k) * (260 - i * 200), y: end.y + (1 - k) * 420 + Math.sin(e * 15) * 24 * (1 - k) });
            sp.place(1 + 0.3 * (1 - k), 1 + 0.3 * (1 - k), (-b.turn * Math.PI) / 180 + Math.sin(e * 11) * 0.14 * (1 - k));
          })).then(() => s.burst(end.x, end.y, 8, 150));
        }
        await s.wait(2.8);
        w.say("al9");
        sfx.done();
        await s.wait(5);
      } };
    }
  }
}
