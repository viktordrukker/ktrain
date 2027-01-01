import type { Lang } from "./content";
import { settings } from "./store";
import { getRecording } from "./recordings";
import { captionFor, isRead } from "./captions";
import { content } from "./content";

let ctx: AudioContext | null = null;
let sfxGain: GainNode;
let voiceGain: GainNode;

export function audio(): AudioContext {
  if (!ctx) {
    ctx = new AudioContext({ latencyHint: "interactive" });
    sfxGain = ctx.createGain();
    voiceGain = ctx.createGain();
    const comp = ctx.createDynamicsCompressor();
    sfxGain.connect(comp);
    voiceGain.connect(comp);
    comp.connect(ctx.destination);
    applyVolume();
  }
  return ctx;
}

export function applyVolume() {
  if (!ctx) return;
  sfxGain.gain.value = 0.55 * settings.sfx;
  voiceGain.gain.value = settings.voice ? 1.0 : 0;
}

/** Must be called from a user gesture (click / keydown). */
export function unlockAudio() {
  const c = audio();
  if (c.state !== "running") c.resume().catch(() => {});
}

// ---------------------------------------------------------------- voice clips

const buffers = new Map<string, Promise<AudioBuffer | null>>();

/** TTS clips carry ~0.5 s of silence at each end; cut it so reactions feel instant. */
function trim(buf: AudioBuffer): AudioBuffer {
  const d = buf.getChannelData(0);
  const th = 0.012;
  let a = 0;
  let b = d.length - 1;
  while (a < b && Math.abs(d[a]) < th) a++;
  while (b > a && Math.abs(d[b]) < th) b--;
  const pad = Math.floor(buf.sampleRate * 0.04);
  a = Math.max(0, a - pad);
  b = Math.min(d.length, b + pad * 3);
  if (b - a < buf.sampleRate * 0.1) return buf;
  const out = audio().createBuffer(buf.numberOfChannels, b - a, buf.sampleRate);
  for (let ch = 0; ch < buf.numberOfChannels; ch++) out.copyToChannel(buf.getChannelData(ch).subarray(a, b), ch);
  return out;
}

const bytes = new Map<string, Promise<ArrayBuffer | null>>();

let wanted = 0; // clips the game is waiting for right now

function fetchBytes(lang: Lang, name: string, priority: RequestPriority = "high"): Promise<ArrayBuffer | null> {
  const k = `${lang}/${name}`;
  let p = bytes.get(k);
  if (!p) {
    p = fetch(`./assets/voice/${lang}/${name}.mp3`, { priority })
      .then((r) => (r.ok ? r.arrayBuffer() : null))
      .catch(() => null);
    bytes.set(k, p);
  }
  return p;
}

/** Download every clip of a language in the background, so no answer waits for the network. */
export async function prefetchVoice(lang: Lang) {
  if (!settings.voice) return void dispatchEvent(new Event("voice-ready"));
  let names: string[] = [];
  try {
    names = Object.keys(await (await fetch(`./assets/voice/${lang}/index.json`)).json()).filter((n) => speaks() || isName(n));
  } catch {
    return;
  }
  let i = 0;
  const worker = async () => {
    while (i < names.length) {
      // step aside while the child is waiting for a phrase
      while (wanted > 0) await new Promise((r) => setTimeout(r, 60));
      if (i < names.length) await fetchBytes(lang, names[i++], "low");
    }
  };
  await Promise.all(Array.from({ length: 4 }, worker));
  dispatchEvent(new Event("voice-ready"));
}

async function fetchClip(lang: Lang, name: string): Promise<AudioBuffer | null> {
  const c = audio();
  try {
    const custom = await getRecording(lang, name);
    if (custom) return trim(await c.decodeAudioData(await custom.arrayBuffer()));
  } catch {
    /* fall back to the bundled clip */
  }
  try {
    const data = await fetchBytes(lang, name);
    if (!data) return null;
    return trim(await c.decodeAudioData(data.slice(0)));
  } catch {
    return null;
  }
}

export function clip(lang: Lang, name: string): Promise<AudioBuffer | null> {
  const k = `${lang}/${name}`;
  let p = buffers.get(k);
  if (!p) {
    p = fetchClip(lang, name);
    buffers.set(k, p);
  }
  return p;
}

export function forgetClip(lang: Lang, name: string) {
  buffers.delete(`${lang}/${name}`);
}

export function preload(lang: Lang, names: string[]) {
  for (const n of names) if (settings.voice && (speaks() || isName(n))) clip(lang, n);
}

