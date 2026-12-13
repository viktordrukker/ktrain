/** Full-screen canvas for confetti, stars, bubbles and balloons. Runs only while particles exist. */

type Kind = "confetti" | "star" | "bubble" | "balloon" | "spark" | "image";
interface P {
  kind: Kind;
  x: number;
  y: number;
  vx: number;
  vy: number;
  g: number;
  life: number;
  max: number;
  size: number;
  rot: number;
  vr: number;
  color: string;
  img?: HTMLImageElement;
}

const COLORS = ["#ff5d8f", "#ffb703", "#fb8500", "#8ecae6", "#219ebc", "#06d6a0", "#a06cd5", "#ff70a6", "#ffd60a", "#4cc9f0"];
const pick = <T,>(a: T[]) => a[Math.floor(Math.random() * a.length)];

let canvas: HTMLCanvasElement;
let g: CanvasRenderingContext2D;
let parts: P[] = [];
let running = false;
let dpr = 1;
const imgCache = new Map<string, HTMLImageElement>();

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

function add(p: Partial<P> & { x: number; y: number }) {
  if (parts.length > 600) parts.splice(0, parts.length - 600);
  parts.push({
    kind: "confetti",
    vx: 0,
    vy: 0,
    g: 0,
    life: 0,
    max: 1.5,
    size: 10,
    rot: Math.random() * 6.28,
    vr: (Math.random() - 0.5) * 8,
    color: pick(COLORS),
    ...p,
  });
  if (!running) {
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  }
}

let last = 0;
function frame(now: number) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, innerWidth, innerHeight);
  parts = parts.filter((p) => (p.life += dt) < p.max);
  for (const p of parts) {
    p.vy += p.g * dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.rot += p.vr * dt;
    const t = p.life / p.max;
    g.globalAlpha = t > 0.75 ? (1 - t) / 0.25 : 1;
    draw(p, t);
  }
  g.globalAlpha = 1;
  if (parts.length) requestAnimationFrame(frame);
  else running = false;
}

function starPath(r: number) {
  g.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = (i * Math.PI) / 5 - Math.PI / 2;
    const rr = i % 2 ? r * 0.45 : r;
    g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
  }
  g.closePath();
}

function draw(p: P, t: number) {
  g.save();
  g.translate(p.x, p.y);
  g.rotate(p.rot);
  g.fillStyle = p.color;
  switch (p.kind) {
    case "confetti":
      g.scale(1, Math.cos(p.life * 9));
      g.fillRect(-p.size / 2, -p.size / 4, p.size, p.size / 2);
      break;
    case "star":
      starPath(p.size);
      g.fill();
      g.lineWidth = 2;
      g.strokeStyle = "rgba(255,255,255,.8)";
      g.stroke();
      break;
    case "spark":
      g.beginPath();
      g.arc(0, 0, p.size * (1 - t), 0, 6.28);
      g.fill();
      break;
    case "bubble": {
      g.rotate(-p.rot);
      g.beginPath();
      g.arc(0, 0, p.size, 0, 6.28);
      g.fillStyle = "rgba(255,255,255,.18)";
      g.fill();
      g.lineWidth = 3;
      g.strokeStyle = p.color;
      g.stroke();
      g.beginPath();
      g.arc(-p.size * 0.35, -p.size * 0.35, p.size * 0.18, 0, 6.28);
      g.fillStyle = "rgba(255,255,255,.85)";
      g.fill();
      break;
    }
    case "balloon": {
      g.rotate(-p.rot + Math.sin(p.life * 3) * 0.12);
      g.strokeStyle = "rgba(80,80,80,.6)";
      g.lineWidth = 2;
      g.beginPath();
      g.moveTo(0, p.size * 1.2);
      g.quadraticCurveTo(p.size * 0.3, p.size * 2, 0, p.size * 2.8);
      g.stroke();
      g.beginPath();
      g.ellipse(0, 0, p.size, p.size * 1.2, 0, 0, 6.28);
      g.fill();
      g.beginPath();
      g.ellipse(-p.size * 0.35, -p.size * 0.45, p.size * 0.2, p.size * 0.32, -0.5, 0, 6.28);
      g.fillStyle = "rgba(255,255,255,.55)";
      g.fill();
      break;
    }
    case "image":
      if (p.img?.complete) g.drawImage(p.img, -p.size / 2, -p.size / 2, p.size, p.size);
      break;
  }
  g.restore();
}

// ---------------------------------------------------------------- public effects

export function confetti(x = innerWidth / 2, y = innerHeight / 2, n = 90) {
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2;
    const s = 300 + Math.random() * 700;
    add({ kind: "confetti", x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 400, g: 900, max: 2 + Math.random(), size: 10 + Math.random() * 10 });
  }
}

export function stars(x: number, y: number, n = 14, spread = 1) {
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2;
    const s = (150 + Math.random() * 450) * spread;
    add({ kind: "star", x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 150, g: 500, max: 1.1 + Math.random() * 0.6, size: 9 + Math.random() * 14, color: pick(["#ffd60a", "#ffb703", "#fff1a8", "#ff70a6"]) });
  }
}

export function sparks(x: number, y: number, color?: string) {
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    add({ kind: "spark", x, y, vx: Math.cos(a) * 260, vy: Math.sin(a) * 260, max: 0.5, size: 7, color: color ?? pick(COLORS) });
  }
}

export function bubbles(n = 18) {
  for (let i = 0; i < n; i++)
    add({ kind: "bubble", x: Math.random() * innerWidth, y: innerHeight + 40, vx: (Math.random() - 0.5) * 60, vy: -(120 + Math.random() * 200), max: 4 + Math.random() * 2, size: 18 + Math.random() * 34 });
}

export function balloons(n = 10) {
  for (let i = 0; i < n; i++)
    add({ kind: "balloon", x: Math.random() * innerWidth, y: innerHeight + 80 + Math.random() * 200, vx: (Math.random() - 0.5) * 40, vy: -(140 + Math.random() * 140), max: 6, size: 30 + Math.random() * 22, vr: 0 });
}

export function shower(x: number, dir: number) {
  for (let i = 0; i < 24; i++)
    add({ kind: "star", x, y: innerHeight * (0.15 + Math.random() * 0.5), vx: dir * (500 + Math.random() * 600), vy: (Math.random() - 0.5) * 200, max: 1.6, size: 8 + Math.random() * 10, color: pick(["#ffd60a", "#fff", "#8ecae6"]) });
}

export function imageBurst(src: string, x: number, y: number, n = 8, size = 70) {
  let im = imgCache.get(src);
  if (!im) {
    im = new Image();
    im.src = src;
    imgCache.set(src, im);
  }
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2;
    const s = 200 + Math.random() * 400;
    add({ kind: "image", img: im, x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 300, g: 700, max: 1.8, size: size * (0.6 + Math.random() * 0.6), vr: (Math.random() - 0.5) * 4 });
  }
}

/** Palm smash: a ring of everything at once. */
export function splat(x: number, y: number) {
  confetti(x, y, 50);
  stars(x, y, 20, 1.4);
  sparks(x, y);
}
