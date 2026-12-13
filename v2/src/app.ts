import { type Lang, type ThemeId, content, img, pack, voice, scriptOf } from "./content";
import { settings, progress, save } from "./store";
import { KeyGuard, browserGuard, enterFullscreen, exitFullscreen, isFullscreen, type KeyHit } from "./input";
import { OnScreenKeyboard } from "./keyboard";
import { unlockAudio, say, sfx, stopVoice, preload, prefetchVoice, applyVolume, voiceIdle, setMusic } from "./audio";
import * as fx from "./fx";
import { el, picture, sleep, pick, type Game, type Ctx, type Mood } from "./games/common";
import { FreeGame } from "./games/free";
import { FindGame } from "./games/find";
import { WordsGame } from "./games/words";
import { CountGame } from "./games/count";
import { VocabGame, LogicGame } from "./games/choice";
import { MemoryGame } from "./games/memory";
import { RobotGame } from "./games/robot";
import { BlueprintGame } from "./games/blueprint";
import { makeGear } from "./parent";
import * as map from "./map";
import * as art from "./art";

type Screen = "start" | "home" | "games" | "game" | "album";

interface Session {
  c: number;
  s: number;
  def: map.Station;
  done: number;
  misses: number;
}

interface CardDef {
  id: string;
  make: () => Game;
  hue: number;
  render: (lang: Lang) => HTMLElement[];
}

const firstLetter = (lang: Lang) => pack(lang).order[0];

const CARDS: CardDef[] = [
  { id: "free", hue: 320, make: () => new FreeGame(), render: () => [picture(content.ui.free, "pic card-pic")] },
  {
    id: "find",
    hue: 205,
    make: () => new FindGame("letters"),
    render: (l) => [el("span", "card-letter", firstLetter(l)), picture(content.ui.find, "pic card-pic small")],
  },
  {
    id: "words",
    hue: 140,
    make: () => new WordsGame(),
    render: (l) => {
      const t = el("div", "card-tiles");
      for (const p of pack(l).words[1].parts) t.append(el("span", "", p));
      return [picture(pack(l).words[1].emoji, "pic card-pic small"), t];
    },
  },
  { id: "count", hue: 35, make: () => new CountGame(), render: () => [picture(content.ui.digits, "pic card-pic")] },
  {
    id: "vocab",
    hue: 265,
    make: () => new VocabGame(),
    render: () => {
      const t = el("div", "card-trio");
      for (const cp of ["1f992", "1f34e", "1f697"]) t.append(picture(cp, "pic"));
      return [t];
    },
  },
  { id: "logic", hue: 0, make: () => new LogicGame(), render: () => [picture("1f914", "pic card-pic")] },
  { id: "memory", hue: 290, make: () => new MemoryGame(), render: () => [picture("1f3b4", "pic card-pic")] },
  {
    id: "digits",
    hue: 180,
    make: () => new FindGame("digits"),
    render: () => [el("span", "card-letter", "3"), picture(content.ui.find, "pic card-pic small")],
  },
  { id: "robot", hue: 220, make: () => new RobotGame(), render: () => [picture("1f916", "pic card-pic")] },
  { id: "blueprint", hue: 15, make: () => new BlueprintGame(), render: () => [picture("1f9f1", "pic card-pic")] },
];

const cardById = (id: string) => CARDS.find((c) => c.id === id)!;

/** Small picture for a map station. */
const STATION_ICON: Record<map.GameId, string> = {
  find: "1f50d", words: "1f9e9", count: "1f522", vocab: "1f992", logic: "1f914", memory: "1f3b4",
  digits: "1f522", robot: "1f916", blueprint: "1f9f1",
};

/** Where the 7 stops of a chapter sit on screen (% of the map area), a winding road. */
const SPOTS: [number, number][] = [[8, 72], [24, 40], [40, 70], [55, 34], [70, 66], [84, 36], [93, 74]];

const THEMES: ThemeId[] = ["meadow", "ice", "stage", "heroes"];

