/**
 * Parent area. Opening it needs: hold the gear for 2.5 s, then solve a small sum.
 * A 4-year-old will not get through both; a grown-up does it in 5 seconds.
 */
import { el, picture, shuffle } from "./games/common";
import { type Lang, LANGS, pack, voice, img } from "./content";
import { CHAPTERS, chapterNo, KNOWS, goTo, isOpen, learned, met, skill } from "./path";
import { LESSON_COUNT, PER_LESSON, finished, known, met as metNumbers } from "./course";
import { type GameId, type Place, settings, progress, save, resetProgress, findKey } from "./store";
import { STAGES, accuracy, box, minutesOn, moreTime, setStage, stage, timeLeft, today, walk, lessonOf, levelKey } from "./learn";
import { applyVolume, clip, forgetClip, say } from "./audio";
import { pageEl, pages } from "./ink";
import { listRecordings, putRecording, deleteRecording } from "./recordings";

export interface ParentHooks {
  onOpen(): void;
  onClose(changed: boolean): void;
  onExit(): void;
}

const PLACE_NAMES: [Place | "auto", string][] = [["auto", "Мир героя"], ["valley", "Долина"], ["forest", "Лес"], ["sea", "Море"], ["snow", "Зима"]];

const GAME_NAMES: Record<GameId, string> = {
  read: "Читать", type: "Печатать", math: "Считать", car: "Устройство машины", space: "Космос", body: "Тело человека", comic: "Отношения и безопасность", house: "Как строят дом", money: "Деньги", clock: "Время на часах",
  count: "Сколько здесь?", digit: "Цифры: вид и имя", order: "Понимать, что сначала, что потом",
  keys: "Знать клавиатуру", abc: "Буквы и звуки (букварь)", mul: "Умножать", eqn: "Находить неизвестное", phys: "Опыты и физика", sudoku: "Судоку: два правила сразу", tale: "Рассказывать по порядку",
  farm: "Ферма", forest: "Лес", sea: "Море", food: "Откуда еда", africa: "Жаркие страны", film: "Мультфильмы", numword: "Числа словами", pen: "Прописи пером",
  trace: "Писать буквы", robot: "Планировать шаги (робот)", blueprint: "Строить по схеме", logic: "Находить правило", memory: "Найди пару",
};
/** The same skill away from the screen: learning sticks when it is met in real life. */
const AT_HOME: Partial<Record<GameId, string>> = {
  farm: "Спросите за завтраком: «Откуда молоко? А яйцо?» Пусть расскажет вам цепочку сначала.",
  forest: "На прогулке ищите, кто здесь живёт: перо, шишка, норка. Кто спит днём, а кто ночью?",
  sea: "Бросайте в ванну разные вещи: что плавает, а что тонет?",
  food: "Посадите семечко в стакан с землёй и поливайте вместе.",
  africa: "Найдите эти страны на глобусе. Кто из зверей живёт рядом с нами, а кто далеко?",
  film: "Посмотрите вместе и прочитайте подписи вслух. Потом спросите: «Расскажи мне, как это устроено».",
  numword: "Напишите на карточках ОДИН, ДВА, ТРИ и раскладывайте их к тарелкам за столом.",
  pen: "Положите рядом настоящую тетрадь и карандаш: пять минут на бумаге после планшета. Хвалите одну удачную палочку, а не всю строку.",
  read: "Читайте вывески и этикетки: одно слово ребёнок, одно вы. Не подсказывайте сразу, дайте прочитать слог.",
  count: "Накрывайте на стол: «Нас четверо, сколько нужно ложек?» Пусть раздаёт по одной, не считая вслух.",
  digit: "Ищите цифры вокруг: лифт, номер дома, ценник. Рисуйте их пальцем на спине и угадывайте.",
  order: "Готовьте вместе и спрашивайте: «Что сначала? А что будет потом?»",
  keys: "Дайте старую клавиатуру без компьютера: пусть «печатает» письма и называет буквы.",
  abc: "Ищите сегодняшнюю букву на вывесках. Хлопайте слоги: ма-ши-на, три хлопка.",
  mul: "Раскладывайте ложки: у четырёх человек по две. Яйца в лотке: два ряда по пять.",
  eqn: "Спрячьте в кулаке несколько орехов: «Было восемь, видно пять. Сколько в кулаке?»",
  phys: "Качели, мостик из линейки, миска с водой: сначала «как думаешь?», потом проверяем.",
  sudoku: "Рассадите игрушки так, чтобы в ряду не было двух одинаковых.",
  tale: "Вечером попросите рассказать день: что было сначала, что потом, чем закончилось. Слушайте и не поправляйте.",
  type: "Пусть напечатает и отправит сообщение бабушке: своё имя, «привет», «я дома».",
  math: "Делите поровну печенье, считайте сдачу, играйте в магазин с настоящими ценами до двадцати.",
  car: "Откройте вместе капот и найдите аккумулятор, радиатор и бачки. Спросите: «Зачем он нужен?»",
  space: "Вечером найдите Луну и яркую «звезду», которая не мерцает: это планета. Слепите планеты по порядку.",
  body: "Послушайте сердце до и после бега. Посчитайте удары за десять секунд.",
  house: "По дороге мимо стройки спросите: «Что уже построили? Что будет дальше?»",
  money: "Дайте заплатить в магазине и посчитать сдачу. Заведите прозрачную копилку на одну мечту.",
  clock: "Повесьте дома часы со стрелками: «Когда короткая будет на шести, ужинаем».",
  comic: "Обсудите историю: «А ты бы как поступил?» Выучите ваш телефон и что делать, если потерялся.",
  trace: "Пишите пальцем на песке или запотевшем стекле, подписывайте рисунки.",
  robot: "Командуйте друг другом: «два шага вперёд, направо». Кто первым найдёт ошибку в команде?",
  blueprint: "Конструктор по инструкции, потом та же модель по памяти.",
  logic: "Бусы с узором: «Какая дальше?» Пусть придумает правило для вас.",
  memory: "Подпишите вещи дома карточками и раз в день меняйте две местами.",
};

