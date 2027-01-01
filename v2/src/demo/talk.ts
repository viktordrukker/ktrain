/**
 * What is told. The voice is that of Aya's elder sister: she tells the story and waits at home with a pie, so Aya is "Aya" here and never "I".
 * A tap on Aya: if something is asked now, the sister tells the next step; if not, a short fact about what is around, five seconds at most.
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
  bell1: "Где один колокольчик?", bell2: "А где два колокольчика?", bell3: "А где три колокольчика?", bells: "Айе страшно без света в лесу. Разбудим колокольчики?",
  lamp1: "Где один фонарик?", lamp2: "А где два фонарика?", lamp3: "А где три фонарика?",
  // friends are found on the way, each in its own place
  seek0: "Кто там пищит? Загляни за кустик!", seek1: "Камыши шуршат. Кто там?", seek2: "Чьи это ушки торчат? Нажми!", found0: "Цыплёнок! Пойдём с нами.", found1: "Уточка! Пойдём с нами.", found2: "Зайка! Пойдём с нами.",
  // why she cannot go on yet
  w1: "Ой, высоко! Поднимемся по грибам?", w2: "Тут овраг. Нужен мостик!", w3: "Айе страшно без света в лесу. Зажжём кристаллы?",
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
Object.assign(LINES, {
  thorns: "Ой, тропинку закрыли колючки. Полезли по лесенке!", up2: "Ещё выше!", beam: "Держи стрелку. Айя пройдёт по бревну над колючками.", tree: "Теперь на дерево!",
  bird: "Журавлик! Он перенесёт Айю через реку.", hang: "Держи кнопку, и Айя крепко держится!", letgo: "Отпускай! Там мягкий гриб.", hopdown: "А теперь на землю!", overit: "Перебрались! И друзья прибежали.",
  lost: "Цыплёнок один на камне! Как к нему доплыть?", wake: "Черепаха спит. Постучи по панцирю: тук-тук.", swim: "Держи стрелку, и черепаха плывёт.", callhim: "Позови цыплёнка! Нажми на него.", swim2: "Плывём дальше!", block: "Бревно загородило путь. Найди букву Л.", saved: "Спасибо, черепаха!",
  stuck: "Котёнок залез высоко и боится слезть!", deep: "Держи дольше, и гриб подбросит до ветки.", kitty: "Нажми на котёнка. Иди в корзинку!", lower: "Крути колёсико, опустим корзинку.", safe: "Вот ты и дома, на земле!",
  drag: "Ёжик просит угощение. Возьми и отнеси!", thanks: "Спасибо! Это к чаю.",
  hold: "Нажми и держи. Отпусти, и Айя взлетит!", hold3: "А теперь держи долго-долго!",
  trace: "Веди за улиткой. Это буква М!", trace2: "М! Как мама.",
  plan: "Сначала выложи стрелки. Куда идти?", sp2: "Готово? Жми длинную кнопку!", plan2: "Ой, тут не так. Поправим?",
  chord: "Тянем вместе! Нажми сразу две буквы и держи.", chord2: "Вот это морковка!",
  echo: "Послушай птичку и повтори.", wheel: "Крути колёсико, корзинка поедет вверх!",
  press: "Нарисуй ветер. Большой звезде нажми сильнее, маленькой тихонько.",
  spin: "Намотай клубок. Кругами, кругами!", spin2: "Лови, котёнок!",
  handL: "Левая ручка! Найди букву.", handR: "А теперь правая ручка!", hands2: "Полоса пройдена! Смотри, тортик.",
  erase: "Красные буквы лишние. Сотри их!", erase2: "А какая буква нужна?",
  paint: "Раскрась крылья! Каждому крылу свой цветок.", paint2: "Ожила! Полетели с нами.",
  maze: "Проведи огонёк по дорожке. Не спеши.", knock: "Мы дома! Открой светящуюся дверь.", home: "Вот и вы! Пирог готов, садитесь пить чай!", wStumps: "Ой, цветы! Пойдём по пенькам, чтобы не помять?", wLilies: "Тут вода. Листья Айю удержат!", wLadder: "Высоко! Поднимемся по лесенке?",
  al0: "Смотри, я нарисовала всю нашу сказку!", al: "Дотронься до рисунка, и он станет цветным.",
  al1: "Вот вы прыгаете по грибам!", al2: "А здесь зажигаете огоньки.", al3: "Журавлик несёт Айю над рекой!", al4: "Айя лезет за котёнком на дерево.", al5: "Ёжик получил яблоко и грушу.", al6: "И вот вы дома. Мы пьём чай!", al9: "Эту сказку мы нарисовали вместе.",
  wTree: "Вот это дерево! Полезли по веткам?", wLogs: "Тут вода. Перейдём по брёвнышкам?", wVines: "Тут качели! Перелетим?", wTurtles: "Черепашки нас перевезут!", wRock: "Какая скала! Заберёмся?", wBlooms: "Цветы пружинят! Попрыгаем наверх?" });
const FACTS = Object.keys(LINES).filter((k) => /^f\d/.test(k));
let order: string[] = [];
export const fact = () => {
  if (!order.length) order = FACTS.slice().sort(() => Math.random() - 0.5);
  return order.pop()!;
};

/**
 * The elder sister is always with the girl: in the corner over the wood, drawing the tale into her album. She looks at the picture, speaks
 * when something is to be done, is glad when it is done, and a tap on her is a question.
 */
