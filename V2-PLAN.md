# ktrain v2 — план (2026-12-13)

Игра для дочери пользователя (почти 4 года). RU / EN / UZ. С нуля, старый код не трогаем до переключения прода.

## Состояние окружения
- На хосте нет node/npm/playwright/sudo. Есть образы node:22-alpine, python:3.12-slim.
- Сборка и тесты — в одноразовых контейнерах (`docker run --rm -m 1g`), временные образы удалять по тегу.
- Playwright: python:3.12-slim + pip playwright + chromium (или mcr playwright image) в контейнере в сети caddy_net, ходит на ktrain-dev:3000.
- ktrain-dev контейнера сейчас нет; Caddy уже знает ktrain-dev.thedrukkers.com -> ktrain-dev:3000 (править Caddy не нужно).
- Прод: контейнер ktrain (образ ktrain-local:ktrain-e5baefd) — держать для отката.

## Архитектура
- `v2/` в репо: Vite + TypeScript, без фреймворка, DOM + CSS-анимации + canvas-частицы. Web Audio для эффектов (синтез, без файлов) + mp3/ogg голос.
- Без бэкенда. Прогресс и настройки — localStorage.
- Рантайм: nginx:alpine (или caddy file_server) со статикой, mem_limit 64m. Service worker precache всех ассетов -> офлайн.
- Build-time пайплайн `v2/tools/`: content.json (слова) -> pollinations картинки -> ручной просмотр -> webp в `v2/public/assets/img`; Edge TTS -> `v2/public/assets/voice/{lang}/*.mp3`. Ассеты коммитятся.
- Механизм своей записи: `v2/public/assets/voice/{lang}/custom/<id>.mp3` перекрывает сгенерированное (+ кнопка записи с микрофона в родительском меню -> IndexedDB, опционально).

## Режимы (3, отполированных)
1. «Волшебные клавиши» — любая клавиша: большая буква + картинка + голос («А — арбуз»), шарики/звёзды. Не-буквенные клавиши — смешные звуки/фейерверк.
2. «Найди букву» — персонаж держит букву, голос просит «Найди букву А!»; на экране виртуальная клавиатура с подсветкой нужной клавиши (подсказка усиливается со временем). Неверно — мягкий «бульк», без штрафа. Верно — праздник + слово.
3. «Собери слово» — картинка + слово из 2–4 букв (КОТ, CAT, OT), буквы по очереди с подсветкой.
Прогрессия: буквы вводятся порциями (сначала домашний ряд/частые), звёздочки-наклейки копятся в «альбом», без проигрышей.

## Языки / раскладки
- RU: ЙЦУКЕН, маппинг через event.code (KeyF->А ...), так что работает и при EN-раскладке ОС. Подсказка, если event.key не совпадает с ожидаемой раскладкой — показываем значок флага/картинку раскладки для родителя (без текста для ребёнка).
- EN: QWERTY по event.code.
- UZ: латиница. Oʻ/Gʻ — одна клавиша O/G + апостроф опционален (принимаем просто O/G, показываем Oʻ). Sh/Ch/Ng — две клавиши, считаем «буквосочетание» в режиме слов; в режиме букв — отдельные карточки с подсветкой двух клавиш. Кириллица UZ — опция позже, если просят.
- Ориентируемся на event.code -> игра не зависит от системной раскладки; подсказка о раскладке — информативная.

## Защита
- Fullscreen + Keyboard Lock API (navigator.keyboard.lock()) — в Chrome в fullscreen ловит Esc/Alt+Tab-нет, но Win/Alt/Ctrl-комбо частично. preventDefault на всё, contextmenu off, beforeunload.
- Антидребезг: игнор повторов (event.repeat), >N клавиш одновременно = «ладошка» -> одна общая весёлая реакция.
- Родительский замок: удерживать Ctrl+Shift+P... -> вариант: удержание кнопки-шестерёнки в углу 3 сек + решить пример (сложение) — ребёнок не сможет.
- При выходе из fullscreen — большой экран «нажми, чтобы вернуться» (клик возвращает fullscreen).

## Озвучка
- Проверить: Edge TTS uz-UZ-MadinaNeural / SardorNeural, ru-RU-SvetlanaNeural/DariyaNeural, en-US-AnaNeural (детский). Pollinations audio. Piper uz — нет хорошей модели (проверить).
- Если UZ сомнительно — инструмент записи + список слов для пользователя.

## Деплой
1. ktrain-dev (compose v2/deploy/docker-compose.dev.yml, сеть caddy_net, alias ktrain-dev, mem_limit 64m).
2. Проверка Playwright.
3. Прод: новый контейнер с тем же именем ktrain (serverwatch не править), старый образ ktrain-local:ktrain-e5baefd оставить; вернуть = старый compose.
4. После переключения: удалить строку OpenAI-ключа из settings в ff_ktrain.

## Прогресс
- [x] План, каркас, контент (RU/EN/UZ), картинки Noto 3D, голос Edge TTS
- [x] 8 игр: клавиши, найди букву (вкл. «с какой буквы начинается»), слово, счёт, «что это», «подумай» (вкл. тени), пары, найди цифру; 4 мира; наклейки; тихая музыка
- [x] Защита, родительский замок, полноэкранный режим, офлайн (service worker), планшеты
- [x] e2e в Playwright (локально и на dev), скриншоты просмотрены
- [x] dev: ktrain-dev.thedrukkers.com (контейнер ktrain-dev, образ ktrain-v2:<sha>)
- [ ] prod: ждёт «да» пользователя. План: docker stop ktrain; docker rename ktrain ktrain-old; docker update --restart=no ktrain-old;
      IMAGE=ktrain-v2:<sha> docker compose -p ktrain-v2 -f v2/deploy/docker-compose.prod.yml up -d.
      Откат: docker rm -f ktrain; docker rename ktrain-old ktrain; docker update --restart=unless-stopped ktrain; docker start ktrain.
- [ ] после прода: удалить строку OpenAI-ключа из settings в ff_ktrain
