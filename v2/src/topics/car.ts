/** Cutaway of a car seen from the side. Every <g data-part> can be tapped; ".run" on the svg starts the engine. */
const INK = "#5a4642";
const coil = (x: number, y: number, w: number, h: number, n: number) => {
  let d = `M${x - w / 2} ${y}`;
  for (let i = 0; i < n; i++) d += ` L${x + w / 2} ${y + (h / n) * (i + 0.5)} L${x - w / 2} ${y + (h / n) * (i + 1)}`;
  return d;
};
const wheel = (x: number, brake: boolean) => `
  <g data-part="wheel"><circle cx="${x}" cy="400" r="66" fill="#4c4a4d" stroke="${INK}" stroke-width="4"/><circle cx="${x}" cy="400" r="46" fill="#cfcabd"/>
    <g class="spin">${[0, 60, 120].map((a) => `<rect x="${x - 45}" y="394" width="90" height="12" rx="5" fill="#9d9788" transform="rotate(${a} ${x} 400)"/>`).join("")}<circle cx="${x}" cy="400" r="45" fill="none" stroke="#8f897b" stroke-width="5"/></g>
    <circle cx="${x}" cy="400" r="12" fill="#7a7468"/></g>
  ${brake ? `<g data-part="brake"><circle cx="${x}" cy="400" r="31" fill="#e2ded2" stroke="${INK}" stroke-width="3"/><circle cx="${x}" cy="400" r="12" fill="#7a7468"/><path d="M${x + 6} 368 A33 33 0 0 1 ${x + 33} 398 L${x + 17} 398 A17 17 0 0 0 ${x + 5} 384 Z" fill="#b4533f" stroke="${INK}" stroke-width="3"/></g>` : ""}`;

export const carSvg = `
<defs><linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dcdcd4"/><stop offset="1" stop-color="#9aa0a0"/></linearGradient>
<linearGradient id="paint" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fb7c4"/><stop offset="1" stop-color="#5e8fa7"/></linearGradient></defs>
<path d="M20 467 H980" stroke="${INK}" stroke-opacity=".4" stroke-width="5" stroke-linecap="round"/>
<path d="M48 335 Q46 270 110 258 L225 246 Q305 140 415 132 L560 132 Q640 142 706 226 L890 246 Q952 256 958 318 L958 372 Q956 398 922 398 L880 398 A80 80 0 0 0 720 398 L310 398 A80 80 0 0 0 150 398 L78 398 Q48 396 48 366 Z" fill="url(#paint)" fill-opacity=".34" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
<path d="M262 244 Q326 162 412 156 L448 156 L448 244 Z M470 156 L556 156 Q616 164 662 226 L664 244 L470 244 Z" fill="#dcecec" fill-opacity=".85" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
<path d="M330 330 Q318 250 336 226 Q352 214 364 232 L374 302 L440 306 Q452 318 440 332 Z M462 330 Q452 250 470 226 Q486 214 498 232 L506 302 L556 306 Q568 318 556 332 Z" fill="#c79a6c" stroke="${INK}" stroke-width="3.5"/>
<g data-part="spring"><path d="M212 262 H248 M212 334 H248" stroke="#6b665c" stroke-width="8" stroke-linecap="round"/><path d="${coil(230, 266, 40, 64, 5)}" fill="none" stroke="#c98a2c" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/></g>
<g data-part="exhaust"><path d="M640 384 L624 426 L300 426 M196 426 L62 426" fill="none" stroke="#8a8478" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><rect x="318" y="410" width="104" height="32" rx="15" fill="#a9a396" stroke="${INK}" stroke-width="3"/><path d="M62 426 H40" stroke="#6b665c" stroke-width="17" stroke-linecap="round"/><g class="puff"><circle cx="24" cy="418" r="9" fill="#cfd6d6"/><circle cx="8" cy="406" r="13" fill="#dde3e3"/></g></g>
<g data-part="tank"><rect x="318" y="344" width="118" height="48" rx="14" fill="#e3b7a0" stroke="${INK}" stroke-width="4"/><path d="M322 366 q14 -7 28 0 t28 0 t28 0 t26 0 v14 q0 10 -12 10 h-86 q-12 0 -12 -10 Z" fill="#c8624c"/><path d="M330 344 Q296 320 282 262" fill="none" stroke="#a5705c" stroke-width="8" stroke-linecap="round"/></g>
<g data-part="shaft"><path d="M544 372 L238 394" stroke="${INK}" stroke-width="19" stroke-linecap="round"/><path d="M544 372 L238 394" stroke="#b9bcb6" stroke-width="13" stroke-linecap="round"/><path class="turn" d="M544 372 L238 394" stroke="#7f8583" stroke-width="13" stroke-dasharray="7 19"/></g>
${wheel(230, false)}
<g data-part="gearbox"><path d="M548 346 L612 322 L612 398 L548 392 Z" fill="#a8ad9b" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><circle cx="592" cy="352" r="15" fill="#d8d6c4" stroke="${INK}" stroke-width="3" class="spin2"/><circle cx="570" cy="374" r="11" fill="#d8d6c4" stroke="${INK}" stroke-width="3"/><path d="M572 344 L556 286" stroke="${INK}" stroke-width="6" stroke-linecap="round"/><circle cx="555" cy="282" r="9" fill="#5a4642"/></g>
<g data-part="engine"><path d="M618 282 H716 V396 H618 Z" fill="url(#metal)" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M612 264 H722 V284 H612 Z" fill="#b4533f" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
  ${[636, 667, 698].map((x, i) => `<rect x="${x - 12}" y="290" width="24" height="54" fill="#f3efe2" stroke="${INK}" stroke-width="2.5"/><g class="piston p${i}"><path d="M${x} 326 L${x} 370" stroke="#7a7468" stroke-width="6"/><rect x="${x - 11}" y="306" width="22" height="21" rx="3" fill="#8d9391" stroke="${INK}" stroke-width="2.5"/></g>`).join("")}<path d="M622 376 H712" stroke="#6b665c" stroke-width="13" stroke-linecap="round"/></g>
<g data-part="steer"><path d="M596 298 L556 232" stroke="#6b665c" stroke-width="8" stroke-linecap="round"/><path d="M540 254 L574 204" stroke="#3f3a3a" stroke-width="13" stroke-linecap="round"/></g>
<g data-part="battery"><rect x="740" y="262" width="74" height="42" rx="5" fill="#6a9b4f" stroke="${INK}" stroke-width="4"/><path d="M752 262 V252 M802 262 V252" stroke="${INK}" stroke-width="9"/><path d="M749 283 H763 M756 276 V290 M792 283 H806" stroke="#fcfaf2" stroke-width="4"/></g>
${wheel(800, true)}
<g data-part="radiator"><rect x="880" y="272" width="26" height="108" rx="4" fill="#8fc0d0" stroke="${INK}" stroke-width="4"/><path d="M882 288 H904 M882 304 H904 M882 320 H904 M882 336 H904 M882 352 H904 M882 367 H904" stroke="${INK}" stroke-width="2.5"/></g>
<g data-part="light"><path d="M926 276 Q954 284 956 316 L926 318 Z" fill="#f6dda0" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path class="beam" d="M960 286 L1000 268 L1000 344 L960 314 Z" fill="#f6dda0"/></g>`;
