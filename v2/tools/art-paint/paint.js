/* Gouache-like landscapes painted with thousands of small dabs on a canvas. Seeded, so every build paints the same picture. */
let R, W, H, g, U;
const rnd = (a = 1, b) => (b === undefined ? R() * a : a + R() * (b - a));
const pick = (a) => a[Math.floor(R() * a.length)];
function seed(s) { R = () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => { const x = hex(a), y = hex(b); return "#" + x.map((v, i) => Math.round(v + (y[i] - v) * t).toString(16).padStart(2, "0")).join(""); };
const jit = (c, d = 10) => "#" + hex(c).map((v) => Math.max(0, Math.min(255, Math.round(v + rnd(-d, d)))).toString(16).padStart(2, "0")).join("");
function dab(x, y, rx, ry, rot, c, a = 1) { g.globalAlpha = a; g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, 7); g.fill(); g.globalAlpha = 1; }
function grad(y0, y1, stops) { const q = g.createLinearGradient(0, y0, 0, y1); stops.forEach(([t, c]) => q.addColorStop(t, c)); return q; }

function sky(stops, horizon) {
  g.fillStyle = grad(0, horizon, stops); g.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { // wide, almost invisible brush strokes
    const y = rnd(horizon); const t = y / horizon; let k = 0; while (k < stops.length - 2 && stops[k + 1][0] < t) k++;
    const c = mix(stops[k][1], stops[k + 1][1], (t - stops[k][0]) / (stops[k + 1][0] - stops[k][0]));
    dab(rnd(W), y, rnd(80, 320) * U, rnd(5, 16) * U, rnd(-0.05, 0.05), jit(c, 7), 0.22);
  }
}
/** Tall summer cloud: a heap of puffs, lit from the upper left, flat hazy base. */
function cumulus(cx, base, w, h, light = "#fffdf4", shade = "#b9cbe0", haze = "#dcebf2") {
  const o = document.createElement("canvas"); o.width = W; o.height = H; const keep = g; g = o.getContext("2d");
  const puffs = [];
  const n = 120;
  for (let i = 0; i < n; i++) {
    const u = rnd(-1, 1); const env = Math.pow(1 - Math.abs(u), 0.75) * (0.72 + 0.28 * Math.sin(u * 7 + cx));
    const v = Math.pow(R(), 0.8) * env; const r = (0.09 + 0.13 * (1 - v) * R() + 0.03) * h * 0.95;
    puffs.push([cx + u * w * 0.5, base - v * h * 0.86, r]);
  }
  puffs.sort((a, b) => a[1] - b[1]);
  for (const [x, y, r] of puffs) dab(x, y, r, r * 0.92, 0, shade, 0.9);
  for (const [x, y, r] of puffs) {
    const k = (base - y) / h; const q = g.createRadialGradient(x - r * 0.35, y - r * 0.42, r * 0.05, x, y, r);
    q.addColorStop(0, light); q.addColorStop(0.55, mix(light, shade, 0.12 + 0.25 * (1 - k))); q.addColorStop(1, mix(light, shade, 0.75) + "00");
    g.globalAlpha = 0.95; g.fillStyle = q; g.beginPath(); g.ellipse(x, y, r, r * 0.95, 0, 0, 7); g.fill();
  }
  for (const [x, y, r] of puffs) for (let j = 0; j < 5; j++) { const a = rnd(3.3, 5.4); dab(x + Math.cos(a) * r * 0.8, y + Math.sin(a) * r * 0.78, r * 0.26, r * 0.2, a, light, 0.5); }
  g.globalAlpha = 1; g.globalCompositeOperation = "source-atop"; g.fillStyle = grad(base - h * 0.45, base + h * 0.12, [[0, haze + "00"], [1, haze + "e0"]]); g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = "destination-out"; g.fillStyle = grad(base - h * 0.03, base + h * 0.13, [[0, "#00000000"], [1, "#000000ff"]]); g.fillRect(0, base - h * 0.03, W, H);
  g = keep; g.drawImage(o, 0, 0);
}
function wisps(n, y0, y1, c = "#ffffff") { for (let i = 0; i < n; i++) { const x = rnd(W), y = rnd(y0, y1), w = rnd(90, 260) * U; for (let j = 0; j < 14; j++) dab(x + rnd(-w, w), y + rnd(-7, 7) * U, rnd(25, 80) * U, rnd(2, 6) * U, -0.04, c, 0.13); } }

const ridge = (y, amp, f, ph, rough = 0) => { const k = [rnd(6), rnd(6), rnd(6)]; const m = Array.from({ length: 6 }, () => [rnd(6), rnd(6, 34)]);
  return (x) => { const u = x / 1920 / U; let v = y - amp * (0.6 * Math.sin(u * f + ph) + 0.28 * Math.sin(u * f * 2.3 + k[0]) + 0.12 * Math.sin(u * f * 5.1 + k[1])); for (const [p, q] of m) v -= rough * Math.abs(Math.sin(u * q + p)) / 6; return v; }; };
