/** All the films on one shelf: posters to choose from. The seen ones keep a small leaf. */
import type { KeyHit } from "../input";
import { BaseGame, center, el } from "./common";
import { pack } from "../content";
import { filmButton, films, playFilm, poster } from "../film";
import { progress } from "../store";
import type { FilmId } from "../content";

export class CinemaGame extends BaseGame {
  kbdMode = null;
  private busy = false;

  protected begin() {
    const grid = el("div", "cinema-grid");
    // what has not been seen comes first
    const list = films().sort((a, b) => (progress.seen[`film:${a}`] ?? 0) - (progress.seen[`film:${b}`] ?? 0));
    for (const id of list) {
      const b = filmButton(id, () => void this.watch(id, b), "film-card");
      b.classList.toggle("known", !!progress.seen[`film:${id}`]);
      b.append(el("span", "film-title", pack(this.ctx.lang).films[id].title));
      grid.append(b);
    }
    this.ctx.stage.append(grid);
  }

  private async watch(id: FilmId, card: HTMLElement) {
    if (this.busy) return;
    this.busy = true;
    const seen = await playFilm(id, this.ctx.lang);
    this.busy = false;
    if (!this.alive || !seen) return;
    card.classList.add("known");
    const p = el("img", "pic");
    p.src = poster(id);
    this.ctx.mascot("happy");
    void this.ctx.reward(...center(card), p);
  }

  key(hit: KeyHit) {
    const n = /^(?:Digit|Numpad)([1-9])$/.exec(hit.code);
    if (n) this.ctx.stage.querySelectorAll(".film-card")[Number(n[1]) - 1]?.dispatchEvent(new PointerEvent("pointerdown", { cancelable: true }));
  }
}