let voiceToken = 0;
let speaking = 0;
let idleWaiters: (() => void)[] = [];

/** Resolves when no voice clip is playing. */
export function voiceIdle(): Promise<void> {
  if (!speaking) return Promise.resolve();
  return new Promise((r) => idleWaiters.push(r));
}
function speakEnd() {
  speaking = Math.max(0, speaking - 1);
  if (!speaking) {
    const w = idleWaiters;
    idleWaiters = [];
    w.forEach((f) => f());
  }
}
let current: AudioBufferSourceNode | null = null;

export function stopVoice() {
  voiceToken++;
  sounding = false;
  try {
    current?.stop();
  } catch {
    /* already stopped */
  }
  current = null;
}

/** Plays clips one after another; a newer call interrupts an older one. Resolves when done. */
export async function say(lang: Lang, names: string[], opts: { gap?: number } = {}): Promise<boolean> {
  stopVoice();
  naming = false;
  speaking++;
  try {
    return await sayInner(lang, names, opts);
  } finally {
    speakEnd();
  }
}

/** Names of things: a number, a letter, a syllable, a word, a colour, an hour. They are said even while whole phrases are only written. */
export const isName = (clip: string) => /^(n|l|lw|sl|rw|c|s|ck|ch|pn)_/.test(clip);

let naming = false;
let sounding = false; // a clip is playing right now; a caption on the screen is not speech
/** A finger or a mouse rests on something: it says what it is. It never talks over the game itself. */
export async function nameIt(lang: Lang, names: string[]) {
  if (!settings.voice || (sounding && !naming)) return;
  const said = say(lang, names);
  naming = true;
  if (await said) naming = false; // cut short: whoever speaks now has set it
}

/** Does the voice read whole phrases? */
export const speaks = () => settings.speech && settings.voice;

/** Without the voice the phrase is written in a bubble. The game goes on when it has been read, or at once after a tap. */
async function showInstead(lang: Lang, names: string[], token: number): Promise<boolean> {
  const text = names.map((n) => captionFor(lang, n)).filter(Boolean).join(" ");
  dispatchEvent(new CustomEvent("caption", { detail: text }));
  const long = names.some(isRead);
  // an instruction does not hold the game up; an explanation does
  // where a word of praise was, there is time to look at what has been done
  const ms = long ? 4200 : text ? 900 : names.some((n) => n.startsWith("p_")) ? 1300 : 160;
  await new Promise<void>((resolve) => {
    const end = () => {
      clearTimeout(t);
      removeEventListener("pointerup", end);
      removeEventListener("keydown", end, true);
      resolve();
    };
    const t = setTimeout(end, ms);
    if (long) setTimeout(() => (addEventListener("pointerup", end), addEventListener("keydown", end, true)), 500);
  });
  return token === voiceToken;
}

async function sayInner(lang: Lang, names: string[], opts: { gap?: number }): Promise<boolean> {
  const token = voiceToken;
  if (!speaks()) {
    const rest = names;
    names = settings.voice ? names.filter(isName) : [];
    if (!names.length) return showInstead(lang, rest, token);
    const text = rest.map((n) => captionFor(lang, n)).filter(Boolean).join(" ");
    if (text) dispatchEvent(new CustomEvent("caption", { detail: text }));
  }
  const c = audio();
  if (c.state !== "running") c.resume().catch(() => {});
  for (const name of names) {
    wanted++;
    // a slow network must not hold up the game: after 2.5 s it goes on without this phrase
    const buf = await Promise.race([clip(lang, name), new Promise<null>((r) => setTimeout(() => r(null), 2500))]);
    wanted--;
    if (token !== voiceToken) return false;
    if (!buf) continue;
    await new Promise<void>((resolve) => {
      const src = c.createBufferSource();
      src.buffer = buf;
      src.connect(voiceGain);
      // "ended" may never come when the device pauses audio (a call, sleep): go on by the clock then
      const t = setTimeout(resolve, buf.duration * 1000 + 400);
      src.onended = () => {
        clearTimeout(t);
        resolve();
      };
      current = src;
      sounding = true;
      src.start();
    });
    if (token === voiceToken) sounding = false;
    if (token !== voiceToken) return false;
    if (opts.gap) await new Promise((r) => setTimeout(r, opts.gap));
  }
  return true;
}

// ---------------------------------------------------------------- synthesized effects

function env(g: GainNode, t: number, a: number, peak: number, d: number) {
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(peak, t + a);
  g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
}

