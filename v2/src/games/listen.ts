/** "Listen to words": hearing sounds before reading them.
 *  blend – the voice says syllables, which picture is it?   first – what starts with the same sound?
 *  clap  – how many times do we clap (syllables)?  English syllables sound wrong one by one, so English has "first" only. */
import { ChoiceGame, type Round } from "./choice";
import { el, picture, shuffle, pick, pickLearning } from "./common";
import { content, pack, voice, type VocabItem } from "../content";
import { progress } from "../store";

const item = (cp: string): VocabItem => content.vocab.find((v) => v.emoji === cp)!;
const seen = (id: string) => progress.seen[id] ?? 0;
const pic = (cp: string) => picture(cp, "pic choice-pic");

export class SoundsGame extends ChoiceGame {
  protected get levelKey() {
    return `sounds:${this.ctx.lang}`;
  }

  protected make(level: number): Round {
    const syl = Object.keys(pack(this.ctx.lang).syllables).length > 0;
    const kind = !syl ? "first" : level < 6 ? "blend" : level < 14 ? pick(["blend", "first"]) : pick(["blend", "first", "first", "clap"]);
    return kind === "blend" ? this.blend(level) : kind === "clap" ? this.clap() : this.first(level);
  }

  private blend(level: number): Round {
    const all = Object.keys(pack(this.ctx.lang).syllables);
    const t = pickLearning(all, (cp) => seen(`sy:${cp}`));
    const list = shuffle([t, ...shuffle(all.filter((x) => x !== t)).slice(0, level < 4 ? 1 : 2)]);
    return { id: `sy:${t}`, prompt: [voice.blend(t)], options: list.map(pic), correct: list.indexOf(t), after: [voice.vocabName(item(t))] };
  }

  private first(level: number): Round {
    const groups = pack(this.ctx.lang).firstSound;
    const g = pickLearning(groups, (x) => seen(`fs:${x[0]}`));
    const [q, a] = shuffle(g);
    const letter = item(q)[this.ctx.lang][0];
    // the other pictures must clearly start with something else
    const others = shuffle(groups.filter((x) => x !== g).map((x) => pick(x)).filter((cp) => item(cp)[this.ctx.lang][0] !== letter)).slice(0, level < 10 ? 1 : 2);
    const list = shuffle([a, ...others]);
    const header = el("div", "paper head-pic");
    header.append(picture(q, "pic"));
    return { id: `fs:${g[0]}`, prompt: [voice.sameSound(q)], header, options: list.map(pic), correct: list.indexOf(a), after: [voice.vocabName(item(q)), voice.vocabName(item(a))] };
  }

  private clap(): Round {
    const S = pack(this.ctx.lang).syllables;
    const t = pickLearning(Object.keys(S), (cp) => seen(`sc:${cp}`));
    const header = el("div", "paper head-pic");
    header.append(picture(t, "pic"));
    const options = [1, 2, 3, 4].map((n) => {
      const g = el("div", "group claps");
      for (let i = 0; i < n; i++) g.append(picture("1f44f", "pic group-pic"));
      return g;
    });
    return { id: `sc:${t}`, prompt: [voice.clap(t)], header, options, correct: S[t].length - 1, after: [voice.syllables(t), voice.digit(S[t].length)] };
  }
}
