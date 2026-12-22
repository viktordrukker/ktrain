/** "Tell the story": first she watches it in order, then puts the mixed pictures back, then tells it herself. */
import type { KeyHit } from "../input";
import { el, pickLearning } from "./common";
import { content, pack, voice } from "../content";
import { draw } from "./comic";
import { say } from "../audio";
import { SlotsGame, type Story } from "./order";
import { progress } from "../store";

export class TaleGame extends SlotsGame {
  protected game = "tale" as const;
  private i = 0;
  private last?: number;
  private go: (() => void) | null = null;

  private get good() {
    return content.comics[this.i].options.findIndex((o) => o.good);
  }
  private text(k: number) {
    const t = pack(this.ctx.lang).comics[this.i];
    return k < 3 ? t.frames[k] : t.options[this.good].then;
  }

  protected make(): Story {
    // stories she already knows from "Stories" come first
    const known = [...content.comics.keys()].filter((k) => progress.seen[`cm:${content.comics[k].id}`]);
    const pool = known.length ? known : [...content.comics.keys()];
    this.i = this.last = pickLearning(pool, (k) => progress.seen[`tale:${content.comics[k].id}`] ?? 0, this.last);
    const c = content.comics[this.i];
    return { id: c.id, cards: [...c.frames.map((f) => draw(f.s, f.bg)), draw(c.options[this.good].s, c.frames[2].bg)] };
  }

  private clip(k: number) {
    return k < 3 ? [voice.frame(this.i, k)] : [voice.option(this.i, this.good), voice.outcome(this.i, this.good)];
  }

  /** The whole story once, picture by picture, with the words under it. */
  protected async intro() {
    const film = el("div", "paper flipbook tale-film");
    this.wrap.append(film);
    this.wrap.classList.add("film");
    say(this.ctx.lang, [voice.game("taleWatch")]);
    await this.wait(600);
    await this.walk(async (k) => {
      film.replaceChildren(this.story.cards[k].cloneNode(true), el("div", "caption", this.text(k)), el("b", "film-no", String(k + 1)));
      await say(this.ctx.lang, this.clip(k), { gap: 150 });
      await this.wait(300);
    });
    film.remove();
    this.wrap.classList.remove("film");
  }

  /** Her own story comes first; a tap or a key goes on. */
  protected async told() {
    const mine = el("button", "paper tale-talk");
    mine.append(el("span", "tale-mouth"), el("span", "tale-next", "▶"));
    this.wrap.append(mine);
    await say(this.ctx.lang, [voice.game("taleTell")]);
    if (!this.alive) return;
    await new Promise<void>((r) => {
      this.go = r;
      mine.addEventListener("pointerdown", (e) => (e.preventDefault(), r()));
      this.later(r, 60000);
    });
    this.go = null;
    mine.remove();
  }

  protected token() {
    return draw([content.comics[this.i].options[this.good].icon]);
  }

  key(hit: KeyHit) {
    if (this.go && /^(Enter|NumpadEnter|Space)$/.test(hit.code)) return this.go();
    super.key(hit);
  }
}