function land(fn, top, bottom, depth = H) { g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 4) g.lineTo(x, fn(x)); g.lineTo(W, H); g.closePath(); let m = H; for (let x = 0; x <= W; x += 20) m = Math.min(m, fn(x)); g.fillStyle = grad(m, Math.min(H, m + depth), [[0, top], [1, bottom]]); g.fill(); }
/** Grass texture that follows the slope; lighter near the crest, longer strokes near the viewer. */
function strokes(fn, n, len, cols, depth, a = 0.5) {
  for (let i = 0; i < n; i++) { const x = rnd(W), t = Math.pow(R(), 1.3), y = fn(x) + 3 * U + t * depth; if (y > H + 20) continue; const s = (fn(x + 8) - fn(x - 8)) / 16; const l = len * (0.55 + t * 1.2) * rnd(0.6, 1.4) * U; const c = cols[Math.min(cols.length - 1, Math.floor((t * 0.75 + R() * 0.35) * cols.length))]; dab(x, y, l, l * rnd(0.14, 0.3), s + rnd(-0.12, 0.12), jit(c, 9), a); }
}
function clump(x, y, r, cols, lx = -0.5, ly = -0.6) {
  const [dark, mid, light, top] = cols; const big = r / (55 * U); const n = Math.round(46 * Math.max(1, big ** 1.3)); if (big > 1) return clumpFine(x, y, r, cols, lx, ly, n, 1 / big ** 0.62);
  for (let i = 0; i < n; i++) { const a = rnd(7), d = Math.sqrt(R()) * r; dab(x + Math.cos(a) * d, y + Math.sin(a) * d * 0.86, r * rnd(0.12, 0.22), r * rnd(0.09, 0.16), rnd(3), jit(dark, 8), 0.95); }
  for (let i = 0; i < n * 1.2; i++) { const a = rnd(7), d = Math.sqrt(R()) * r * 0.86; dab(x + r * 0.08 * lx + Math.cos(a) * d, y + r * 0.14 * ly + Math.sin(a) * d * 0.8, r * rnd(0.08, 0.16), r * rnd(0.06, 0.11), rnd(3), jit(mid, 9), 0.85); }
  for (let i = 0; i < n; i++) { const a = rnd(7), d = Math.sqrt(R()) * r * 0.6; dab(x + r * 0.34 * lx + Math.cos(a) * d, y + r * 0.42 * ly + Math.sin(a) * d * 0.7, r * rnd(0.05, 0.11), r * rnd(0.04, 0.08), rnd(3), jit(light, 9), 0.85); }
  for (let i = 0; i < n * 0.5; i++) { const a = rnd(7), d = Math.sqrt(R()) * r * 0.42; dab(x + r * 0.45 * lx + Math.cos(a) * d, y + r * 0.6 * ly + Math.sin(a) * d * 0.6, r * rnd(0.03, 0.07), r * rnd(0.025, 0.05), rnd(3), jit(top, 7), 0.9); }
}
/** Same foliage for big trees near the viewer: more and smaller leaves. */
function clumpFine(x, y, r, [dark, mid, light, top], lx, ly, n, k) {
  const lay = (m, c, spread, ox, oy, s0, s1, a) => { for (let i = 0; i < n * m; i++) { const q = rnd(7), d = Math.sqrt(R()) * r * spread, z = r * rnd(s0, s1) * k; dab(x + r * ox * lx + Math.cos(q) * d, y + r * oy * ly + Math.sin(q) * d * 0.84, z, z * 0.62, rnd(3), jit(c, 9), a); } };
  lay(1.5, dark, 1, 0, 0, 0.13, 0.22, 0.95); lay(1.6, mid, 0.86, 0.08, 0.14, 0.09, 0.16, 0.85); lay(1.3, light, 0.6, 0.34, 0.42, 0.06, 0.11, 0.85); lay(0.6, top, 0.42, 0.45, 0.6, 0.035, 0.07, 0.9);
}
const LEAF = ["#2f5d3a", "#4b8246", "#82ad55", "#c4d67c"];
const LEAF_FAR = ["#5f8f78", "#7aa684", "#9dbf92", "#bfd3a2"];
function trunk(x, y, h, w, c = "#6b5140", lit = "#9a7a5c") {
  g.fillStyle = c; g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * 0.4, y - h * 0.3, x - w * 0.45, y - h); g.lineTo(x + w * 0.45, y - h); g.quadraticCurveTo(x + w * 0.4, y - h * 0.3, x + w * 1.1, y); g.fill();
  for (let i = 0; i < 16; i++) dab(x - w * 0.2 + rnd(-w * 0.2, w * 0.15), y - rnd(h), w * 0.08, h * rnd(0.04, 0.1), rnd(-0.1, 0.1), jit(lit, 9), 0.7);
}
function tree(x, y, s, cols = LEAF) {
  dab(x + s * 0.12, y + s * 0.02, s * 0.55, s * 0.07, 0, "#2f4d33", 0.28);
  trunk(x, y, s * 0.62, s * 0.05);
  const c = [[0, -1.02, 0.3], [-0.27, -0.86, 0.27], [0.28, -0.84, 0.27], [-0.38, -0.64, 0.23], [0.4, -0.62, 0.23], [0.02, -0.72, 0.31], [-0.15, -0.58, 0.22], [0.2, -0.56, 0.22]];
  c.slice().sort((a, b) => b[2] - a[2]).forEach(([dx, dy, r]) => clump(x + dx * s + rnd(-0.03, 0.03) * s, y + dy * s, r * s * rnd(0.92, 1.08), cols));
}
function pine(x, y, s, cols = ["#244a45", "#356655", "#5b8a68", "#9cb98a"]) {
  dab(x + s * 0.08, y + s * 0.01, s * 0.26, s * 0.035, 0, "#24403a", 0.28); trunk(x, y, s * 0.3, s * 0.025);
  for (let k = 0; k < 7; k++) { const t = k / 6, w = s * (0.3 - 0.27 * t), yy = y - s * (0.16 + 0.8 * t); for (let i = 0; i < 46; i++) { const u = rnd(-1, 1); dab(x + u * w, yy + Math.abs(u) * s * 0.06 + rnd(-0.02, 0.02) * s, s * 0.032, s * 0.014, u * 0.9, jit(u < -0.1 && R() < 0.75 ? pick(cols.slice(2)) : pick(cols.slice(0, 2)), 8), 0.92); } }
}
function bushes(fn, x0, x1, n, r, cols = LEAF) { for (let i = 0; i < n; i++) { const x = rnd(x0, x1); clump(x, fn(x) - r * 0.25 * U, r * rnd(0.6, 1.2) * U, cols); } }
/** Winding path from the bottom to a far point. */
function path(pts, w0, w1, c = "#e2cf9f", edge = "#a9ab62") {
  const P = (t) => { const n = pts.length - 1, k = Math.min(n - 1, Math.floor(t * n)), f = t * n - k; const a = pts[Math.max(0, k - 1)], b = pts[k], d = pts[k + 1], e = pts[Math.min(n, k + 2)]; const q = (i) => 0.5 * (2 * b[i] + (d[i] - a[i]) * f + (2 * a[i] - 5 * b[i] + 4 * d[i] - e[i]) * f * f + (3 * b[i] - a[i] - 3 * d[i] + e[i]) * f ** 3); return [q(0), q(1)]; };
  for (const [k, col, al] of [[1.22, edge, 0.35], [1, c, 1]]) for (let i = 0; i <= 900; i++) { const t = i / 900, [x, y] = P(t), w = (w0 + (w1 - w0) * Math.pow(t, 0.6)) * U * k; dab(x, y, w, Math.max(1.5, w * 0.32), 0, k > 1 ? col : jit(col, 4), al); }
  for (let i = 0; i < 900; i++) { const t = R(), [x, y] = P(t), w = (w0 + (w1 - w0) * Math.pow(t, 0.6)) * U; dab(x + rnd(-0.9, 0.9) * w, y + rnd(-0.2, 0.2) * w, w * rnd(0.05, 0.22), Math.max(0.8, w * 0.03), 0, pick(["#f3e6bd", "#cdb781", "#d9c48f"]), 0.5); }
}
function cottage(x, y, s, wall = "#f3e7cf", roof = "#b4634a", lit = false) {
  const w = s, h = s * 0.55;
  dab(x + s * 0.55, y + s * 0.02, s * 0.75, s * 0.07, 0, "#2f4d33", 0.3);
  g.fillStyle = mix(wall, "#8d8aa0", 0.28); g.beginPath(); g.moveTo(x + w * 0.62, y); g.lineTo(x + w * 1.05, y - h * 0.06); g.lineTo(x + w * 1.05, y - h); g.lineTo(x + w * 0.83, y - h * 1.62); g.lineTo(x + w * 0.62, y - h); g.fill();
  g.fillStyle = wall; g.fillRect(x, y - h, w * 0.62, h);
  g.fillStyle = roof; g.beginPath(); g.moveTo(x - w * 0.07, y - h * 0.93); g.lineTo(x + w * 0.17, y - h * 1.75); g.lineTo(x + w * 0.85, y - h * 1.75); g.lineTo(x + w * 0.63, y - h * 0.9); g.fill();
  for (let i = 0; i < 120; i++) { const v = R(), u = R(); const xx = x - w * 0.05 + v * w * 0.23 + u * w * 0.66, yy = y - h * (0.95 + v * 0.78); dab(xx, yy, s * 0.028, s * 0.01, 0, jit(R() < 0.5 ? mix(roof, "#ffffff", 0.16) : mix(roof, "#3b2030", 0.18), 8), 0.7); }
  g.strokeStyle = mix(roof, "#3b2030", 0.35); g.lineWidth = s * 0.022; g.beginPath(); g.moveTo(x + w * 0.85, y - h * 1.75); g.lineTo(x + w * 1.09, y - h * 0.92); g.stroke();
  g.fillStyle = "#9c6b56"; g.fillRect(x + w * 0.3, y - h * 2.02, s * 0.08, h * 0.38);
  const win = lit ? "#ffd98a" : "#8fb3bd"; for (const [wx, wy] of [[0.09, 0.68], [0.4, 0.68]]) { g.fillStyle = "#7a5a45"; g.fillRect(x + w * wx - s * 0.012, y - h * wy - s * 0.012, s * 0.144, s * 0.164); g.fillStyle = win; g.fillRect(x + w * wx, y - h * wy, s * 0.12, s * 0.14); g.fillStyle = "#f7efdc"; g.fillRect(x + w * wx + s * 0.055, y - h * wy, s * 0.012, s * 0.14); g.fillRect(x + w * wx, y - h * wy + s * 0.06, s * 0.12, s * 0.012); }
  g.fillStyle = "#7d5a43"; g.beginPath(); g.roundRect(x + w * 0.77, y - h * 0.62, s * 0.13, h * 0.58, [s * 0.06, s * 0.06, 0, 0]); g.fill();
}
function flowers(fn, n, depth, cols, size = 5) { for (let i = 0; i < n; i++) { const x = rnd(W), t = R(), y = fn(x) + 10 * U + t * depth; if (y > H) continue; const s = size * (0.35 + t) * U; const c = pick(cols); g.strokeStyle = "#5d8544"; g.globalAlpha = 0.7; g.lineWidth = s * 0.25; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s * 0.3, y + s * 2.4); g.stroke(); g.globalAlpha = 1; for (let k = 0; k < 5; k++) dab(x + Math.cos(k * 1.26) * s * 0.55, y + Math.sin(k * 1.26) * s * 0.42, s * 0.5, s * 0.36, k * 1.26, jit(c, 8), 0.95); dab(x, y, s * 0.28, s * 0.22, 0, "#f2c14e"); } }
function blades(n, y0, len, cols) { for (let i = 0; i < n; i++) { const x = rnd(W), y = rnd(y0, H + 20 * U), l = len * rnd(0.5, 1.25) * U, b = rnd(-0.35, 0.35) * l; g.strokeStyle = jit(pick(cols), 10); g.globalAlpha = 0.75; g.lineWidth = rnd(1.4, 3.6) * U; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + b * 0.2, y - l * 0.6, x + b, y - l); g.stroke(); } g.globalAlpha = 1; }
function finish(warm = "#ffe9b8", amt = 0.1) {
  g.globalCompositeOperation = "soft-light"; const q = g.createRadialGradient(W * 0.25, 0, 0, W * 0.25, 0, Math.hypot(W, H)); q.addColorStop(0, warm); q.addColorStop(1, warm + "00"); g.globalAlpha = amt * 4; g.fillStyle = q; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
  const d = g.getImageData(0, 0, W, H), p = d.data; for (let i = 0; i < p.length; i += 4) { const n = (R() - 0.5) * 9; p[i] += n; p[i + 1] += n; p[i + 2] += n; } g.putImageData(d, 0, 0); // paper grain
}