export function makeGear(hooks: ParentHooks): HTMLElement {
  const gear = el("button", "gear");
  gear.setAttribute("aria-label", "Для родителей");
  gear.innerHTML = `<svg viewBox="0 0 24 24"><path d="M19.4 13a7.7 7.7 0 0 0 0-2l2-1.6-2-3.4-2.4 1a7.6 7.6 0 0 0-1.7-1L15 3.5h-4l-.4 2.5a7.6 7.6 0 0 0-1.7 1l-2.4-1-2 3.4L6.6 11a7.7 7.7 0 0 0 0 2l-2 1.6 2 3.4 2.4-1a7.6 7.6 0 0 0 1.7 1l.4 2.5h4l.4-2.5a7.6 7.6 0 0 0 1.7-1l2.4 1 2-3.4zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" transform="translate(-1 0)"/></svg><i class="ring"></i>`;
  let t = 0;
  let start = 0;
  const ring = gear.querySelector(".ring") as HTMLElement;
  const cancel = () => {
    clearTimeout(t);
    gear.classList.remove("holding");
    ring.style.setProperty("--p", "0");
    cancelAnimationFrame(raf);
  };
  let raf = 0;
  const tick = () => {
    const p = Math.min(1, (performance.now() - start) / 2500);
    ring.style.setProperty("--p", String(p));
    if (p < 1) raf = requestAnimationFrame(tick);
  };
  gear.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    start = performance.now();
    gear.classList.add("holding");
    raf = requestAnimationFrame(tick);
    t = window.setTimeout(() => {
      cancel();
      challenge(hooks);
    }, 2500);
  });
  ["pointerup", "pointerleave", "pointercancel"].forEach((ev) => gear.addEventListener(ev, cancel));
  return gear;
}

function overlay(cls: string) {
  const o = el("div", `overlay ${cls}`);
  document.body.append(o);
  return o;
}

