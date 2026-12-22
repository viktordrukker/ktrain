/** The text of a voice clip, for playing without the voice: the phrase is shown instead of being said. */
import { type Lang, type TopicId, pack } from "./content";

export function captionFor(lang: Lang, clip: string): string {
  const L = pack(lang);
  const [k, a, b] = clip.split("_");
  const T = (L.topics as Record<string, (typeof L.topics)[TopicId]>)[a];
  switch (k) {
    case "g":
      return (L.game as Record<string, string>)[clip.slice(2)] ?? "";
    case "ms":
      return L.missions[Number(a)] ?? "";
    case "ca":
      return T?.parts[b] ? `${T.parts[b].name}. ${T.parts[b].does}` : "";
    case "wh":
      return T?.why[Number(b)]?.hint ?? "";
    case "cn":
      return T?.early[b] ?? "";
    default:
      return "";
  }
}
/** Longer texts that are already written on the screen: they still need time to be read. */
export const isRead = (clip: string) => /^(wb|ce|cm|cr)_|^g_phys\w+B$/.test(clip);