const S = {
  valley() {
    const h = H * 0.52; sky([[0, "#5fa6cf"], [0.55, "#a5d2df"], [1, "#e9f1dc"]], h * 1.05);
    wisps(5, H * 0.05, H * 0.2); cumulus(W * 0.72, h * 1.0, 860 * U, 430 * U); cumulus(W * 0.2, h * 0.99, 560 * U, 230 * U); 
    let f = ridge(h * 0.98, 42 * U, 7, 1, 60 * U); land(f, "#9dbccb", "#c9dcd5", 180 * U);
    f = ridge(h * 1.04, 30 * U, 6, 3); land(f, "#a3c2a4", "#b9cfa3", 160 * U); bushes(f, 0, W, 60, 13, LEAF_FAR);
    f = ridge(h * 1.13, 34 * U, 5, 0.6); land(f, "#b6cd84", "#8fb463", 260 * U); strokes(f, 5200, 10, ["#c9da92", "#aac673", "#8db45f"], 210 * U, 0.4); bushes(f, W * 0.55, W, 16, 26); cottage(W * 0.6, f(W * 0.62) + 26 * U, 120 * U); tree(W * 0.7, f(W * 0.7) + 24 * U, 170 * U); tree(W * 0.535, f(W * 0.535) + 14 * U, 110 * U);
    f = ridge(h * 1.34, 46 * U, 4, 4.1); land(f, "#a9c86e", "#6f9f4c", 420 * U); strokes(f, 9000, 15, ["#cfe08d", "#a6c868", "#86b054", "#6a9a48"], 460 * U, 0.42);
    path([[W * 0.42, H * 1.05], [W * 0.5, H * 0.88], [W * 0.38, H * 0.76], [W * 0.55, H * 0.68], [W * 0.635, f(W * 0.635) - 60 * U]], 74, 9);
    tree(W * 0.1, f(W * 0.1) + 60 * U, 430 * U); tree(W * 0.93, f(W * 0.93) + 40 * U, 330 * U);
    flowers(f, 260, H - f(W / 2), ["#fff7e6", "#f4b6a6", "#f7d774", "#e98f7c", "#d9c2ec"]); blades(900, H * 0.95, 70, ["#4f7f3c", "#6fa04a", "#9cc266", "#3f6e38"]); finish();
  },
  forest() {
    const h = H * 0.6; sky([[0, "#a9d3c4"], [0.6, "#d8ead0"], [1, "#f4f2d2"]], h);
    let f = ridge(h * 0.92, 20 * U, 6, 2); land(f, "#bcd6b8", "#c8dbb0", 200 * U); for (let i = 0; i < 40; i++) { const x = rnd(W); pine(x, f(x) + 24 * U, rnd(150, 270) * U, ["#8fb5a2", "#9dc0a7", "#b0ccac", "#c6d8b4"]); }
    f = ridge(h * 1.02, 18 * U, 5, 1); land(f, "#a6c78a", "#8db56b", 200 * U); for (let i = 0; i < 24; i++) { const x = rnd(W); (R() < 0.6 ? tree : pine)(x, f(x) + 24 * U, rnd(230, 380) * U, R() < 0.5 ? LEAF_FAR : ["#4d7f5e", "#669a66", "#94b975", "#c6d88e"]); }
    g.fillStyle = grad(0, h * 1.2, [[0, "#f7f3d033"], [1, "#eef2cf99"]]); g.fillRect(0, 0, W, h * 1.2);
    for (let i = 0; i < 5; i++) { const x = W * (0.12 + i * 0.17); g.fillStyle = "#fff6cf"; g.globalAlpha = 0.13; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 90 * U, 0); g.lineTo(x + 420 * U, H * 0.85); g.lineTo(x + 170 * U, H * 0.85); g.fill(); g.globalAlpha = 1; }
    f = ridge(h * 1.18, 26 * U, 4, 5); land(f, "#93b968", "#557f45", 420 * U); strokes(f, 9000, 14, ["#b9d37e", "#8fb85f", "#6f9c50", "#557f45"], 480 * U, 0.42);
    path([[W * 0.56, H * 1.05], [W * 0.46, H * 0.9], [W * 0.58, H * 0.79], [W * 0.5, f(W * 0.5) + 6 * U]], 80, 16, "#d8c495", "#8c9a58");
    for (const [x, s] of [[0.04, 660], [0.95, 720], [0.19, 400], [0.82, 420]]) tree(W * x, f(W * x) + s * 0.16 * U, s * U, s > 500 ? ["#234b35", "#3b6e40", "#6f9c4c", "#b6cc70"] : LEAF);
    for (let i = 0; i < 12; i++) { const x = pick([rnd(0.05, 0.36), rnd(0.68, 0.96)]) * W, y = rnd(H * 0.86, H * 0.97), s = rnd(14, 28) * U; dab(x, y, s * 0.3, s * 0.7, 0, "#f3e8d2"); g.fillStyle = "#c8624c"; g.beginPath(); g.ellipse(x, y - s * 0.5, s, s * 0.72, 0, Math.PI, 0); g.fill(); for (let k = 0; k < 4; k++) dab(x + rnd(-0.6, 0.6) * s, y - s * rnd(0.6, 1), s * 0.12, s * 0.09, 0, "#fbf0dc"); }
    flowers(f, 160, H - f(W / 2), ["#ffffff", "#cfd8f2", "#f7e08a"], 4.5); blades(1000, H * 0.95, 80, ["#335f35", "#4f8142", "#7daa55", "#a7c76c"]); finish("#fff2b8", 0.14);
  },
  sea() {
    const h = H * 0.56; sky([[0, "#5ba0cc"], [0.55, "#a9d5e2"], [1, "#f2efdc"]], h); wisps(6, H * 0.06, H * 0.24); cumulus(W * 0.3, h * 1.0, 900 * U, 400 * U); cumulus(W * 0.8, h * 1.0, 620 * U, 220 * U);
    g.fillStyle = grad(h, H * 0.86, [[0, "#6fb0c4"], [0.4, "#5aa5b8"], [1, "#a9d8cd"]]); g.fillRect(0, h, W, H - h);
    for (let i = 0; i < 2600; i++) { const t = R(), y = h + t * t * (H * 0.33); dab(rnd(W), y, rnd(10, 60) * (0.3 + t) * U, rnd(1, 3.2) * (0.4 + t) * U, 0, pick(["#8cc7d2", "#4a93ab", "#c7e7e2", "#ffffff", "#5fa9bb"]), 0.35); }
    let f0 = ridge(h * 0.99, 30 * U, 9, 2); g.save(); g.beginPath(); g.rect(W * 0.68, 0, W * 0.32, h + 3); g.clip(); land((x) => h - Math.max(0, Math.sin((x / W - 0.68) / 0.32 * Math.PI * 0.62)) * 120 * U + (f0(x) - h) * 0.15, "#8fb39b", "#a9c49c", 160 * U); g.restore(); bushes((x) => h - 70 * U, W * 0.86, W * 0.99, 14, 17, LEAF_FAR);
    { const x = W * 0.89, y = h - 100 * U; g.fillStyle = "#f7f0e0"; g.beginPath(); g.moveTo(x - 13 * U, y); g.lineTo(x - 8 * U, y - 96 * U); g.lineTo(x + 8 * U, y - 96 * U); g.lineTo(x + 13 * U, y); g.fill(); g.fillStyle = "#b4634a"; g.fillRect(x - 11 * U, y - 60 * U, 22 * U, 16 * U); g.beginPath(); g.moveTo(x - 12 * U, y - 108 * U); g.lineTo(x, y - 130 * U); g.lineTo(x + 12 * U, y - 108 * U); g.fill(); g.fillStyle = "#ffe3a0"; g.fillRect(x - 7 * U, y - 108 * U, 14 * U, 12 * U); }
    { const x = W * 0.52, y = h + 46 * U; dab(x, y + 12 * U, 74 * U, 6 * U, 0, "#3f8199", 0.35); g.fillStyle = "#8c5d44"; g.beginPath(); g.moveTo(x - 56 * U, y - 12 * U); g.quadraticCurveTo(x, y + 26 * U, x + 58 * U, y - 14 * U); g.fill(); g.fillStyle = "#fbf3e0"; g.beginPath(); g.moveTo(x - 2 * U, y - 126 * U); g.quadraticCurveTo(x + 58 * U, y - 70 * U, x + 46 * U, y - 24 * U); g.lineTo(x - 2 * U, y - 20 * U); g.fill(); g.fillStyle = "#ead9bd"; g.beginPath(); g.moveTo(x - 8 * U, y - 104 * U); g.quadraticCurveTo(x - 38 * U, y - 60 * U, x - 40 * U, y - 24 * U); g.lineTo(x - 8 * U, y - 20 * U); g.fill(); }
    const shore = (x) => H * 0.86 - 70 * U * Math.sin(x / W * 2.6 + 0.3) + 12 * U * Math.sin(x / W * 13); for (const [d, c, a] of [[-22, "#ffffff", 0.55], [-10, "#d8efe8", 0.6]]) for (let x = 0; x < W; x += 9) dab(x, shore(x) + d * U + rnd(-3, 3) * U, rnd(12, 26) * U, rnd(3, 7) * U, 0, c, a);
    land(shore, "#ecd9ac", "#e2c78f", 260 * U); strokes(shore, 5000, 13, ["#f6e8c4", "#e6d0a0", "#d8bd87"], 300 * U, 0.35);
    for (let i = 0; i < 26; i++) { const x = rnd(W), y = shore(x) + rnd(40, 200) * U, s = rnd(5, 12) * U; dab(x, y, s, s * 0.7, 0, pick(["#fff4e4", "#e9b7a2", "#c9bfae", "#a8b8b5"])); dab(x - s * 0.2, y - s * 0.2, s * 0.5, s * 0.28, 0, "#ffffff", 0.5); }
    const f = (x) => H * 0.93 + 120 * U * Math.sin(x / W * Math.PI) ** 0.8; land(f, "#9fbd6c", "#6f9a4e", 200 * U); strokes(f, 2500, 14, ["#c6d98a", "#93b65f", "#739e50"], 170 * U, 0.45); clump(W * 0.02, H * 0.9, 110 * U, LEAF); clump(W * 0.98, H * 0.92, 130 * U, LEAF);
    for (let i = 0; i < 260; i++) { const x = pick([rnd(0.24), rnd(0.76, 1)]) * W, y = f(x) + 30 * U, l = rnd(50, 110) * U, b = rnd(-0.3, 0.3) * l; g.strokeStyle = pick(["#7fa353", "#a9c270", "#5f8a47"]); g.lineWidth = 2.4 * U; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x, y - l * 0.6, x + b, y - l); g.stroke(); } finish();
  },
  snow() {
    const h = H * 0.55; sky([[0, "#8fb3cf"], [0.5, "#c5d8e2"], [1, "#f8ead8"]], h * 1.05); wisps(7, H * 0.05, H * 0.35, "#fff6ec");
    const P = ["#4f7680", "#6d929a", "#dfe9ee", "#ffffff"], PF = ["#a9c0cc", "#b8ccd5", "#dbe6ea", "#f3f6f5"];
    let f = ridge(h * 0.86, 40 * U, 6, 1, 170 * U); land(f, "#c9d9e4", "#e9e9e6", 300 * U); for (let i = 0; i < 1300; i++) { const x = rnd(W), y = f(x) + rnd(4, 150) * U; dab(x, y, rnd(4, 22) * U, rnd(1.5, 5) * U, rnd(0.4, 1), pick(["#ffffff", "#a9c0d2", "#dfe8ee"]), 0.4); }
    f = ridge(h * 1.05, 26 * U, 5, 3); land(f, "#e6edf0", "#d5e1ea", 220 * U); for (let i = 0; i < 46; i++) { const x = rnd(W); pine(x, f(x) + 16 * U, rnd(70, 130) * U, PF); }
    f = ridge(h * 1.18, 34 * U, 4, 0.4); land(f, "#f7f6f1", "#cfdde8", 330 * U); strokes(f, 4200, 18, ["#ffffff", "#eef3f5", "#d6e3ec", "#c3d4e2"], 300 * U, 0.4);
    cottage(W * 0.6, f(W * 0.62) + 26 * U, 150 * U, "#d9b893", "#f4f6f6", true); for (let i = 0; i < 9; i++) dab(W * 0.6 + 58 * U + i * 5 * U, f(W * 0.62) - 130 * U - i * 13 * U, (9 + i * 3) * U, (7 + i * 2) * U, 0, "#ffffff", 0.3); pine(W * 0.72, f(W * 0.72) + 26 * U, 240 * U, P); pine(W * 0.55, f(W * 0.55) + 18 * U, 170 * U, P); pine(W * 0.77, f(W * 0.77) + 30 * U, 180 * U, P);
    f = ridge(h * 1.42, 44 * U, 3.6, 4); land(f, "#ffffff", "#c6d7e6", 420 * U); strokes(f, 5200, 26, ["#ffffff", "#f3f6f6", "#dde8ef", "#cadae7"], 440 * U, 0.42);
    path([[W * 0.4, H * 1.05], [W * 0.5, H * 0.9], [W * 0.4, H * 0.79], [W * 0.56, H * 0.71], [W * 0.655, f(W * 0.65) - 62 * U]], 60, 8, "#dbe5ee", "#b9cbdc");
    pine(W * 0.08, f(W * 0.08) + 90 * U, 640 * U, P); pine(W * 0.93, f(W * 0.93) + 70 * U, 520 * U, P); pine(W * 0.2, f(W * 0.2) + 80 * U, 330 * U, P); finish("#ffe6c4", 0.12);
  },
  evening() {
    const h = H * 0.54; sky([[0, "#2f4a72"], [0.42, "#6d7fa6"], [0.75, "#d9a79a"], [1, "#f6cf9b"]], h * 1.05);
    for (let i = 0; i < 90; i++) { const y = Math.pow(R(), 1.6) * h * 0.6, s = rnd(0.8, 2.6) * U; dab(rnd(W), y, s, s, 0, "#fff3d0", rnd(0.4, 0.95)); }
    { const x = W * 0.76, y = H * 0.17, r = 58 * U; const q = g.createRadialGradient(x, y, r * 0.8, x, y, r * 4); q.addColorStop(0, "#fff1c855"); q.addColorStop(1, "#fff1c800"); g.fillStyle = q; g.fillRect(0, 0, W, H); dab(x, y, r, r, 0, "#fff0cb"); dab(x - r * 0.3, y - r * 0.1, r * 0.22, r * 0.17, 0, "#eadbb2", 0.7); dab(x + r * 0.25, y + r * 0.3, r * 0.15, r * 0.12, 0, "#eadbb2", 0.7); }
    cumulus(W * 0.3, h * 1.0, 700 * U, 210 * U, "#f7cdb0", "#8f86ab", "#e6b7a0");
    const LN = ["#1f3b40", "#2e5550", "#4b7560", "#7f9a6c"], LF = ["#516f80", "#617f88", "#7f968d", "#a3a88f"];
    let f = ridge(h * 0.98, 42 * U, 7, 1, 60 * U); land(f, "#76839f", "#a99fa0", 180 * U); f = ridge(h * 1.04, 30 * U, 6, 3); land(f, "#5f7f80", "#6d8b7c", 160 * U); bushes(f, 0, W, 60, 13, LF);
    f = ridge(h * 1.13, 34 * U, 5, 0.6); land(f, "#648a6a", "#4c7358", 260 * U); strokes(f, 5000, 10, ["#7e9f74", "#5d8562", "#4a7056"], 210 * U, 0.4); bushes(f, W * 0.55, W, 16, 26, LN); cottage(W * 0.6, f(W * 0.62) + 26 * U, 120 * U, "#a59a95", "#76505a", true); { const q = g.createRadialGradient(W * 0.625, f(W * 0.62) - 10 * U, 0, W * 0.625, f(W * 0.62) - 10 * U, 150 * U); q.addColorStop(0, "#ffd98a55"); q.addColorStop(1, "#ffd98a00"); g.fillStyle = q; g.fillRect(0, 0, W, H); } tree(W * 0.7, f(W * 0.7) + 24 * U, 170 * U, LN); tree(W * 0.535, f(W * 0.535) + 14 * U, 110 * U, LN);
    f = ridge(h * 1.34, 46 * U, 4, 4.1); land(f, "#51785a", "#2f5247", 420 * U); strokes(f, 9000, 15, ["#739569", "#52795a", "#3f6650", "#2f5247"], 460 * U, 0.42);
    path([[W * 0.42, H * 1.05], [W * 0.5, H * 0.88], [W * 0.38, H * 0.76], [W * 0.55, H * 0.68], [W * 0.635, f(W * 0.635) - 60 * U]], 74, 9, "#9c9a8c", "#5d7660"); tree(W * 0.1, f(W * 0.1) + 60 * U, 430 * U, LN); tree(W * 0.93, f(W * 0.93) + 40 * U, 330 * U, LN); blades(900, H * 0.95, 70, ["#234339", "#32584a", "#49705a"]);
    for (let i = 0; i < 34; i++) { const x = rnd(W), y = rnd(h * 1.2, H * 0.95), r = rnd(9, 17) * U; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, "#fff2a8dd"); q.addColorStop(0.25, "#f7dd7a77"); q.addColorStop(1, "#f7dd7a00"); g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } finish("#f0c8a0", 0.05);
  },
  yard() { // an open meadow with a pond: the place she builds herself
    const h = H * 0.4; sky([[0, "#6fb0d2"], [0.6, "#b3d8e0"], [1, "#eef2dc"]], h * 1.05); wisps(4, H * 0.03, H * 0.16); cumulus(W * 0.7, h, 720 * U, 270 * U); cumulus(W * 0.18, h, 460 * U, 170 * U);
    let f = ridge(h * 0.98, 34 * U, 7, 1, 50 * U); land(f, "#9dbccb", "#c9dcd5", 150 * U); f = ridge(h * 1.03, 20 * U, 6, 3); land(f, "#a5c4a2", "#b9cfa3", 120 * U); bushes(f, 0, W, 60, 13, LEAF_FAR);
    f = ridge(h * 1.12, 16 * U, 4, 0.8); land(f, "#b9d187", "#7fae55", H * 0.62); strokes(f, 13000, 14, ["#d2e294", "#b2ce76", "#92b95e", "#79a74f"], H * 0.62, 0.38);
    const px = W * (W > H ? 0.8 : 0.74), py = H * 0.6, pw = Math.min(W * 0.17, 330 * U), ph = pw * 0.3; dab(px, py + 5 * U, pw * 1.1, ph * 1.16, 0, "#8a9a5a", 0.8); dab(px, py, pw, ph, 0, "#7dbccb"); for (let i = 0; i < 170; i++) { const a = rnd(7), d = Math.sqrt(R()) * 0.9; dab(px + Math.cos(a) * pw * d, py + Math.sin(a) * ph * d, rnd(12, 46) * U, rnd(1, 3) * U, 0, pick(["#a9d8dc", "#5fa3b6", "#ffffff", "#8fcad4"]), 0.4); } for (let i = 0; i < 60; i++) { const a = rnd(3.3, 6.1), l = rnd(26, 58) * U, x = px + Math.cos(a) * pw * 1.05, y = py + Math.sin(a) * ph * 1.05; g.strokeStyle = pick(["#5f8a47", "#7fa353", "#4f7f3c"]); g.lineWidth = 2.6 * U; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd(-7, 7) * U, y - l); g.stroke(); }
    path([[W * 0.3, H * 1.05], [W * 0.36, H * 0.88], [W * 0.26, H * 0.74], [W * 0.42, H * 0.62], [W * 0.5, f(W * 0.5) + 6 * U]], 58, 8); flowers(f, 150, H * 0.6, ["#fff7e6", "#f4b6a6", "#f7d774", "#d9c2ec"], 4.5); finish();
  },
  room() {
    g.fillStyle = grad(0, H * 0.7, [[0, "#ead9b8"], [1, "#f3e6cb"]]); g.fillRect(0, 0, W, H); for (let i = 0; i < 1600; i++) dab(rnd(W), rnd(H * 0.7), rnd(20, 90) * U, rnd(5, 16) * U, rnd(-0.2, 0.2), jit("#efe0c2", 8), 0.25);
    g.fillStyle = grad(H * 0.7, H, [[0, "#b98a5e"], [1, "#9c6f49"]]); g.fillRect(0, H * 0.7, W, H); for (let y = H * 0.7, k = 0; y < H; y += (26 + k * 9) * U, k++) { g.fillStyle = "#7d5637"; g.globalAlpha = 0.35; g.fillRect(0, y, W, 2.5 * U); } g.globalAlpha = 1; for (let i = 0; i < 1500; i++) dab(rnd(W), rnd(H * 0.7, H), rnd(20, 80) * U, rnd(1.5, 4) * U, 0, pick(["#c79a6c", "#a87c54", "#d3a87a"]), 0.35);
    const wx = W * 0.3, wy = H * 0.12, ww = W * 0.3, wh = H * 0.42; g.save(); g.beginPath(); g.rect(wx, wy, ww, wh); g.clip(); g.fillStyle = grad(wy, wy + wh, [[0, "#86bfd8"], [1, "#e4efdc"]]); g.fillRect(wx, wy, ww, wh); cumulus(wx + ww * 0.62, wy + wh * 0.72, 330 * U, 170 * U); land((x) => wy + wh * 0.74 + 18 * U * Math.sin(x / 90 / U), "#a9c87c", "#7fa758"); clump(wx + ww * 0.12, wy + wh * 0.7, 70 * U, LEAF); g.restore();
    g.strokeStyle = "#f7efdc"; g.lineWidth = 20 * U; g.strokeRect(wx, wy, ww, wh); g.lineWidth = 9 * U; g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); g.moveTo(wx, wy + wh / 2); g.lineTo(wx + ww, wy + wh / 2); g.stroke(); g.fillStyle = "#d9c39c"; g.fillRect(wx - 30 * U, wy + wh + 8 * U, ww + 60 * U, 20 * U);
    for (const s of [-1, 1]) { const x0 = s < 0 ? wx - 70 * U : wx + ww + 70 * U; g.fillStyle = "#8fb0a0"; g.beginPath(); g.moveTo(x0 - 62 * U, wy - 24 * U); g.lineTo(x0 + 62 * U, wy - 24 * U); g.quadraticCurveTo(x0 + s * 20 * U, wy + wh * 0.6, x0 + s * 52 * U, wy + wh + 60 * U); g.lineTo(x0 - 48 * U, wy + wh + 60 * U); g.fill(); }
    g.fillStyle = "#a77b52"; g.fillRect(W * 0.72, H * 0.3, W * 0.22, 16 * U); g.fillRect(W * 0.72, H * 0.5, W * 0.22, 16 * U); for (let x = W * 0.73, k = 0; x < W * 0.92; k++) { const w = rnd(16, 34) * U, h = rnd(80, 135) * U; g.fillStyle = pick(["#b4634a", "#5e8fa7", "#7f9d5c", "#d8a94a", "#8a6a50"]); g.fillRect(x, H * (k % 2 ? 0.5 : 0.3) - h, w, h); x += w * (k % 2 ? 1.05 : 0.6); }
    dab(W * 0.5, H * 0.86, W * 0.3, H * 0.075, 0, "#c98a72"); dab(W * 0.5, H * 0.86, W * 0.26, H * 0.06, 0, "#e3c9a4"); dab(W * 0.5, H * 0.86, W * 0.2, H * 0.043, 0, "#8fb0a0"); finish("#ffe2a8", 0.13);
  },
  shop() {
    g.fillStyle = grad(0, H * 0.72, [[0, "#dfe6cf"], [1, "#eef0dc"]]); g.fillRect(0, 0, W, H); g.fillStyle = grad(H * 0.72, H, [[0, "#d9cdb4"], [1, "#c2b293"]]); g.fillRect(0, H * 0.72, W, H); for (let i = 0; i < 900; i++) dab(rnd(W), rnd(H * 0.72, H), rnd(20, 80) * U, rnd(2, 5) * U, 0, pick(["#e3d9c2", "#cbbd9f"]), 0.4);
    const F = [["#c9503f", "#e07a5a"], ["#e6bb3f", "#f3d676"], ["#6a9b4f", "#9cc266"], ["#dd8440", "#f0ab6a"], ["#8a68a8", "#b294c8"]];
    for (let r = 0; r < 3; r++) { const y = H * (0.24 + r * 0.17); g.fillStyle = "#a77b52"; g.fillRect(W * 0.04, y, W * 0.92, 18 * U); g.fillStyle = "#8a6240"; g.fillRect(W * 0.04, y + 18 * U, W * 0.92, 7 * U); for (let b = 0; b < 6; b++) { const [c, l] = F[(b + r * 2) % 5], x0 = W * (0.07 + b * 0.152), bw = W * 0.12; for (let k = 0; k < 26; k++) { const x = x0 + rnd(bw), yy = y - 14 * U - rnd(52) * U, q = 21 * U; dab(x, yy, q, q * 0.95, 0, jit(c, 10)); dab(x - q * 0.3, yy - q * 0.35, q * 0.36, q * 0.26, -0.5, l, 0.8); } g.fillStyle = "#c79a6c"; g.fillRect(x0 - 14 * U, y - 26 * U, bw + 28 * U, 28 * U); for (let k = 0; k < 9; k++) dab(x0 + rnd(bw), y - 12 * U, rnd(12, 34) * U, 2 * U, 0, "#a87c54", 0.6); } }
    g.fillStyle = "#b4634a"; for (let x = 0; x < W; x += 120 * U) { g.fillStyle = (x / (120 * U)) % 2 < 1 ? "#c98a72" : "#f3ead6"; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 120 * U, 0); g.lineTo(x + 120 * U, H * 0.07); g.arc(x + 60 * U, H * 0.07, 60 * U, 0, Math.PI); g.fill(); } finish("#fff0c8", 0.1);
  },
  garden() {
    const h = H * 0.3; sky([[0, "#7db8d2"], [1, "#eef2dc"]], h * 1.1); wisps(4, H * 0.03, H * 0.18); cumulus(W * 0.25, h, 560 * U, 170 * U);
    let f = ridge(h, 24 * U, 6, 2); land(f, "#a9c6a2", "#b9cfa3", 140 * U); bushes(f, 0, W, 50, 18, LEAF_FAR);
    f = ridge(h * 1.12, 12 * U, 4, 1); land(f, "#b4cf80", "#86b058", 700 * U); strokes(f, 11000, 15, ["#cfe08d", "#acc970", "#8db65a", "#79a74f"], H, 0.38);
    cottage(W * 0.76, f(W * 0.78) + 40 * U, 230 * U); tree(W * 0.94, f(W * 0.94) + 60 * U, 330 * U); tree(W * 0.05, f(W * 0.05) + 50 * U, 300 * U);
    g.lineCap = "round"; for (let x = W * 0.12; x < W * 0.7; x += 46 * U) { const y = f(x) + 58 * U; g.strokeStyle = "#f3ead6"; g.lineWidth = 9 * U; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd(-2, 2) * U, y - 54 * U); g.stroke(); } for (const d of [18, 40]) { g.strokeStyle = "#eadfc6"; g.lineWidth = 6 * U; g.beginPath(); for (let x = W * 0.1; x < W * 0.71; x += 20 * U) g.lineTo(x, f(x) + 58 * U - d * U); g.stroke(); }
    for (let r = 0; r < 4; r++) { const y = H * (0.5 + r * 0.135), k = 0.86 + r * 0.05; for (let i = 0; i < 1500; i++) { const u = rnd(-1, 1), v = rnd(-1, 1); if (Math.abs(u) ** 6 + v * v > 1) continue; dab(W / 2 + u * W * 0.45 * k, y + v * 24 * U, rnd(8, 24) * U, rnd(3, 7) * U, rnd(-0.1, 0.1), jit(pick(["#7b5a42", "#8d6a4d", "#6a4c39", "#9d7a59"]), 7), 0.8); } }
    blades(500, H * 0.97, 50, ["#4f7f3c", "#6fa04a", "#9cc266"]); finish();
  },
};
window.paint = (name, w, h, s) => { W = w; H = h; U = Math.max(w, h) / 1920 * (h > w ? 0.86 : 1); seed(s); const c = document.createElement("canvas"); c.width = w; c.height = h; g = c.getContext("2d", { willReadFrequently: true }); S[name](); return c.toDataURL("image/png"); };
window.scenes = Object.keys(S);
