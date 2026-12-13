/**
 * "Robot": guide a robot to the star on a small grid — first steps of programming.
 *  Tier 0  direct control: every arrow press moves the robot.
 *  Tier 1+ program mode: arrows add commands to a strip, the green button runs them step by step
 *          (Backspace removes the last one). Later tiers: bigger boards, more rocks, several stars.
 * Wrong turn = gentle bump, the program stays for fixing. After two failed runs a dotted path hints the way.
 */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, center, praiseClip, pick } from "./common";
import { voice } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

type Dir = "up" | "down" | "left" | "right";
type P = [number, number]; // col, row
const D: Record<Dir, P> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const ARROW: Record<Dir, string> = { up: "↑", down: "↓", left: "←", right: "→" };
const KEY_DIR: Record<string, Dir> = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };
const OBSTACLES = ["1faa8", "1f333", "1f9f1"];
const MAX_CMDS = 14;

interface Level {
  cols: number;
  rows: number;
  rocks: number;
  stars: number;
  program: boolean;
  minDist: number;
}

const TIERS: Level[] = [
  { cols: 5, rows: 3, rocks: 1, stars: 1, program: false, minDist: 3 },
  { cols: 5, rows: 3, rocks: 1, stars: 1, program: true, minDist: 2 },
  { cols: 5, rows: 4, rocks: 3, stars: 1, program: true, minDist: 4 },
  { cols: 6, rows: 4, rocks: 4, stars: 2, program: true, minDist: 3 },
  { cols: 6, rows: 5, rocks: 5, stars: 2, program: true, minDist: 4 },
  { cols: 6, rows: 5, rocks: 6, stars: 3, program: true, minDist: 4 },
  { cols: 7, rows: 5, rocks: 8, stars: 3, program: true, minDist: 5 },
];

const key = (p: P) => `${p[0]},${p[1]}`;

export class RobotGame extends BaseGame {
  kbdMode = null;
  private lv!: Level;
  private board!: HTMLElement;
  private bot!: HTMLElement;
  private strip!: HTMLElement;
  private pad!: HTMLElement;
  private rocks = new Set<string>();
  private stars: P[] = [];
  private starEls = new Map<string, HTMLElement>();
  private got = new Set<string>();
  private start_: P = [0, 0];
  private pos: P = [0, 0];
  private prog: Dir[] = [];
  private busy = false;
  private fails = 0;
  private bumps = 0;
  private told = false;

  private get tier() {
    return Math.min(TIERS.length - 1, progress.levels["robot"] ?? 0);
  }

  protected begin() {
    const wrap = el("div", "robot-wrap");
    this.board = el("div", "robot-board");
    this.strip = el("div", "robot-strip");
    this.pad = el("div", "robot-pad");
    wrap.append(this.board, this.strip, this.pad);
    this.ctx.stage.append(wrap);
    this.later(() => this.next(), 300);
  }

  // ------------------------------------------------------------------ level generation

  private next() {
    this.lv = TIERS[this.tier];
    const { cols, rows } = this.lv;
    this.got.clear();
    let ok = false;
    for (let tries = 0; tries < 300 && !ok; tries++) {
      const cells: P[] = [];
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells.push([c, r]);
      const start: P = [0, Math.floor(Math.random() * rows)];
      const free = shuffle(cells.filter((p) => key(p) !== key(start)));
      const stars = free.slice(0, this.lv.stars);
      const rocks = new Set(free.slice(this.lv.stars, this.lv.stars + this.lv.rocks).map(key));
      const dist = this.bfs(start, rocks);
      if (!stars.every((s) => dist.has(key(s)))) continue;
      if (Math.min(...stars.map((s) => dist.get(key(s))!)) < this.lv.minDist) continue;
      // tier 2+: the way must need a turn (star not on the robot's row)
      if (this.tier >= 2 && this.lv.stars === 1 && stars[0][1] === start[1]) continue;
      this.start_ = start;
      this.stars = stars;
      this.rocks = rocks;
      ok = this.route().length <= MAX_CMDS - 2; // leave room in the program strip
    }
    if (!ok) {
      // always-solvable fallback: straight line
      const row = Math.floor(Math.random() * rows);
      this.start_ = [0, row];
      this.stars = [[cols - 1, row]];
      this.rocks = new Set();
    }
    this.got.clear();
    this.pos = [...this.start_] as P;
    this.prog = [];
    this.busy = false;
    this.fails = 0;
    this.bumps = 0;
    this.render();
    const prompt = this.lv.stars > 1 ? voice.game("robotStars") : this.lv.program ? voice.game("robotPlan") : voice.game("robotGo");
    // first board of the session with several stars: also explain how to program
    say(this.ctx.lang, !this.told && this.lv.stars > 1 ? [voice.game("robotPlan"), prompt] : [prompt]);
    this.told = true;
  }