function challenge(hooks: ParentHooks) {
  hooks.onOpen();
  const a = 3 + Math.floor(Math.random() * 6);
  const b = 2 + Math.floor(Math.random() * 7);
  const o = overlay("parent-check");
  const box = el("div", "panel small");
  box.append(el("h2", "", "Для взрослых"), el("p", "", `Сколько будет ${a} + ${b}?`));
  const row = el("div", "answers");
  const answers = shuffle([a + b, a + b + 1, a + b - 2, a + b + 3]);
  for (const v of answers) {
    const btn = el("button", "btn big", String(v));
    btn.onclick = () => {
      o.remove();
      if (v === a + b) openPanel(hooks);
      else hooks.onClose(false);
    };
    row.append(btn);
  }
  const cancel = el("button", "btn ghost", "Отмена");
  cancel.onclick = () => {
    o.remove();
    hooks.onClose(false);
  };
  box.append(row, cancel);
  o.append(box);
  setTimeout(() => {
    if (o.isConnected) {
      o.remove();
      hooks.onClose(false);
    }
  }, 20000);
}

function seg<T extends string>(options: [T, string][], value: T, onPick: (v: T) => void) {
  const row = el("div", "seg");
  for (const [v, label] of options) {
    const b = el("button", "seg-btn" + (v === value ? " on" : ""), label);
    b.onclick = () => {
      row.querySelectorAll(".seg-btn").forEach((x) => x.classList.remove("on"));
      b.classList.add("on");
      onPick(v);
    };
    row.append(b);
  }
  return row;
}

function toggle(label: string, value: boolean, on: (v: boolean) => void) {
  const l = el("label", "toggle");
  const i = el("input");
  i.type = "checkbox";
  i.checked = value;
  i.onchange = () => on(i.checked);
  l.append(i, el("span", "", label));
  return l;
}

