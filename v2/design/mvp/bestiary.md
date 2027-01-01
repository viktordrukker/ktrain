# Живность: кто, как двигается, кто рисует

Один стиль: тёплая акварель, тонкая тушь, как грибы и черепаха в `v2/art-gen/forest/`. Мягкие мордочки, без зубов. Кадры одного зверя на одном холсте, смотрит вправо, линия земли общая. Имена кадров ниже ждёт игра (`src/demo/life.ts`). Времена и позы: `research/motion.md`.

| Зверь | Папка | Обязательные кадры | Потом | Поток |
|---|---|---|---|---|
| Котёнок | kitten | run-1..6, sit, blink, crouch, leap, fly, land | walk-1..4, scratch-1..2, wash-1..2, meow, pet, joy-1..6, roll-1..3 | А |
| Айя | aya-climb, aya-act | grab, hang, pull, climb, drop, palms | push, pull-rope, carry, turn-crank, knock, sit, wave, listen | А |
| Утёнок | duck | run-1..4 (вразвалку), sit, blink, flap-1..3, fly-1..4, land | swim-1..2, quack, preen, joy-1..4 | Б |
| Цыплёнок | chick | run-1..4, sit, blink, flap-1..3, leap, land | peck, peep, joy-1..4 | Б |
| Гусь | goose | run-1..4, sit, blink, flap-1..3, fly-1..4, honk | swim-1..2, preen, joy-1..4 | Б |
| Голубь | dove | fly-1..6, sit, sing | land | Б |
| Зайчонок | bunny | hop-1..4, sit, blink, crouch, leap, fly, land | listen, wash-1..2, scratch-1..2, joy-1..6 | В |
| Ёжик | hedgehog | run-1..4, sit, blink, happy | carry-1..4 (яблоко на спинке), curl, joy-1..4 | В |
| Белка | squirrel | run-1..4, sit, blink, leap, fly, climb-1..4 | nibble-1..2, joy-1..4 | В |
| Улитка | snail | crawl-1..3, hide | | В |
| Лягушонок | frog | sit, blink, crouch, leap, fly, land | croak, joy-1..4 | В |
| Бабочка | butterfly | fly-1..3 | белые крылья под раскраску: blank-1..3 | В |

Звери появляются в игре с тем набором, который готов: обязательные кадры в первую очередь.