export class App {
  private root: HTMLElement;
  private screenEl!: HTMLElement;
  private screen: Screen = "start";
  private game: Game | null = null;
  private kbd: OnScreenKeyboard | null = null;
  private guard = new KeyGuard();
  private mascotEl!: HTMLImageElement;
  private starsEl!: HTMLElement;
  private homeBtn!: HTMLElement;
  private bg!: HTMLElement;
  private layoutHint!: HTMLElement;
  private comeback: HTMLElement | null = null;
  private parentOpen = false;
  private exited = false;
  private wrongLayout = 0;
  private homeFocus = -1;
  private idleTimer = 0;
  private idleCount = 0;
  private titleTimer = 0;
  private lastTitle = "";
  private session: Session | null = null;
  private mapChapter = -1;
  private fresh = "";
  private host: art.Host = "mira";

  constructor(root: HTMLElement) {
    this.root = root;
    browserGuard.init();
    this.build();
    this.guard.onKey = (h) => this.onKey(h);
    this.guard.onSmash = (h) => this.onSmash(h);
    this.guard.onExtra = (h) => this.kbd?.press(h.code, "soft");
    this.guard.passThrough = () => this.parentOpen;
    this.guard.active = true;
    document.addEventListener("fullscreenchange", () => this.onFullscreenChange());
    this.applyTheme();
    this.show("start");
    void art.loadArt().then(() => {
      this.applyTheme();
      this.mascot("idle");
    });
  }

  // ------------------------------------------------------------------ layout

