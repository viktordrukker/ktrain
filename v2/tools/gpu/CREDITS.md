# Модели, данные и программы

Веса скачиваются сами в `models/` и в git не лежат.

| Для чего | Что | Лицензия | Ссылка |
|---|---|---|---|
| Музыка | ACE-Step 1.5 XL turbo; карточка ACE-Step 1.5 прямо разрешает коммерческое использование музыки | MIT | https://huggingface.co/ACE-Music/acestep-v15-xl-turbo-diffusers, https://huggingface.co/ACE-Music/Ace-Step1.5 |
| Текст для музыки (внутри неё) | Qwen3-Embedding-0.6B | Apache 2.0 | https://huggingface.co/Qwen/Qwen3-Embedding-0.6B |
| Проверка на голос и ударные | AST AudioSet | BSD-3-Clause | https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593 |
| Оживление кадров | Wan 2.2 TI2V 5B | Apache 2.0 | https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers |
| Она же, сжатая до 5 бит | QuantStack GGUF | Apache 2.0 | https://huggingface.co/QuantStack/Wan2.2-TI2V-5B-GGUF |
| Картинки фильмов | FLUX.2 [klein] 4B | Apache 2.0 | https://huggingface.co/black-forest-labs/FLUX.2-klein-4B |
| Береговые линии Земли | Natural Earth 1:50m | общественное достояние | https://www.naturalearthdata.com |
| Библиотеки | PyTorch (BSD), diffusers, transformers (Apache 2.0), librosa (ISC), pyloudnorm, gguf (MIT), Pillow (MIT-CMU), NumPy, SciPy, soundfile (BSD) | открытые | |
| Монтаж | ffmpeg (GPL, только как программа, в игру не входит) | GPL | https://ffmpeg.org |

Не взяты: LTX-2.5 (своя лицензия Lightricks, 22 млрд параметров, для 8 ГБ велика) и ускоренная Wan 2.2 TI2V 5B Turbo (авторы не указали лицензию весов).
Чужих картинок, имён художников и студий в запросах нет; Айя взята из `v2/public/assets/heroes`.
