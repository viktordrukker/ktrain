/** The planets in their real order (sizes and distances are squeezed to fit). ".run" lets them fly around the Sun. */
interface Pl { id: string; x: number; y: number; r: number; c: string[]; extra?: string }
const P: Pl[] = [
  { id: "mercury", x: 176, y: 300, r: 10, c: ["#cbbfae", "#8f8375"] },
  { id: "venus", x: 232, y: 216, r: 18, c: ["#f1dcae", "#c99a55"], extra: "clouds" },
  { id: "earth", x: 306, y: 306, r: 20, c: ["#8cc3d8", "#3f7ea3"], extra: "land" },
  { id: "mars", x: 388, y: 214, r: 14, c: ["#e08a60", "#a5502f"] },
  { id: "jupiter", x: 504, y: 292, r: 60, c: ["#ecd3b0", "#b98a62"], extra: "bands" },
  { id: "saturn", x: 664, y: 216, r: 44, c: ["#f0dca8", "#c29a5a"], extra: "rings" },
  { id: "uranus", x: 804, y: 312, r: 31, c: ["#c3e3e2", "#6ea6b2"], extra: "side" },
  { id: "neptune", x: 914, y: 212, r: 30, c: ["#8aa9dd", "#3f5da0"] },
];
let seed = 5;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const stars = Array.from({ length: 110 }, () => `<circle cx="${(rnd() * 1000).toFixed(0)}" cy="${(rnd() * 520).toFixed(0)}" r="${(0.6 + rnd() * 1.8).toFixed(1)}" fill="#fff3d0" opacity="${(0.35 + rnd() * 0.6).toFixed(2)}"/>`).join("");
const planet = (p: Pl) => {
  const { x, y, r } = p;
  let deco = "";
  if (p.extra === "land") deco = `<path d="M${x - 14} ${y - 8} q8 -9 15 -3 q3 7 -5 10 q-9 3 -10 -7 Z M${x + 2} ${y + 4} q10 -4 13 3 q-3 9 -10 9 q-7 -4 -3 -12 Z" fill="#8fb45e"/><path d="M${x - 12} ${y - 15} q12 -6 24 0" stroke="#fffdf4" stroke-width="3" fill="none"/>`;
  if (p.extra === "clouds") deco = `<path d="M${x - 16} ${y - 5} q16 -7 32 0 M${x - 17} ${y + 4} q17 7 34 -1" stroke="#fff6df" stroke-width="3.5" fill="none" opacity=".8"/>`;
  if (p.extra === "bands") deco = `<g clip-path="url(#cj)"><path d="M440 262 H570 M440 292 H570 M440 326 H570" stroke="#a9764e" stroke-width="10" opacity=".55"/><path d="M440 276 H570 M440 309 H570" stroke="#fbeed6" stroke-width="8" opacity=".6"/><ellipse cx="528" cy="314" rx="15" ry="9" fill="#b4533f" opacity=".85"/></g>`;
  if (p.extra === "side") deco = `<ellipse cx="${x}" cy="${y}" rx="9" ry="${r + 13}" fill="none" stroke="#e6f3f1" stroke-width="2.5" opacity=".8" transform="rotate(12 ${x} ${y})"/>`;
  const back = p.extra === "rings" ? `<path d="M${x - 82} ${y + 10} A84 20 -12 0 1 ${x + 80} ${y - 22}" fill="none" stroke="#d9bd8a" stroke-width="11"/>` : "";
  const front = p.extra === "rings" ? `<path d="M${x - 82} ${y + 10} A84 20 -12 0 0 ${x + 80} ${y - 22}" fill="none" stroke="#e9d3a2" stroke-width="11"/><path d="M${x - 82} ${y + 10} A84 20 -12 0 0 ${x + 80} ${y - 22}" fill="none" stroke="#a9875a" stroke-width="1.5"/>` : "";
  return `<g class="orb"><g data-part="${p.id}"><circle cx="${x}" cy="${y}" r="${Math.max(30, r + 8)}" fill="transparent"/>${back}<circle cx="${x}" cy="${y}" r="${r}" fill="url(#g-${p.id})"/>${deco}${front}</g>${
    p.id === "earth" ? `<g data-part="moon" class="moon"><circle cx="${x + 40}" cy="${y - 30}" r="19" fill="transparent"/><circle cx="${x + 40}" cy="${y - 30}" r="8" fill="#e9e3d2"/><circle cx="${x + 38}" cy="${y - 32}" r="2" fill="#bdb5a2"/><circle cx="${x + 43}" cy="${y - 27}" r="1.6" fill="#bdb5a2"/></g>` : ""
  }</g>`;
};
export const spaceSvg = `
<defs><radialGradient id="g-sun"><stop offset="0" stop-color="#fff6cf"/><stop offset=".55" stop-color="#f6c95e"/><stop offset="1" stop-color="#e08a3f"/></radialGradient><radialGradient id="glow"><stop offset=".5" stop-color="#f6c95e" stop-opacity=".6"/><stop offset="1" stop-color="#f6c95e" stop-opacity="0"/></radialGradient>
<linearGradient id="night" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b3b63"/><stop offset=".6" stop-color="#1f2a4a"/><stop offset="1" stop-color="#2d2c4d"/></linearGradient><clipPath id="cj"><circle cx="504" cy="292" r="60"/></clipPath>
${P.map((p) => `<radialGradient id="g-${p.id}" cx=".32" cy=".36" r=".85"><stop offset="0" stop-color="${p.c[0]}"/><stop offset="1" stop-color="${p.c[1]}"/></radialGradient>`).join("")}</defs>
<clipPath id="sky"><rect width="1000" height="520" rx="26"/></clipPath>
<g clip-path="url(#sky)"><rect width="1000" height="520" fill="url(#night)"/>${stars}
<g fill="none" stroke="#fff3d0" stroke-opacity=".16" stroke-width="2">${P.map((p) => `<circle cx="-40" cy="260" r="${Math.hypot(p.x + 40, p.y - 260).toFixed(0)}"/>`).join("")}</g>
<g data-part="sun"><circle cx="-40" cy="260" r="215" fill="url(#glow)"/><circle cx="-40" cy="260" r="150" fill="url(#g-sun)"/></g>
${P.map(planet).join("")}</g>`;
