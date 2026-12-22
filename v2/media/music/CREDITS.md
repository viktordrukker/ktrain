# Музыка ktrain v2

Все дорожки созданы моделью ACE-Step 1.5 XL turbo (лицензия MIT; карточка модели разрешает коммерческое использование музыки): https://huggingface.co/ACE-Music/acestep-v15-xl-turbo-diffusers

Описания тем, номера случайных чисел и обработка: `v2/tools/gpu/music_make.py`, `music_master.py`. Имён исполнителей и чужих записей в запросах нет. Измерения вариантов: `measure.json`.

Как проигрывать без щелчка: Web Audio (`decodeAudioData`, `loop = true`). Тег `<audio loop>` делает паузу на стыке.