  private build() {
    this.bg = el("div", "bg");
    const canvas = el("canvas", "fx");
    fx.initFx(canvas);
    const top = el("div", "topbar");
    this.homeBtn = el("button", "home-btn");
    this.homeBtn.append(picture(content.ui.home, "pic"));
    this.homeBtn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (this.screen === "game" && !this.session) this.show("games");
      else if (this.screen !== "home" && this.screen !== "start") this.show("home");
    });
    this.starsEl = el("div", "stars");
    for (let i = 0; i < 5; i++) this.starsEl.append(picture(content.ui.star, "pic star-slot"));
    const gear = makeGear({
      onOpen: () => {
        this.parentOpen = true;
        stopVoice();
      },
      onClose: (changed) => this.closeParent(changed),
      onExit: () => this.exitGame(),
    });
    top.append(this.homeBtn, this.starsEl, gear);
    this.screenEl = el("div", "screen");
    this.mascotEl = picture(content.themes[settings.theme].mascot, "pic mascot");
    this.layoutHint = el("div", "layout-hint");
    this.root.append(this.bg, this.screenEl, this.mascotEl, top, this.layoutHint, canvas);
    this.updateStars();
  }

  private applyTheme() {
    const t = content.themes[settings.theme];
    document.body.dataset.theme = settings.theme;
    this.mascotEl.src = art.hostPic(this.host, "idle") ?? img(t.mascot);
    const bg = art.bgPic(settings.theme);
    this.bg.style.backgroundImage = bg ? `url(${bg})` : "";
    this.bg.classList.toggle("painted", !!bg);
    document.body.classList.toggle("has-art", art.hasArt());
    this.bg.replaceChildren();
    // floating decorations, a different set per world
    const deco: Record<ThemeId, [string, number][]> = {
      meadow: [["2601", 0], ["1f308", 1], ["1f33c", 2], ["1f98b", 3]],
      ice: [["2744", 0], ["2744", 1], ["2744", 2], ["1f3f0", 4], ["26c4", 5], ["1f48e", 3]],
      stage: [["1f3b6", 0], ["1f49c", 1], ["2b50", 2], ["1f3a4", 3], ["2728", 5]],
      heroes: [["1f3f0", 4], ["1f6e1", 3], ["1f40e", 5], ["2b50", 2], ["1f409", 1]],
    };
    for (const [cp, slot] of deco[settings.theme]) {
      const p = picture(cp, `pic deco deco-${slot}`);
      p.onerror = () => p.remove();
      this.bg.append(p);
    }
    if (settings.theme === "ice")
      for (let i = 0; i < 14; i++) {
        const s = el("i", "snow");
        s.style.left = `${Math.random() * 100}%`;
        s.style.animationDelay = `${-Math.random() * 12}s`;
        s.style.animationDuration = `${8 + Math.random() * 8}s`;
        this.bg.append(s);
      }
    if (settings.theme === "stage") for (let i = 0; i < 3; i++) this.bg.append(el("i", `beam beam-${i}`));
  }

  /** Top bar: on the map's levels it shows the level's rounds, in free play the stars toward a sticker. */
  private updateStars() {
    const n = this.session ? this.session.def.rounds : 5;
    const on = this.session ? this.session.done : progress.stars;
    while (this.starsEl.children.length < n) this.starsEl.append(picture(content.ui.star, "pic star-slot"));
    while (this.starsEl.children.length > n) this.starsEl.lastElementChild!.remove();
    this.starsEl.classList.toggle("level", !!this.session);
    [...this.starsEl.children].forEach((s, i) => s.classList.toggle("on", i < on));
  }

  // ------------------------------------------------------------------ screens

  private show(s: Screen, game?: CardDef) {
    this.game?.stop();
    this.game = null;
    this.kbd = null;
    if (s !== "game") this.session = null;
    stopVoice();
    this.screen = s;
    this.screenEl.replaceChildren();
    document.body.dataset.screen = s;
    if (s === "start") this.renderStart();
    clearTimeout(this.idleTimer);
    if (s !== "game") {
      this.host = "mira";
      if (art.hasArt()) this.mascot("idle");
    }
    if (s === "home") this.renderMap();
    if (s === "games") this.renderHome();
    if (s === "home" || s === "games") {
      this.idleCount = 0;
      this.armHomeIdle();
    }
    this.updateStars();
    if (s === "album") this.renderAlbum();
    if (s === "game" && game) this.startGame(game);
  }

  private renderStart() {
    const wrap = el("div", "start");
    const btn = el("button", "play-btn");
    btn.append(picture(content.themes[settings.theme].mascot, "pic play-mascot"), el("span", "play-tri"));
    btn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.begin();
    });
    wrap.append(btn);
    this.screenEl.append(wrap);
  }

  /** First gesture: audio on, fullscreen + keyboard lock, guard on. */
  private async begin() {
    unlockAudio();
    applyVolume();
    this.exited = false;
    browserGuard.playing = true;
    this.guard.active = true;
    await enterFullscreen();
    this.preloadLang();
    this.show("home");
    setMusic(settings.music);
    say(settings.lang, [voice.hello]);
  }

  private preloadLang() {
    const L = pack(settings.lang);
    preload(settings.lang, [voice.hello, ...L.phrases.praise.map((_, i) => voice.praise(i))]);
    void prefetchVoice(settings.lang);
  }

  private themeRow(): HTMLElement {
    const themes = el("div", "theme-row");
    for (const t of THEMES) {
      const b = el("button", "theme-btn" + (t === settings.theme ? " on" : ""));
      b.append(picture(content.themes[t].icon, "pic"));
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        settings.theme = t;
        save();
        this.applyTheme();
        themes.querySelectorAll(".theme-btn").forEach((x) => x.classList.remove("on"));
        b.classList.add("on");
        sfx.chime();
        const r = b.getBoundingClientRect();
        fx.imageBurst(img(pick(content.themes[t].burst)), r.left + r.width / 2, r.top + r.height / 2, 10, 60);
        this.mascot("dance");
      });
      themes.append(b);
    }
    return themes;
  }

  private cornerButtons(): HTMLElement[] {
    const album = el("button", "album-btn");
    album.append(picture(content.ui.album, "pic"), el("span", "album-count", String(progress.stickers.length)));
    album.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.show("album");
    });
    this.hoverTitle(album, "album");
    if (this.screen !== "home") return [album];
    const all = el("button", "all-btn");
    for (const cp of ["1f50d", "1f916", "1f9e9", "1f9f1"]) all.append(picture(cp, "pic"));
    all.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      sfx.pop();
      this.show("games");
    });
    this.hoverTitle(all, "all");
    return [all, album];
  }

  /** All games as big cards (free choice). */
  private renderHome() {
    const wrap = el("div", "home");
    const grid = el("div", "cards");
    CARDS.forEach((c, i) => {
      const card = el("button", `card card-${c.id}`);
      card.style.setProperty("--hue", String(c.hue));
      card.style.animationDelay = `${i * 50}ms`;
      card.append(...c.render(settings.lang));
      card.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        sfx.pop();
        this.show("game", c);
      });
      this.hoverTitle(card, c.id);
      grid.append(card);
    });
    wrap.append(this.themeRow(), grid, ...this.cornerButtons());
    this.screenEl.append(wrap);
    this.homeFocus = -1;
    this.lastTitle = "";
  }

  // ------------------------------------------------------------------ adventure map

  private renderMap() {
    const lang = settings.lang;
    const [cc] = map.current(lang);
    if (this.mapChapter < 0 || this.mapChapter > cc) this.mapChapter = cc;
    const c = this.mapChapter;
    const wrap = el("div", "home map-home");
    const area = el("div", "map");
    // the road
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 100 100");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.classList.add("road");
    const d = SPOTS.map(([x, y], i) => {
      if (i === 0) return `M${x} ${y}`;
      const [px, py] = SPOTS[i - 1];
      return `C${(px + x) / 2} ${py} ${(px + x) / 2} ${y} ${x} ${y}`;
    }).join(" ");
    svg.innerHTML = `<path d="${d}" class="road-base"/><path d="${d}" class="road-line"/>`;
    area.append(svg);
    const stations = map.chapter(c, lang);
    SPOTS.forEach(([x, y], i) => {
      const chest = i === map.STATIONS_PER_CHAPTER;
      const open = map.isOpen(lang, c, i);
      const stars = map.starsAt(lang, c, i);
      const [cur0, cur1] = map.current(lang);
      const isCur = cur0 === c && cur1 === i;
      const node = el("button", "stop" + (chest ? " chest" : "") + (open ? "" : " locked") + (isCur ? " current" : "") + (stars ? " done" : ""));
      node.style.left = `${x}%`;
      node.style.top = `${y}%`;
      node.dataset.i = String(i);
      if (this.fresh === `${c}.${i}`) node.classList.add("fresh");
      const disc = el("div", "stop-disc");
      disc.append(picture(chest ? (stars ? "1f389" : content.ui.gift) : STATION_ICON[stations[i].game], "pic"));
      if (!open) disc.append(picture("1f512", "pic stop-lock"));
      node.append(disc);
      if (!chest) {
        node.append(el("span", "stop-num", String(c * map.STATIONS_PER_CHAPTER + i + 1)));
        const row = el("div", "stop-stars");
        for (let k = 0; k < 3; k++) row.append(picture(content.ui.star, "pic" + (k < stars ? " on" : "")));
        node.append(row);
      }
      if (isCur) {
        const hero = picture(content.themes[settings.theme].mascot, "pic stop-hero");
        const pic = art.hostPic("mira", "point");
        if (pic) hero.src = pic;
        node.append(hero);
      }
      node.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.openStop(i);
      });
      if (!chest) this.hoverTitle(node, stations[i].game);
      area.append(node);
    });
    // chapter switch
    const nav = el("div", "map-nav");
    const prev = el("button", "map-arrow", "◀");
    const next = el("button", "map-arrow", "▶");
    prev.disabled = c === 0;
    next.disabled = c >= cc;
    prev.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (c > 0) this.flipChapter(c - 1);
    });
    next.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (c < cc) this.flipChapter(c + 1);
    });
    const dots = el("div", "map-dots");
    for (let k = 0; k <= cc; k++) dots.append(el("i", k === c ? "on" : ""));
    nav.append(prev, dots, next);
    wrap.append(this.themeRow(), area, nav, ...this.cornerButtons());
    this.screenEl.append(wrap);
    this.homeFocus = -1;
    this.lastTitle = "";
    this.fresh = "";
  }

  private flipChapter(c: number) {
    this.mapChapter = c;
    sfx.chime();
    this.show("home");
  }

  private openStop(i: number) {
    const lang = settings.lang;
    const c = this.mapChapter;
    if (!map.isOpen(lang, c, i)) {
      const n = this.screenEl.querySelector<HTMLElement>(`.stop[data-i="${i}"]`);
      n?.classList.remove("nope");
      void n?.offsetWidth;
      n?.classList.add("nope");
      return void sfx.boop();
    }
    if (i === map.STATIONS_PER_CHAPTER) return void this.openChest(c);
    const def = map.chapter(c, lang)[i];
    map.applyFloors(def);
    sfx.pop();
    this.show("game", cardById(def.game));
    this.session = { c, s: i, def, done: 0, misses: 0 };
    this.updateStars();
  }

  private mapKey(h: KeyHit) {
    const stops = [...this.screenEl.querySelectorAll<HTMLElement>(".stop")];
    const open = stops.filter((s) => !s.classList.contains("locked"));
    if (h.code === "ArrowRight" || h.code === "ArrowDown" || h.code === "ArrowLeft" || h.code === "ArrowUp") {
      const d = h.code === "ArrowRight" || h.code === "ArrowDown" ? 1 : -1;
      const cur = open.findIndex((s) => s.classList.contains("focus"));
      const start = cur < 0 ? open.findIndex((s) => s.classList.contains("current")) : cur + d;
      const k = Math.max(0, Math.min(open.length - 1, start < 0 ? open.length - 1 : start));
      stops.forEach((s) => s.classList.remove("focus"));
      open[k]?.classList.add("focus");
      sfx.note(k + 2);
      const i = Number(open[k]?.dataset.i);
      if (i < map.STATIONS_PER_CHAPTER) {
        this.lastTitle = "";
        this.sayTitle(map.chapter(this.mapChapter, settings.lang)[i].game);
      }
      return;
    }
    if (h.code === "Enter" || h.code === "NumpadEnter" || h.code === "Space") {
      const f = stops.find((s) => s.classList.contains("focus")) ?? stops.find((s) => s.classList.contains("current"));
      if (f) return this.openStop(Number(f.dataset.i));
    }
    sfx.note(Math.floor(Math.random() * 12));
    fx.sparks(Math.random() * innerWidth, innerHeight * (0.3 + Math.random() * 0.4));
  }

  /** Level finished: 1-3 stars, then back to the map where the next stop lights up. */
  private async finishStation() {
    const ses = this.session;
    if (!ses) return;
    const lang = settings.lang;
    const stars = map.starsFor(ses.misses, ses.def.rounds);
    const before = map.current(lang);
    map.complete(lang, ses.c, ses.s, stars);
    await voiceIdle();
    if (this.session !== ses) return;
    this.game?.stop();
    const o = el("div", "overlay level-done");
    const card = el("div", "level-card");
    const row = el("div", "level-stars");
    for (let k = 0; k < 3; k++) {
      const p = picture(content.ui.star, "pic" + (k < stars ? " on" : ""));
      p.style.animationDelay = `${300 + k * 350}ms`;
      row.append(p);
    }
    card.append(picture(STATION_ICON[ses.def.game], "pic level-icon"), row);
    o.append(card);
    document.body.append(o);
    this.celebrate(innerWidth / 2, innerHeight / 2, stars === 3);
    for (let k = 0; k < stars; k++) setTimeout(() => sfx.note(6 + k * 2), 300 + k * 350);
    await say(lang, [voice.game("levelDone")]);
    await sleep(450);
    o.remove();
    const after = map.current(lang);
    if (after[0] !== before[0] || after[1] !== before[1]) this.fresh = `${after[0]}.${after[1]}`;
    this.mapChapter = after[0] > ses.c && after[1] > 0 ? after[0] : ses.c;
    if (this.screen === "game" && this.session === ses) this.show("home");
  }

  private async openChest(c: number) {
    const lang = settings.lang;
    if (map.starsAt(lang, c, map.STATIONS_PER_CHAPTER)) return void sfx.chime();
    const o = el("div", "overlay chest-show");
    const gift = picture(content.ui.gift, "pic chest-gift");
    o.append(gift);
    document.body.append(o);
    say(lang, [voice.game("chest")]);
    await new Promise<void>((res) => {
      const go = () => {
        o.removeEventListener("pointerdown", go);
        window.removeEventListener("keydown", go, true);
        res();
      };
      o.addEventListener("pointerdown", go);
      window.addEventListener("keydown", go, true);
      setTimeout(go, 6000);
    });
    stopVoice();
    gift.classList.add("open");
    sfx.fanfare();
    const left = content.stickers.filter((s) => !progress.stickers.includes(s));
    const sticker = pick(left.length ? left : content.stickers);
    if (!progress.stickers.includes(sticker)) progress.stickers.push(sticker);
    map.complete(lang, c, map.STATIONS_PER_CHAPTER, 1);
    await sleep(400);
    gift.replaceWith(picture(sticker, "pic sticker-big"));
    this.celebrate(innerWidth / 2, innerHeight / 2, true);
    await say(lang, [voice.sticker, voice.game("chapterDone")], { gap: 200 });
    await sleep(600);
    o.remove();
    this.mapChapter = c + 1;
    this.fresh = `${c + 1}.0`;
    this.show("home");
  }

  /** Mouse users (who can't read yet) hear the game's name when resting on a card. Touch taps start the game at once. */
  private hoverTitle(btn: HTMLElement, id: string) {
    btn.addEventListener("pointerenter", (e) => {
      if (e.pointerType !== "mouse") return;
      clearTimeout(this.titleTimer);
      this.titleTimer = window.setTimeout(() => this.sayTitle(id), 250);
    });
    btn.addEventListener("pointerleave", () => clearTimeout(this.titleTimer));
  }

  private sayTitle(id: string) {
    if ((this.screen !== "home" && this.screen !== "games") || this.parentOpen || this.lastTitle === id) return;
    this.lastTitle = id;
    say(settings.lang, [voice.title(id)]);
  }

  /** On the home screen, if nothing happens for a while, invite the child to pick a game. */
  private armHomeIdle() {
    clearTimeout(this.idleTimer);
    if (this.idleCount >= 3) return;
    this.idleTimer = window.setTimeout(() => {
      if ((this.screen !== "home" && this.screen !== "games") || this.parentOpen) return;
      this.idleCount++;
      say(settings.lang, [voice.game("pickGame")]);
      this.screenEl.querySelectorAll<HTMLElement>(".card, .stop.current").forEach((c, i) => {
        c.classList.remove("nudge");
        void c.offsetWidth;
        c.style.animationDelay = `${i * 80}ms`;
        c.classList.add("nudge");
      });
      this.armHomeIdle();
    }, this.idleCount === 0 ? 15000 : 40000);
  }

  private renderAlbum() {
    const wrap = el("div", "album");
    const grid = el("div", "album-grid");
    for (const cp of content.stickers) {
      const has = progress.stickers.includes(cp);
      const cell = el("div", "sticker-cell" + (has ? " has" : ""));
      cell.append(picture(cp, "pic"));
      if (has)
        cell.addEventListener("pointerdown", () => {
          sfx.boing();
          cell.classList.remove("jump");
          void cell.offsetWidth;
          cell.classList.add("jump");
        });
      grid.append(cell);
    }
    wrap.append(grid);
    this.screenEl.append(wrap);
  }

  private startGame(def: CardDef) {
    this.host = art.HOST_OF[def.id] ?? "mira";
    this.mascot("idle");
    const g = def.make();
    const gameEl = el("div", `game game-${def.id}`);
    const stage = el("div", "stage");
    gameEl.append(stage);
    if (g.kbdMode) {
      this.kbd = new OnScreenKeyboard(settings.lang, g.kbdMode);
      const wrap = el("div", "kbd-wrap");
      wrap.append(this.kbd.el);
      gameEl.append(wrap);
      // tablets: tap the on-screen keys
      this.kbd.el.addEventListener("pointerdown", (e) => {
        const k = (e.target as HTMLElement).closest(".key") as HTMLElement | null;
        if (!k) return;
        e.preventDefault();
        unlockAudio();
        this.dispatch({ code: k.dataset.code!, key: k.textContent ?? "", time: performance.now() });
      });
    }
    this.screenEl.append(gameEl);
    this.game = g;
    const ctx: Ctx = {
      lang: settings.lang,
      stage,
      kbd: this.kbd,
      reward: (x, y) => this.reward(x, y),
      mascot: (m) => this.mascot(m),
      celebrate: (x, y, big) => this.celebrate(x, y, big),
      miss: () => {
        if (this.session && this.game === g) this.session.misses++;
      },
    };
    g.start(ctx);
  }

  // ------------------------------------------------------------------ input

  private onKey(h: KeyHit) {
    unlockAudio();
    if (this.comeback) return void this.resume();
    if (!this.exited && browserGuard.playing && !isFullscreen() && document.fullscreenEnabled) enterFullscreen();
    this.checkLayout(h);
    if (this.screen === "start") return void this.begin();
    this.dispatch(h);
  }

  private dispatch(h: KeyHit) {
    if (this.screen === "game" && this.game) return this.game.key(h);
    if (this.screen === "home") {
      this.armHomeIdle();
      return this.mapKey(h);
    }
    if (this.screen === "games") {
      this.armHomeIdle();
      return this.homeKey(h);
    }
    if (this.screen === "album") {
      sfx.note(Math.floor(Math.random() * 10));
      fx.stars(Math.random() * innerWidth, innerHeight * 0.5, 8);
    }
  }

  private homeKey(h: KeyHit) {
    const cards = [...this.screenEl.querySelectorAll<HTMLElement>(".card")];
    if (h.code === "ArrowRight" || h.code === "ArrowDown" || h.code === "ArrowLeft" || h.code === "ArrowUp") {
      const d = h.code === "ArrowRight" || h.code === "ArrowDown" ? 1 : -1;
      this.homeFocus = (this.homeFocus + d + cards.length) % cards.length;
      cards.forEach((c, i) => c.classList.toggle("focus", i === this.homeFocus));
      sfx.note(this.homeFocus + 2);
      this.lastTitle = "";
      this.sayTitle(CARDS[this.homeFocus].id);
      return;
    }
    if ((h.code === "Enter" || h.code === "NumpadEnter") && this.homeFocus >= 0) return this.show("game", CARDS[this.homeFocus]);
    sfx.note(Math.floor(Math.random() * 12));
    fx.sparks(Math.random() * innerWidth, innerHeight * (0.3 + Math.random() * 0.4));
  }

  private onSmash(h: KeyHit) {
    unlockAudio();
    if (this.comeback) return void this.resume();
    if (this.screen === "game" && this.game?.smash) return this.game.smash(h);
    sfx.splat();
    fx.splat(innerWidth / 2, innerHeight / 2);
    this.mascot("dance");
  }

  /** Keys are read by position (event.code), so the game works in any layout; we only hint the parent. */
  private checkLayout(h: KeyHit) {
    if (!/^Key[A-Z]$/.test(h.code)) return;
    const s = scriptOf(h.key);
    if (!s) return;
    const want = pack(settings.lang).script;
    this.wrongLayout = s === want ? 0 : this.wrongLayout + 1;
    const show = this.wrongLayout >= 3;
    this.layoutHint.classList.toggle("show", show);
    if (show) this.layoutHint.textContent = want === "cyrillic" ? "⌨ РУС" : "⌨ ENG";
  }

  // ------------------------------------------------------------------ fullscreen

  private onFullscreenChange() {
    if (isFullscreen()) {
      this.comeback?.remove();
      this.comeback = null;
      return;
    }
    if (this.exited || this.parentOpen || !browserGuard.playing || this.screen === "start") return;
    // fell out of fullscreen (Esc held, F11...): a big friendly button brings it back
    this.comeback = el("div", "overlay comeback");
    const b = el("button", "play-btn");
    b.append(picture(content.themes[settings.theme].mascot, "pic play-mascot"), el("span", "play-tri"));
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.resume();
    });
    this.comeback.append(b);
    document.body.append(this.comeback);
  }

  private async resume() {
    this.comeback?.remove();
    this.comeback = null;
    await enterFullscreen();
  }

  private closeParent(changed: boolean) {
    this.parentOpen = false;
    applyVolume();
    setMusic(settings.music && !this.exited);
    if (changed) {
      this.applyTheme();
      this.preloadLang();
      if (this.screen !== "start") this.show("home");
    }
    if (!this.exited && browserGuard.playing && !isFullscreen()) enterFullscreen();
  }

  private exitGame() {
    this.parentOpen = false;
    this.exited = true;
    browserGuard.playing = false;
    this.guard.active = false;
    setMusic(false);
    exitFullscreen();
    this.show("start");
  }

  // ------------------------------------------------------------------ feedback

  mascot(m: Mood) {
    const e = this.mascotEl;
    const pic = art.hostPic(this.host, m);
    if (pic && !e.src.endsWith(pic.slice(1))) e.src = pic;
    e.classList.remove("happy", "think", "oops", "dance");
    void e.offsetWidth;
    if (m !== "idle") e.classList.add(m);
  }

  celebrate(x = innerWidth / 2, y = innerHeight / 2, big = false) {
    sfx.fanfare();
    fx.confetti(x, y, big ? 140 : 80);
    fx.imageBurst(img(pick(content.themes[settings.theme].burst)), x, y, big ? 12 : 7, 64);
    if (big) fx.balloons(10);
  }

  private async reward(x?: number, y?: number) {
    const ses = this.session;
    if (ses) {
      ses.done++;
      const slot = this.starsEl.children[ses.done - 1] as HTMLElement | undefined;
      if (slot && x !== undefined) {
        const r = slot.getBoundingClientRect();
        fx.sparks(r.left + r.width / 2, r.top + r.height / 2, "#ffd60a");
      }
      this.updateStars();
      if (ses.done >= ses.def.rounds) {
        void this.finishStation();
        // keep the game waiting: it is stopped when the level screen appears
        return new Promise<void>(() => {});
      }
      return;
    }
    progress.stars++;
    const slot = this.starsEl.children[Math.min(4, progress.stars - 1)] as HTMLElement | undefined;
    if (slot && x !== undefined && y !== undefined) {
      const r = slot.getBoundingClientRect();
      fx.sparks(r.left + r.width / 2, r.top + r.height / 2, "#ffd60a");
    }
    this.updateStars();
    save();
    if (progress.stars < 5) return;
    await voiceIdle();
    await sleep(300);
    progress.stars = 0;
    const left = content.stickers.filter((s) => !progress.stickers.includes(s));
    const sticker = pick(left.length ? left : content.stickers);
    if (!progress.stickers.includes(sticker)) progress.stickers.push(sticker);
    save();
    const o = el("div", "overlay sticker-show");
    o.append(picture(sticker, "pic sticker-big"));
    document.body.append(o);
    this.celebrate(innerWidth / 2, innerHeight / 2, true);
    await say(settings.lang, [voice.sticker]);
    await sleep(1200);
    o.classList.add("away");
    await sleep(600);
    o.remove();
    this.updateStars();
  }
}