  private bfs(from: P, rocks: Set<string>): Map<string, number> {
    const d = new Map([[key(from), 0]]);
    const q: P[] = [from];
    while (q.length) {
      const p = q.shift()!;
      for (const v of Object.values(D)) {
        const n: P = [p[0] + v[0], p[1] + v[1]];
        if (!this.inside(n) || rocks.has(key(n)) || d.has(key(n))) continue;
        d.set(key(n), d.get(key(p))! + 1);
        q.push(n);
      }
    }
    return d;
  }

  private inside(p: P) {
    return p[0] >= 0 && p[1] >= 0 && p[0] < this.lv.cols && p[1] < this.lv.rows;
  }

  /** Shortest route visiting all remaining stars (greedy nearest-first), as cells. */
  private route(): P[] {
    const out: P[] = [];
    let at = this.start_;
    const left = this.stars.filter((s) => !this.got.has(key(s)));
    while (left.length) {
      // BFS with parents to the nearest star
      const prev = new Map<string, P | null>([[key(at), null]]);
      const q: P[] = [at];
      let hit: P | null = null;
      while (q.length && !hit) {
        const p = q.shift()!;
        for (const v of Object.values(D)) {
          const n: P = [p[0] + v[0], p[1] + v[1]];
          if (!this.inside(n) || this.rocks.has(key(n)) || prev.has(key(n))) continue;
          prev.set(key(n), p);
          if (left.some((s) => key(s) === key(n))) { hit = n; break; }
          q.push(n);
        }
      }
      if (!hit) break;
      const path: P[] = [];
      for (let c: P | null = hit; c && key(c) !== key(at); c = prev.get(key(c)) ?? null) path.unshift(c);
      out.push(...path);
      left.splice(left.findIndex((s) => key(s) === key(hit!)), 1);
      at = hit;
    }
    return out;
  }

  // ------------------------------------------------------------------ drawing

