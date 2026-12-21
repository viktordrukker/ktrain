/** Painted pictures (tools/art-paint): the guide of the game and the places of the walk. */
import type { Mood } from "./games/common";

export type FoxMood = "calm" | "happy" | "cheer" | "think" | "oops" | "sad" | "angry" | "scared" | "wow" | "sleep";
const MOOD: Record<Mood, FoxMood> = { happy: "happy", think: "think", oops: "oops", dance: "cheer", idle: "calm" };

export const foxPic = (m: FoxMood) => `./assets/art/fox-${m}.webp`;
export const moodPic = (m: Mood) => foxPic(MOOD[m]);
export const scene = (name: string) => `./assets/art/${name}-${innerHeight > innerWidth ? "port" : "land"}.webp`;
