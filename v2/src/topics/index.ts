import { carSvg } from "./car";
import { spaceSvg } from "./space";
import { bodySvg } from "./body";
import { houseSvg } from "./house";
import type { TopicId } from "../content";

/** viewBox and drawing of every topic. A new topic = a drawing here + data in tools/topics.py. */
export const DRAWINGS: Record<TopicId, { box: string; svg: string }> = {
  car: { box: "0 118 1000 356", svg: carSvg },
  space: { box: "0 0 1000 520", svg: spaceSvg },
  house: { box: "0 0 1000 520", svg: houseSvg },
  body: { box: "150 -40 700 562", svg: bodySvg },
};

/** One part cut out of the big drawing, as a small picture of its own. */
export function partIcon(t: TopicId, id: string): SVGSVGElement {
  const NS = "http://www.w3.org/2000/svg";
  const make = (inner: string, box: string) => {
    const s = document.createElementNS(NS, "svg");
    s.setAttribute("viewBox", box);
    s.setAttribute("class", "part-icon");
    s.innerHTML = inner;
    return s;
  };
  // measure off screen; invisible helpers (tap areas) do not count
  const all = make(DRAWINGS[t].svg, DRAWINGS[t].box);
  all.style.cssText = "position:absolute;width:1000px;height:600px;left:-3000px;top:0";
  document.body.append(all);
  const parts = [...all.querySelectorAll<SVGGElement>(`[data-part="${id}"]`)].slice(0, id === "wheel" || id === "light" ? 1 : 9);
  parts.forEach((p) => p.querySelectorAll('[fill="transparent"], [stroke="transparent"]').forEach((x) => x.remove()));
  const b = parts.map((p) => p.getBBox());
  const x = Math.min(...b.map((r) => r.x)), y = Math.min(...b.map((r) => r.y));
  const w = Math.max(...b.map((r) => r.x + r.width)) - x, h = Math.max(...b.map((r) => r.y + r.height)) - y;
  const side = Math.max(w, h, 1) * 1.12;
  const html = [...all.querySelectorAll("defs")].map((d) => d.outerHTML).join("") + parts.map((p) => p.outerHTML).join("");
  all.remove();
  return make(html, `${x + w / 2 - side / 2} ${y + h / 2 - side / 2} ${side} ${side}`);
}
