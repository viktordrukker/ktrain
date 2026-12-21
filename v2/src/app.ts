import { type Lang, content, pack, voice, scriptOf } from "./content";
import { type GameId, settings, progress, save } from "./store";
import { KeyGuard, browserGuard, enterFullscreen, exitFullscreen, isFullscreen, type KeyHit } from "./input";
import { OnScreenKeyboard } from "./keyboard";
import { unlockAudio, say, sfx, stopVoice, preload, prefetchVoice, applyVolume, voiceIdle, setMusic } from "./audio";
import * as fx from "./fx";
import * as learn from "./learn";
import { el, picture, letterEl, sleep, shuffle, type Game, type Ctx, type Mood } from "./games/common";
import { FreeGame } from "./games/free";
import { FindGame } from "./games/find";
import { TraceGame } from "./games/trace";
import { WordsGame } from "./games/words";
import { CountGame } from "./games/count";
import { VocabGame, LogicGame } from "./games/choice";
import { SoundsGame } from "./games/listen";
import { FeelingsGame } from "./games/feelings";
import { OrderGame } from "./games/order";
import { MemoryGame } from "./games/memory";
import { RobotGame } from "./games/robot";
import { BlueprintGame } from "./games/blueprint";
import { makeGear } from "./parent";
import { foxPic, moodPic, scene, type FoxMood } from "./art";

type Screen = "start" | "home" | "games" | "game" | "garden" | "evening";

/** One stop of today's walk being played. */
interface Session {
  step: number;
  rounds: number;
}

const GAMES: Record<GameId, () => Game> = {
  find: () => new FindGame("letters"),
  trace: () => new TraceGame(),
  words: () => new WordsGame(),
  sounds: () => new SoundsGame(),
  vocab: () => new VocabGame(),
  count: () => new CountGame(),
  digits: () => new FindGame("digits"),
  logic: () => new LogicGame(),
  memory: () => new MemoryGame(),
  order: () => new OrderGame(),
  feelings: () => new FeelingsGame(),
  robot: () => new RobotGame(),
  blueprint: () => new BlueprintGame(),
  free: () => new FreeGame(),
};
/** Order in the book of games: letters, numbers, thinking, the world. */
const BOOK: GameId[] = ["sounds", "find", "trace", "words", "free", "count", "digits", "logic", "memory", "robot", "blueprint", "order", "feelings", "vocab"];

const PIC: Partial<Record<GameId, string>> = {
  sounds: "1f442", trace: "270f", vocab: "1f992", count: "1f352", logic: "1f9e9", order: "1f331", robot: "1f916", free: "1f3b9",
};

function foxImg(m: FoxMood, cls: string) {
  const i = el("img", `pic ${cls}`);
  i.src = foxPic(m);
  i.alt = "";
  i.draggable = false;
  return i;
}

/** The picture that stands for an activity; letters and numbers stand for themselves. */
function icon(g: GameId, lang: Lang): HTMLElement {
  if (g === "find") return letterEl("icon-letter", pack(lang).order[0]);
  if (g === "digits") return el("div", "icon-letter sign", "3");
  if (g === "feelings") return foxImg("happy", "icon-pic");
  if (g === "words") {
    const t = el("div", "icon-word");
    for (const p of pack(lang).words[1].parts) t.append(letterEl("", p));
    return t;
  }
  if (g === "memory") {
    const t = el("div", "icon-pair");
    t.append(picture("1f98b"), picture("1f98b"));
    return t;
  }
  if (g === "blueprint") {
    const t = el("div", "icon-bricks");
    for (const id of ["red", "yellow", "blue"]) {
      const b = el("i", "bp-cell brick");
      b.style.setProperty("--c", content.colors.find((c) => c.id === id)!.hex);
      t.append(b);
    }
    return t;
  }
  return picture(PIC[g]!, "pic icon-pic");
}

/** Where the six stones and the garden gate stand, in % of the screen: across the meadow, or up the path on a phone. */
const SPOTS = {
  land: [[13, 80], [27, 69], [41, 77], [54, 66], [67, 74], [79, 63], [92, 57]],
  port: [[24, 87], [55, 80], [27, 72], [60, 65], [30, 57], [64, 51], [30, 43]],
};

