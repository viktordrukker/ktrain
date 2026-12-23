/**
 * Video comics: a short film without a voice, one thought in every shot, the words written under it.
 * She can stop it with a tap, go back and forth shot by shot, and leave whenever she likes. Nothing is asked afterwards.
 */
import { type FilmId, type Lang, content, pack } from "./content";
import { el } from "./games/common";
import { setTheme, sfx, type Theme } from "./audio";
import { progress, save } from "./store";

/** The shelf: a film of the story comes to it after it has been met on the way. */
export const films = () => (Object.keys(content.films) as FilmId[]).filter((id) => !id.startsWith("story-") || progress.shown[`film:${id}`]);
export const hasFilm = (id: FilmId) => id in content.films;
export const poster = (id: FilmId) => `./assets/film/${id}/poster.webp`;
/** The film that belongs to a page or an experiment. */
export const FILMS_OF: Record<string, FilmId[]> = {
  house: ["house"], car: ["car"], body: ["food"], space: ["daynight", "winter"], lever: ["lever"], gears: ["gears"], wires: ["lamp"], float: ["ship"],
};

/** A small poster with an arrow. */
export function filmButton(id: FilmId, open: (id: FilmId) => void, cls = "film-btn") {
  const b = el("button", `paper ${cls}`);
  b.dataset.film = id;
  const p = el("img", "film-poster");
  p.src = poster(id);
  p.alt = "";
  p.draggable = false;
  b.append(p, el("i", "film-play"));
  b.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    open(id);
  });
  return b;
}

let live: { close(): void; key(code: string): void } | null = null;
/** Keys go to the film while it is on. */
export const filmKey = (code: string) => (live ? (live.key(code), true) : false);
export const closeFilm = () => live?.close();

/** Resolves with true when it was seen to the end. broken: it could not be shown at all. */
export function playFilm(id: FilmId, lang: Lang, after: Theme = "focus", broken?: () => void): Promise<boolean> {
  live?.close();
  const F = content.films[id];
  const text = pack(lang).films[id];
  // the story fills the whole screen; when it ends, the way begins
  const story = id.startsWith("story-");
  const o = el("div", `overlay cinema${story ? " story" : ""}`);
  const v = el("video", "cinema-pic");
  v.muted = true;
  v.playsInline = true;
  v.poster = poster(id);
  for (const [ext, type] of [["mp4", 'video/mp4; codecs="avc1.640028"'], ["webm", 'video/webm; codecs="vp9"']]) {
    const s = el("source");
    s.src = `./assets/film/${id}/film.${ext}`;
    s.type = type;
    v.append(s);
  }
  const line = el("div", "paper cinema-line");
  const dots = el("div", "cinema-dots");
  const btn = (cls: string, label: string, fn: () => void) => {
    const b = el("button", `paper cinema-btn ${cls}`, label);
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      e.stopPropagation();
      fn();
    });
    return b;
  };
  const stage = el("div", "cinema-stage");
  stage.append(v, el("i", "film-play"));
  const ctl = el("div", "cinema-ctl");
  o.append(stage, line, ctl);
  document.body.append(o);
  void setTheme("film");

  let at = -1;
  F.forEach((_, i) => {
    const d = el("button", "cinema-dot");
    d.addEventListener("pointerdown", (e) => (e.preventDefault(), go(i)));
    dots.append(d);
  });
  const shot = () => {
    let k = 0;
    while (k + 1 < F.length && v.currentTime >= F[k + 1] - 0.05) k++;
    return k;
  };
  const show = (k: number) => {
    if (k === at) return;
    at = k;
    line.textContent = text.shots[k];
    [...dots.children].forEach((d, i) => d.classList.toggle("on", i <= k));
  };
  const go = (k: number) => {
    v.currentTime = F[Math.max(0, Math.min(F.length - 1, k))] + 0.02;
    show(shot());
    void v.play().catch(() => {});
  };
  const toggle = () => (v.paused ? void v.play().catch(() => {}) : v.pause());
  show(0);
  return new Promise((resolve) => {
    let done = false;
    const close = () => {
      if (done) return;
      done = true;
      seen ||= shot() >= F.length - 1;
      live = null;
      v.pause();
      v.replaceChildren();
      v.load(); // let go of the memory: tablets have little
      o.remove();
      void setTheme(after);
      resolve(seen);
    };
    let seen = false;
    ctl.append(btn("back", "◀", () => go(shot() - 1)), dots, btn("on", "▶", () => (shot() >= F.length - 1 ? close() : go(shot() + 1))), btn("out", "✕", close));
    stage.addEventListener("pointerdown", (e) => (e.preventDefault(), toggle()));
    let rung = false;
    v.addEventListener("timeupdate", () => {
      show(shot());
      // every season gives back one note of the lullaby; in the last one it is heard whole
      const end = /^story-(\d)-end$/.exec(id);
      if (end && at === 3 && !rung && v.currentTime > F[3] + 1.2) (rung = true), end[1] === "7" ? sfx.lullaby() : sfx.bell(Number(end[1]) - 1);
    });
    v.addEventListener("pause", () => o.classList.add("still"));
    v.addEventListener("play", () => o.classList.remove("still", "over"));
    v.addEventListener("ended", () => {
      seen = true;
      o.classList.add("over");
      progress.seen[`film:${id}`] = (progress.seen[`film:${id}`] ?? 0) + 1;
      save();
      if (story) return void setTimeout(close, 700);
      sfx.chime();
    });
    // no network, or a format the device does not know: the page goes on without the film
    const fail = () => (broken?.(), close());
    v.lastElementChild!.addEventListener("error", fail);
    v.addEventListener("error", fail);
    live = {
      close,
      key: (code) => {
        if (code === "Space") toggle();
        else if (code === "ArrowRight") go(shot() + 1);
        else if (code === "ArrowLeft") go(shot() - 1);
        else if (/Enter|Escape/.test(code)) close();
      },
    };
    o.classList.add("still");
    void v.play().catch(() => {});
  });
}