function tone(freq: number, type: OscillatorType, t: number, dur: number, peak = 0.5, slideTo?: number) {
  const c = audio();
  const o = c.createOscillator();
  const g = c.createGain();
  o.type = type;
  o.frequency.setValueAtTime(freq, t);
  if (slideTo) o.frequency.exponentialRampToValueAtTime(slideTo, t + dur);
  env(g, t, 0.008, peak, dur);
  o.connect(g).connect(sfxGain);
  o.start(t);
  o.stop(t + dur + 0.05);
}

// ---------------------------------------------------------------- quiet background music
// Four soft chords, sixty beats a minute, a sparse melody made of their own notes, and rests. Quieter while the voice speaks.
// A stand-in until the recorded themes come.

let musicGain: GainNode | null = null;
let musicTimer = 0;
const CHORDS = [[130.8, 196, 246.9, 329.6], [110, 164.8, 196, 261.6], [87.3, 174.6, 220, 329.6], [98, 146.8, 220, 293.7]];
const LEVEL = 0.2;

function soft(freq: number, t: number, attack: number, dur: number, peak: number) {
  const c = audio();
  const g = c.createGain();
  env(g, t, attack, peak, dur);
  g.connect(musicGain!);
  for (const [k, a] of [[1, 1], [2, 0.18], [3, 0.05]]) {
    const o = c.createOscillator();
    const h = c.createGain();
    o.frequency.value = freq * k;
    h.gain.value = a;
    o.connect(h).connect(g);
    o.start(t);
    o.stop(t + attack + dur + 0.1);
  }
}

/** Recorded themes, one for each kind of screen. A theme that is missing gives way to the path's one. */
export type Theme = "path" | "focus" | "valley" | "film" | "evening" | "night";
const themes = new Map<Theme, Promise<AudioBuffer | null>>();
let playing: { name: Theme; src: AudioBufferSourceNode; gain: GainNode } | null = null;
let wantTheme: Theme = "path";
let musicOn = false;
const VOLUME: Record<Theme, number> = { path: 0.9, focus: 0.55, valley: 0.9, film: 0.9, evening: 0.7, night: 0.9 };

const have = (t: Theme): Theme | null => (content.art.music.includes(t) ? t : content.art.music.includes("path") ? "path" : null);

function loadTheme(t: Theme) {
  let p = themes.get(t);
  if (!p) {
    p = fetch(`./assets/music/${t}.mp3`).then((r) => r.arrayBuffer()).then((b) => audio().decodeAudioData(b)).catch(() => null);
    themes.set(t, p);
  }
  return p;
}

/** Another screen, another theme: the old one fades out while the new one comes in. The same theme just goes on. */
export async function setTheme(t: Theme) {
  wantTheme = t;
  const name = have(t);
  if (!musicOn || !name || playing?.name === name) return;
  const buf = await loadTheme(name);
  if (!buf || !musicOn || have(wantTheme) !== name || playing?.name === name) return;
  const c = audio();
  fadeOut();
  const src = c.createBufferSource();
  src.buffer = buf;
  src.loop = true;
  const gain = c.createGain();
  gain.gain.setValueAtTime(0.0001, c.currentTime);
  gain.gain.exponentialRampToValueAtTime(VOLUME[name], c.currentTime + 2.5);
  src.connect(gain).connect(sfxGain);
  src.start();
  playing = { name, src, gain };
}
function fadeOut() {
  if (!playing) return;
  const { src, gain } = playing;
  const t = audio().currentTime;
  gain.gain.cancelScheduledValues(t);
  gain.gain.setTargetAtTime(0, t, 0.5);
  src.stop(t + 3);
  playing = null;
}

export function setMusic(on: boolean) {
  const c = audio();
  musicOn = on;
  if (content.art.music.length) {
    if (on) void setTheme(wantTheme);
    else fadeOut();
    return;
  }
  if (!musicGain) {
    musicGain = c.createGain();
    musicGain.gain.value = 0;
    const low = c.createBiquadFilter();
    low.type = "lowpass";
    low.frequency.value = 1400;
    // a little room around the notes
    const echo = c.createDelay(1);
    echo.delayTime.value = 0.42;
    const back = c.createGain();
    back.gain.value = 0.28;
    musicGain.connect(low).connect(sfxGain);
    low.connect(echo).connect(back).connect(echo);
    back.connect(sfxGain);
  }
  clearInterval(musicTimer);
  if (!on) {
    musicGain.gain.setTargetAtTime(0, c.currentTime, 0.3);
    return;
  }
  musicGain.gain.setTargetAtTime(LEVEL, c.currentTime, 1.5);
  let beat = 0;
  const step = () => {
    if (!musicGain || c.state !== "running" || document.hidden) return;
    const t = c.currentTime + 0.05;
    musicGain.gain.setTargetAtTime(speaking && speaks() ? LEVEL * 0.3 : LEVEL, t, 0.3);
    const bar = Math.floor(beat / 8);
    const chord = CHORDS[bar % 4];
    if (beat % 8 === 0) chord.forEach((f, i) => soft(f, t + i * 0.09, 0.5, 6.5, 0.13));
    // every fourth line is a rest
    else if (bar % 4 !== 3 && [2, 3, 5, 6].includes(beat % 8) && Math.random() < 0.6) soft(chord[1 + Math.floor(Math.random() * 3)] * 2, t, 0.03, 2.2, 0.16);
    beat++;
  };
  step();
  musicTimer = window.setInterval(step, 1000);
}

