/** Two quiet effects drawn on one canvas: a soft ring where something happened, a few leaves when a task is done. */
interface P {
  leaf: boolean;
  x: number; y: number; vx: number; vy: number;
  life: number; max: number; size: number; rot: number; vr: number;
  color: string;
}
const LEAVES = ["#8fae5d", "#c9a24a", "#b9764f", "#a9c270", "#e3c27a"];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let canvas: HTMLCanvasElement;
let g: CanvasRenderingContext2D;
let parts: P[] = [];
let running = false;
let last = 0;
let dpr = 1;

export function initFx(el: HTMLCanvasElement) {
  canvas = el;
  g = el.getContext("2d")!;
  const resize = () => {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = innerWidth * dpr;
    canvas.height = innerHeight * dpr;
  };
  resize();
  addEventListener("resize", resize);
}

function add(p: P) {
  if (calm.matches) return;
  parts = parts.slice(-24);
  parts.push(p);
  if (running) return;
  running = true;
  last = performance.now();
  requestAnimationFrame(frame);
}

function frame(now: number) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, innerWidth, innerHeight);
  parts = parts.filter((p) => (p.life += dt) < p.max);
  for (const p of parts) {
    const t = p.life / p.max;
    g.save();
    g.translate(p.x, p.y);
    if (p.leaf) {
      p.x += (p.vx + Math.sin(p.life * 2.4 + p.rot) * 26) * dt;
      p.y += p.vy * dt;
      p.rot += p.vr * dt;
      g.globalAlpha = 0.9 * Math.min(1, (1 - t) * 2.5, t * 8);
      g.rotate(p.rot);
      g.fillStyle = p.color;
      g.beginPath();
      g.moveTo(-p.size, 0);
      g.quadraticCurveTo(0, -p.size * 0.75, p.size, 0);
      g.quadraticCurveTo(0, p.size * 0.75, -p.size, 0);
      g.fill();
    } else {
      g.globalAlpha = 0.55 * (1 - t);
      g.strokeStyle = p.color;
      g.lineWidth = 5 * (1 - t) + 1;
      g.beginPath();
      g.arc(0, 0, p.size * (0.5 + 0.7 * Math.sqrt(t)), 0, 6.3);
      g.stroke();
    }
    g.restore();
  }
  if (parts.length) requestAnimationFrame(frame);
  else running = false;
}

export function ring(x: number, y: number, color = "#e0a93f") {
  add({ leaf: false, x, y, vx: 0, vy: 0, life: 0, max: 0.6, size: innerHeight * 0.08, rot: 0, vr: 0, color });
}

export function leaves(x: number, y: number, n = 5) {
  for (let i = 0; i < n; i++)
    add({
      leaf: true, x: x + (Math.random() - 0.5) * innerWidth * 0.18, y: y - innerHeight * (0.05 + Math.random() * 0.12),
      vx: (Math.random() - 0.5) * 30, vy: 46 + Math.random() * 40, life: 0, max: 2 + Math.random(), size: 8 + Math.random() * 7,
      rot: Math.random() * 6, vr: (Math.random() - 0.5) * 1.6, color: LEAVES[i % LEAVES.length],
    });
}