type Mood = "calm" | "smile" | "blink" | "cheer" | "hint" | "wave-1" | "wave-2" | "talk-1" | "talk-2" | "talk-3" | "draw-1" | "draw-2" | "draw-3";
const GLAD = new Set(["thanks", "trace2", "chord2", "spin2", "paint2", "overit", "saved", "safe", "home", "hands2", "al0", "al9"]);
const sis = document.createElement("button");
sis.className = "sister";
sis.setAttribute("aria-label", "Сестра подскажет");
const faces = new Map((["calm", "smile", "blink", "cheer", "hint", "wave-1", "wave-2", "talk-1", "talk-2", "talk-3", "draw-1", "draw-2", "draw-3"] as Mood[]).map((m) => {
  const i = new Image();
  i.src = `./assets/forest/sister/face-${m}.webp`;
  i.alt = "";
  i.decoding = "sync";
  void i.decode().catch(() => {});
  i.draggable = false;
  sis.append(i);
  return [m, i] as const;
}));
let mood: Mood = "calm";
let talking = false;
let until = 0;
const face = (m: Mood) => faces.forEach((i, k) => i.classList.toggle("on", k === m));
export const sister = {
  show(ask: () => void) {
    face(mood);
    document.body.append(sis);
    sis.addEventListener("click", (e) => (e.stopPropagation(), ask()));
    // she does not take the finger away from the game
    sis.addEventListener("pointerdown", (e) => e.stopPropagation());
    const blink = () => {
      if (mood === "calm" && !talking) face("blink"), window.setTimeout(() => talking || face(mood), 130);
      window.setTimeout(blink, 2400 + Math.random() * 3200);
    };
    window.setTimeout(blink, 3400);
    // hello: she waves as the tale begins
    [0, 1, 2, 3, 4, 5].forEach((i) => window.setTimeout(() => mood === "calm" && !talking && face(i % 2 ? "wave-2" : "wave-1"), 500 + i * 230));
    window.setTimeout(() => talking || face(mood), 2000);
    // her lips move while she speaks; when it is quiet the pencil goes along the page
    let n = 0;
    window.setInterval(() => {
      n++;
      if (talking) face((["talk-1", "talk-2", "talk-1", "talk-3", mood] as Mood[])[(n * 3 + Math.floor(Math.random() * 2)) % 5]);
      else if (mood === "calm" && n % 70 > 42) face((["draw-1", "draw-2", "draw-3", "draw-2"] as Mood[])[Math.floor(n / 2) % 4]);
      else if (mood === "calm" && n % 70 === 0) face(mood);
    }, 130);
  },
  mood(m: Mood, sec: number) {
    mood = m;
    face(m);
    const mine = (until = performance.now() + sec * 1000);
    window.setTimeout(() => mine === until && ((mood = "calm"), face(mood)), sec * 1000);
  },
  glad: (sec = 2.4) => sister.mood(Math.random() < 0.5 ? "cheer" : "smile", sec),
  /** something to be touched lies under her corner: she leans out of the picture until it is done */
  aside: (on: boolean) => void sis.classList.toggle("aside", on),
  /** she is there herself: the picture in the corner goes */
  away: () => sis.classList.add("away"),
};

let now: AudioBufferSourceNode | null = null;
const box = document.createElement("div");
box.className = "say";
let timer = 0;
export async function speak(id: string) {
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
  box.classList.add("on");
  sis.classList.add("talks");
  sister.mood(GLAD.has(id) ? "smile" : "calm", long);
  talking = true;
  timer = window.setTimeout(() => (box.classList.remove("on"), sis.classList.remove("talks"), (talking = false), GLAD.has(id) || /^f\d/.test(id) ? face(mood) : sister.mood("hint", 1.8)), long * 1000);
}
