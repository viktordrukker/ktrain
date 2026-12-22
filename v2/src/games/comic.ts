/** Stories about living together: three frames, then she decides what to do and sees what comes of it.
 *  Nobody says "wrong". A poor choice shows its result, and there is another try. */
import type { KeyHit } from "../input";
import { BaseGame, el, picture, shuffle, pickLearning, center } from "./common";
import { content, pack, voice, type Scene } from "../content";
import { say, sfx, stopVoice } from "../audio";
import * as fx from "../fx";
import { progress, save } from "../store";

const sprite = (id: string): HTMLImageElement => {
  if (!id.includes("-")) return picture(id);
  const i = el("img", "pic");
  i.src = `./assets/art/${id}.webp`;
  i.alt = "";
  i.draggable = false;
  return i;
};

export function draw(sc: Scene, bg?: string): HTMLElement {
  const d = el("div", bg ? "strip-pic" : "opt-pic");
  if (bg) d.style.backgroundImage = `url(./assets/art/${bg}-land.webp)`;
  for (const [id, x, y, w] of sc) {
    const p = sprite(id);
    p.style.cssText = `left:${x}%;top:${y}%;width:${w}%`;
    d.append(p);
  }
  return d;
}

export class ComicGame extends BaseGame {
  kbdMode = null;
  private frames!: HTMLElement;
  private below!: HTMLElement;
  private i = 0;
  private last?: number;
  private busy = true;
  private go: (() => void) | null = null;

  protected begin() {
    const wrap = el("div", "comic");
    this.frames = el("div", "strip");
    this.below = el("div", "comic-below");
    wrap.append(this.frames, this.below);
    // a tap on the strip turns to the next frame without waiting
    this.frames.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.go?.();
    });
    this.ctx.stage.append(wrap);
    this.later(() => void this.play(), 200);
  }

  private async play() {
    const { lang } = this.ctx;
    this.i = this.last = pickLearning([...content.comics.keys()], (k) => progress.seen[`cm:${content.comics[k].id}`] ?? 0, this.last);
    const c = content.comics[this.i];
    const t = pack(lang).comics[this.i];
    this.frames.replaceChildren();
    this.below.replaceChildren();
    this.busy = true;
    for (let k = 0; k < c.frames.length; k++) {
      this.frames.querySelectorAll(".now").forEach((x) => x.classList.remove("now"));
      const f = el("div", "paper frame now pop-in");
      f.append(draw(c.frames[k].s, c.frames[k].bg), el("div", "caption", t.frames[k]));
      this.frames.append(f);
      await Promise.race([say(lang, [voice.frame(this.i, k)]).then(() => this.wait(500)), new Promise<void>((r) => (this.go = r))]);
      this.go = null;
      if (!this.alive) return;
    }
    this.options();
  }

  private options(tried: number[] = []) {
    const { lang } = this.ctx;
    const c = content.comics[this.i];
    const t = pack(lang).comics[this.i];
    const row = el("div", "opts-row");
    const order = this.order.length === c.options.length && tried.length ? this.order : shuffle([...c.options.keys()]);
    this.order = order;
    order.forEach((k, n) => {
      const b = el("button", "paper opt" + (tried.includes(k) ? " tried" : ""));
      b.append(draw([c.options[k].icon]), el("div", "caption", t.options[k].do), el("span", "badge", String(n + 1)));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        void this.choose(k, tried);
      });
      row.append(b);
    });
    this.below.replaceChildren(row);
    this.busy = false;
    if (tried.length) say(lang, [voice.game("again")]);
    else say(lang, order.map((k) => voice.option(this.i, k)), { gap: 350 });
  }
  private order: number[] = [];

  private async choose(k: number, tried: number[]) {
    if (this.busy || tried.includes(k)) return;
    this.busy = true;
    stopVoice();
    sfx.pop();
    const { lang } = this.ctx;
    const o = content.comics[this.i].options[k];
    const res = el("div", "paper frame result pop-in" + (o.good ? " good" : ""));
    res.append(draw(o.s, content.comics[this.i].frames[2].bg), el("div", "caption", pack(lang).comics[this.i].options[k].then));
    this.below.replaceChildren(res);
    if (o.good) {
      sfx.chime();
      fx.leaves(...center(res));
      this.ctx.mascot("happy");
    }
    await say(lang, [voice.option(this.i, k), voice.outcome(this.i, k)], { gap: 200 });
    if (!(await this.wait(900))) return;
    if (!o.good) return this.options([...tried, k]);
    const id = `cm:${content.comics[this.i].id}`;
    progress.seen[id] = (progress.seen[id] ?? 0) + 1;
    save();
    await this.ctx.reward(...center(res), draw([o.icon]));
    if (this.alive) void this.play();
  }

  key(hit: KeyHit) {
    if (this.go && /^(Enter|NumpadEnter|Space|ArrowRight)$/.test(hit.code)) return this.go();
    const m = /^(?:Digit|Numpad)([1-3])$/.exec(hit.code);
    if (m && !this.busy) (this.below.querySelectorAll(".opt")[Number(m[1]) - 1] as HTMLElement | undefined)?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
  }
}