// C major pentatonic: every combination sounds pleasant
const PENTA = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5];

/** Quiet wooden sounds. Every sound means something: heard you / right / finished; a wrong answer has no sound. */
/** Seven notes, one for a season. */
const LULLABY = [659.3, 784, 880, 784, 659.3, 587.3, 523.3];
export const sfx = {
  /** kalimba-like note; i picks a pentatonic step */
  note(i: number) {
    const f = PENTA[((i % 8) + 8) % 8];
    const t = audio().currentTime;
    tone(f, "sine", t, 0.55, 0.26);
    tone(f * 3, "sine", t, 0.08, 0.04);
  },
  /** a key or a button was heard */
  pop() {
    const t = audio().currentTime;
    tone(330, "sine", t, 0.07, 0.2, 260);
  },
  /** a sole touches a cloud: a short soft breath, louder after a higher jump */
  land(hard = 1) {
    const c = audio();
    const t = c.currentTime;
    const n = Math.floor(c.sampleRate * 0.22);
    const b = c.createBuffer(1, n, c.sampleRate);
    const d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.min(1, i / (c.sampleRate * 0.012)) * (1 - i / n) ** 2.4;
    const s = c.createBufferSource();
    s.buffer = b;
    const low = c.createBiquadFilter();
    low.type = "lowpass";
    low.frequency.setValueAtTime(900, t);
    low.frequency.exponentialRampToValueAtTime(240, t + 0.2);
    const g = c.createGain();
    g.gain.value = 0.2 * Math.max(0.2, Math.min(1.3, hard));
    s.connect(low).connect(g).connect(sfxGain);
    s.start(t);
  },
  /** a sole on moss: softer than a landing, never twice the same */
  step() {
    sfx.land(0.22 + Math.random() * 0.16);
  },
  /** the pen sings: the farther along the way, the higher */
  draw(k: number) {
    const t = audio().currentTime;
    tone(PENTA[Math.max(0, Math.min(7, Math.floor(k * 8)))], "sine", t, 0.22, 0.07);
  },
  /** she pushes off */
  leap() {
    const t = audio().currentTime;
    tone(260, "sine", t, 0.16, 0.1, 430);
  },
  /** a sole on a plank */
  plank() {
    const t = audio().currentTime;
    tone(150 + Math.random() * 24, "sine", t, 0.07, 0.13, 92);
    tone(410, "triangle", t, 0.025, 0.03, 300);
  },
  /** one clear note that hangs in the air: the lullaby comes back a note at a time */
  bell(i = 0, after = 0) {
    const t = audio().currentTime + after;
    const f = LULLABY[i];
    tone(f, "sine", t, 3.2, 0.24);
    tone(f * 2, "sine", t, 1.9, 0.07);
    tone(f * 3, "sine", t, 0.9, 0.03);
  },
  lullaby() {
    [0, 0.8, 1.6, 2.4, 3.6, 4.4, 5.2].forEach((s, i) => sfx.bell(i, s));
  },
  /** right */
  chime() {
    const t = audio().currentTime;
    tone(523.3, "sine", t, 0.4, 0.22);
    tone(784, "sine", t + 0.12, 0.55, 0.2);
  },
  /** not that one: two soft low notes, never a buzzer */
  wrong() {
    const t = audio().currentTime;
    tone(247, "sine", t, 0.16, 0.24, 226);
    tone(196, "sine", t + 0.13, 0.26, 0.22, 176);
  },
  /** the whole task is finished */
  done() {
    const t = audio().currentTime;
    [392, 523.3, 659.3].forEach((f, k) => tone(f, "sine", t + k * 0.16, 0.7, 0.2));
  },
};
