/**
 * Parent area. Opening it needs: hold the gear for 2.5 s, then solve a small sum.
 * A 4-year-old will not get through both; a grown-up does it in 5 seconds.
 */
import { el, picture, shuffle } from "./games/common";
import { type Lang, type ThemeId, LANGS, pack, content, voice, img } from "./content";
import { settings, progress, save, resetProgress, findKey } from "./store";
import { applyVolume, clip, forgetClip, say } from "./audio";
import { listRecordings, putRecording, deleteRecording } from "./recordings";

export interface ParentHooks {
  onOpen(): void;
  onClose(changed: boolean): void;
  onExit(): void;
}

const THEME_NAMES: Record<ThemeId, string> = {
  meadow: "Радужная поляна",
  ice: "Ледяное королевство",
  stage: "Звёздная сцена",
  heroes: "Богатырская застава",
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
  top.append(el("h2", "", "Настройки для родителей"));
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

  // theme
  p.append(el("h3", "", "Мир (ребёнок может выбрать и сам на главном экране)"));
  p.append(
    seg<ThemeId>(
      (Object.keys(THEME_NAMES) as ThemeId[]).map((t) => [t, THEME_NAMES[t]]),
      settings.theme,
      (v) => {
        settings.theme = v;
        changed = true;
      },
    ),
  );

  // options
  p.append(el("h3", "", "Звук и буквы"));
  const opts = el("div", "opts");
  opts.append(
    toggle("Голос", settings.voice, (v) => {
      settings.voice = v;
      applyVolume();
    }),
    toggle("Тихая музыка", settings.music, (v) => {
      settings.music = v;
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
  p.append(el("h3", "", "Успехи"));
  const prog = el("div", "progress");
  p.append(prog);
  const renderProgress = () => {
    const L = pack(settings.lang);
    prog.replaceChildren();
    const grid = el("div", "prog-grid");
    for (const id of L.order) {
      const n = progress.finds[findKey(settings.lang, id)] ?? 0;
      const c = el("div", "prog-cell lvl" + Math.min(3, n), id);
      c.title = `найдено: ${n}`;
      grid.append(c);
    }
    prog.append(grid);
    const words = Object.entries(progress.words).filter(([k]) => k.startsWith(settings.lang + ":")).length;
    prog.append(
      el(
        "p",
        "tip",
        `Нажатий всего: ${progress.presses}. Наклеек: ${progress.stickers.length}. Слов собрано: ${words}. ` +
          `Уровни: пары ${progress.levels.memory ?? 0}, счёт ${progress.levels[`count:${settings.lang}`] ?? 0}, «Что это?» ${progress.levels[`vocab:${settings.lang}`] ?? 0}, «Подумай» ${progress.levels[`logic:${settings.lang}`] ?? 0}.`,
      ),
    );
  };
  renderProgress();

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
        "Игра работает без интернета после первой загрузки; на планшете добавьте её на главный экран.",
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
  p.append(el("p", "tip credits", "Картинки: Noto Emoji 3D (Google, Apache 2.0). Голос: нейросетевой синтез Microsoft Edge."));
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
  for (const u of L.units) items.push({ name: voice.letterWord(u), text: u.word ? `${u.label}! ${u.word}!` : `${u.label}!`, emoji: u.emoji });
  for (const v of content.vocab) items.push({ name: voice.vocabName(v), text: `${v[lang]}!`, emoji: v.emoji });
  L.digits.forEach((d, n) => items.push({ name: voice.digit(n), text: `${n} — ${d}` }));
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

