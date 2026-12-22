/** A two-storey house with its front wall taken away, a digger and a crane. In "assemble" mode the steps appear one by one. */
const INK = "#5a4642";
const bricks = (x: number, y: number, w: number, h: number) => {
  let s = `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#c98a72"/>`;
  for (let r = 0; r * 13 < h; r++) {
    s += `<path d="M${x} ${y + r * 13} H${x + w}" stroke="#ead9c4" stroke-width="2.5"/>`;
    for (let c = r % 2 ? 9 : 18; c < w; c += 18) s += `<path d="M${x + c} ${y + r * 13} v13" stroke="#ead9c4" stroke-width="2.5"/>`;
  }
  return s + `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="${INK}" stroke-width="4"/>`;
};
const win = (x: number, y: number) => `<rect x="${x}" y="${y}" width="66" height="60" rx="3" fill="#bcdbe2" class="glass"/><path d="M${x + 33} ${y} v60 M${x} ${y + 30} h66" stroke="#f7efdc" stroke-width="6"/><rect x="${x}" y="${y}" width="66" height="60" rx="3" fill="none" stroke="#f7efdc" stroke-width="8"/><rect x="${x - 4}" y="${y - 4}" width="74" height="68" rx="4" fill="none" stroke="${INK}" stroke-width="3"/>`;
const tiles = () => {
  let s = "";
  for (let r = 0; r < 6; r++) {
    const y = 72 + r * 17;
    const half = (y - 48) * 1.98;
    for (let x = 500 - half + 6; x < 500 + half - 14; x += 22) s += `<path d="M${x.toFixed(0)} ${y} q11 13 22 0" fill="none" stroke="#8a4a3a" stroke-width="2.5" opacity=".7"/>`;
  }
  return s;
};
const lamp = (x: number, y: number) => `<g class="lamp"><circle cx="${x}" cy="${y + 22}" r="34" fill="#ffe29a" class="shine"/><path d="M${x} ${y} v12" stroke="${INK}" stroke-width="3"/><path d="M${x - 14} ${y + 24} Q${x} ${y + 4} ${x + 14} ${y + 24} Z" fill="#e0a93f" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/></g>`;

