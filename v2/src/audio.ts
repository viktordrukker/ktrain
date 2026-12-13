import type { Lang } from "./content";
import { settings } from "./store";
import { getRecording } from "./recordings";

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

function fetchBytes(lang: Lang, name: string): Promise<ArrayBuffer | null> {
  const k = `${lang}/${name}`;
  let p = bytes.get(k);
  if (!p) {
    p = fetch(`./assets/voice/${lang}/${name}.mp3`)
      .then((r) => (r.ok ? r.arrayBuffer() : null))
      .catch(() => null);
    bytes.set(k, p);
  }
  return p;
}

/** Download every clip of a language in the background, so no answer waits for the network. */
export async function prefetchVoice(lang: Lang) {
  let names: string[] = [];
  try {
    names = Object.keys(await (await fetch(`./assets/voice/${lang}/index.json`)).json());
  } catch {
    return;
  }
  let i = 0;
  const worker = async () => {
    while (i < names.length) await fetchBytes(lang, names[i++]);
  };
  await Promise.all(Array.from({ length: 6 }, worker));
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
  for (const n of names) clip(lang, n);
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
  speaking++;
  try {
    return await sayInner(lang, names, opts);
  } finally {
    speakEnd();
  }
}

async function sayInner(lang: Lang, names: string[], opts: { gap?: number }): Promise<boolean> {
  const token = voiceToken;
  const c = audio();
  for (const name of names) {
    const buf = await clip(lang, name);
    if (token !== voiceToken) return false;
    if (!buf) continue;
    await new Promise<void>((resolve) => {
      const src = c.createBufferSource();
      src.buffer = buf;
      src.connect(voiceGain);
      src.onended = () => resolve();
      current = src;
      src.start();
    });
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
// A slow random walk over a pentatonic scale with soft chords; ducks while the voice speaks.

let musicGain: GainNode | null = null;
let musicTimer = 0;
let musicStep = 4;

export function setMusic(on: boolean) {
  const c = audio();
  if (!musicGain) {
    musicGain = c.createGain();
    musicGain.gain.value = 0;
    musicGain.connect(sfxGain);
  }
  clearInterval(musicTimer);
  if (!on) {
    musicGain.gain.setTargetAtTime(0, c.currentTime, 0.3);
    return;
  }
  musicGain.gain.setTargetAtTime(0.16, c.currentTime, 0.5);
  let beat = 0;
  musicTimer = window.setInterval(() => {
    if (!musicGain || c.state !== "running") return;
    const t = c.currentTime;
    musicGain.gain.setTargetAtTime(speaking ? 0.05 : 0.16, t, 0.15);
    musicStep = Math.max(0, Math.min(9, musicStep + Math.floor(Math.random() * 5) - 2));
    const f = PENTA[musicStep];
    const o = c.createOscillator();
    const g = c.createGain();
    o.type = "sine";
    o.frequency.value = f;
    env(g, t, 0.02, 0.5, 0.9);
    o.connect(g).connect(musicGain);
    o.start(t);
    o.stop(t + 1);
    if (beat++ % 8 === 0) {
      for (const k of [0, 2, 4]) {
        const ob = c.createOscillator();
        const gb = c.createGain();
        ob.type = "triangle";
        ob.frequency.value = PENTA[k] / 2;
        env(gb, t, 0.3, 0.18, 3.2);
        ob.connect(gb).connect(musicGain);
        ob.start(t);
        ob.stop(t + 3.6);
      }
    }
  }, 480);
}

// C major pentatonic: every combination sounds pleasant
const PENTA = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5];

export const sfx = {
  /** xylophone-like note; i picks a pentatonic step */
  note(i: number) {
    const c = audio();
    const f = PENTA[((i % PENTA.length) + PENTA.length) % PENTA.length];
    const t = c.currentTime;
    tone(f, "sine", t, 0.6, 0.45);
    tone(f * 4, "sine", t, 0.12, 0.12);
  },
  pop() {
    const t = audio().currentTime;
    tone(500, "sine", t, 0.12, 0.6, 1400);
  },
  /** gentle "not that one" sound — never harsh */
  boop() {
    const t = audio().currentTime;
    tone(320, "sine", t, 0.18, 0.35, 220);
    tone(240, "sine", t + 0.12, 0.2, 0.3, 180);
  },
  chime() {
    const t = audio().currentTime;
    [523.3, 659.3, 784.0, 1046.5].forEach((f, i) => tone(f, "triangle", t + i * 0.07, 0.35, 0.3));
  },
  fanfare() {
    const t = audio().currentTime;
    const seq = [523.3, 659.3, 784.0, 659.3, 784.0, 1046.5];
    seq.forEach((f, i) => {
      tone(f, "triangle", t + i * 0.11, i === seq.length - 1 ? 0.7 : 0.16, 0.32);
      tone(f / 2, "sine", t + i * 0.11, 0.16, 0.18);
    });
  },
  boing() {
    const t = audio().currentTime;
    tone(150, "triangle", t, 0.35, 0.5, 600);
  },
  whoosh() {
    const c = audio();
    const t = c.currentTime;
    const len = 0.4;
    const buf = c.createBuffer(1, Math.floor(c.sampleRate * len), c.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    const src = c.createBufferSource();
    src.buffer = buf;
    const f = c.createBiquadFilter();
    f.type = "bandpass";
    f.frequency.setValueAtTime(400, t);
    f.frequency.exponentialRampToValueAtTime(3000, t + len);
    const g = c.createGain();
    g.gain.value = 0.35;
    src.connect(f).connect(g).connect(sfxGain);
    src.start(t);
  },
  bubbles() {
    const t = audio().currentTime;
    for (let i = 0; i < 6; i++) tone(300 + Math.random() * 900, "sine", t + i * 0.06, 0.08, 0.3, 1200 + Math.random() * 800);
  },
  /** "boom" for palm-smashes: funny, not scary */
  splat() {
    const t = audio().currentTime;
    tone(700, "square", t, 0.25, 0.12, 90);
    tone(200, "sine", t, 0.3, 0.4, 60);
    for (let i = 0; i < 4; i++) tone(900 + i * 220, "sine", t + 0.18 + i * 0.05, 0.08, 0.15);
  },
};
