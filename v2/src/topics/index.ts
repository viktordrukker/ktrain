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
