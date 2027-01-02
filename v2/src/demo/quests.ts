/**
 * Adventures: one way through a living place. A thing stands where the place needs it, the way has a reason and an end,
 * and what the hand does is what Aya does (design/mvp/adventures.md). Nobody falls: thorns do not let her down, the bird and the turtle wait.
 */
import { Sprite, clamp, lerp } from "./engine";
import { LOOK, build, plan, sign as mark2, type Plan, type Point, type Step } from "./routes";
import marks from "./points.json";
import { sfx } from "../audio";
import type { Geo, World } from "./scenes";

export type QuestKind = "over" | "ferry" | "rescue";
export const QUESTS: QuestKind[] = ["over", "ferry", "rescue"];
export const isQuest = (k: string): k is QuestKind => (QUESTS as string[]).includes(k);

export function questGeo(kind: QuestKind, x0: number, H: number): Geo {
  const g = { kind, x0, H, H1: H };
  if (kind === "over") return { ...g, near: x0 + 1950, far: x0 + 2980, end: x0 + 3420, bed: "water" };
  if (kind === "ferry") return { ...g, near: x0, far: x0 + 2150, end: x0 + 2290, bed: "water" };
  return { ...g, near: x0 + 1500, far: x0 + 1500, end: x0 + 1500, bed: "ground" };
}

const M = marks as unknown as Record<string, { size: number[]; foot: number[]; letter: number[]; base: number }>;
const soft = (k: number) => k * k * (3 - 2 * k);