  private render() {
    const { cols, rows } = this.lv;
    this.board.replaceChildren();
    this.board.style.setProperty("--cols", String(cols));
    this.board.style.setProperty("--rows", String(rows));
    this.starEls.clear();
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        const cell = el("div", "robot-cell");
        cell.dataset.p = key([c, r]);
        if (this.rocks.has(key([c, r]))) cell.append(picture(OBSTACLES[(c * 7 + r * 3) % OBSTACLES.length], "pic robot-rock"));
        this.board.append(cell);
      }
    for (const s of this.stars) {
      const st = picture("2b50", "pic robot-star pop-in");
      this.place(st, s);
      this.board.append(st);
      this.starEls.set(key(s), st);
    }
    this.bot = el("div", "robot-bot");
    this.bot.append(picture("1f916", "pic"));
    this.place(this.bot, this.pos);
    this.board.append(this.bot);
    this.board.classList.toggle("program", this.lv.program);
    this.renderStrip();
    this.renderPad();
  }

  private place(e: HTMLElement, p: P) {
    e.style.setProperty("--x", String(p[0]));
    e.style.setProperty("--y", String(p[1]));
  }

  private renderStrip() {
    this.strip.classList.toggle("hidden", !this.lv.program);
    this.strip.replaceChildren(
      ...this.prog.map((d, i) => {
        const c = el("span", "cmd", ARROW[d]);
        c.dataset.i = String(i);
        return c;
      }),
    );
    if (this.lv.program && this.prog.length === 0) this.strip.append(el("span", "cmd ghost", "?"));
  }

  private renderPad() {
    this.pad.replaceChildren();
    const btn = (cls: string, label: string, fn: () => void) => {
      const b = el("button", `pad-btn ${cls}`, label);
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        fn();
      });
      return b;
    };
    const dirs = el("div", "pad-dirs");
    dirs.append(
      el("span"),
      btn("up", ARROW.up, () => this.press("up")),
      el("span"),
      btn("left", ARROW.left, () => this.press("left")),
      btn("down", ARROW.down, () => this.press("down")),
      btn("right", ARROW.right, () => this.press("right")),
    );
    this.pad.append(dirs);
    if (this.lv.program) {
      this.pad.append(btn("undo", "⌫", () => this.undo()), btn("run", "▶", () => void this.run()));
    }
  }

  // ------------------------------------------------------------------ input

  key(hit: KeyHit) {
    const d = KEY_DIR[hit.code];
    if (d) return this.press(d);
    if (!this.lv) return;
    if (this.lv.program && (hit.code === "Backspace" || hit.code === "Delete")) return this.undo();
    if (this.lv.program && (hit.code === "Enter" || hit.code === "NumpadEnter" || hit.code === "Space")) return void this.run();
    sfx.pop();
  }

  private press(d: Dir) {
    if (this.busy || !this.lv) return;
    if (!this.lv.program) return void this.step(d, true);
    if (this.prog.length >= MAX_CMDS) return void sfx.boop();
    this.prog.push(d);
    sfx.note(this.prog.length + 2);
    this.renderStrip();
    this.strip.lastElementChild?.classList.add("pop-in");
  }

  private undo() {
    if (this.busy || !this.prog.length) return;
    this.prog.pop();
    sfx.pop();
    this.renderStrip();
  }

  /** Move one cell. Returns false on a bump. */
  private async step(d: Dir, direct: boolean): Promise<boolean> {
    const n: P = [this.pos[0] + D[d][0], this.pos[1] + D[d][1]];
    this.bot.classList.toggle("flip", d === "left" ? true : d === "right" ? false : this.bot.classList.contains("flip"));
    if (!this.inside(n) || this.rocks.has(key(n))) {
      this.bot.classList.remove("bump");
      void this.bot.offsetWidth;
      this.bot.classList.add("bump");
      sfx.boop();
      this.ctx.mascot("oops");
      if (direct) {
        this.ctx.miss();
        this.bumps++;
        if (this.bumps === 1 || this.bumps % 3 === 0) say(this.ctx.lang, [voice.game("robotBump")]);
        if (this.bumps >= 3) this.hint(1);
      }
      return false;
    }
    this.pos = n;
    this.place(this.bot, n);
    sfx.note(4 + ((n[0] + n[1]) % 6));
    const k = key(n);
    if (this.starEls.has(k) && !this.got.has(k)) {
      this.got.add(k);
      const s = this.starEls.get(k)!;
      s.classList.add("got");
      const [x, y] = center(s);
      fx.stars(x, y, 12);
      sfx.chime();
    }
    if (direct && this.got.size === this.stars.length) await this.win();
    return true;
  }

  private async run() {
    if (this.busy || !this.prog.length) {
      if (!this.prog.length) say(this.ctx.lang, [voice.game("robotPlan")]);
      return;
    }
    this.busy = true;
    this.clearHint();
    const cmds = [...this.strip.querySelectorAll<HTMLElement>(".cmd")];
    let ok = true;
    for (let i = 0; i < this.prog.length; i++) {
      cmds.forEach((c, j) => c.classList.toggle("now", j === i));
      if (!(await this.wait(120))) return;
      ok = await this.step(this.prog[i], false);
      if (!(await this.wait(380))) return;
      if (!ok) {
        cmds[i]?.classList.add("bad");
        break;
      }
      if (this.got.size === this.stars.length) break;
    }
    cmds.forEach((c) => c.classList.remove("now"));
    if (ok && this.got.size === this.stars.length) return void this.win();
    // not there yet: back to the start, keep the program to fix
    this.ctx.miss();
    this.fails++;
    say(this.ctx.lang, [voice.game(ok ? "robotFix" : "robotBump")]);
    if (!(await this.wait(1100))) return;
    this.reset();
    if (this.fails >= 2) this.hint(99);
    this.busy = false;
  }

  private reset() {
    this.pos = [...this.start_] as P;
    this.place(this.bot, this.pos);
    this.got.clear();
    this.starEls.forEach((s) => s.classList.remove("got"));
    this.strip.querySelectorAll(".bad").forEach((c) => c.classList.remove("bad"));
  }

  private hint(n: number) {
    this.clearHint();
    const from = this.lv.program ? this.start_ : this.pos;
    const saved = this.start_;
    this.start_ = from;
    const route = this.route().slice(0, n);
    this.start_ = saved;
    for (const p of route) this.board.querySelector(`[data-p="${key(p)}"]`)?.classList.add("hint");
  }

  private clearHint() {
    this.board.querySelectorAll(".hint").forEach((c) => c.classList.remove("hint"));
  }

  private async win() {
    this.busy = true;
    stopVoice();
    this.clearHint();
    this.bot.classList.add("win");
    const [x, y] = center(this.bot);
    this.ctx.celebrate(x, y);
    this.ctx.mascot("dance");
    if (this.fails === 0) {
      const w = (progress.levels["robot:wins"] ?? 0) + 1;
      progress.levels["robot:wins"] = w;
      if (w >= 3 * (this.tier + 1) && this.tier < TIERS.length - 1) progress.levels["robot"] = this.tier + 1;
    }
    save();
    const rewarded = this.ctx.reward(x, y);
    await say(this.ctx.lang, [praiseClip(this.ctx.lang)]);
    if (!this.alive) return;
    await rewarded;
    this.later(() => this.next(), 700);
  }

  smash() {
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight / 2);
    if (pick([true, false])) this.ctx.mascot("dance");
  }
}
