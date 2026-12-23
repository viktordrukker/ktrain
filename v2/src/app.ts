import { enliven } from "./figure";
import { type Lang, content, pack, voice, scriptOf } from "./content";
import { type GameId, settings, progress, save, freeze, thaw, isFree } from "./store";
import { KeyGuard, browserGuard, enterFullscreen, exitFullscreen, isFullscreen, type KeyHit } from "./input";
import { initNames } from "./names";
import { initTouch, isIOS, isTouch } from "./touch";
import { OnScreenKeyboard } from "./keyboard";
import { unlockAudio, say, speaks, sfx, stopVoice, preload, prefetchVoice, applyVolume, voiceIdle, setMusic, setTheme } from "./audio";
import * as fx from "./fx";
import * as learn from "./learn";
import { el, picture, letterEl, sleep, type Game, type Ctx, type Mood } from "./games/common";
import { ReadGame, wordEl } from "./games/read";
import { TypeGame } from "./games/type";
import { MathGame } from "./games/math";
import { MoneyGame } from "./games/money";
import { ClockGame } from "./games/clock";
import { KnowGame, PlaceGame } from "./games/know";
import { ComicGame } from "./games/comic";
import { CinemaGame } from "./games/cinema";
import { closeFilm, filmKey } from "./film";
import { CountGame } from "./games/count";
import { DigitGame } from "./games/digit";
import { OrderGame } from "./games/order";
import { KeysGame } from "./games/keys";
import { AbcGame } from "./games/abc";
import { MulGame } from "./games/mul";
import { EqnGame } from "./games/eqn";
import { PhysGame } from "./games/phys";
import { SudokuGame } from "./games/sudoku";
import { TaleGame } from "./games/tale";
import { TraceGame } from "./games/trace";
import { LogicGame } from "./games/choice";
import { MemoryGame } from "./games/memory";
import { RobotGame } from "./games/robot";
import { BlueprintGame } from "./games/blueprint";
import { makeGear } from "./parent";
import { find, give, pieceEl, pieceOf, renderValley } from "./valley";
import { renderAlbum } from "./album";
import { foxPic, scene, type FoxMood } from "./art";
import { heroBadge, heroMood, heroPic, isPainted, renderWorlds, world, worldPath, worldScene } from "./worlds";
import { CHAPTERS, KNOWS, SKILLS, advance, inTurn, isOpen, mainNow, type Chapter } from "./path";
import { PenGame } from "./games/pen";
import { NumWordGame } from "./games/numword";
import { episodeKey, hasStory, isNew, isOver, playEpisode, playFinale } from "./episode";
import { bar, levelCard, renderLevels, wardrobe } from "./levels";
import { playAgain } from "./course";
import { hideHand, showHand } from "./hand";
import { walk3d, type Walk3d } from "./walk3d";

type Screen = "home" | "games" | "levels" | "game" | "garden" | "album" | "worlds" | "evening";

/** One stop of today's walk being played. */
interface Session {
  step: number;
  rounds: number;
}

const GAMES: Record<GameId, () => Game> = {
  read: () => new ReadGame(),
  type: () => new TypeGame(),
  math: () => new MathGame(),
  car: () => new KnowGame("car"),
  space: () => new KnowGame("space"),
  body: () => new KnowGame("body"),
  house: () => new KnowGame("house"),
  numword: () => new NumWordGame(),
  pen: () => new PenGame(),
  film: () => new CinemaGame(),
  farm: () => new PlaceGame("farm"),
  forest: () => new PlaceGame("forest"),
  sea: () => new PlaceGame("sea"),
  africa: () => new PlaceGame("africa"),
  food: () => new PlaceGame("food"),
  money: () => new MoneyGame(),
  clock: () => new ClockGame(),
  comic: () => new ComicGame(),
  count: () => new CountGame(),
  digit: () => new DigitGame(),
  order: () => new OrderGame(),
  keys: () => new KeysGame(),
  abc: () => new AbcGame(),
  mul: () => new MulGame(),
  eqn: () => new EqnGame(),
  phys: () => new PhysGame(),
  sudoku: () => new SudokuGame(),
  tale: () => new TaleGame(),
  trace: () => new TraceGame(),
  robot: () => new RobotGame(),
  blueprint: () => new BlueprintGame(),
  logic: () => new LogicGame(),
  memory: () => new MemoryGame(),
};
/** The book shows what is open: by the season, or by a parent. */
const book = () => [...SKILLS, ...KNOWS].filter(isOpen);

function foxImg(m: FoxMood, cls: string) {
  const i = el("img", `pic ${cls}`);
  i.src = foxPic(m);
  i.alt = "";
  i.draggable = false;
  return i;
}

/** The guide she has chosen. */
function heroImg(m: FoxMood, cls: string) {
  const i = foxImg(m, cls);
  i.src = heroPic(m);
  if (isPainted()) i.classList.add("tall");
  return i;
}