export class App {
  private root: HTMLElement;
  private screenEl!: HTMLElement;
  private screen: Screen = "start";
  private game: Game | null = null;
  private gameId: GameId = "free";
  private kbd: OnScreenKeyboard | null = null;
  private guard = new KeyGuard();
  private foxEl!: HTMLImageElement;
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
    this.build();
    this.guard.onKey = (h) => this.onKey(h);
    this.guard.onSmash = () => this.onSmash();
    this.guard.onExtra = () => {};
    this.guard.passThrough = () => this.parentOpen;
    this.guard.active = true;
    document.addEventListener("fullscreenchange", () => this.onFullscreenChange());
    addEventListener("resize", () => this.paintBg());
    setInterval(() => this.tick(), 5000);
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
      this.show(this.screen === "game" && !this.session ? "games" : "home");
    });
    this.stepsEl = el("div", "steps");
    const gear = makeGear({
      onOpen: () => {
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
    this.root.append(this.bg, this.screenEl, this.foxEl, top, this.layoutHint, canvas);
  }

  private paintBg() {
    const name = this.screen === "evening" ? "evening" : this.screen === "garden" ? "garden" : learn.placeToday();
    this.bg.style.backgroundImage = `url(${scene(name)})`;
  }

  /** Small stones on top: how many rounds of this activity are done. Only on the walk, so the child sees the end. */
  private updateSteps(done = 0) {
    this.stepsEl.replaceChildren(...Array.from({ length: this.session?.rounds ?? 0 }, (_, i) => el("i", i < done ? "on" : "")));
  }

  // ------------------------------------------------------------------ screens

  private show(s: Screen, game?: GameId) {
    this.closeGame();
    if (s !== "game") this.session = null;
    if ((s === "home" || s === "games") && learn.timeLeft() <= 0 && !this.toPlant()) s = "evening";
    stopVoice();
    this.screen = s;
    this.screenEl.replaceChildren();
    document.body.dataset.screen = s;
    this.paintBg();
    this.updateSteps();
    this.focus = -1;
    this.lastTitle = "";
    clearTimeout(this.idleTimer);
    if (s === "start") this.renderStart();
    if (s === "home") this.renderHome();
    if (s === "games") this.renderBook();
    if (s === "garden") this.renderGarden();
    if (s === "evening") this.renderEvening();
    if (s === "game" && game) this.startGame(game);
  }

  private closeGame() {
    if (!this.game) return;
    this.game.stop();
    this.game = null;
    this.kbd = null;
    learn.record(this.gameId, settings.lang, this.tally.ok, this.tally.miss);
    this.tally = { ok: 0, miss: 0 };
  }

  private renderStart() {
    const wrap = el("div", "start");
    const btn = el("button", "play-btn");
    btn.setAttribute("aria-label", "Играть");
    btn.append(foxImg("calm", "play-fox"), el("span", "play-tri"));
    btn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      void this.begin();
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
    this.prepareLang();
    setMusic(settings.music);
    this.show("home");
    if (this.screen === "home") say(settings.lang, learn.walk(settings.lang).done ? [voice.hello] : [voice.hello, voice.game("walkStart")], { gap: 250 });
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

  /** Today's walk: six stones and the garden at the end. One clear next step. */
  private renderHome() {
    const lang = settings.lang;
    const day = learn.walk(lang);
    const wrap = el("div", "walk");
    const spots = innerHeight > innerWidth ? SPOTS.port : SPOTS.land;
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 100 100");
    svg.setAttribute("preserveAspectRatio", "none");
    const d = spots.map(([x, y], i) => {
      if (!i) return `M${x} ${y}`;
      const [px, py] = spots[i - 1];
      return `C${(px + x) / 2} ${py} ${(px + x) / 2} ${y} ${x} ${y}`;
    });
    svg.innerHTML = `<path d="${d.join(" ")}"/>`;
    wrap.append(svg);
    spots.forEach(([x, y], i) => {
      const gate = i === day.steps.length;
      const state = i < day.done ? "past" : i === day.done && !(gate && day.planted) ? "now" : "later";
      const b = el("button", gate ? "stop gate" : `stop ${state}`);
      if (gate && state === "now") b.classList.add("now");
      b.dataset.i = String(i);
      b.style.left = `${x}%`;
      b.style.top = `${y}%`;
      const stone = el("div", "stone");
      stone.append(gate ? picture("1f33b", "pic icon-pic") : icon(day.steps[i], lang));
      b.append(stone);
      if (i < day.done) b.append(picture("1f331", "pic stop-done"));
      if (state === "now") b.append(foxImg(gate ? "cheer" : "calm", "stop-fox"));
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
    wrap.append(book);
    this.screenEl.append(wrap);
    this.armIdle();
  }

  private openStop(i: number) {
    const day = learn.walk(settings.lang);
    if (i === day.steps.length) {
      sfx.pop();
      return this.toPlant() ? void this.plant() : this.show("garden");
    }
    if (i > day.done) {
      // not yet: the next stone shows itself
      sfx.boop();
      return this.nudge(this.screenEl.querySelector(".stop.now"));
    }
    sfx.pop();
    this.session = { step: i, rounds: learn.ROUNDS[day.steps[i]] };
    this.show("game", day.steps[i]);
  }

  private nudge(e: Element | null) {
    if (!e) return;
    e.classList.remove("nudge");
    void (e as HTMLElement).offsetWidth;
    e.classList.add("nudge");
  }

  /** All activities, for free choice. */
  private renderBook() {
    const grid = el("div", "book");
    BOOK.forEach((g) => {
      const b = el("button", `paper card card-${g}`);
      b.append(icon(g, settings.lang));
      this.tapped(b, () => {
        sfx.pop();
        this.show("game", g);
      });
      this.hoverTitle(b, g);
      grid.append(b);
    });
    this.screenEl.append(grid);
  }

  // ------------------------------------------------------------------ garden and evening

  private toPlant() {
    const day = learn.walk(settings.lang);
    return day.done >= day.steps.length && !day.planted;
  }

  /** The walk is over: the child chooses what to plant. */
  private async plant() {
    this.show("garden");
    const o = el("div", "overlay choose-plant");
    const row = el("div", "plant-row");
    const picked = await new Promise<string>((res) => {
      const three = shuffle(content.plants).slice(0, 3);
      three.forEach((cp, i) => {
        const b = el("button", "paper plant-card");
        b.append(picture(cp), el("span", "badge", String(i + 1)));
        this.tapped(b, () => res(cp));
        row.append(b);
      });
      this.pickKey = (n) => three[n - 1] && res(three[n - 1]);
      o.append(row);
      document.body.append(o);
      say(settings.lang, [voice.game("plant")]);
    });
    this.pickKey = null;
    o.remove();
    progress.garden.push(picked);
    learn.walk(settings.lang).planted = true;
    save();
    this.show("garden");
    const last = this.screenEl.querySelector(".plant:last-child");
    last?.classList.add("grow");
    sfx.done();
    this.fox("happy");
    await say(settings.lang, [voice.game("planted")]);
    if (this.screen !== "garden") return;
    await sleep(900);
    if (this.screen === "garden") say(settings.lang, [this.mission()]);
  }
  private pickKey: ((n: number) => void) | null = null;

  /** One small thing to do away from the screen; the same all day long. */
  private mission() {
    return voice.mission(learn.dayNo() % pack(settings.lang).missions.length);
  }

  private renderGarden() {
    const wrap = el("div", "garden");
    progress.garden.slice(-28).forEach((cp, i) => {
      const p = el("button", "plant");
      p.append(picture(cp));
      p.style.left = `${14 + (i % 7) * 12 + (Math.floor(i / 7) % 2) * 1.5}%`;
      p.style.top = `${50.5 + Math.floor(i / 7) * 13.5}%`;
      const word = content.vocab.find((v) => v.emoji === cp);
      this.tapped(p, () => {
        this.nudge(p);
        if (word) say(settings.lang, [voice.vocabName(word)]);
        else sfx.note(i);
      });
      wrap.append(p);
    });
    this.screenEl.append(wrap);
  }

  /** Enough for today. No locks and no counters for the child: the sun goes down and the fox sleeps. */
  private renderEvening() {
    const wrap = el("div", "evening");
    const b = el("button", "evening-fox");
    b.append(foxImg("sleep", ""));
    this.tapped(b, () => say(settings.lang, [voice.game("evening")]));
    wrap.append(b);
    this.screenEl.append(wrap);
    setMusic(false);
    say(settings.lang, [voice.game("evening"), this.mission()], { gap: 700 });
  }

  private tick() {
    if (this.screen === "start" || this.screen === "evening" || this.parentOpen || this.exited || document.hidden || this.comeback) return;
    learn.addTime(5);
    // an activity may be finished in peace; three minutes later the evening comes anyway
    const left = learn.timeLeft();
    if (left <= -180 || (left <= 0 && this.gameId === "free" && this.screen === "game")) this.show("evening");
  }

  // ------------------------------------------------------------------ playing

  private startGame(id: GameId) {
    this.gameId = id;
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
      reward: () => (this.game === g ? this.roundDone() : Promise.resolve()),
      mascot: (m) => this.game === g && this.mood(m),
      celebrate: (x = innerWidth / 2, y = innerHeight / 2) => {
        sfx.done();
        fx.leaves(x, y, 8);
      },
      miss: () => {
        if (this.game === g) this.tally.miss++;
      },
    };
    g.start(ctx);
  }

  /** A round is over. The last round of a stop (or of the day) never resolves: the screen changes instead. */
  private async roundDone(): Promise<void> {
    this.tally.ok++;
    const never = new Promise<void>(() => {});
    const ses = this.session;
    if (!ses) {
      if (learn.timeLeft() > 0) return;
      void voiceIdle().then(() => this.screen === "game" && this.show("home"));
      return never;
    }
    this.updateSteps(this.tally.ok);
    if (this.tally.ok < ses.rounds) return;
    void this.finishStop(ses);
    return never;
  }

  private async finishStop(ses: Session) {
    await voiceIdle();
    await sleep(500);
    if (this.session !== ses || this.screen !== "game") return;
    const day = learn.walk(settings.lang);
    if (ses.step === day.done) day.done++;
    save();
    if (this.toPlant()) return void this.plant();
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
    this.idleTimer = window.setTimeout(() => {
      if (this.screen !== "home" || this.parentOpen) return;
      this.nudge(this.screenEl.querySelector(".stop.now"));
      if (this.screenEl.querySelector(".stop.now:not(.gate)")) say(settings.lang, [voice.game("walkStart")]);
    }, 20000);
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
    if (this.pickKey) {
      const m = /^(?:Digit|Numpad)([1-3])$/.exec(h.code);
      return m ? this.pickKey(Number(m[1])) : undefined;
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
      return this.show("game", BOOK[this.focus]);
    }
    if (!h.code.startsWith("Arrow")) return;
    const d = /Right|Down/.test(h.code) ? 1 : -1;
    this.focus = Math.max(0, Math.min(list.length - 1, this.focus + d));
    list.forEach((x, i) => x.classList.toggle("focus", i === this.focus));
    sfx.pop();
    const day = learn.walk(settings.lang);
    this.lastTitle = "";
    this.sayTitle(this.screen === "home" ? (day.steps[Number(list[this.focus].dataset.i)] ?? "garden") : BOOK[this.focus]);
  }

  /** Banging on the keyboard is not rewarded: nothing flashes, a calm voice reminds how to press. */
  private onSmash() {
    unlockAudio();
    if (this.comeback) return void this.resume();
    if (this.screen === "start" || this.screen === "evening" || performance.now() - this.slowAt < 12000) return;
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
    if (this.exited || this.parentOpen || !browserGuard.playing || this.screen === "start") return;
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
    setMusic(settings.music && !this.exited);
    if (changed) this.prepareLang();
    if (this.screen !== "start" && (changed || (this.screen === "evening" && learn.timeLeft() > 0))) this.show("home");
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

  // ------------------------------------------------------------------ the fox

  private fox(m: FoxMood) {
    this.foxEl.src = foxPic(m);
  }

  /** The fox reacts and then sits still again. */
  private mood(m: Mood) {
    this.foxEl.src = moodPic(m);
    clearTimeout(this.moodTimer);
    if (m !== "idle") this.moodTimer = window.setTimeout(() => this.fox("calm"), 2600);
  }
}