export const houseSvg = `
<defs><linearGradient id="soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b08a62"/><stop offset="1" stop-color="#8a6544"/></linearGradient></defs>
<path d="M0 408 H1000 V520 H0 Z" fill="url(#soil)"/><path d="M0 408 H1000 V420 H0 Z" fill="#8fb45e"/>
<g fill="#7a583b" opacity=".45"><ellipse cx="90" cy="470" rx="16" ry="8"/><ellipse cx="180" cy="500" rx="11" ry="6"/><ellipse cx="820" cy="466" rx="15" ry="8"/><ellipse cx="930" cy="496" rx="18" ry="8"/><ellipse cx="760" cy="500" rx="9" ry="5"/></g>
<g data-part="pit"><path d="M282 404 H718 L704 484 H296 Z" fill="#6f4f36" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M300 462 q30 -12 60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t40 0" fill="none" stroke="#5d412c" stroke-width="4"/></g>
<g data-part="base"><path d="M304 408 H696 V440 H668 V470 H332 V440 H304 Z" fill="#c3c0b4" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M344 424 H656 M344 454 H656" stroke="#8d8a7e" stroke-width="4" stroke-dasharray="16 9"/><path d="M362 416 V462 M424 416 V462 M486 416 V462 M548 416 V462 M610 416 V462" stroke="#a65f3e" stroke-width="4"/></g>
<g data-part="wall"><rect x="334" y="170" width="332" height="238" fill="#f3e6cb"/>${bricks(306, 168, 30, 240)}${bricks(664, 168, 30, 240)}</g>
<g data-part="slab"><rect x="306" y="276" width="388" height="20" fill="#cfcbbd" stroke="${INK}" stroke-width="4"/>${[340, 380, 420, 460, 500, 540, 580, 620, 660].map((x) => `<circle cx="${x}" cy="286" r="5" fill="#9b978a"/>`).join("")}</g>
<g data-part="roof"><path d="M252 176 L500 46 L748 176 Z" fill="#b4634a" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>${tiles()}<path d="M604 100 V52 H640 V120" fill="#c98a72" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><g class="smoke"><circle cx="622" cy="36" r="10" fill="#e8ecea"/><circle cx="636" cy="16" r="14" fill="#eef1ee"/></g></g>
<g data-part="window">${win(372, 194)}${win(556, 194)}${win(576, 312)}</g>
<g class="later"><path d="M352 320 h52 v88 h-52 Z" fill="#8a6a50" stroke="${INK}" stroke-width="4"/><circle cx="394" cy="366" r="4" fill="#e0a93f"/></g>
<g class="later" data-part="stairs"><path d="M430 408 v-19 h17 v-19 h17 v-19 h17 v-19 h17 v-19 h17 v-17 h24 v112 Z" fill="#c79a6c" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M424 366 L510 268" stroke="#8a6a50" stroke-width="6" stroke-linecap="round"/></g>
<g class="later" data-part="pipe"><path d="M760 500 H652 V392 M652 392 H628 M652 392 V262 H626" fill="none" stroke="${INK}" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/><path d="M760 500 H652 V392 M652 392 H628 M652 392 V262 H626" fill="none" stroke="#5e9fc0" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path d="M590 392 h40 q0 16 -14 16 h-12 q-14 0 -14 -16 Z M588 262 h40 q-2 14 -14 14 h-12 q-12 0 -14 -14 Z" fill="#fbf7ee" stroke="${INK}" stroke-width="3.5"/></g>
<g class="later" data-part="wire"><path d="M772 150 Q730 176 694 186 M694 186 H336 M520 186 V194 M694 186 V302 H470 V306" fill="none" stroke="transparent" stroke-width="20"/><path d="M786 152 Q730 180 690 186 H510 M690 186 V303 H500" fill="none" stroke="#c98a2c" stroke-width="5" stroke-linejoin="round"/>${lamp(508, 186)}${lamp(500, 300)}<path d="M786 408 V142 M770 156 H802" stroke="#7d5a43" stroke-width="9" stroke-linecap="round"/></g>
<g data-part="digger"><rect x="28" y="378" width="140" height="32" rx="16" fill="#5a5653" stroke="${INK}" stroke-width="4"/><circle cx="48" cy="394" r="8" fill="#a9a396"/><circle cx="98" cy="394" r="8" fill="#a9a396"/><circle cx="148" cy="394" r="8" fill="#a9a396"/><path d="M36 376 V336 Q36 326 48 326 H76 V296 Q76 288 84 288 H122 Q132 288 134 298 L140 340 H160 V376 Z" fill="#e0a93f" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M86 298 H120 L125 330 H86 Z" fill="#bcdbe2" stroke="${INK}" stroke-width="3"/><g class="arm"><path d="M150 340 L196 262 L250 330" fill="none" stroke="${INK}" stroke-width="21" stroke-linejoin="round" stroke-linecap="round"/><path d="M150 340 L196 262 L250 330" fill="none" stroke="#e0a93f" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/><path d="M236 328 L266 330 Q272 366 240 368 Q224 356 236 328 Z" fill="#8a8478" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/></g></g>
<g data-part="crane"><path d="M866 408 V40 M900 408 V40" stroke="#c8624c" stroke-width="8"/><path d="M866 400 L900 364 L866 328 L900 292 L866 256 L900 220 L866 184 L900 148 L866 112 L900 76" fill="none" stroke="#c8624c" stroke-width="5"/><path d="M700 56 H980 M700 40 H980 M700 40 V56" stroke="#c8624c" stroke-width="7"/><path d="M712 56 l16 -16 l16 16 l16 -16 l16 16 l16 -16 l16 16 l16 -16 l16 16" fill="none" stroke="#c8624c" stroke-width="4"/><path d="M883 8 L720 40 M883 8 L974 40 M883 8 V40" stroke="${INK}" stroke-width="3.5"/><rect x="940" y="56" width="42" height="32" fill="#8d8a7e" stroke="${INK}" stroke-width="4"/><rect x="854" y="58" width="34" height="34" rx="4" fill="#e8c06a" stroke="${INK}" stroke-width="4"/><rect x="850" y="402" width="66" height="14" fill="#8d8a7e" stroke="${INK}" stroke-width="3"/><g class="load"><path d="M824 56 V104 M824 104 L800 122 M824 104 L848 122" stroke="${INK}" stroke-width="3.5"/><rect x="792" y="122" width="64" height="13" fill="#cfcbbd" stroke="${INK}" stroke-width="3.5"/></g></g>`;