/** The picture that stands for an activity; letters and numbers stand for themselves. */
function icon(g: GameId, lang: Lang): HTMLElement {
  const word = (syl: string[], cls = "") => {
    const w = wordEl({ syl });
    w.className = `icon-word ${cls}`;
    return w;
  };
  const colour = (id: string) => content.colors.find((c) => c.id === id)!.hex;
  switch (g) {
    case "read": {
      const w = pack(lang).read.find((x) => x.syl.length === 2) ?? pack(lang).read[0];
      return word(w.syl);
    }
    case "type":
      return word([pack(lang).order[0]], "caret");
    case "count": {
      const t = el("div", "icon-dice");
      for (let i = 0; i < 5; i++) t.append(el("i"));
      return t;
    }
    case "digit":
      return el("div", "icon-word digits", "123");
    case "order": {
      const t = el("div", "icon-order");
      for (const h of [30, 60, 100]) {
        const b = el("i");
        b.style.height = `${h}%`;
        t.append(b);
      }
      return t;
    }
    case "keys": {
      const t = el("div", "icon-keys");
      for (const id of pack(lang).order.slice(0, 2)) t.append(letterEl("key icon-key", id));
      return t;
    }
    case "abc": {
      const w = word([pack(lang).order[0]], "big");
      const low = pack(lang).order[0].toLowerCase();
      w.append(el("span", "syl small", low));
      return w;
    }
    case "mul":
      return el("div", "icon-word sign", "3×4");
    case "eqn":
      return el("div", "icon-word sign", "x+2");
    case "phys": {
      const d = el("div", "icon-planet");
      d.innerHTML = '<svg viewBox="0 0 100 80"><path d="M50 42 L30 76 H70 Z" fill="#c79a6c" stroke="#5a4642" stroke-width="4" stroke-linejoin="round"/><path d="M8 52 L92 32" stroke="#8a6a50" stroke-width="8" stroke-linecap="round"/><rect x="8" y="26" width="22" height="22" rx="4" fill="#5e8fa7" stroke="#5a4642" stroke-width="3" transform="rotate(-13 19 37)"/><circle cx="82" cy="22" r="8" fill="#b4533f" stroke="#5a4642" stroke-width="3"/></svg>';
      return d;
    }
    case "sudoku": {
      const t = el("div", "icon-sud");
      for (const id of ["red", "blue", "", "red"]) {
        const b = el("i");
        if (id) b.style.background = colour(id);
        t.append(b);
      }
      return t;
    }
    case "tale": {
      const t = el("div", "icon-tale");
      for (const n of [2, 1, 3]) t.append(el("i", "", String(n)));
      return t;
    }
    case "math":
      return el("div", "icon-word sign", "2+3");
    case "space": {
      const d = el("div", "icon-planet");
      d.innerHTML = '<svg viewBox="0 0 100 70"><path d="M12 44 A42 11 -14 0 1 88 24" fill="none" stroke="#d9bd8a" stroke-width="7"/><circle cx="50" cy="35" r="25" fill="#dcb873"/><path d="M12 44 A42 11 -14 0 0 88 24" fill="none" stroke="#b98f4f" stroke-width="7"/></svg>';
      return d;
    }
    case "body": {
      const d = el("div", "icon-planet");
      d.innerHTML = '<svg viewBox="0 0 100 90"><path d="M50 84 C8 54 6 18 30 12 C42 10 48 20 50 28 C52 20 58 10 70 12 C94 18 92 54 50 84 Z" fill="#c0463a"/><path d="M16 46 H36 L43 32 L53 62 L60 46 H84" fill="none" stroke="#fcfaf2" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/></svg>';
      return d;
    }
    case "film": {
      const d = el("div", "icon-film");
      d.append(el("i", "film-play"));
      return d;
    }
    case "pen": {
      const d = el("div", "icon-planet");
      d.innerHTML = '<svg viewBox="0 0 100 74"><path d="M4 18 H96 M4 60 H96" stroke="#9db7c4" stroke-width="3"/><path d="M8 54 C18 10 30 14 34 40 C38 66 48 64 58 24" fill="none" stroke="#2f5a78" stroke-width="7" stroke-linecap="round"/><g transform="rotate(38 74 30)"><rect x="68" y="-14" width="13" height="40" rx="3" fill="#e0a93f" stroke="#5a4642" stroke-width="3"/><path d="M68 26 L74.5 42 L81 26 Z" fill="#f4e2c0" stroke="#5a4642" stroke-width="3" stroke-linejoin="round"/></g></svg>';
      return d;
    }
    case "numword":
      return word([pack(lang).numbers[5].toUpperCase()]);
    case "farm":
      return picture("1f42e", "pic icon-pic");
    case "forest":
      return picture("1f994", "pic icon-pic");
    case "sea":
      return picture("1f433", "pic icon-pic");
    case "africa":
      return picture("1f992", "pic icon-pic");
    case "food":
      return picture("1f353", "pic icon-pic");
    case "house":
      return picture("1f3e0", "pic icon-pic");
    case "money": {
      const t = el("div", "icon-coins");
      t.append(el("span", "coin c5", "5"), el("span", "coin c1", "1"));
      return t;
    }
    case "clock": {
      const d = el("div", "icon-planet");
      d.innerHTML = '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" fill="#fffdf6" stroke="#a07a58" stroke-width="9"/><path d="M50 52 V24" stroke="#3b6b88" stroke-width="6" stroke-linecap="round"/><path d="M50 52 L68 62" stroke="#b4533f" stroke-width="8" stroke-linecap="round"/><circle cx="50" cy="52" r="5" fill="#5a4642"/></svg>';
      return d;
    }
    case "comic": {
      const t = el("div", "icon-pair");
      for (const n of ["fox-calm", "wolf-calm"]) {
        const i = el("img", "pic");
        i.src = `./assets/art/${n}.webp`;
        i.alt = "";
        t.append(i);
      }
      return t;
    }
    case "blueprint": {
      const t = el("div", "icon-bricks");
      for (const id of ["red", "yellow", "blue"]) {
        const b = el("i", "bp-cell brick");
        b.style.setProperty("--c", colour(id));
        t.append(b);
      }
      return t;
    }
    case "logic": {
      const t = el("div", "icon-dots");
      for (const id of ["red", "blue", "red", ""]) {
        const b = el("i", "", id ? "" : "?");
        if (id) b.style.background = colour(id);
        t.append(b);
      }
      return t;
    }
    case "memory": {
      const t = el("div", "icon-pair twins");
      t.append(picture("1f98b"), picture("1f98b"));
      return t;
    }
    default:
      return picture({ car: "1f697", trace: "270f", robot: "1f916" }[g as "car"], "pic icon-pic");
  }
}

/** In free play every eighth answer brings a piece for the valley, as a stop of the walk does. */
const FREE_FIND = 8;

