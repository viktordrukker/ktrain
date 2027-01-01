/** Small voices made by code: a source with a melody of its own goes through the shape of a throat. Recorded ones may replace them later. */
import { audio } from "../audio";

function throat(type: OscillatorType, sec: number, pitch: [number, number][], open: [number, number][], loud: number, rough = 0) {
  const c = audio();
  const t = c.currentTime + 0.01;
  const o = c.createOscillator();
  o.type = type;
  const f = c.createBiquadFilter();
  f.type = "bandpass";
  f.Q.value = 2.2;
  const g = c.createGain();
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(loud, t + sec * 0.15);
  g.gain.setValueAtTime(loud, t + sec * 0.6);
  g.gain.linearRampToValueAtTime(0, t + sec);
  pitch.forEach(([k, v], i) => (i ? o.frequency.linearRampToValueAtTime(v, t + k * sec) : o.frequency.setValueAtTime(v, t)));
  open.forEach(([k, v], i) => (i ? f.frequency.linearRampToValueAtTime(v, t + k * sec) : f.frequency.setValueAtTime(v, t)));
  if (rough) {
    const r = c.createOscillator();
    const d = c.createGain();
    r.frequency.value = rough;
    d.gain.value = loud * 0.6;
    r.connect(d).connect(g.gain);
    r.start(t);
    r.stop(t + sec);
  }
  o.connect(f).connect(g).connect(c.destination);
  o.start(t);
  o.stop(t + sec + 0.05);
}
const some = (a: number, b: number) => a + Math.random() * (b - a);
export const voice = {
  meow() {
    const p = some(0.92, 1.12);
    throat("sawtooth", some(0.55, 0.75), [[0, 520 * p], [0.3, 760 * p], [1, 430 * p]], [[0, 700], [0.35, 1900], [1, 650]], 0.22);
  },
  purr: () => throat("sawtooth", 2.4, [[0, 62], [1, 58]], [[0, 260], [1, 230]], 0.3, 24),
  quack() {
    for (let i = 0; i < 2; i++) setTimeout(() => throat("sawtooth", 0.2, [[0, 300], [1, 205]], [[0, 1250], [1, 950]], 0.3, 46), i * 250);
  },
  peep() {
    for (let i = 0; i < 3; i++) setTimeout(() => throat("sine", 0.11, [[0, 3100], [0.4, 3900], [1, 2900]], [[0, 3400], [1, 3400]], 0.13), i * 170);
  },
  rub() {
    for (let i = 0; i < 6; i++) setTimeout(() => throat("sawtooth", 0.07, [[0, 90], [1, 130]], [[0, 2600], [1, 1900]], 0.07, 70), i * 150);
  },
};
