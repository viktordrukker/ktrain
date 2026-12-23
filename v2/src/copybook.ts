/** What is written in the copybook, level by level. */
import { type Lang, pack } from "./content";
import { STROKES } from "./strokes";

/** What letters are made of, with the slope of real writing. */
const PARTS: Record<string, string[]> = {
  stick: ["M50 10 L50 110"], slope: ["M66 10 L34 110"], under: ["M58 10 L42 82 C37 108 58 116 76 88"], over: ["M26 40 C40 4 68 8 60 40 L44 110"],
  oval: ["M64 22 C30 2 12 98 44 109 C80 116 92 26 64 22"], loop: ["M22 104 C58 92 88 24 62 11 C38 4 32 70 48 110"], wave: ["M4 92 C16 10 38 10 47 60 C55 110 74 110 96 28"],
};
const FIRST: string[][] = [["stick"], ["slope"], ["under"], ["over"], ["oval"], ["loop", "wave"], ["1", "4"], ["7", "2"], ["3", "5"], ["6", "9"], ["8", "0", "10"]];
/** All the levels of a language: the parts and the digits first, then its letters by three. */
export function copybook(lang: Lang): string[][] {
  const L = pack(lang);
  const letters = L.order.map((id) => L.units.find((u) => u.id === id)!.label).filter((x) => pathOf(x).length);
  const out = [...FIRST];
  for (let i = 0; i < letters.length; i += 3) out.push(letters.slice(i, i + 3));
  return out;
}
export const pathOf = (s: string) => PARTS[s] ?? STROKES[s] ?? [];