function openPanel(hooks: ParentHooks) {
  let changed = false;
  const o = overlay("parent");
  const p = el("div", "panel");
  const close = () => {
    o.remove();
    save();
    hooks.onClose(changed);
  };

  const top = el("div", "panel-top");
  top.append(el("h2", "", "Для родителей"));
  const x = el("button", "btn", "▶ Вернуться в игру");
  x.onclick = close;
  top.append(x);
  p.append(top);

  // language
  p.append(el("h3", "", "Язык игры"));
  p.append(
    seg<Lang>(
      LANGS.map((l) => [l, pack(l).name]),
      settings.lang,
      (v) => {
        settings.lang = v;
        changed = true;
        renderProgress();
        renderLevels();
        renderWay();
      },
    ),
  );
  const layoutTip = el("p", "tip");
  const tipFor = () =>
    settings.lang === "ru"
      ? "Буквы распознаются по клавишам, поэтому игра работает при любой раскладке. Для порядка включите русскую: Win+Пробел или Alt+Shift."
      : settings.lang === "uz"
        ? "Узбекская латиница набирается на английской раскладке. Oʻ и Gʻ — просто клавиши O и G (апостроф можно не нажимать). Sh, Ch, Ng — две клавиши подряд."
        : "English uses the QWERTY layout.";
  layoutTip.textContent = tipFor();
  p.append(layoutTip);

  // seasons and activities: what is open
  p.append(el("h3", "", "Сезоны и игры"), el("p", "tip", "Ребёнок видит только открытое. Каждый сезон можно открыть или закрыть целиком, каждую игру отдельно. Нажмите на игру, чтобы открыть или закрыть её."));
  p.append(toggle("Открывать следующий сезон самостоятельно, когда этот усвоен", settings.auto, (v) => {
    settings.auto = v;
    save();
  }));
  const way = el("div", "way");
  p.append(way);
  let shownSeason = chapterNo();
  const renderWay = () => {
    const { lang } = settings;
    const c = progress.course;
    const solid = known();
    const now = metNumbers().filter((n) => !solid.includes(n));
    way.replaceChildren(
      el("p", "way-sum", `Сейчас сезон ${chapterNo() + 1}: «${CHAPTERS[chapterNo()].title}».` + (learned(lang) ? " Он усвоен, можно открывать следующий." : "")),
      el("p", "tip", `Числа: ${finished() ? "все уровни пройдены" : `уровень ${c.lesson + 1} из ${LESSON_COUNT}, задача ${c.at + 1} из ${PER_LESSON}`}. Решено задач: ${c.total}. Помнит на другой день: ${solid.join(", ") || "пока рано судить"}.${now.length ? ` Учит: ${now.join(", ")}.` : ""}`),
    );
    CHAPTERS.forEach((ch, i) => {
      const d = el("details", "way-ch");
      d.open = i === shownSeason;
      d.addEventListener("toggle", () => d.open && (shownSeason = i));
      const open = ch.games.filter(isOpen).length;
      d.append(el("summary", "", `${i + 1}. ${ch.title}${i === chapterNo() ? " · занимаемся" : !ch.games.length ? "" : open === ch.games.length ? " · открыт" : open ? ` · открыто ${open} из ${ch.games.length}` : " · закрыт"}`));
      const row = el("div", "way-games");
      for (const g of ch.games) {
        const b = el("button", "seg-btn" + (isOpen(g) ? " on" : ""), GAME_NAMES[g]);
        b.dataset.g = g;
        b.setAttribute("aria-pressed", String(isOpen(g)));
        b.onclick = () => {
          settings.open[g] = !isOpen(g);
          changed = true;
          save();
          renderWay();
        };
        row.append(b);
      }
      const act = el("div", "way-act");
      const btn = (cls: string, text: string, fn: () => void) => {
        const b = el("button", `btn small ${cls}`, text);
        b.onclick = () => {
          fn();
          changed = true;
          save();
          renderWay();
        };
        act.append(b);
      };
      if (ch.games.length) {
        btn("open-all", "Открыть все игры сезона", () => ch.games.forEach((g) => (settings.open[g] = true)));
        btn("ghost close-all", "Закрыть все", () => ch.games.forEach((g) => (settings.open[g] = false)));
      }
      if (i !== chapterNo()) btn("go", "Заниматься этим сезоном", () => {
        goTo(i);
        ch.games.forEach((g) => delete settings.open[g]);
        shownSeason = i;
      });
      d.append(row, act);
      for (const g of ch.goals) d.append(el("p", met(g, lang) ? "way-ok" : "", `${g.text}: ${Math.min(skill(g.g, lang), g.lv)} из ${g.lv}`));
      way.append(d);
    });
    way.append(el("p", "tip", "«Заниматься этим сезоном» меняет ежедневную прогулку: в ней будут игры этого сезона и повторение прошлых. К школе важны ещё сон, прогулки, рисование и рассказы вслух."));
  };
  renderWay();

  // where to start
  p.append(el("h3", "", "С чего начать"), el("p", "tip", "Дорога идёт по порядку, по одному навыку: сначала счёт до 10, потом цифры, и так далее. Уровень это несколько задач; примерно семь из десяти верно, и открывается следующий, с наградой. Из книги можно взять любую открытую игру, но до своей очереди она не даёт ни уровней, ни наград. Ошибка никак не показывается. Если ребёнок что-то уже умеет, выберите начало сами."));
  const levels = el("div", "levels");
  p.append(levels);
  const renderLevels = () => {
    const lang = settings.lang;
    levels.replaceChildren();
    const add = (name: string, opts: [string, string][], cur: string, pick: (v: string) => void) => {
      const r = el("div", "level-row");
      r.append(el("b", "", name), seg(opts, cur, pick));
      levels.append(r);
    };
    const now = (g: GameId) => String(STAGES[g]!.filter(([m]) => (progress.levels[levelKey(g, lang)] ?? 0) >= m).at(-1)?.[0] ?? 0);
    const N: [string, string][] = [["0", "от 1 до 5"], ["3", "от 5 до 10"], ["6", "от 1 до 10"], ["9", "цифра и предметы"], [String(LESSON_COUNT), "считает уверенно"]];
    add("Счёт до 10", N, N.filter(([m]) => progress.course.lesson >= Number(m)).at(-1)![0], (v) => {
      Object.assign(progress.course, { lesson: Number(v), at: 0, ok: 0 });
      save();
      renderWay();
    });
    for (const [g, name] of [["keys", "Клавиатура"], ["math", "Сложение"], ["read", "Чтение"], ["type", "Набор"], ["mul", "Умножение"], ["eqn", "Уравнения"], ["money", "Деньги"], ["clock", "Часы"]] as [GameId, string][])
      if (isOpen(g)) add(name, STAGES[g]!.map(([m, t]) => [String(m), t]), now(g), (v) => setStage(g, lang, Number(v)));
  };
  renderLevels();
  const nm = el("label", "toggle name-row");
  const ni = el("input");
  ni.type = "text";
  ni.maxLength = 14;
  ni.value = settings.name;
  ni.oninput = () => (settings.name = ni.value.trim());
  nm.append(el("span", "", "Имя ребёнка, чтобы печатать его на клавиатуре"), ni);
  p.append(nm);

  // time
  p.append(el("h3", "", "Время в день"));
  p.append(seg([["10", "10 минут"], ["15", "15"], ["20", "20"], ["30", "30"], ["0", "Без ограничения"]], String(settings.limit), (v) => {
    settings.limit = Number(v);
    renderTime();
  }));
  const timeBox = el("div");
  p.append(timeBox);
  const renderTime = () => {
    const week = Array.from({ length: 7 }, (_, k) => today(new Date(Date.now() - (6 - k) * 86400000)));
    const left = timeLeft();
    timeBox.replaceChildren(
      el("p", "tip", `За 7 дней, по минутам: ${week.map(minutesOn).join(", ")}. ` + (left === Infinity ? "" : left > 0 ? `Сегодня осталось ${Math.ceil(left / 60)} мин. ` : "На сегодня всё, в игре вечер. ") +
        "Прогулка из шести занятий длится 10–15 минут. ВОЗ советует детям 3–4 лет не больше часа экрана в день, и чем меньше, тем лучше."),
    );
    if (left <= 0) {
      const b = el("button", "btn", "Разрешить ещё 10 минут");
      b.onclick = () => {
        moreTime(10);
        renderTime();
      };
      timeBox.append(b);
    }
  };
  renderTime();

  p.append(el("h3", "", "Где гуляем"));
  p.append(seg<Place | "auto">(PLACE_NAMES, settings.place, (v) => {
    settings.place = v;
    changed = true;
  }));

  // options
  p.append(el("h3", "", "Звук и буквы"));
  const voiceRow = el("div", "level-row");
  voiceRow.append(el("b", "", "Голос"), seg([["names", "только названия"], ["all", "все фразы (черновик)"], ["off", "без голоса"]], !settings.voice ? "off" : settings.speech ? "all" : "names", (v) => {
    settings.voice = v !== "off";
    settings.speech = v === "all";
    applyVolume();
    changed = true;
  }));
  p.append(voiceRow, el("p", "tip", "Числа звучат, когда ребёнок отвечает верно. У верного и неверного ответа свой тихий звук; после трёх ошибок подряд приходит подсказка."));
  const opts = el("div", "opts");
  opts.append(
    toggle("Называть цифры и буквы, когда на них наводят", settings.names, (v) => {
      settings.names = v;
    }),
    toggle("Тихая музыка", settings.tune, (v) => {
      settings.tune = v;
    }),
    toggle("Показывать и маленькие буквы (Аа)", settings.lowercase, (v) => {
      settings.lowercase = v;
      changed = true;
    }),
  );
  const vol = el("label", "toggle");
  const r = el("input");
  r.type = "range";
  r.min = "0";
  r.max = "1";
  r.step = "0.05";
  r.value = String(settings.sfx);
  r.oninput = () => {
    settings.sfx = Number(r.value);
    applyVolume();
  };
  vol.append(el("span", "", "Громкость звуков"), r);
  opts.append(vol);
  p.append(opts);

  // progress
  p.append(el("h3", "", "Чему учимся"));
  const prog = el("div", "progress");
  p.append(prog);
  const renderProgress = () => {
    const lang = settings.lang;
    const L = pack(lang);
    const day = walk(lang);
    prog.replaceChildren(el("p", "tip", `Сегодня пройдено занятий: ${day.done} из ${day.steps.length}. Всего прогулок: ${progress.walks}.`));
    const grid = el("div", "prog-grid");
    for (const id of L.order) {
      const b = box(findKey(lang, id));
      const c = el("div", `prog-cell lvl${b >= 3 ? 3 : b > 0 ? 1 : 0}`, id);
      c.title = b >= 3 ? "помнит через неделю и дольше" : b > 0 ? "учит" : "ещё не начали";
      grid.append(c);
    }
    prog.append(grid, el("p", "tip", "Буквы на клавиатуре: зелёные помнит через неделю и дольше, жёлтые учит. Слова, примеры и факты тоже возвращаются через 1, 3, 7, 14 и 30 дней."));
    const table = el("div", "skills");
    for (const g of (Object.keys(AT_HOME) as GameId[]).filter(isOpen)) {
      const page = KNOWS.includes(g);
      const a = accuracy(g, lang);
      const traced = progress.log.filter((x) => x.g === "trace" && x.l === lang).reduce((n, x) => n + x.ok, 0);
      const [cls, txt] = page ? ["none", "книга"] : g === "trace" ? ["none", `обведено: ${traced}`] : a === null ? ["none", "мало данных"] : a >= 0.85 ? ["good", "уверенно"] : a >= 0.6 ? ["mid", "учится"] : ["low", "пока трудно"];
      const row = el("div", "skill");
      const text = el("div");
      const st = stage(g, lang);
      const w = progress.work[levelKey(g, lang)];
      text.append(el("b", "", GAME_NAMES[g] + (st ? `: ${st}` : "") + (st && w?.n ? `, ${w.n} из ${lessonOf(g)} задач шага` : "")), el("span", "", AT_HOME[g]));
      row.append(el("i", cls, txt), text);
      table.append(row);
    }
    prog.append(table, el("p", "tip", "Лучше всего навыки закрепляются вне экрана: под каждым есть, что сделать вместе."));
  };
  renderProgress();

  // her handwriting, the first page and the last ones
  const written = pages();
  if (written.length) {
    p.append(el("h3", "", "Прописи"), el("p", "tip", "Как менялась рука: первые страницы и последние. Хранятся только на этом устройстве."));
    const row = el("div", "ink-pages");
    for (const w of written.length > 8 ? [...written.slice(0, 3), ...written.slice(-5)] : written) {
      const f = el("figure", "ink-page");
      f.append(pageEl(w), el("figcaption", "", new Date(`${w.d}T12:00`).toLocaleDateString("ru", { day: "numeric", month: "short" })));
      row.append(f);
    }
    p.append(row);
  }

  // own voice
  p.append(el("h3", "", "Свой голос"));
  p.append(
    el(
      "p",
      "tip",
      "Можно записать слова своим голосом — они заменят компьютерный голос на этом устройстве. Особенно полезно для узбекского.",
    ),
  );
  const rec = el("button", "btn", "🎙 Записать свои слова…");
  rec.onclick = () => openRecorder(settings.lang);
  p.append(rec);

  // tips + exit
  p.append(el("h3", "", "Советы"));
  p.append(
    el(
      "p",
      "tip",
      "Windows: отключите «Залипание клавиш» (Параметры → Специальные возможности → Клавиатура), иначе пять нажатий Shift открывают системное окно — браузер не может его перехватить. " +
        "В полноэкранном режиме игра перехватывает Esc, Alt+Tab, Win и Ctrl+W. Чтобы выйти без этого меню, удерживайте Esc 2 секунды. " +
        "Игра работает без интернета после первой загрузки; на iPad откройте «Поделиться» → «На экран „Домой“» и запускайте оттуда: тогда нет адресной строки и свайп не уводит из игры.",
    ),
  );
  const danger = el("div", "danger");
  const reset = el("button", "btn ghost", "Сбросить успехи");
  let armed = false;
  reset.onclick = () => {
    if (!armed) {
      armed = true;
      reset.textContent = "Точно сбросить? Нажмите ещё раз";
      return;
    }
    resetProgress();
    renderProgress();
    reset.textContent = "Сброшено";
  };
  const exit = el("button", "btn warn", "Выйти из игры (снять защиту)");
  exit.onclick = () => {
    o.remove();
    save();
    hooks.onExit();
  };
  danger.append(reset, exit);
  p.append(danger);
  p.append(el("p", "tip credits", "Герои, их миры, пейзажи и лисёнок придуманы для этой игры; героев и миры рисовала нейросеть FLUX.2 klein (Apache 2.0). Предметы: Noto Emoji (Google, Apache 2.0), перерисованные под гуашь. Шрифт: Andika (SIL, OFL), сделан для тех, кто учится читать. Музыка: ACE-Step 1.5 (MIT). Голос «Сказка»: Qwen3-TTS; узбекский и отдельные фразы пока Microsoft Edge."), el("p", "tip credits", `Версия от ${new Date(`${__BUILT__}:00Z`).toLocaleString("ru", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" })}. Новая версия открывается сама при следующем входе.`));
  o.append(p);
}

