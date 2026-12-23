/**
 * "Experiments": think first, then try and see. The picture does not know the right answer by heart, it is worked out.
 *  lever – find the place where the seesaw is level       gears  – which way will the last one turn?
 *  wires – what can close the circuit?                    float  – will it sink?
 *  light – turn the mirrors so that the beam gets to the lantern
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, center, pick, shuffle } from "./common";
import { pack, voice, img } from "../content";
import { say, sfx, stopVoice } from "../audio";
import { firstTimes, showHand } from "../hand";
import * as fx from "../fx";
import { progress, save } from "../store";
import { level, levelUp } from "../learn";
import { FILMS_OF, filmButton, hasFilm, playFilm } from "../film";
import type { FilmId } from "../content";
import { int } from "./answer";

type Kind = "lever" | "gears" | "wires" | "float" | "light";
const INK = "#5a4642";
const METAL = ["1fa99", "1f511", "1f944"];
const NOT_METAL = ["1f9e6", "1fab5", "26bd", "270f"];
const FLOATS = ["1fab5", "26bd", "1f34e", "1f9ca", "1f6a2", "1f388"];
const SINKS = ["1faa8", "1f511", "1fa99", "1f944"];

export class PhysGame extends BaseGame {
  kbdMode = null;
  private lab!: HTMLElement;
  private ctl!: HTMLElement;
  private busy = true;
  private misses = 0;
  private kind: Kind = "lever";
  private prompt: string[] = [];
  private idle = 0;
  private bag: Kind[] = [];
  private own: (code: string) => void = () => {};
  private lastThing = "";
  /** The first time an experiment is shown: the hand does it, the reason is told, then it is her turn. */
  private demo = false;
  private auto: { at: () => Element | null | undefined; run: () => void } | null = null;

  private get level() {
    return level(`phys:${this.ctx.lang}`);
  }

  protected begin() {
    const wrap = el("div", "phys");
    this.lab = el("div", "paper phys-lab");
    this.ctl = el("div", "phys-ctl");
    wrap.append(this.lab, this.ctl);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 250);
  }
  stop() {
    clearTimeout(this.idle);
    super.stop();
  }

  private next() {
    // every experiment once before any comes again
    if (!this.bag.length) this.bag = shuffle<Kind>(["lever", "gears", "wires", "float", "light"]);
    this.kind = this.bag.pop()!;
    this.misses = 0;
    this.lab.className = `paper phys-lab l-${this.kind}`;
    this.lab.replaceChildren();
    this.ctl.replaceChildren();
    this.own = () => {};
    this.auto = null;
    this.busy = false;
    this[this.kind]();
    const reel = (FILMS_OF[this.kind] ?? []).filter(hasFilm)[0];
    if (reel) this.lab.append(filmButton(reel, () => void this.film(reel)));
    this.demo = firstTimes(`lesson:phys:${this.kind}`, 1);
    // first the film explains, then the hand shows, then it is her turn
    if (this.demo) return void (reel ? this.film(reel).then(() => (this.alive ? this.show() : undefined)) : this.show());
    say(this.ctx.lang, this.prompt);
    this.arm();
  }

  private async film(id: FilmId) {
    clearTimeout(this.idle);
    const was = this.busy;
    this.busy = true;
    await playFilm(id, this.ctx.lang);
    this.busy = was;
    if (this.alive && !this.demo) this.arm();
  }

  private async show() {
    clearTimeout(this.idle);
    this.lab.classList.add("lesson");
    say(this.ctx.lang, [voice.game("lesson")]);
    if (!(await this.wait(1700))) return;
    const a = this.auto as { at: () => Element | null | undefined; run: () => void } | null;
    if (!a) return;
    await showHand([a.at()]);
    if (this.alive) a.run();
  }

  private arm() {
    clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      if (!this.alive || this.busy) return;
      say(this.ctx.lang, this.prompt);
      this.arm();
    }, 15000);
  }

  private miss(tip: string[]) {
    this.misses++;
    this.ctx.miss();
    this.arm();
    if (tip.length) say(this.ctx.lang, tip);
  }

  /** It worked: watch it, hear why, then the next one. */
  private async works(because: string, token: Element) {
    this.busy = true;
    clearTimeout(this.idle);
    stopVoice();
    sfx.chime();
    this.lab.classList.add("run", "right");
    this.ctx.mascot("happy");
    const [x, y] = center(this.lab);
    fx.ring(x, y);
    if (this.demo) {
      await say(this.ctx.lang, [voice.game(because as "physLeverB")]);
      if (!(await this.wait(1200))) return;
      this.demo = false;
      this.bag.push(this.kind); // the same again, now by herself
      return this.next();
    }
    progress.seen[`phys:${this.kind}`] = (progress.seen[`phys:${this.kind}`] ?? 0) + 1;
    levelUp("phys", this.ctx.lang, this.misses === 0);
    save();
    await say(this.ctx.lang, [voice.game(because as "physLeverB")]);
    if (!(await this.wait(900))) return;
    await this.ctx.reward(x, y, token);
    if (this.alive) this.next();
  }

  private svg(box: string, inner: string) {
    const d = el("div", "phys-pic");
    d.innerHTML = `<svg viewBox="${box}" xmlns="http://www.w3.org/2000/svg">${inner}</svg>`;
    this.lab.append(d);
    return d.querySelector("svg")!;
  }
  private choice(nodes: { node: Node; go: () => void; cls?: string; ok?: boolean }[]) {
    const bs = nodes.map(({ node, go, cls, ok }, i) => {
      const b = el("button", `paper phys-btn ${cls ?? ""}`);
      if (ok) b.dataset.ok = "1";
      b.append(node, el("span", "badge", String(i + 1)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        if (!this.busy && !this.demo && !b.classList.contains("used")) go();
      });
      if (ok) this.auto = { at: () => b, run: go };
      this.ctl.append(b);
      return b;
    });
    return bs;
  }

  // ------------------------------------------------------------------ weight and distance

  private lever() {
    // weight × distance is the same on both sides; there is always an exact place
    const easy = this.level < 4;
    const all: [number, number, number, number][] = [];
    for (let w = 1; w <= 6; w++) for (let d = 1; d <= 5; d++) for (let v = 1; v <= 6; v++) if ((w * d) % v === 0 && (w * d) / v <= 5 && v !== w) all.push([w, d, v, (w * d) / v]);
    const [w, d, v, at] = pick(all.filter((x) => (easy ? Math.max(x[0], x[2]) <= 3 : Math.max(x[0], x[2]) >= 3)));
    this.prompt = [voice.game("physLever")];
    const X = (k: number) => k * 78;
    const block = (n: number, x: number, col: string, cls: string) => {
      const s = 34 + n * 7;
      return `<g class="${cls}" transform="translate(${x} 0)"><rect x="${-s / 2}" y="${-10 - s}" width="${s}" height="${s}" rx="7" fill="${col}" stroke="${INK}" stroke-width="4"/><text x="0" y="${-10 - s / 2 + 10}" text-anchor="middle" font-size="28" font-weight="700" fill="#fcfaf2">${n}</text></g>`;
    };
    const s = this.svg("-450 -150 900 290", `<path d="M0 6 L-46 116 H46 Z" fill="#c79a6c" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M-430 118 H430" stroke="#8fae6c" stroke-width="8" stroke-linecap="round"/>
      <g class="beam-l"><rect x="-420" y="-9" width="840" height="18" rx="8" fill="#a07a58" stroke="${INK}" stroke-width="4"/>${[1, 2, 3, 4, 5].map((k) => `<circle cx="${-X(k)}" cy="0" r="5" fill="#f3e6cb"/><g class="peg" data-k="${k}"><rect x="${X(k) - 38}" y="-120" width="76" height="230" fill="transparent"/><circle class="spot" cx="${X(k)}" cy="0" r="15"/><text x="${X(k)}" y="42" text-anchor="middle" font-size="24" fill="${INK}">${k}</text></g><text x="${-X(k)}" y="42" text-anchor="middle" font-size="24" fill="${INK}">${k}</text>`).join("")}
      ${block(w, -X(d), "#8a6a50", "fix")}<g class="mine">${block(v, 0, "#3b6b88", "")}</g></g>`);
    const beam = s.querySelector<SVGGElement>(".beam-l")!;
    const mine = s.querySelector<SVGGElement>(".mine")!;
    let k = 0;
    const put = (n: number) => {
      if (this.busy) return;
      k = Math.max(1, Math.min(5, n));
      mine.style.transform = `translate(${X(k)}px, 0)`;
      const t = v * k - w * d;
      beam.style.transform = `rotate(${Math.max(-9, Math.min(9, t * 1.6))}deg)`;
      sfx.pop();
      this.arm();
      if (t === 0) this.later(() => !this.busy && v * k === w * d && void this.works("physLeverB", el("span", "tok", `${w}·${d}=${v}·${k}`)), 650);
      else {
        this.misses++;
        if (this.misses === 4) s.querySelector(`.peg[data-k="${at}"]`)?.classList.add("way");
      }
    };
    beam.style.transform = "rotate(-9deg)";
    mine.style.transform = "translate(0, 126px)";
    s.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const p = (e.target as Element).closest<SVGGElement>(".peg");
      if (p && !this.demo) put(Number(p.dataset.k));
    });
    this.auto = { at: () => s.querySelector(`.peg[data-k="${at}"] .spot`), run: () => put(at) };
    this.own = (code) => {
      const n = /^(?:Digit|Numpad)([1-5])$/.exec(code);
      if (n) put(Number(n[1]));
      else if (code === "ArrowRight") put(k + 1);
      else if (code === "ArrowLeft") put(k - 1);
    };
  }

  // ------------------------------------------------------------------ gears

  private gears() {
    const n = int(2, this.level < 4 ? 3 : this.level < 10 ? 5 : 6);
    const cw = Math.random() < 0.5;
    this.prompt = [voice.game("physGears")];
    const sizes = Array.from({ length: n }, () => pick([8, 10, 12, 14]));
    const col = ["#c98a2c", "#5e8fa7", "#b4634a", "#7f9d5c", "#8d7aa8", "#a07a58"];
    let x = 0;
    let out = "";
    const M = 11; // size of a tooth: gears of any number of teeth fit together
    let turned = 0;
    sizes.forEach((t, i) => {
      const r = (t * M) / 2;
      if (i) x += (sizes[i - 1] * M) / 2 + r;
      const y = 0;
      const teeth = Array.from({ length: t }, (_, k) => {
        const a = (k / t) * 360;
        return `<path d="M-7.5 ${-r + 6} L-4 ${-r - 8} H4 L7.5 ${-r + 6} Z" transform="rotate(${a})"/>`;
      }).join("");
      const dir = (i % 2 ? -1 : 1) * (cw ? 1 : -1);
      // each gear stands so that its teeth meet the gaps of the one before
      const phase: number = i ? 90 + 180 / t + 180 - ((turned + 90) * sizes[i - 1]) / t : 0;
      const rot: number = i ? (((90 - 0) * 1) % (360 / t)) + 180 / t + ((-90 + turned) * -1 * sizes[i - 1]) / t - 180 + 0 * phase : 0;
      turned = rot;
      out += `<g transform="translate(${x} ${y})"><g class="gear-w" style="--dir:${dir};--s:${(t * 0.32).toFixed(2)}s"><g transform="rotate(${rot.toFixed(2)})"><g fill="${col[i]}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round">${teeth}</g><circle r="${r - 4}" fill="${col[i]}" stroke="${INK}" stroke-width="3"/><circle r="${r * 0.62}" fill="none" stroke="rgba(252,250,242,.5)" stroke-width="5"/><path d="M0 ${-r * 0.62} V${-r * 0.2}" stroke="#fcfaf2" stroke-width="6" stroke-linecap="round"/></g></g><circle r="7" fill="#fcfaf2" stroke="${INK}" stroke-width="3"/></g>`;
    });
    const r0 = (sizes[0] * M) / 2;
    const rn = (sizes[n - 1] * M) / 2;
    const top = Math.max(...sizes) * M * 0.5 + 60;
    const arrow = (cx: number, r: number, clock: boolean) => {
      const R = r + 24;
      const e = clock ? 1 : -1;
      return `<g transform="translate(${cx} 0)" class="arr"><path d="M${-R * 0.7 * e} ${-R * 0.72} A${R} ${R} 0 0 ${clock ? 1 : 0} ${R * 0.7 * e} ${-R * 0.72}" fill="none" stroke="#b4533f" stroke-width="7" stroke-linecap="round"/><path d="M${R * 0.7 * e - 17 * e} ${-R * 0.72 - 9} L${R * 0.7 * e + 5 * e} ${-R * 0.72 + 5} L${R * 0.7 * e - 14 * e} ${-R * 0.72 + 17}" fill="none" stroke="#b4533f" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>`;
    };
    const s = this.svg(`${-r0 - 40} ${-top} ${x + r0 + rn + 80} ${top * 2 - 20}`, out + arrow(0, r0, cw) + `<text x="${x}" y="${-rn - 18}" text-anchor="middle" font-size="46" font-weight="700" fill="#b0812a" class="ask">?</text>`);
    const lastCw = n % 2 ? cw : !cw;
    const sign = (c: boolean) => el("span", "phys-turn", c ? "↻" : "↺");
    const answer = (c: boolean, b: HTMLElement) => {
      if (c === lastCw) {
        b.classList.add("right");
        s.querySelector(".ask")?.remove();
        s.insertAdjacentHTML("beforeend", arrow(x, rn, lastCw));
        return void this.works("physGearsB", sign(lastCw));
      }
      b.classList.add("used");
      // follow it from gear to gear
      s.querySelectorAll(".arr").forEach((a) => a.remove());
      let cx = 0;
      sizes.slice(0, -1).forEach((t, i) => {
        if (i) cx += ((sizes[i - 1] + t) * M) / 2;
        s.insertAdjacentHTML("beforeend", arrow(cx, (t * M) / 2, i % 2 ? !cw : cw));
      });
      this.miss([voice.game("physGearsB")]);
    };
    const bs = this.choice([{ node: sign(false), go: () => answer(false, bs[0]), ok: !lastCw }, { node: sign(true), go: () => answer(true, bs[1]), ok: lastCw }]);
    this.own = (code) => {
      const i = code === "ArrowLeft" || /1$/.test(code) ? 0 : code === "ArrowRight" || /2$/.test(code) ? 1 : -1;
      if (i >= 0 && !bs[i].classList.contains("used")) answer(i === 1, bs[i]);
    };
  }

  // ------------------------------------------------------------------ a circuit

  private wires() {
    this.prompt = [voice.game("physCircuit")];
    const good = pick(METAL);
    const list = shuffle([good, ...shuffle(NOT_METAL).slice(0, this.level < 6 ? 2 : 3)]);
    const wire = (d: string) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="#c8624c" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`;
    const s = this.svg("0 0 900 400", `${wire("M150 170 V60 H390")}${wire("M510 60 H750 V120")}${wire("M750 240 V340 H150 V250")}
      <path class="flow" d="M150 170 V60 H750 V340 H150 V250" fill="none"/>
      <g><rect x="104" y="166" width="92" height="96" rx="12" fill="#7f9d5c" stroke="${INK}" stroke-width="5"/><rect x="132" y="150" width="36" height="18" rx="4" fill="#d9dcd6" stroke="${INK}" stroke-width="4"/><path d="M150 186 v26 M137 199 h26 M137 240 h26" stroke="#fcfaf2" stroke-width="7" stroke-linecap="round"/></g>
      <g class="bulb"><circle class="shine" cx="750" cy="170" r="104"/><path d="M726 226 Q726 208 712 194 A48 48 0 1 1 788 194 Q774 208 774 226 Z" fill="#fdf6df" stroke="${INK}" stroke-width="5" class="glass"/><path d="M734 190 L742 168 L750 188 L758 168 L766 190" fill="none" stroke="#b98a2c" stroke-width="5" stroke-linejoin="round"/><rect x="728" y="226" width="44" height="22" rx="5" fill="#a9a396" stroke="${INK}" stroke-width="4"/></g>
      <circle cx="390" cy="60" r="11" fill="#d9bd8a" stroke="${INK}" stroke-width="4"/><circle cx="510" cy="60" r="11" fill="#d9bd8a" stroke="${INK}" stroke-width="4"/><image class="bridge" x="392" y="2" width="116" height="116"/>`);
    const bridge = s.querySelector<SVGImageElement>(".bridge")!;
    const go = (cp: string, b: HTMLElement) => {
      bridge.setAttribute("href", img(cp));
      if (METAL.includes(cp)) {
        b.classList.add("right");
        return void this.works("physCircuitB", picture("1f4a1"));
      }
      b.classList.add("used");
      this.miss([voice.game("physCircuitNo")]);
      this.later(() => !this.busy && bridge.getAttribute("href") === img(cp) && bridge.removeAttribute("href"), 1600);
      if (this.misses >= 2) this.ctl.querySelector('[data-ok="1"]')?.classList.add("glow");
    };
    const bs = this.choice(list.map((cp, i) => ({ node: picture(cp), go: () => go(cp, bs[i]), ok: METAL.includes(cp) })));
    this.own = (code) => this.press(code, bs);
  }
  private press(code: string, bs: HTMLElement[]) {
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(code);
    if (n) bs[Number(n[1]) - 1]?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
  }

  // ------------------------------------------------------------------ water

  private float() {
    this.prompt = [voice.game("physFloat")];
    const floats = Math.random() < 0.5;
    const cp = (this.lastThing = pick((floats ? FLOATS : SINKS).filter((x) => x !== this.lastThing)));
    const up = FLOATS.includes(cp);
    const tank = el("div", "tank");
    const thing = picture(cp, "pic thing");
    tank.append(el("div", "water"), thing);
    this.lab.append(tank);
    const ui = pack(this.ctx.lang).ui;
    const answer = (says: boolean, b: HTMLElement) => {
      if (this.busy) return;
      this.busy = true;
      // the water answers, not the voice
      tank.classList.add(up ? "up" : "down");
      sfx.pop();
      if (says !== up) {
        this.misses++;
        this.ctx.miss();
      }
      b.classList.add(says === up ? "right" : "used");
      this.later(() => void this.works(cp === "1f6a2" ? "physShipB" : up ? "physFloatB" : "physSinkB", picture(cp)), 1500);
    };
    const word = (t: string) => el("span", "phys-word", t);
    const bs = this.choice([{ node: word(ui.sink), go: () => answer(false, bs[0]), ok: !up }, { node: word(ui.float), go: () => answer(true, bs[1]), ok: up }]);
    this.own = (code) => this.press(code.replace("ArrowLeft", "Digit1").replace("ArrowRight", "Digit2"), bs);
  }

  // ------------------------------------------------------------------ light and mirrors

  private light() {
    this.prompt = [voice.game("physMirror")];
    const [C, R] = [6, 4];
    const want = this.level < 4 ? 1 : this.level < 10 ? 2 : 3;
    // walk a random path with exactly that many turns, then put mirrors on the turns
    type P = [number, number];
    let path: P[] = [];
    let turns: { p: P; slash: boolean }[] = [];
    for (let t = 0; t < 400; t++) {
      const y0 = int(0, R - 1);
      let [x, y, dx, dy] = [0, y0, 1, 0];
      path = [[x, y]];
      turns = [];
      let ok = true;
      for (let k = 0; k <= want && ok; k++) {
        const len = int(1, k ? 3 : 4);
        for (let i = 0; i < len; i++) {
          x += dx;
          y += dy;
          if (x < 0 || y < 0 || x >= C || y >= R || path.some(([a, b]) => a === x && b === y)) ok = false;
          path.push([x, y]);
        }
        if (!ok || k === want) break;
        const side = pick([1, -1]);
        const [nx, ny] = dx ? [0, side] : [side, 0];
        // "/" sends right to up and up to right; "\" sends right to down and down to right
        turns.push({ p: [x, y], slash: dx ? ny === -dx : nx === -dy });
        [dx, dy] = [nx, ny];
      }
      if (ok && turns.length === want) break;
    }
    const start = path[0];
    const end = path.at(-1)!;
    const state = turns.map((m) => ({ ...m, now: !m.slash }));
    if (want > 1 && Math.random() < 0.4) state[int(0, want - 1)].now = !state[0].now;
    const S = 90;
    const c = ([x, y]: P) => [x * S + S / 2, y * S + S / 2];
    const s = this.svg(`-70 0 ${C * S + 80} ${R * S}`, `${Array.from({ length: C * R }, (_, i) => `<rect x="${(i % C) * S + 3}" y="${Math.floor(i / C) * S + 3}" width="${S - 6}" height="${S - 6}" rx="12" fill="rgba(84,62,58,.06)"/>`).join("")}
      <polyline class="ray" fill="none"/><g transform="translate(-34 ${start[1] * S + S / 2})"><rect x="-30" y="-20" width="46" height="40" rx="8" fill="#5e8fa7" stroke="${INK}" stroke-width="4"/><path d="M16 -20 L36 -28 V28 L16 20 Z" fill="#e0a93f" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/></g>
      <g class="goal" transform="translate(${c(end)[0]} ${c(end)[1]})"><circle r="38" class="shine"/><path d="M-18 -20 H18 L24 20 H-24 Z" fill="#fdf6df" class="glass" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M-22 -20 L0 -36 L22 -20 Z M-26 20 H26 V28 H-26 Z" fill="#a85a48" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/></g>
      ${state.map((m, i) => `<g class="mirror" data-i="${i}" transform="translate(${c(m.p)[0]} ${c(m.p)[1]})"><rect x="-44" y="-44" width="88" height="88" fill="transparent"/><g class="glassy"><rect x="-6" y="-42" width="12" height="84" rx="5" fill="#bfe0e8" stroke="${INK}" stroke-width="4"/></g></g>`).join("")}`);
    const ray = s.querySelector(".ray")!;
    const trace = () => {
      let [x, y, dx, dy] = [start[0], start[1], 1, 0];
      const pts = [[-20, y * S + S / 2]];
      let hit = false;
      for (let k = 0; k < 40; k++) {
        if (x < 0 || y < 0 || x >= C || y >= R) {
          pts.push([x * S + S / 2 - (dx * S) / 2, y * S + S / 2 - (dy * S) / 2]);
          break;
        }
        const m = state.find((q) => q.p[0] === x && q.p[1] === y);
        if (x === end[0] && y === end[1]) {
          pts.push(c([x, y]));
          hit = true;
          break;
        }
        if (m) {
          pts.push(c([x, y]));
          [dx, dy] = m.now ? [-dy, -dx] : [dy, dx];
        }
        x += dx;
        y += dy;
      }
      ray.setAttribute("points", pts.map((p) => p.join(",")).join(" "));
      return hit;
    };
    const draw = () => {
      s.querySelectorAll<SVGGElement>(".glassy").forEach((g, i) => (g.style.transform = `rotate(${state[i].now ? 45 : -45}deg)`));
      return trace();
    };
    let moves = 0;
    const flip = (i: number) => {
      if (this.busy || !state[i]) return;
      state[i].now = !state[i].now;
      sfx.pop();
      this.arm();
      moves++;
      if (draw()) {
        this.busy = true;
        this.misses = moves > want * 3 ? 1 : 0;
        return void this.later(() => void this.works("physMirrorB", picture("1f3ee")), 500);
      }
      if (moves === want * 4) {
        const w = state.findIndex((m) => m.now !== m.slash);
        s.querySelector(`.mirror[data-i="${w}"]`)?.classList.add("way");
      }
    };
    s.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const m = (e.target as Element).closest<SVGGElement>(".mirror");
      if (m && !this.demo) flip(Number(m.dataset.i));
    });
    const wrong = () => state.findIndex((m) => m.now !== m.slash);
    this.auto = {
      at: () => s.querySelector(`.mirror[data-i="${wrong()}"]`),
      run: () => {
        const go = () => {
          const w = wrong();
          if (w < 0 || this.busy) return;
          flip(w);
          this.later(go, 900);
        };
        go();
      },
    };
    this.own = (code) => {
      const n = /^(?:Digit|Numpad)([1-9])$/.exec(code);
      if (n) flip(Number(n[1]) - 1);
    };
    if (draw()) {
      // by chance it is solved already: spoil one mirror
      state[0].now = !state[0].now;
      draw();
    }
  }

  key(hit: KeyHit) {
    if (!this.busy && !this.demo) this.own(hit.code);
  }
}
