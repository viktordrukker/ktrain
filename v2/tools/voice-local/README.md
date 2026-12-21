# Тёплый голос для ktrain v2: генерация на своём компьютере

Модель: **VoxCPM2** (openbmb, Apache-2.0). Русский и английский она знает сама, для узбекского включается дообучение **Anadil_Uzbek_TTS** (MIT).
Сначала из описания создаётся голос: «тёплая молодая воспитательница говорит с трёхлетней девочкой». Потом этим голосом озвучиваются все фразы. У каждой фразы своя эмоция:
- вопросы звучат мягко и с интересом;
- похвала звучит радостно и гордо;
- «попробуй ещё» звучит нежно и ободряюще.

Можно взять за образец и голос мамы или папы: нужна запись на 10–15 секунд.

## Второй движок для сравнения: Chatterbox
У Chatterbox multilingual (Resemble AI, MIT) есть регулятор силы эмоции. Он клонирует выбранный голос и умеет русский и английский.
Ставится в отдельное окружение, потому что требует torch 2.6 (команды в `tools/LAPTOP-TASK.md`):
`python tools/voice-local/make_voice.py --engine chatterbox sample` → `voice-local-out/sample/chatterbox/index.html`.
Эмоцию можно усилить: `--emotion 1.3`.

## Что нужно
- NVIDIA с 8+ ГБ видеопамяти (лучше всего) или Mac на Apple Silicon с 16+ ГБ памяти. На обычном процессоре тоже работает, но очень медленно: часы.
- Python 3.10–3.12, git, ffmpeg (`brew install ffmpeg`, `winget install ffmpeg` или `sudo apt install ffmpeg`).
- ~10 ГБ на диске: модели скачаются при первом запуске.

## Установка (один раз)
```sh
git clone -b v2 https://github.com/viktordrukker/ktrain.git && cd ktrain/v2      # или git pull в существующем клоне
python -m venv .venv-voice
# Windows: .venv-voice\Scripts\activate      macOS/Linux: source .venv-voice/bin/activate
# NVIDIA: сначала torch с CUDA, например:  pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
pip install voxcpm soundfile huggingface_hub
```

## Шаги
```sh
python tools/voice-local/make_voice.py design      # по 4 варианта голоса на каждый язык → открыть voice-local-out/design/index.html
python tools/voice-local/make_voice.py pick ru 2   # выбрать понравившийся (так же для en и uz)
#   своя запись вместо варианта:  pick ru путь/к/записи.wav   (10–15 с, тихая комната, весёлым голосом)
#   узбекский тем же голосом, что русский:  pick uz voice-local-out/design/ru/2.wav
python tools/voice-local/make_voice.py sample      # ~16 фраз на язык, рядом старый голос → voice-local-out/sample/index.html
python tools/voice-local/make_voice.py all         # все ~1500 фраз прямо в public/assets/voice/  (можно прервать и продолжить)
git add public/assets/voice tools/voice-local/refs && git commit -m "voice: VoxCPM2" && git push
```
После `git push` сервер подхватит голос при следующей сборке dev.

## Если что-то звучит не так
- В узбекском вслух читается подсказка в скобках: добавьте `--uz-plain`.
- Эмоции слабые: `--cfg 2.5`. Звук «грязный»: `--steps 16`.
- Отдельные фразы переделать: `all --only p_ try --redo` (имена есть в `public/assets/voice/<язык>/index.json`).
- Запись родителей из игры («Записать свои слова») всё равно важнее: она хранится в браузере и заменяет любой сгенерированный клип.