export async function quest(w: World, g: Geo): Promise<{ stage: [number, number] | null; edge: number; play: () => Promise<void> }> {
  const { s, aya, io } = w;
  const { x0, H } = g;
  const F = (id: string) => s.tex(`./assets/forest/${id}.webp`);
  const img = (id: string) => s.tex(`./assets/img/${id}.webp`);
  const ratio = (t: { image: unknown }) => (t.image as HTMLImageElement).width / (t.image as HTMLImageElement).height;
  /** a painted thing whose top, where one can stand, is this high over the line it stands on */
  const stand = async (id: string, x: number, line: number, tall: number, order: number, flip = false) => {
    const m = M[id];
    const k = tall / (m.base - m.foot[1]);
    const q = new Sprite(s, await F(id), x, line, m.size[0] * k, m.size[1] * k, order, 1 - m.base / m.size[1]);
    q.place(flip ? -1 : 1, 1);
    return q;
  };
  const pic = async (id: string, x: number, y: number, h: number, order: number, foot = 0.03) => {
    const t = await img(id);
    return new Sprite(s, t, x, y, h * ratio(t), h, order, foot);
  };
  /** the big tree: a place on it, by the painter's own picture */
  const tree = async (x: number, order = 199) => {
    const t = await F("tree-1");
    new Sprite(s, t, x, H - 34, 1090, 1220, order, 0);
    // the picture ends above the boughs, the trunk does not: when we look up, it goes on
    new Sprite(s, t, x, H - 34 + 2438, 1090, 1220, order - 0.1, 0).place(1, -1);
    return (px: number, py: number): Point => ({ x: x - 545 + px, y: H - 34 + 960 - py });
  };
  /** letters that lie on something already painted */
  const letters = async (word: string[], at: Point[], look: "bark" | "wood" = "bark", big = 92) => {
    return at.map((p, i) => {
      const glow = s.light(p.x, p.y, 300, 290);
      glow.alpha = 0;
      const mark = new Sprite(s, mark2(word[i], LOOK[look]), p.x, p.y, big * 2, big, 291);
      return { ...p, sign: word[i], mark, glow, done: false };
    });
  };
  const quiet = () => {
    Object.assign(io, { key: null, keyUp: null, down: null, move: null, up: null, wheel: null, fingers: false });
    w.ask(null);
    w.keysAway(true);
  };
  /** One key that is the next movement itself. */
  const press = async (sign: string, at: () => Point, line: string, i = 0, glow?: Sprite) => {
    const since = s.t;
    const beat = s.on((t) => void (glow && (glow.alpha = 0.45 + 0.25 * Math.sin(t * 3.4))));
    w.cap(i)?.classList.add("glow");
    await new Promise<void>((ok) => {
      w.ask({ kind: "key", sign, code: w.code[sign], at }, line);
      io.key = (c) => {
        if (c === w.code[sign]) ok();
        else if (/^(Key|Arrow|Space)/.test(c) && s.t - since > 0.15) sfx.wrong();
      };
      io.down = (p) => Math.abs(p.x - at().x) < 130 && Math.abs(p.y - at().y) < 130 && (ok(), true);
    });
    beat();
    if (glow) glow.alpha = 0.5;
    w.ask(null);
    io.key = io.down = null;
    w.cap(i)?.classList.remove("glow");
    w.cap(i)?.classList.add("done");
    sfx.note(i + 1);
  };
  const row = (signs: string[]) => {
    w.strip(signs, (x) => io.key?.(w.code[x]));
    w.keysAway(!w.keyboard());
  };
  /** Held: the arrow, the round arrow on the glass, or the finger anywhere. Let go: she stops and waits. */
  const held = () => {
    let on = false;
    io.down = () => (on = true);
    io.up = () => (on = false);
    return () => on || w.input() > 0;
  };
  const eye = (f: () => [number, number]) => s.on(() => void ([s.aim, s.lowAim] = f()));
  const near = async (x: number) => {
    w.free(false);
    if (Math.abs(aya.x - x) > 20) await aya.runTo(x, 430);
    aya.side = 1;
  };
  /** the friends went round by the long way and run to meet her */
  const friends = (x: number) => {
    // they wait on firm ground until she is down with them; nobody runs out over the water
    const all = [w.chick, w.duck, w.hare, w.cat];
    all.forEach((p, i) => ((p.x = x + 1150 + i * 130), (p.y = H), (p.goal = x + 430 + i * 150)));
    s.on(() => {
      if (!aya.free || aya.x < x + 30 || aya.y > H + 40) return;
      all.forEach((p) => (p.goal = null));
      return true;
    });
  };

  // ------------------------------------------------------------------ thorns on the path, a river behind them: over the top
  if (g.kind === "over") {
    const A = x0 + 300;
    const B = x0 + 1170;
    const top = H + 318;
    await stand("stone-1", A, H - 10, 328, 204);
    await stand("stone-2", B, H - 10, 328, 204);
    // the trunk lies on both stones
    const m = M["log-bridge"];
    const k = 820 / m.size[0];
    const beam = new Sprite(s, await F("log-bridge"), (A + B) / 2 + 25, top - 6, 820, m.size[1] * k, 207, 1 - m.base / m.size[1]);
    beam.place();
    const ridge = top - 6 + (m.base - m.foot[1]) * k;
    // brambles and wild roses: they close the path, and nobody has to touch them
    for (const [id, d, h, o] of [["bramble-1", 545, 215, 205], ["bramble-2", 745, 268, 202], ["bramble-4", 945, 232, 206]] as const) {
      const t0 = await F(id);
      const r = new Sprite(s, t0, x0 + d, H - 10, h * ratio(t0), h, o, 0.03);
      s.on((t) => r.place(1, 1, 0.014 * Math.sin(t * 1.2 + d)));
    }
    // the ladder leans against the first stone
    const L = (marks as unknown as Record<string, { size: number[]; rungs: number[][]; top: number[]; base: number }>)["ladder-2"];
    const lk = 340 / (L.base - L.top[1]);
    const ladder = new Sprite(s, await F("ladder-2"), x0 + 88, H - 8, L.size[0] * lk, L.size[1] * lk, 208, 1 - L.base / L.size[1]);
    ladder.place();
    const rungs = L.rungs.map(([px, py]) => ({ x: ladder.x + (px - L.size[0] / 2) * lk, y: H - 8 + (L.base - py) * lk }));
    const steps = await letters(["М", "О", "Х"], rungs, "wood", 74);
    steps.forEach((q) => (q.glow.mesh.renderOrder = 209.5, q.mark.mesh.renderOrder = 210));
    const on = await tree(x0 + 1600);
    const boughs = [on(292, 335), on(700, 412), on(806, 268)];
    const signs = await letters(["Д", "У", "Б"], [on(330, 408), on(660, 486), on(792, 330)], "bark", 88);
    const shroom = await build(s, { ...plan("mushrooms", 1, 0, H), stops: [{ x: x0 + 3130, y: H + 170 }], mix: ["mushroom-3"] } as Plan, [" "], []);
    const cap = shroom[0];
    return { stage: null, edge: x0 - 40, play: async () => {
      await near(x0 - 30);
      let fly = 0;
      // in the air the whole bird is to be seen, and the river under her feet
      const look = eye(() => fly ? [aya.x + 300, lerp(aya.y - 320, H - 215, fly)] : [aya.x + 300, Math.max(H - 240, Math.min(H + 120, aya.y - 520))]);
      // up the ladder, rung by rung
      row(["М", "О", "Х"]);
      for (const [i, q] of steps.entries()) {
        await press(q.sign, () => q, i ? "up2" : "thorns", i, q.glow);
        const on = (n: number) => () => ({ x: rungs[n].x - 6, y: rungs[n].y + 91 * lk });
        await aya.ladder(i, 3, on(i), on(2), H);
      }
      await aya.jump(() => ({ x: A - 60, y: top }), 50);
      // along the trunk over the thorns, as long as the arrow is held
      await aya.jump(() => ({ x: A + 110, y: ridge }), 60);
      w.strip(["→"], () => {});
      w.keysAway(!w.keyboard());
      w.cap(0)?.classList.add("glow");
      const go = held();
      w.ask({ kind: "walk" }, "beam");
      await aya.runTo(B - 70, 130, { y: () => ridge, sway: 0.11, go });
      quiet();
      await aya.jump(() => ({ x: B + 60, y: top }), 50);
      // the tree stands close: from bough to bough
      row(["Д", "У", "Б"]);
      for (const [i, q] of signs.entries()) {
        await press(q.sign, () => q, i ? "up2" : "tree", i, q.glow);
        await (i === 2 ? aya.climb(() => boughs[2]) : aya.grab(() => boughs[i]));
      }
      quiet();
      // the crane that has been leading her comes, and it has grown with the wind
      const from = { x: boughs[2].x + 8, y: boughs[2].y + 326 };
      const C = { x: from.x - 700, y: from.y + 260 };
      w.bird.pin = { ...C, size: 1, beat: true };
      fly = 0.01;
      w.say("bird");
      sfx.chime();
      await s.tween(2, (e) => Object.assign(w.bird.pin!, { x: lerp(C.x, from.x, soft(e)), y: lerp(C.y, from.y + 4, soft(e)), size: 1 + 3.2 * soft(e) }));
      await aya.reach();
      let e = 0;
      let fast = 0;
      let down = false;
      let out = false;
      const end = { x: cap.x, y: H + 540 };
      w.strip(["␣"], () => {});
      w.keysAway(!w.keyboard());
      w.cap(0)?.classList.add("glow");
      const ask = () => w.ask({ kind: "hold", code: "Space", at: { x: aya.x + 60, y: aya.y + 150 }, sec: e >= 1 ? 0.1 : (1 - e) * 5 + 1.2 }, e >= 1 ? "letgo" : "hang");
      ask();
      await new Promise<void>((ok) => {
        io.key = (c) => void (c === "Space" && (down = true));
        io.keyUp = (c) => void (c === "Space" && (down = false));
        io.down = () => (down = true);
        io.up = () => (down = false);
        s.on((t, dt) => {
          fast = lerp(fast, down && e < 1 ? 1 : 0, 1 - Math.exp(-dt * 3));
          const was = e;
          e = Math.min(1, e + (dt / 5) * fast);
          if (e > 0 && !out) (out = true), sfx.leap();
          const x = lerp(from.x, end.x, e);
          fly = Math.max(0.01, Math.min(1, e * 2.6));
          // down in a long glide, close over the river, and up again to the mushroom
          const dip = H + 395;
          const y = (e < 0.55 ? lerp(from.y, dip, soft(e / 0.55)) : lerp(dip, end.y, soft((e - 0.55) / 0.45))) + Math.sin(t * 2.6) * 12 * Math.min(1, e * 9);
          Object.assign(w.bird.pin!, { x, y: y + 4 });
          // she hangs by her hands and swings back when the bird pulls
          if (e > 0.4 && e < 0.72 && Math.random() < dt * 14) s.burst(x - 30, H - 52, 2, 90, 16);
          if (out) aya.hang(x, y, -0.16 * fast + 0.05 * Math.sin(t * 2.1));
          if (was < 1 && e >= 1) ask();
          if (e < 1 || down) return;
          ok();
          return true;
        });
      });
      quiet();
      await aya.jump(cap.at, 4);
      fly = 0;
      cap.light();
      cap.feel.touch(4);
      const P = { ...w.bird.pin! };
      void s.tween(1.8, (q) => Object.assign(w.bird.pin!, { x: P.x + q * 620, y: P.y + q * 200, size: 4.2 - 3.2 * q })).then(() => (w.bird.pin = null));
      friends(g.far);
      row(["␣"]);
      w.keysAway(false); // the key is shown again: it is another task
      await press("␣", () => ({ x: cap.x, y: cap.y + 60 }), "hopdown");
      await aya.jump(() => ({ x: g.end - 60, y: H }), 130);
      quiet();
      look();
      w.free(true);
      w.say("overit");
      w.party(3, 1, 0, 2);
    } };
  }

  // ------------------------------------------------------------------ the chick is on a stone in the middle of the river
  if (g.kind === "ferry") {
    const line = H - 82;
    const X = [x0 + 190, x0 + 800, x0 + 1330, x0 + 1990];
    const [boat] = await build(s, { ...plan("turtles", 1, x0, H), stops: [{ x: X[0], y: H - 6 }] }, [" "], []);
    const P = { x: X[0] };
    const isle = await stand("stone-3", X[1] + 230, line, 128, 205);
    const baby = await F("chick/sit");
    const chick = new Sprite(s, baby, isle.x, line + 124, 128 * ratio(baby), 128, 296, 0.04);
    const trunk = await build(s, { ...plan("logs", 1, x0, H), stops: [{ x: X[2] + 345, y: H - 44 }] }, ["Л"], []);
    return { stage: null, edge: x0 - 60, play: async () => {
      w.chick.sp.alpha = 0;
      let calm = true;
      const cheep = s.on((t) => {
        if (!calm) return;
        chick.place(-1, 1 + 0.05 * Math.abs(Math.sin(t * 5)), 0.05 * Math.sin(t * 3));
      });
      w.free(false);
      // first the reason: we look across the water at the little one, and come back
      s.aim = isle.x - 120;
      s.lowAim = H - 360;
      w.say("lost");
      await s.wait(2.2);
      const look = eye(() => [aya.x + 300, H - 360]);
      await near(x0 - 50);
      // knock on the shell: it wakes up
      await new Promise<void>((ok) => {
        let last = -9;
        w.ask({ kind: "double", at: { x: boat.x - 20, y: H - 60 } }, "wake");
        io.down = (p) => {
          if (Math.abs(p.x - boat.x) > 240 || Math.abs(p.y - H) > 260) return false;
          sfx.plank();
          s.burst(p.x, p.y, 5, 120);
          if (s.t - last < 1.6) ok();
          last = s.t;
          return true;
        };
        io.key = (c) => void (c === "Enter" && ok());
      });
      quiet();
      boat.light();
      sfx.chime();
      await aya.jump(boat.at, 90);
      aya.sit(boat.at, 62);
      /** it swims as long as she is led on, and waits on the water when not */
      const swim = async (to: number, line2: string) => {
        w.strip(["→"], () => {});
        w.keysAway(!w.keyboard());
        w.cap(0)?.classList.add("glow");
        const go = held();
        w.ask({ kind: "walk" }, line2);
        let v = 0;
        await new Promise<void>((ok) => s.on((t, dt) => {
          const left = to - P.x;
          v = lerp(v, go() ? Math.min(250, 40 + left * 1.6) : 0, 1 - Math.exp(-dt * 2.4));
          P.x = Math.min(to, P.x + v * dt);
          boat.move(P.x, 1 + Math.abs(Math.sin(t * 3)) * 0);
          if (Math.random() < (dt * v) / 40) s.burst(P.x + 190, line + 6, 2, 80, 20);
          if (left > 4) return;
          ok();
          return true;
        }));
        quiet();
      };
      await swim(X[1], "swim");
      // the little one is called, and hops over
      await new Promise<void>((ok) => {
        w.ask({ kind: "click", at: { x: isle.x, y: line + 170 } }, "callhim");
        io.down = (p) => Math.abs(p.x - isle.x) < 170 && Math.abs(p.y - line - 150) < 190 && (ok(), true);
        io.key = (c) => void ((c === "Space" || c === "Enter") && ok());
      });
      quiet();
      calm = false;
      const from = { x: chick.x, y: chick.y };
      await s.tween(0.8, (k) => {
        const b = boat.at();
        Object.assign(chick, { x: lerp(from.x, b.x + 95, k), y: lerp(from.y, b.y - 16, k) + Math.sin(Math.PI * k) * 130 });
        chick.place(k < 0.5 ? -1 : 1, 1, 0.5 * Math.sin(k * 12));
      });
      const sits = s.on((t) => {
        const b = boat.at();
        Object.assign(chick, { x: b.x + 95, y: b.y - 16 });
        chick.place(1, 1 + 0.03 * Math.sin(t * 5), 0.03 * Math.sin(t * 2));
      });
      sfx.done();
      await swim(X[2], "swim2");
      // a trunk lies across the water: turned aside by its letter, it floats by
      row(["Л"]);
      await press("Л", () => ({ x: trunk[0].sign.x, y: trunk[0].sign.y }), "block", 0, trunk[0].glow);
      await s.tween(1.6, (k) => ((trunk[0].sink = 170 * soft(k)), (trunk[0].near.alpha = trunk[0].sign.alpha = 1 - soft(k)), (trunk[0].glow.alpha = 0.5 * (1 - k))));
      quiet();
      await swim(X[3], "swim2");
      sits();
      cheep();
      await aya.jump(() => ({ x: g.end, y: H }), 110);
      const c = { x: chick.x, y: chick.y };
      await s.tween(0.7, (k) => (Object.assign(chick, { x: lerp(c.x, g.end + 120, k), y: lerp(c.y, H, k) + Math.sin(Math.PI * k) * 120 }), chick.place(1, 1, 0.4 * Math.sin(k * 12))));
      // from here on he runs with the others again
      friends(g.far);
      Object.assign(w.chick, { x: chick.x, y: H });
      w.chick.sp.alpha = 1;
      chick.alpha = 0;
      look();
      w.free(true);
      w.say("saved");
      w.party(0, 1, 2, 3);
    } };
  }

  // ------------------------------------------------------------------ the kitten has climbed up and is afraid to come down
  const X = x0 + 560;
  const on = await tree(X);
  const spring = (await build(s, { ...plan("mushrooms", 1, 0, H), stops: [{ x: x0 + 250, y: H + 150 }], mix: ["mushroom-2"] } as Plan, [" "], []))[0];
  const boughs = [on(292, 335), on(700, 412)];
  const signs = await letters(["К", "О"], [on(660, 486), on(792, 330)], "bark", 88);
  const perch = on(806, 268);
  const kitty = await pic("1f431", perch.x + 10, perch.y - 8, 165, 296);
  // somebody's basket on a line over the bough: for nuts, and for kittens too
  const drop = { x: perch.x + 190, y: perch.y - 70 };
  const line = new Sprite(s, await F("rail"), drop.x, drop.y + 120, 9, 900, 196, 0);
  const basket = await pic("1f9fa", drop.x, drop.y, 250, 310, 0.06);
  return { stage: null, edge: x0 - 20, play: async () => {
    const mew = s.on((t) => kitty.place(-1, 1 + 0.02 * Math.sin(t * 2.4), 0.03 * Math.sin(t * 4)));
    const hang = s.on((t) => {
      line.y = basket.y + 130;
      line.place();
      basket.place(1, 1, 0.02 * Math.sin(t * 1.6));
    });
    w.cat.sp.alpha = 0;
    w.free(false);
    s.aim = perch.x - 200;
    s.lowAim = H + 60;
    w.say("stuck");
    await s.wait(2.4);
    const look = eye(() => [Math.max(aya.x + 200, X - 60), Math.max(H - 240, Math.min(H + 110, aya.y - 500))]);
    await near(x0 + 60);
    await aya.jump(spring.at);
    spring.feel.touch(2);
    spring.light();
    // the bough is high: press the cap down as deep as it goes
    await new Promise<void>((ok) => {
      let t0 = -1;
      w.ask({ kind: "hold", code: "Space", at: { x: spring.x, y: spring.y - 30 }, sec: 1.3 }, "deep");
      const k = () => (t0 < 0 ? 0 : clamp((s.t - t0) / 1.2, 0, 1));
      const sink = s.on(() => void (spring.squeeze = lerp(spring.squeeze, k(), 0.3)));
      const down = () => void (t0 < 0 && ((t0 = s.t), sfx.pop()));
      const up = () => {
        if (t0 < 0) return;
        const q = k();
        t0 = -1;
        io.key = io.down = null;
        if (q > 0.6) {
          sink();
          spring.squeeze = 0;
          spring.feel.leave();
          return ok();
        }
        // a short press, a small hop: she sees that it must be longer
        void aya.jump(spring.at, 60 + q * 120).then(() => (spring.feel.touch(2), (io.key = key), (io.down = touch)));
      };
      const key = (c: string) => void (c === "Space" && down());
      const touch = () => (down(), true);
      Object.assign(io, { key, down: touch, keyUp: (c: string) => c === "Space" && up(), up });
    });
    quiet();
    await aya.grab(() => boughs[0]);
    row(["К", "О"]);
    await press("К", () => signs[0], "tree", 0, signs[0].glow);
    await aya.grab(() => boughs[1]);
    await press("О", () => signs[1], "up2", 1, signs[1].glow);
    await aya.climb(() => ({ x: perch.x - 78, y: perch.y - 62 }));
    quiet();
    aya.side = 1;
    // into the basket with him
    await new Promise<void>((ok) => {
      w.ask({ kind: "click", at: { x: kitty.x, y: kitty.y + 80 } }, "kitty");
      io.down = (p) => Math.abs(p.x - kitty.x) < 170 && Math.abs(p.y - kitty.y - 80) < 170 && (ok(), true);
      io.key = (c) => void ((c === "Space" || c === "Enter") && ok());
    });
    quiet();
    mew();
    const k0 = { x: kitty.x, y: kitty.y };
    const seat = () => ({ x: basket.x + 55, y: basket.y + 104 });
    await s.tween(0.6, (k) => (Object.assign(kitty, { x: lerp(k0.x, seat().x, k), y: lerp(k0.y, seat().y, k) + Math.sin(Math.PI * k) * 110 }), kitty.place(1, 1)));
    const rides = s.on(() => (Object.assign(kitty, seat()), void kitty.place()));
    await aya.jump(() => ({ x: basket.x - 45, y: basket.y + 62 }), 70);
    aya.ride = () => ({ x: basket.x - 45, y: basket.y + 62 });
    // down by the winch, as gently as one likes
    const high = basket.y;
    let to = high;
    const sink = s.on((_, dt) => void (basket.y = lerp(basket.y, to, 1 - Math.exp(-dt * 5))));
    w.ask({ kind: "wheel", at: { x: basket.x, y: H + 330 } }, "lower");
    let click = high;
    const turn = (d: number) => {
      to = Math.max(H - 6, to - Math.min(60, Math.abs(d)));
      if (click - to > 45) (click = to), sfx.plank();
    };
    await new Promise<void>((ok) => {
      let last: PointerEvent | null = null;
      io.wheel = (d) => turn(d * 0.5);
      io.key = (c) => void (c === "ArrowDown" && turn(60));
      io.down = (_, e) => ((last = e), true);
      io.move = (_, e) => {
        if (!last) return;
        turn(Math.hypot(e.clientX - last.clientX, e.clientY - last.clientY) * 0.5);
        last = e;
      };
      io.up = () => (last = null);
      s.on(() => basket.y < H + 6 && (ok(), true));
    });
    quiet();
    rides();
    await aya.jump(() => ({ x: basket.x + 230, y: H }), 90);
    const k1 = { x: kitty.x, y: kitty.y };
    await s.tween(0.5, (k) => (Object.assign(kitty, { x: lerp(k1.x, basket.x + 110, k), y: lerp(k1.y, H, k) + Math.sin(Math.PI * k) * 80 }), kitty.place()));
    sink();
    hang();
    Object.assign(w.cat, { x: kitty.x, y: H });
    w.cat.sp.alpha = 1;
    kitty.alpha = 0;
    look();
    w.free(true);
    w.say("safe");
    w.party(3, 0, 1, 2);
  } };
}
export type { Step };
