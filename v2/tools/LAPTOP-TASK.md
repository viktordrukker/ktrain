# Задание для Claude Code на ноутбуке (RTX 4070, 8 ГБ видеопамяти)

Ты работаешь на ноутбуке Виктора. Сделай для игры ktrain v2 живой тёплый голос. Картинки уже готовы, их рисует сам проект.
Игру ведёт сессия на сервере. Она соберёт и выложит результат на ktrain-dev.thedrukkers.com.

## Правила
- Работай только в клоне `viktordrukker/ktrain`, в ветке `v2`. В `main` не пушить: это запустит старый деплой.
- Коммить только `v2/public/assets/voice/` и `v2/tools/voice-local/refs/`. Кандидаты (`voice-local-out/`) в git не класть.
- Пиши Виктору по-русски и коротко.

## 0. Подготовка (один раз)
Windows, PowerShell (на macOS и Linux то же самое своими средствами):
```powershell
winget install -e --id Python.Python.3.11; winget install -e --id Git.Git; winget install -e --id Gyan.FFmpeg.Shared
nvidia-smi        # драйвер NVIDIA должен быть, CUDA 12.x
cd $HOME\ktrain\v2    # или где лежит клон; git pull origin v2
```
Если клона нет: `git clone -b v2 https://github.com/viktordrukker/ktrain.git $HOME\ktrain`. Нужен вход в GitHub: `gh auth login` или Git Credential Manager.

Два отдельных окружения, потому что библиотеки конфликтуют:
```powershell
py -3.11 -m venv .venv-voice; .\.venv-voice\Scripts\pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128; .\.venv-voice\Scripts\pip install voxcpm soundfile huggingface_hub
py -3.11 -m venv .venv-cb;    .\.venv-cb\Scripts\pip install chatterbox-tts soundfile; .\.venv-cb\Scripts\pip install --force-reinstall torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
```
Проверь: `.\.venv-voice\Scripts\python -c "import torch;print(torch.cuda.is_available())"` должно напечатать `True`.

## 1. Голос
Подробности в `tools/voice-local/README.md`.
1. `.\.venv-voice\Scripts\python tools/voice-local/make_voice.py design`. Открой `voice-local-out/design/index.html` и дай Виктору послушать 4 варианта на каждый язык.
   Выбор: `... make_voice.py pick ru <n>`, то же для en и uz. Нужен тёплый, спокойный, живой голос, как у мамы, которая читает книжку. Не «дикторский» и не восторженный.
   Если Виктор захочет свой голос или голос мамы, запиши 10–15 секунд весёлой речи в wav и выполни `pick ru путь.wav`.
2. Сравни два движка на одних и тех же фразах:
   - `.\.venv-voice\Scripts\python tools/voice-local/make_voice.py sample`, результат в `voice-local-out/sample/voxcpm2/index.html`;
   - `.\.venv-cb\Scripts\python tools/voice-local/make_voice.py --engine chatterbox sample`, результат в `voice-local-out/sample/chatterbox/index.html`.
   Пусть Виктор выберет движок для русского и английского. Узбекский только VoxCPM2.
   Можно крутить эмоцию: `--cfg 2.5` для VoxCPM2, `--emotion 1.3` для Chatterbox.
3. Полный прогон выбранным движком, около 1950 фраз (на 4070 примерно 30–60 минут):
   `... make_voice.py [--engine chatterbox] all --lang ru en`, затем `.\.venv-voice\Scripts\python tools/voice-local/make_voice.py all --lang uz`.
4. Коммит и push в `v2`: `git add public/assets/voice tools/voice-local/refs; git commit -m "voice: <движок>"; git push origin v2`.

## 2. Если что-то не так
- Не хватает видеопамяти: закрой другие программы. Для голоса добавь `--steps 8`.
- Chatterbox ругается на версии: переустанови torch 2.6 в `.venv-cb`, как в разделе 0.
- Модель читает вслух подсказку в скобках (бывает в узбекском): добавь `--uz-plain`.
- Ошибка, которую не получается исправить: опиши её Виктору в двух строках и спроси, что делать.
