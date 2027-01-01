/**
 * What Aya says. A tap on her: if something is asked now, she tells the next step; if not, a short fact about what is around, five seconds at most.
 * The line is heard where it is recorded (public/assets/say/<id>.mp3); until the voice is chosen it is shown in a bubble for the grown-up who reads it aloud.
 */
import { audio } from "../audio";
import said from "./said.json";

export const LINES: Record<string, string> = {
  // the next step
  go: "Идём! Нажми стрелку. Или покажи пальчиком, куда.",
  n1: "Найди цифру один.", n2: "Найди цифру два.", n3: "Найди цифру три.",
  lK: "Найди букву К.", lO: "Найди букву О.", lT: "Найди букву Т.", lA: "Найди букву А.",
  draw: "Нарисуй дорожку через овраг. От огонька до огонька.",
  sp: "А теперь длинная кнопка. Пробел!",
  aD: "Нажми стрелку вниз.", aR: "Нажми стрелку вправо.", aU: "Нажми стрелку вверх.",
  fly: "Нажми на кристалл. Где одна звёздочка?", fly2: "А где две звёздочки?", fly3: "А где три звёздочки?", fly4: "А где четыре звёздочки?", fly5: "А где пять звёздочек?",
  hill: "Нарисуй мостик через камни. По огонькам!",
  // why she cannot go on yet
  w1: "Ой, высоко! Поднимемся по грибам?", w2: "Тут овраг. Нужен мостик!", w3: "Мне страшно без света в лесу. Зажжём кристаллы?",
  w4: "Ручеёк! Спустимся по камушкам?", w5: "Ручеёк широкий. Нужен мостик с горочкой!", w6: "Уже вечер. Давай зажжём фонарики?",
  up: "Проведи вверх, до фонарика.",
  lead: "Отнеси огонёк к последнему фонарику.",
  cat: "Гладить можно только домашних кошечек.",
  // facts
  f1: "Деревья пьют воду корнями.", f2: "Грибы вырастают после дождя.", f3: "Мох мягкий, как подушка.", f4: "Листья ловят солнышко.",
  f5: "Самое старое дерево старше пирамид.", f6: "Бабочка пробует еду лапками.", f7: "Светлячок светит, чтобы найти друга.", f8: "Утка не промокает: перья у неё с жирком.",
  f9: "Заяц слышит даже тихий шорох.", f10: "У зайца задние лапы длиннее передних.", f11: "Кошка мурлычет, когда ей хорошо.", f12: "Усы помогают кошке в темноте.",
  f13: "Цыплёнок пищит ещё в яйце.", f14: "Уточка гребёт лапками, как вёслами.", f15: "Птицы поют на рассвете.", f16: "Туман это маленькое облако на земле.",
  f17: "В лесу дышится легко: деревья чистят воздух.", f18: "Муравей поднимает больше, чем весит сам.", f19: "Улитка носит домик с собой.", f20: "По кольцам на пне видно, сколько дереву лет.",
  f21: "Цветы пахнут, чтобы позвать пчёл.", f22: "Кошка спит больше половины дня.", f23: "Ёжик ночью гуляет, а днём спит.", f24: "Лес вырастает из маленьких семечек.",
};
// every other letter of the keyboard; the recorded name of a letter is a file of its own
"Q W E R T Y U I O P BracketLeft BracketRight A S D F G H J K L Semicolon Quote Z X C V B N M Comma Period".split(" ").forEach((c, i) => {
  LINES[`l${c.length > 1 ? c : `Key${c}`}`] = `Найди букву ${"ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ"[i]}.`;
});
Object.assign(LINES, { wStumps: "Ой, цветы! Пойдём по пенькам, чтобы не помять?", wLilies: "Тут вода. Листья меня удержат!", wLadder: "Высоко! Поднимемся по лесенке?",
  wTree: "Вот это дерево! Полезли по веткам?", wLogs: "Тут вода. Перейдём по брёвнышкам?", wVines: "Тут качели! Перелетим?", wTurtles: "Черепашки нас перевезут!", wRock: "Какая скала! Заберёмся?", wBlooms: "Цветы пружинят! Попрыгаем наверх?" });
const FACTS = Object.keys(LINES).filter((k) => /^f\d/.test(k));
let order: string[] = [];
export const fact = () => {
  if (!order.length) order = FACTS.slice().sort(() => Math.random() - 0.5);
  return order.pop()!;
};

let now: AudioBufferSourceNode | null = null;
const box = document.createElement("div");
box.className = "say";
let timer = 0;
export async function speak(id: string, at?: () => { x: number; y: number }) {
  now?.stop();
  now = null;
  clearTimeout(timer);
  let long = 1.4 + LINES[id].length * 0.062;
  if ((said as string[]).includes(id)) {
    const c = audio();
    const b = await fetch(`./assets/say/${id}.mp3`).then((r) => r.arrayBuffer()).then((x) => c.decodeAudioData(x)).catch(() => null);
    if (b) {
      now = c.createBufferSource();
      now.buffer = b;
      now.connect(c.destination);
      now.start();
      long = b.duration + 0.3;
    }
  }
  if (!box.isConnected) document.body.append(box);
  box.textContent = LINES[id];
  const p = at?.();
  if (p) box.style.left = `${Math.max(20, Math.min(80, (p.x / innerWidth) * 100))}%`, (box.style.top = `${Math.max(10, (p.y / innerHeight) * 100)}%`);
  box.classList.add("on");
  timer = window.setTimeout(() => box.classList.remove("on"), long * 1000);
}