/** Where the six stones and the gate stand, in % of the screen: always on the ground of the painted place, nearer ones lower and bigger. */
type Spots = [number, number][];
const LAND: Spots = [[10, 84], [24, 89], [38, 82], [51, 89], [64, 82], [77, 88], [90, 79]];
const PORT: Spots = [[17, 89], [44, 93], [72, 90], [83, 80], [57, 77], [31, 79], [50, 69]];
const SPOTS: Record<string, { land?: Spots; port?: Spots }> = {
  sound: { land: [[17, 88], [28, 92], [40, 85], [51, 91], [62, 85], [73, 91], [83, 86]], port: [[17, 89], [44, 93], [72, 90], [78, 81], [55, 78], [32, 80], [50, 71]] },
  spark: { land: [[10, 86], [24, 91], [38, 85], [51, 91], [64, 85], [77, 91], [90, 84]], port: [[17, 93], [43, 95], [69, 93], [84, 87], [61, 84], [37, 85], [15, 83]] },
};
/** Nearer is bigger. */
const depth = (y: number) => 0.78 + ((y - 66) / 30) * 0.3;

export class App {
  private root: HTMLElement;
  private screenEl!: HTMLElement;
  private screen: Screen = "home";
  private game: Game | null = null;
  private gameId: GameId = "read";
  private kbd: OnScreenKeyboard | null = null;
  private guard = new KeyGuard();
  private foxEl!: HTMLImageElement;
  private bubble!: HTMLElement;
  private bubbleTimer = 0;
  private stepsEl!: HTMLElement;
  private homeBtn!: HTMLElement;
  private bg!: HTMLElement;
  private layoutHint!: HTMLElement;
  private comeback: HTMLElement | null = null;
  private parentOpen = false;
  private exited = false;
  private wrongLayout = 0;
  private focus = -1;
  private idleTimer = 0;
  private titleTimer = 0;
  private lastTitle = "";
  private moodTimer = 0;
  private session: Session | null = null;
  private tally = { ok: 0, miss: 0 };
  private slowAt = 0;

  constructor(root: HTMLElement) {
    this.root = root;
    browserGuard.init();
    initNames(); // before the taps are held back until the finger lifts
    initTouch(() => this.back());
    this.build();
    this.guard.onKey = (h) => this.onKey(h);
    this.guard.onSmash = () => this.onSmash();
    this.guard.onExtra = () => {};
    this.guard.passThrough = () => this.parentOpen;
    this.guard.active = true;
    document.addEventListener("fullscreenchange", () => this.onFullscreenChange());
    addEventListener("resize", () => {
      this.paintBg();
      if (this.screen === "home") this.show("home"); // the path is laid for this shape of screen
    });
    // on a tablet the full screen comes back with the next touch, without a question
    addEventListener("pointerup", (e) => {
      if (e.pointerType !== "mouse" && browserGuard.playing && !this.exited && !this.parentOpen && !isFullscreen()) void enterFullscreen();
    });
    addEventListener("world", () => {
      this.paintBg();
      this.fox("calm");
    });
    setInterval(() => this.tick(), 5000);
    addEventListener("levelup", (e) => (this.newLevel = (e as CustomEvent<{ g: GameId; level: number }>).detail));
    addEventListener("caption", (e) => this.caption((e as CustomEvent<string>).detail));
    // the day opens on the path itself; the first touch or key wakes the sound and the full screen
    for (const t of ["pointerup", "keydown"]) addEventListener(t, () => this.begin(), { capture: true });
    learn.ensureLevels(settings.lang);
    this.show("home");
  }

