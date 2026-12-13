import { type Lang, type ThemeId, content, img, pack, voice, scriptOf } from "./content";
import { settings, progress, save } from "./store";
import { KeyGuard, browserGuard, enterFullscreen, exitFullscreen, isFullscreen, type KeyHit } from "./input";
import { OnScreenKeyboard } from "./keyboard";
import { unlockAudio, say, sfx, stopVoice, preload, applyVolume, voiceIdle, setMusic } from "./audio";
import * as fx from "./fx";
import { el, picture, sleep, pick, type Game, type Ctx, type Mood } from "./games/common";
import { FreeGame } from "./games/free";
import { FindGame } from "./games/find";
import { WordsGame } from "./games/words";
import { CountGame } from "./games/count";
import { VocabGame, LogicGame } from "./games/choice";
import { MemoryGame } from "./games/memory";
import { makeGear } from "./parent";

type Screen = "start" | "home" | "game" | "album";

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
];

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
      if (this.screen === "game" || this.screen === "album") this.show("home");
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
    this.mascotEl.src = img(t.mascot);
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

  private updateStars() {
    [...this.starsEl.children].forEach((s, i) => s.classList.toggle("on", i < progress.stars));
  }

  // ------------------------------------------------------------------ screens

  private show(s: Screen, game?: CardDef) {
    this.game?.stop();
    this.game = null;
    this.kbd = null;
    stopVoice();
    this.screen = s;
    this.screenEl.replaceChildren();
    document.body.dataset.screen = s;
    if (s === "start") this.renderStart();
    clearTimeout(this.idleTimer);
    if (s === "home") {
      this.renderHome();
      this.idleCount = 0;
      this.armHomeIdle();
    }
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
  }

  private renderHome() {
    const wrap = el("div", "home");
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
    const grid = el("div", "cards");
    CARDS.forEach((c, i) => {
      const card = el("button", `card card-${c.id}`);
      card.style.setProperty("--hue", String(c.hue));
      card.style.animationDelay = `${i * 60}ms`;
      card.append(...c.render(settings.lang));
      card.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        sfx.pop();
        this.show("game", c);
      });
      this.hoverTitle(card, c.id);
      grid.append(card);
    });
    const album = el("button", "album-btn");
    album.append(picture(content.ui.album, "pic"), el("span", "album-count", String(progress.stickers.length)));
    album.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      this.show("album");
    });
    this.hoverTitle(album, "album");
    wrap.append(themes, grid, album);
    this.screenEl.append(wrap);
    this.homeFocus = -1;
    this.lastTitle = "";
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
    if (this.screen !== "home" || this.parentOpen || this.lastTitle === id) return;
    this.lastTitle = id;
    say(settings.lang, [voice.title(id)]);
  }

  /** On the home screen, if nothing happens for a while, invite the child to pick a game. */
  private armHomeIdle() {
    clearTimeout(this.idleTimer);
    if (this.idleCount >= 3) return;
    this.idleTimer = window.setTimeout(() => {
      if (this.screen !== "home" || this.parentOpen) return;
      this.idleCount++;
      say(settings.lang, [voice.game("pickGame")]);
      this.screenEl.querySelectorAll<HTMLElement>(".card").forEach((c, i) => {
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