// ------------------------------------------------------------------ recorder

interface RecItem {
  name: string;
  text: string;
  emoji?: string | null;
}

function recItems(lang: Lang): RecItem[] {
  const L = pack(lang);
  const items: RecItem[] = [];
  for (const [i, t] of Object.entries({ hello: String(L.phrases.hello), try: String(L.phrases.tryAgain) })) items.push({ name: i, text: t });
  for (const w of L.read) items.push({ name: voice.word(w.w), text: w.w.toLowerCase(), emoji: w.emoji });
  for (const u of L.units) items.push({ name: voice.letterWord(u), text: u.word ? `${u.label}! ${u.word}!` : `${u.label}!`, emoji: u.emoji });
  L.phrases.praise.forEach((t, i) => items.push({ name: voice.praise(i), text: t }));
  return items;
}

async function openRecorder(lang: Lang) {
  const o = overlay("recorder");
  const p = el("div", "panel");
  const top = el("div", "panel-top");
  top.append(el("h2", "", `Свой голос — ${pack(lang).name}`));
  const back = el("button", "btn", "Готово");
  back.onclick = () => o.remove();
  top.append(back);
  p.append(top);
  p.append(el("p", "tip", "Нажмите ● и скажите фразу, затем ■. Запись хранится только в этом браузере. Если удалить — вернётся компьютерный голос."));
  const list = el("div", "rec-list");
  p.append(list);
  o.append(p);
  const have = await listRecordings();
  let active: MediaRecorder | null = null;

  for (const it of recItems(lang)) {
    const row = el("div", "rec-row");
    if (it.emoji) {
      const i = el("img", "rec-pic");
      i.src = img(it.emoji);
      row.append(i);
    } else row.append(el("span", "rec-pic"));
    row.append(el("span", "rec-text", it.text));
    const play = el("button", "btn small", "▶");
    play.onclick = () => say(lang, [it.name]);
    const recBtn = el("button", "btn small rec", "●");
    const del = el("button", "btn small ghost", "✕");
    const mark = () => row.classList.toggle("own", have.has(`${lang}/${it.name}`));
    mark();
    del.onclick = async () => {
      await deleteRecording(lang, it.name);
      forgetClip(lang, it.name);
      mark();
    };
    recBtn.onclick = async () => {
      if (active) {
        active.stop();
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
        const mr = new MediaRecorder(stream);
        const chunks: Blob[] = [];
        mr.ondataavailable = (e) => chunks.push(e.data);
        mr.onstop = async () => {
          stream.getTracks().forEach((t) => t.stop());
          active = null;
          recBtn.textContent = "●";
          row.classList.remove("recording");
          await putRecording(lang, it.name, new Blob(chunks, { type: mr.mimeType }));
          forgetClip(lang, it.name);
          mark();
          await clip(lang, it.name);
          say(lang, [it.name]);
        };
        active = mr;
        mr.start();
        recBtn.textContent = "■";
        row.classList.add("recording");
        setTimeout(() => mr.state === "recording" && mr.stop(), 6000);
      } catch {
        alert("Нет доступа к микрофону. Разрешите микрофон для этого сайта в настройках браузера.");
      }
    };
    row.append(play, recBtn, del);
    list.append(row);
  }
}