  /** A phrase for playing without the voice: a bubble beside the hero. It goes by itself. */
  private caption(text: string) {
    clearTimeout(this.bubbleTimer);
    if (!text || this.parentOpen) return void this.bubble.classList.remove("show");
    this.bubble.textContent = text;
    this.bubble.classList.add("show");
    this.bubbleTimer = window.setTimeout(() => this.bubble.classList.remove("show"), 2600 + text.length * 55);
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
      this.up();
    });
    this.stepsEl = el("div", "steps");
    const gear = makeGear({
      onOpen: () => {
        // free play leaves no trace, but what a parent sets has to stay: the game ends first
        if (isFree()) this.show("games");
        this.parentOpen = true;
        stopVoice();
      },
      onClose: (changed) => this.closeParent(changed),
      onExit: () => this.exitGame(),
    });
    top.append(this.homeBtn, this.stepsEl, gear);
    this.screenEl = el("div", "screen");
    this.foxEl = foxImg("calm", "fox");
    this.layoutHint = el("div", "layout-hint");
    this.bubble = el("div", "bubble");
    this.root.append(this.bubble);
    this.root.append(this.bg, this.screenEl, this.foxEl, top, this.layoutHint, canvas);
  }

  private paintBg() {
    const name = this.screen === "evening" ? "evening" : this.screen === "garden" ? "yard" : settings.place !== "auto" ? settings.place : "";
    const way = this.screen === "home" && !name ? worldPath() : null;
    this.bg.style.backgroundImage = `url(${way ? way.src : name ? scene(name) : worldScene()})`;
    // the painted way has to be on the screen whole: a little stretching is not seen, cut stones are
    this.bg.style.backgroundSize = way && this.stretch() ? "100% 100%" : "";
    document.body.dataset.world = world();
  }

  private get ratio() {
    return innerWidth / innerHeight / (innerHeight > innerWidth ? 9 / 16 : 16 / 9);
  }
  private stretch() {
    return this.ratio > 0.74 && this.ratio < 1.36;
  }
  /** Where a point of the picture is on the screen, in %. */
  private onScreen([x, y]: [number, number]): [number, number] {
    if (this.stretch()) return [x, y];
    const k = this.ratio;
    return k > 1 ? [x, 100 - (100 - y) * k] : [Math.max(7, Math.min(93, 50 + (x - 50) / k)), y];
  }

  /**
   * The row on top: not dots but what she has made herself, word by word and sum by sum.
   * On the walk the empty places show how much is left; in free play it is a shelf of the last eight.
   */
  private updateSteps() {
    // on the walk: the tasks of this stop. In a skill from the book: the tasks of this level, some of them may be behind already
    const S = this.screen === "game" && !this.session && !isFree() && !this.replaying ? learn.standing(this.gameId, settings.lang) : null;
    const n = this.session?.rounds ?? S?.need ?? 0;
    this.stepsEl.replaceChildren(...Array.from({ length: n }, (_, i) => {
      const s = el("div", "slot");
      if (S && i < S.done) s.classList.add("on"), s.append(picture("1f33f"));
      return s;
    }));
    this.stepsEl.classList.toggle("free", !n);
  }
  private addToken(x: number, y: number, token?: Element) {
    let slot = this.stepsEl.querySelector<HTMLElement>(".slot:not(.on)");
    if (this.stepsEl.classList.contains("free")) {
      slot = this.stepsEl.appendChild(el("div", "slot"));
      while (this.stepsEl.children.length > FREE_FIND) this.stepsEl.firstElementChild!.remove();
    }
    if (!slot) return;
    slot.classList.add("on");
    const t = token ?? picture("1f33f");
    slot.append(t);
    const n = t.classList.contains("tok") ? (t.textContent ?? "").length : 0;
    slot.classList.toggle("text", n > 0);
    slot.style.setProperty("--n", String(Math.max(2, n)));
    // it flies up from the place where she made it
    const b = slot.getBoundingClientRect();
    t.animate([{ transform: `translate(${x - b.left - b.width / 2}px, ${y - b.top - b.height / 2}px) scale(2.2)`, opacity: 0.2 }, { opacity: 1, offset: 0.35 }, { transform: "none", opacity: 1 }], { duration: 750, easing: "cubic-bezier(.4,0,.2,1)" });
  }

  // ------------------------------------------------------------------ screens

  private show(s: Screen, game?: GameId, free = false) {
    this.closeGame();
    this.stage?.stop();
    this.stage = null;
    hideHand();
    this.bubble.classList.remove("show");
    this.valley = null;
    if (s !== "game") this.session = null;
    if ((s === "home" || s === "games" || s === "album" || s === "levels") && learn.timeLeft() <= 0 && !this.toValley()) s = "evening";
    stopVoice();
    this.screen = s;
    if (game) this.gameId = game;
    if (free) freeze();
    document.body.classList.toggle("free-play", free);
    document.body.classList.remove("wide");
    this.screenEl.replaceChildren();
    document.body.dataset.screen = s;
    void setTheme(s === "game" ? "focus" : s === "garden" ? "valley" : s === "evening" ? "evening" : ["sound", "swift"].includes(world()) ? "night" : "path");
    this.paintBg();
    this.updateSteps();
    this.focus = -1;
    this.lastTitle = "";
    clearTimeout(this.idleTimer);
    if (s === "home") this.renderHome();
    if (s === "games") this.renderBook();
    if (s === "garden") this.openValley();
    if (s === "worlds") this.valley = renderWorlds(this.screenEl, (g) => icon(g, settings.lang), () => this.show("home"), (w) => wardrobe(w, settings.lang));
    if (s === "levels" && game)
      this.valley = renderLevels(this.screenEl, game, settings.lang, icon(game, settings.lang), (again) => {
        this.replaying = again !== null;
        if (game === "count") playAgain(again);
        else if (again !== null) learn.replay(game, settings.lang, again);
        this.show("game", game);
      }, hasStory(game, settings.lang) ? () => void playEpisode(game, "start", settings.lang, "path") : null);
    if (s === "album") this.valley = renderAlbum(this.screenEl, (g) => icon(g, settings.lang), (g) => this.choose(g));
    if (s === "evening") this.renderEvening();
    if (s === "game" && game) this.startGame(game);
  }

  /** The browser's "back", by a button or a swipe: one step back inside the game. False = let it leave. */
  private back(): boolean {
    if (this.exited) return false;
    if (episodeKey("Escape") || filmKey("Escape")) return true;
    if (this.parentOpen || this.comeback || this.skipFind || this.screen === "home" || this.screen === "evening") return true;
    this.up();
    return true;
  }
  /** One step out: from a game to its levels, from the levels to the book, from the book to the way. */
  private up() {
    if (this.screen === "game" && !this.session) return isFree() || !this.hasMap(this.gameId) ? this.show("games") : this.show("levels", this.gameId);
    this.show(this.screen === "levels" ? "games" : "home");
  }
  private hasMap = (g: GameId) => !!learn.standing(g, settings.lang);
  private newLevel: { g: GameId; level: number } | null = null;
  private replaying = false;

  /** From the book: a skill whose turn has come opens its map; one that is still ahead is only a game. */
  private choose(g: GameId) {
    sfx.pop();
    if (SKILLS.includes(g) && !inTurn(g, settings.lang)) {
      this.show("game", g, true);
      return;
    }
    void this.begins(g, () => this.show(this.hasMap(g) ? "levels" : "game", g));
  }
  /** The first time a skill is met on the way, its episode opens. */
  private async begins(g: GameId, then: () => void) {
    if (SKILLS.includes(g) && isNew(g, "start", settings.lang)) {
      const at = this.screen;
      await playEpisode(g, "start", settings.lang, "path");
      if (this.screen !== at) return;
    }
    then();
  }

  private closeGame() {
    closeFilm();
    document.body.classList.remove("on-sky");
    this.helperGoes();
    if (!this.game) return;
    playAgain(null);
    learn.replay(this.gameId, settings.lang, null);
    this.replaying = false;
    this.newLevel = null;
    this.game.stop();
    this.game = null;
    this.kbd = null;
    if (isFree()) thaw();
    else learn.record(this.gameId, settings.lang, this.tally.ok, this.tally.miss);
    this.tally = { ok: 0, miss: 0 };
  }

  /** First gesture: audio on, fullscreen + keyboard lock, guard on. */
  private begin() {
    if (this.parentOpen || (browserGuard.playing && !this.exited)) return;
    unlockAudio();
    applyVolume();
    this.exited = false;
    browserGuard.playing = true;
    this.guard.active = true;
    void enterFullscreen();
    this.prepareLang();
    setMusic(settings.tune);
    if (this.screen === "home" && speaks()) say(settings.lang, learn.walk(settings.lang).done ? [voice.hello] : [voice.hello, voice.game("walkStart")], { gap: 250 });
  }

  private prepareLang() {
    learn.ensureLevels(settings.lang);
    preload(settings.lang, [voice.hello, voice.game("walkStart"), ...pack(settings.lang).phrases.praise.map((_, i) => voice.praise(i))]);
    void prefetchVoice(settings.lang);
  }

  private tapped(b: HTMLElement, fn: () => void) {
    b.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      fn();
    });
  }

  /** Today's walk: six stops and the valley at the end. One clear next step. */
  private renderHome() {
    const lang = settings.lang;
    const day = learn.walk(lang);
    const wrap = el("div", "walk");
    const tall = innerHeight > innerWidth;
    const way = settings.place === "auto" ? worldPath() : null;
    const spots = way ? way.points.map((p) => this.onScreen(p)) : (SPOTS[world()]?.[tall ? "port" : "land"] ?? (tall ? PORT : LAND));
    if (way) wrap.classList.add("painted");
    else wrap.append(this.paving(spots));
    spots.forEach(([x, y], i) => {
      const gate = i === day.steps.length;
      const state = i < day.done ? "past" : i === day.done && !(gate && day.planted) ? "now" : "later";
      const b = el("button", gate ? "stop gate" : `stop ${state}`);
      if (gate && state === "now") b.classList.add("now");
      b.dataset.i = String(i);
      b.style.left = `${x}%`;
      b.style.top = `${y}%`;
      b.style.setProperty("--d", String(depth(y)));
      b.append(el("div", "ground-slab"));
      const stone = el("div", "stone");
      stone.append(gate ? picture("1f3e1", "pic icon-pic") : icon(day.steps[i], lang));
      b.append(stone);
      if (i < day.done) b.append(day.finds?.[i] ? pieceEl(day.finds[i], "pic stop-done") : picture("1f331", "pic stop-done"));
      if (gate && progress.bag.length) b.append(el("span", "bag-n", String(progress.bag.length)));
      if (state === "now") b.append(heroImg(gate ? "cheer" : "calm", "stop-fox"));
      this.tapped(b, () => this.openStop(i));
      this.hoverTitle(b, gate ? "garden" : day.steps[i]);
      wrap.append(b);
    });
    const book = el("button", "book-btn paper");
    book.append(picture("1f4d6"));
    this.tapped(book, () => {
      sfx.pop();
      this.show("games");
    });
    this.hoverTitle(book, "all");
    const album = el("button", "book-btn album-btn paper");
    album.append(picture("1f50d"));
    this.tapped(album, () => {
      sfx.pop();
      this.show("album");
    });
    this.hoverTitle(album, "album");
    const hero = heroBadge(lang);
    this.tapped(hero, () => {
      sfx.pop();
      this.show("worlds");
    });
    wrap.append(book, album, hero);
    this.screenEl.append(wrap);
    if (way) void this.liveWalk(wrap, spots, day.done);
    this.armIdle();
  }

  private stage: Walk3d | null = null;
  /** Where she stood when the way was seen last: from there she hops on. */
  private stood = { day: "", at: -1 };
  private async liveWalk(wrap: HTMLElement, spots: Spots, done: number) {
    const day = learn.today();
    const from = this.stood.day === day && this.stood.at >= 0 && this.stood.at <= done ? this.stood.at : done;
    this.stood = { day, at: done };
    const s = await walk3d(wrap, spots, from, undefined, this.stretch());
    if (!s) return;
    if (!wrap.isConnected) return s.stop();
    this.stage = s;
    if (from === done) return;
    await sleep(500);
    await s.hop(done);
    if (this.stage === s) await s.joy();
  }

  /** Flat stones laid along the way from stop to stop: small far away, broad near by, never two alike. */
  private paving(spots: Spots): SVGSVGElement {
    const NS = "http://www.w3.org/2000/svg";
    const [W, H] = [innerWidth, innerHeight];
    const u = Math.min(W, H) / 100;
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("class", "paving");
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    let seed = 7;
    const rnd = (a: number, b: number) => a + ((seed = (seed * 16807) % 2147483647) / 2147483647) * (b - a);
    let out = "";
    spots.slice(1).forEach(([x2, y2], k) => {
      const [x1, y1] = spots[k];
      // the plates stand on the ground a little below the middle of a stop
      const P = [[x1, y1], [(x1 + x2) / 2, y1], [(x1 + x2) / 2, y2], [x2, y2]].map(([x, y]) => [(x / 100) * W, (y / 100) * H + 5.4 * u * depth(y)]);
      const at = (t: number, q: number) => (1 - t) ** 3 * P[0][q] + 3 * (1 - t) ** 2 * t * P[1][q] + 3 * (1 - t) * t * t * P[2][q] + t ** 3 * P[3][q];
      const len = Math.hypot(P[3][0] - P[0][0], P[3][1] - P[0][1]);
      const n = Math.max(3, Math.round(len / (4.6 * u)));
      for (let i = 1; i < n; i++) {
        const [x, y] = [at(i / n, 0), at(i / n, 1)];
        const s = depth((y / H) * 100) * u;
        for (const side of i % 2 ? [-1, 1] : [0]) {
          const [rx, ry] = [rnd(1.7, 2.3) * s, rnd(0.75, 1) * s];
          const cx = x + rnd(-0.4, 0.4) * s;
          const cy = y + side * 1.25 * s + rnd(-0.2, 0.2) * s;
          out += `<ellipse class="edge" cx="${cx.toFixed(1)}" cy="${(cy + 0.42 * s).toFixed(1)}" rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}"/><ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}"/>`;
        }
      }
    });
    svg.innerHTML = out;
    return svg;
  }

  private openStop(i: number) {
    const day = learn.walk(settings.lang);
    if (i === day.steps.length) {
      sfx.pop();
      return this.show("garden");
    }
    if (i > day.done) {
      // not yet: the next stone shows itself
      return this.nudge(this.screenEl.querySelector(".stop.now"));
    }
    sfx.pop();
    // a stop of a skill lasts to the end of its level
    const S = learn.standing(day.steps[i], settings.lang);
    const left = S?.need ? S.need - S.done : 0;
    void this.begins(day.steps[i], () => {
      this.session = { step: i, rounds: left ? (left < 3 ? left + S!.need : left) : learn.ROUNDS[day.steps[i]] };
      this.show("game", day.steps[i]);
    });
  }

  private nudge(e: Element | null) {
    if (!e) return;
    e.classList.remove("nudge");
    void (e as HTMLElement).offsetWidth;
    e.classList.add("nudge");
  }

  /** All activities, for free choice. */
  private renderBook() {
    const grid = el("div", `book${book().length <= 10 ? " few" : ""}`);
    const ui = pack(settings.lang).ui;
    for (const [title, all] of [[ui.skill, SKILLS], [ui.know, KNOWS]] as const) {
      const list = all.filter(isOpen);
      if (!list.length) continue;
      const shelf = el("div", "shelf");
      list.forEach((g) => {
        const b = el("button", `paper card card-${g}`);
        b.append(icon(g, settings.lang));
        const turn = !SKILLS.includes(g) || inTurn(g, settings.lang);
        const line = turn ? bar(g, settings.lang) : null;
        if (line) b.append(line);
        b.classList.toggle("ahead", !turn);
        b.classList.toggle("main", g === mainNow(settings.lang));
        this.tapped(b, () => this.choose(g));
        this.hoverTitle(b, g);
        shelf.append(b);
      });
      grid.append(el("div", "shelf-title", title), shelf);
    }
    this.screenEl.append(grid);
  }

  // ------------------------------------------------------------------ the valley and the evening

  private toValley() {
    const day = learn.walk(settings.lang);
    return day.done >= day.steps.length && !day.planted;
  }

  /** One small thing to do away from the screen; the same all day long. */
  private mission() {
    return voice.mission(learn.dayNo() % pack(settings.lang).missions.length);
  }

  /** What takes keys on the screens that are not activities: the valley and the album. */
  private valley: { key(n: never): void } | null = null;

  private openValley() {
    const day = learn.walk(settings.lang);
    const done = this.toValley();
    if (done) {
      day.planted = true;
      progress.walks++;
      save();
    }
    this.valley = renderValley(this.screenEl, () => {
      // everything has found its place
      sfx.done();
      if (day.planted) void voiceIdle().then(() => sleep(900)).then(() => this.screen === "garden" && say(settings.lang, [this.mission()]));
    });
    if (progress.bag.length || done) say(settings.lang, [voice.game("valley")]);
  }

  /** A find: shown for a moment, then it waits in the bag for the valley. */
  private async showFind(g: GameId): Promise<string> {
    const p = find(g);
    const o = el("div", "overlay found");
    const card = el("div", "found-card");
    card.append(pieceEl(p));
    o.append(card);
    document.body.append(o);
    sfx.done();
    this.mood("happy");
    const tap = new Promise<void>((res) => {
      this.skipFind = res;
      this.tapped(o, res);
    });
    await Promise.race([tap, Promise.all([say(settings.lang, [voice.game("found")]).then(() => sleep(900)), sleep(2600)])]);
    this.skipFind = null;
    o.remove();
    return p;
  }
  private skipFind: (() => void) | null = null;

  /** A chapter is over: the next hero comes in with a place and a colour of their own. */
  private async showWorld(c: Chapter) {
    // the season ends with its film: what she has remembered, and who is waiting ahead
    await playFinale(CHAPTERS.indexOf(c) - 1, settings.lang);
    dispatchEvent(new Event("world"));
    const w = pack(settings.lang).worlds[c.id];
    const o = el("div", "overlay new-world");
    o.style.backgroundImage = `url(${worldScene(c.id)})`;
    const card = el("div", "paper new-world-card");
    if (isPainted()) card.append(el("b", "", w.name), el("span", "", w.hello));
    else card.append(el("b", "", String(CHAPTERS.indexOf(c) + 1)));
    o.append(heroImg("cheer", "new-world-hero"), card);
    document.body.append(o);
    sfx.done();
    const tap = new Promise<void>((res) => {
      this.skipFind = res;
      this.tapped(o, res);
    });
    await Promise.race([tap, Promise.all([say(settings.lang, [voice.game("newWorld"), ...(isPainted() ? [voice.world(c.id)] : [])], { gap: 300 }).then(() => sleep(1500)), sleep(5000)])]);
    this.skipFind = null;
    o.remove();
  }

  /** Enough for today. No locks and no counters for the child: the sun goes down and the fox sleeps. */
  private renderEvening() {
    const wrap = el("div", "evening");
    const b = el("button", "evening-fox");
    b.append(foxImg("sleep", ""));
    this.tapped(b, () => say(settings.lang, [voice.game("evening")]));
    wrap.append(b);
    this.screenEl.append(wrap);
    if (!content.art.music.includes("evening")) setMusic(false);
    say(settings.lang, [voice.game("evening"), this.mission()], { gap: 700 });
  }

  private tick() {
    if (this.screen === "evening" || this.parentOpen || this.exited || document.hidden || this.comeback) return;
    learn.addTime(5);
    // an activity may be finished in peace; three minutes later the evening comes anyway
    const left = learn.timeLeft();
    if (left <= -180) this.show("evening");
  }

  // ------------------------------------------------------------------ playing

  private startGame(id: GameId) {
    this.gameId = id;
    document.body.classList.toggle("wide", ["car", "space", "body", "house", "farm", "forest", "sea", "africa", "food", "film", "comic", "phys", "tale", "order", "memory", "count", "digit", "pen"].includes(id));
    this.tally = { ok: 0, miss: 0 };
    this.fox("calm");
    const g = GAMES[id]();
    const gameEl = el("div", `game game-${id}`);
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
    this.updateSteps();
    const ctx: Ctx = {
      lang: settings.lang,
      stage,
      kbd: this.kbd,
      rounds: this.session?.rounds ?? 0,
      reward: (x = innerWidth / 2, y = innerHeight / 2, token) => (this.game === g ? this.roundDone(x, y, token) : Promise.resolve()),
      mascot: (m) => this.game === g && this.mood(m),
      celebrate: (x = innerWidth / 2, y = innerHeight / 2) => {
        sfx.done();
        fx.leaves(x, y, 8);
      },
      miss: () => {
        if (this.game !== g) return;
        this.tally.miss++;
        sfx.wrong();
        if (++this.slips % 3 === 0) this.helper();
      },
      help: () => this.game === g && this.helper(),
    };
    g.start(ctx);
  }

  private slips = 0;
  private helpEl: HTMLElement | null = null;
  /** Aya's mother comes from the right, says a word and shows the way; when the task is done, she goes. */
  private helper() {
    if (!this.game?.hint) return;
    this.game.hint();
    if (this.helpEl) return;
    const o = el("div", "helper");
    const mama = content.art.mama;
    const calm = mama.includes("1-calm");
    const p = el("div", `helper-pic${calm ? "" : " crane"}`);
    const face = (m: string, cls = "") => {
      const i = el("img", `pic ${cls}`);
      i.src = m;
      i.alt = "";
      p.append(i);
    };
    face(calm ? `./assets/mama/${mama.includes("2-hint") ? "2-hint" : "1-calm"}.webp` : "./assets/crane/02.webp");
    if (calm && mama.includes("4-blink")) face("./assets/mama/4-blink.webp", "blinks");
    o.append(el("div", "paper helper-words", pack(settings.lang).game.helper), p);
    this.screenEl.append(o);
    this.helpEl = o;
  }
  private helperGoes(happy = false) {
    this.slips = 0;
    const o = this.helpEl;
    this.helpEl = null;
    if (!o) return;
    // the answer is found: she smiles first, then goes
    const smile = happy && content.art.mama.includes("3-smile") ? o.querySelector<HTMLImageElement>(".helper-pic img") : null;
    if (smile) {
      smile.src = "./assets/mama/3-smile.webp";
      o.classList.add("smiles");
    }
    window.setTimeout(() => o.classList.add("away"), smile ? 1100 : 0);
    window.setTimeout(() => o.remove(), smile ? 1600 : 500);
  }

  /** A round is over. The last round of a stop (or of the day) never resolves: the screen changes instead. */
  private async roundDone(x: number, y: number, token?: Element): Promise<void> {
    this.tally.ok++;
    this.helperGoes(true);
    this.addToken(x, y, token);
    const never = new Promise<void>(() => {});
    const ses = this.session;
    const up = this.newLevel;
    this.newLevel = null;
    if (up && !isFree()) {
      const g = this.game;
      await voiceIdle();
      await this.showLevel(up.g, up.level);
      if (this.game !== g) return never;
      if (ses && this.tally.ok >= ses.rounds) {
        void this.finishStop(ses, pieceOf(up.g, up.level));
        return never;
      }
    }
    if (!ses) {
      if (up || (!this.stepsEl.classList.contains("free") && !this.stepsEl.querySelector(".slot:not(.on)"))) this.updateSteps();
      if (!up && !isFree() && !this.replaying && !this.hasMap(this.gameId) && this.tally.ok % FREE_FIND === 0) {
        const g = this.game;
        await voiceIdle();
        await this.showFind(this.gameId);
        if (this.game !== g) return never;
      }
      if (learn.timeLeft() > 0) return;
      void voiceIdle().then(() => this.screen === "game" && this.show("home"));
      return never;
    }
    if (this.tally.ok < ses.rounds) return;
    void this.finishStop(ses);
    return never;
  }

  /** A level is passed: a quiet feast, the piece goes to the bag, the next level is open. */
  private async showLevel(g: GameId, level: number) {
    give(pieceOf(g, level));
    const o = levelCard(g, level, settings.lang);
    document.body.append(o);
    this.fox("cheer");
    sfx.done();
    fx.leaves(innerWidth / 2, innerHeight / 3, 8);
    const tap = new Promise<void>((res) => {
      this.skipFind = res;
      this.tapped(o, res);
    });
    void say(settings.lang, [voice.num(Math.min(20, level))]);
    await Promise.race([tap, sleep(5200)]);
    this.skipFind = null;
    o.remove();
    if (isOver(g, settings.lang) && isNew(g, "end", settings.lang)) await playEpisode(g, "end", settings.lang, "focus");
    // the way may have moved on to the next skill
    learn.replan(settings.lang);
  }

  private async finishStop(ses: Session, won?: string) {
    await voiceIdle();
    await sleep(500);
    if (this.session !== ses || this.screen !== "game") return;
    const day = learn.walk(settings.lang);
    if (ses.step === day.done) {
      const p = won ?? (await this.showFind(this.gameId));
      (day.finds ??= [])[ses.step] = p;
      day.done++;
      save();
      if (this.session !== ses || (this.screen as Screen) !== "game") return;
    }
    const next = advance(settings.lang);
    if (next) {
      await this.showWorld(next);
      if (this.session !== ses || (this.screen as Screen) !== "game") return;
    }
    if (this.toValley()) return this.show("garden");
    this.show("home");
    if ((this.screen as Screen) === "home") say(settings.lang, [voice.game("walkNext")]);
  }

  // ------------------------------------------------------------------ hints by voice

  /** Mouse users (who can't read yet) hear the activity's name when resting on it. Touch taps start at once. */
  private hoverTitle(btn: HTMLElement, id: string) {
    btn.addEventListener("pointerenter", (e) => {
      if (e.pointerType !== "mouse") return;
      clearTimeout(this.titleTimer);
      this.titleTimer = window.setTimeout(() => this.sayTitle(id), 350);
    });
    btn.addEventListener("pointerleave", () => clearTimeout(this.titleTimer));
  }

  private sayTitle(id: string) {
    if ((this.screen !== "home" && this.screen !== "games") || this.parentOpen || this.lastTitle === id) return;
    this.lastTitle = id;
    say(settings.lang, [voice.title(id)]);
  }

  /** Nothing happens for a while on the walk: one quiet reminder. */
  private armIdle() {
    clearTimeout(this.idleTimer);
    // where to begin is shown, not only said
    if (!learn.walk(settings.lang).done) window.setTimeout(() => this.screen === "home" && !this.parentOpen && void showHand([this.screenEl.querySelector(".stop.now")]), 1500);
    this.idleTimer = window.setTimeout(() => {
      if (this.screen !== "home" || this.parentOpen) return;
      this.nudge(this.screenEl.querySelector(".stop.now"));
      void showHand([this.screenEl.querySelector(".stop.now")]);
      if (this.screenEl.querySelector(".stop.now:not(.gate)")) say(settings.lang, [voice.game("walkStart")]);
    }, 20000);
  }

  // ------------------------------------------------------------------ input

  private onKey(h: KeyHit) {
    unlockAudio();
    if (this.comeback) return void this.resume();
    if (!this.exited && browserGuard.playing && !isFullscreen() && document.fullscreenEnabled && !isIOS) enterFullscreen();
    this.checkLayout(h);
    this.dispatch(h);
  }

  private dispatch(h: KeyHit) {
    if (episodeKey(h.code) || filmKey(h.code)) return;
    if (this.skipFind) return /^(Enter|NumpadEnter|Space)$/.test(h.code) ? this.skipFind() : undefined;
    if (this.screen === "album" || this.screen === "worlds" || this.screen === "levels") return this.valley?.key(h.code as never);
    if (this.screen === "garden") {
      const m = /^(?:Digit|Numpad)([1-9])$/.exec(h.code);
      return m ? this.valley?.key(Number(m[1]) as never) : undefined;
    }
    if (this.screen === "game" && this.game) return this.game.key(h);
    if (this.screen === "home") this.pickByKeys(h, ".stop:not(.later)", ".stop.now");
    if (this.screen === "games") this.pickByKeys(h, ".card");
  }

  /** Arrows move, Enter or Space opens. */
  private pickByKeys(h: KeyHit, sel: string, first?: string) {
    const list = [...this.screenEl.querySelectorAll<HTMLElement>(sel)];
    const open = h.code === "Enter" || h.code === "NumpadEnter" || h.code === "Space";
    if (this.focus < 0 && first) this.focus = list.findIndex((x) => x.matches(first)) - (open ? 0 : /Right|Down/.test(h.code) ? 1 : 0);
    if (open) {
      const b = list[this.focus];
      if (!b) return;
      if (this.screen === "home") return this.openStop(Number(b.dataset.i));
      return this.choose(book()[this.focus]);
    }
    if (!h.code.startsWith("Arrow")) return;
    const d = /Right|Down/.test(h.code) ? 1 : -1;
    this.focus = Math.max(0, Math.min(list.length - 1, this.focus + d));
    list.forEach((x, i) => x.classList.toggle("focus", i === this.focus));
    sfx.pop();
    const day = learn.walk(settings.lang);
    this.lastTitle = "";
    this.sayTitle(this.screen === "home" ? (day.steps[Number(list[this.focus].dataset.i)] ?? "garden") : book()[this.focus]);
  }

  /** Banging on the keyboard is not rewarded: nothing flashes, a calm voice reminds how to press. */
  private onSmash() {
    unlockAudio();
    if (this.comeback) return void this.resume();
    if (this.screen === "evening" || performance.now() - this.slowAt < 12000) return;
    this.slowAt = performance.now();
    this.mood("think");
    say(settings.lang, [voice.game("slow")]);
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
    if (this.exited || this.parentOpen || !browserGuard.playing || isTouch()) return;
    // fell out of fullscreen (Esc held, F11...): a big friendly button brings it back
    this.comeback = el("div", "overlay comeback");
    const b = el("button", "play-btn");
    b.append(foxImg("calm", "play-fox"), el("span", "play-tri"));
    this.tapped(b, () => void this.resume());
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
    setMusic(settings.tune && !this.exited);
    if (changed) this.prepareLang();
    if (changed || (this.screen === "evening" && learn.timeLeft() > 0)) this.show("home");
    if (!this.exited && browserGuard.playing && !isFullscreen()) enterFullscreen();
  }

  private exitGame() {
    this.parentOpen = false;
    this.exited = true;
    browserGuard.playing = false;
    this.guard.active = false;
    setMusic(false);
    exitFullscreen();
    this.show("home");
  }

  // ------------------------------------------------------------------ the fox

  private fox(m: FoxMood) {
    this.foxEl.src = heroPic(m);
    this.foxEl.classList.toggle("tall", isPainted());
    void enliven(this.foxEl, true);
  }

  /** The fox reacts and then sits still again. */
  private mood(m: Mood) {
    this.foxEl.src = heroMood(m);
    clearTimeout(this.moodTimer);
    if (m !== "idle") this.moodTimer = window.setTimeout(() => this.fox("calm"), 2600);
  }
}

