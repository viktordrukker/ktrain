/** "Feelings": something happened to the little fox. How does he feel, and what helps? */
import { ChoiceGame, type Round } from "./choice";
import { el, picture, shuffle, pickLearning } from "./common";
import { content, voice, type Feeling } from "../content";
import { foxPic } from "../art";
import { progress } from "../store";

const ALL: Feeling[] = ["happy", "sad", "angry", "scared", "wow"];
// feelings that are hard to tell apart from one another come later
const NEAR: Record<Feeling, Feeling[]> = { happy: ["wow"], wow: ["happy", "scared"], sad: ["angry", "scared"], angry: ["sad"], scared: ["sad", "wow"] };

export class FeelingsGame extends ChoiceGame {
  protected get levelKey() {
    return `feelings:${this.ctx.lang}`;
  }

  protected make(level: number): Round {
    const F = content.feelings;
    const i = pickLearning([...F.keys()], (k) => progress.seen[`fe:${k}`] ?? 0, this.lastIdx);
    this.lastIdx = i;
    const t = F[i].feel;
    const rest = shuffle(ALL.filter((f) => f !== t && (level >= 8 || !NEAR[t].includes(f))));
    const list = shuffle([t, ...rest.slice(0, 2)]);
    const header = el("div", "paper head-pic");
    header.append(picture(F[i].pic, "pic"));
    return {
      id: `fe:${i}`,
      prompt: [voice.feeling(i)],
      header,
      options: list.map((f) => {
        const p = el("img", "pic choice-pic fox-pic");
        p.src = foxPic(f);
        p.alt = "";
        return p;
      }),
      correct: list.indexOf(t),
      after: [voice.feelHelp(t)],
      praise: false,
    };
  }
  private lastIdx?: number;
}
