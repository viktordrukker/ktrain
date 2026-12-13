/**
 * Illustrated art made on the laptop (tools/art-local): host characters with poses and world backgrounds.
 * Optional: without public/assets/art/manifest.json the game keeps its emoji mascot and CSS backgrounds.
 */
import type { Mood } from "./games/common";

export type Host = "mira" | "bip" | "murka";
type Pose = "wave" | "happy" | "think" | "wow" | "cheer" | "point" | "oops";

let chars = new Set<string>();
let bgs = new Set<string>();

export async function loadArt(): Promise<void> {
  try {
    const r = await fetch("./assets/art/manifest.json");
    if (!r.ok) return;
    const m = (await r.json()) as { chars: string[]; bg: string[] };
    chars = new Set(m.chars);
    bgs = new Set(m.bg);
  } catch {
    /* no art yet */
  }
}

export const hasArt = () => chars.size > 0;

const MOOD_POSE: Record<Mood, Pose> = { happy: "happy", think: "think", oops: "oops", dance: "cheer", idle: "wave" };

/** Picture of a host in a mood, or null if that art is missing. */
export function hostPic(host: Host, mood: Mood | Pose): string | null {
  const pose = (MOOD_POSE as Record<string, Pose>)[mood] ?? (mood as Pose);
  for (const p of [pose, "happy", "wave"]) if (chars.has(`${host}-${p}`)) return `./assets/art/char/${host}-${p}.webp`;
  return null;
}

/** Background picture for a world (landscape or portrait), or null. */
export function bgPic(world: string): string | null {
  const o = innerHeight > innerWidth ? "port" : "land";
  for (const k of [`${world}-${o}`, `${world}-land`]) if (bgs.has(k)) return `./assets/art/bg/${k}.webp`;
  return null;
}

/** Who hosts which game. */
export const HOST_OF: Record<string, Host> = {
  free: "mira", find: "mira", words: "mira", digits: "mira",
  count: "murka", vocab: "murka", logic: "murka", memory: "murka",
  robot: "bip", blueprint: "bip",
};
