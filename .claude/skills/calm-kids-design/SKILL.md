---
name: calm-kids-design
description: Design rules for ktrain v2, a learning game for a four-year-old. Use before changing any screen, activity, picture, sound, voice line or reward in v2/. Kind hand-painted world, no sensory overload, every effect must teach or inform.
---

# Calm design for a small child

Adapted from the `frontend-design` skill (ground the design in the subject, spend boldness in one place, move only with a reason) for children of about four, all over the world, in three languages. Useful skills, not extra sensory load; a kind, hand-painted, anime-countryside feeling; nothing pop.

## Two kinds of activity
A child who is hurried ahead forgets what she knew the day before. Design for every child, not to please a parent.
- **Skill** (numbers, letters, keys, reading, sums): small even steps, many tasks of one kind, one new thing at a time, every fourth task from what is already passed, known only when right on another day. No jumps, and no two tasks alike in a row: every next one is a little harder in one way. Right and wrong each have a soft sound of their own; nothing is taken away, shaken or painted red. After three misses, or a long pause, a helper comes in from the right and shows where to look.
- **Strict order.** Progress, heroes and outfits come only from the skill whose turn it is. Any other open activity may be played for pleasure.
- **Knowledge** is an encyclopedia to touch: no questions to answer, nothing to get wrong. Touch, it comes nearer, says its name, one true fact, a "why" with its answer; chains of pictures for those who cannot read.
- Silence on hover by default: names on pointing (`data-say`) are a switch for parents.
- **One story.** Every activity is a piece of `v2/STORY.md`. Events happen in the painted world: no lines, frames, diagrams or cards floating over it.
- Calm does not mean babyish: real things, real names, real reasons.
- Parents decide which seasons and activities are open.

## The one memorable thing
The painted place (`tools/art-paint/paint.js`): meadow, forest, sea, winter, evening, garden. Everything else stays quiet so the place can breathe. During an activity the place is blurred and veiled: attention belongs to the task.

## A game at every step, without points
- A round leaves a thing: the word she read, the sum she solved, the part she found goes to the row on top.
- A stop leaves a find for "My valley", which she builds herself over months.
- The book of discoveries shows the known in colour and the rest as shadows.
- No coins, scores, streaks, ranks or random prizes, nothing that can be lost.
- The checklist per activity is `v2/PEDAGOGY.md`.

## Before adding anything, answer
1. What does she learn from it? No answer: leave it out.
2. Does it move, flash or sound without her doing something? Then remove that.
3. Is there exactly one obvious next step on the screen?
4. Can she do it alone, with a finger, a mouse or the keyboard? Does the voice say what to do, without giving away what she is supposed to read?
5. Does it have a natural end?

## Look
- Paper `#fcfaf2`, ink `#3f4a4c`, brown pencil line `rgba(84,62,58,.34)`. Hand-cut corners (`--rough`).
- Honey `#e0a93f` means "here, now" and nothing else. Leaf green `#5f8f4e` means "done".
- Vowels `#b4533f`, consonants `#3b6b88`, as in Russian primers. Do not use these two for decoration.
- Other colours come from pigments (see `COLORS` in `tools/content_src.py`), never pure RGB.
- Font Andika: drawn for people learning to read. Weights 400 and 700, sentence case.
- Pictures go through `tools/art-paint/repaint.py`. Never put a glossy emoji on the screen.
- Original characters only. A mood borrowed from a film-maker is fine; their characters, scenes and logos are not.

## Motion and sound
- The interface moves under half a second and only as an answer to her action. No confetti.
- The painted world is alive like a drawn film, down to the foot that dents the cloud: heroes breathe and blink, cloth lags behind, one wind passes through the whole picture. All numbers come from `v2/WORLD-PHYSICS.md` (`tools/world_physics.py`, `src/wind.ts`), none by eye. It stays quieter while she reads or counts.
- Never stretch a painted figure to move its cloth: it tears. A loose part is a layer that turns round its knot (`tools/art/scarf.py`).
- Look at every movement slowed down ten times, frame by frame, before it ships.
- Finished task: up to eight leaves fall. Nothing else.
- Sounds are quiet and wooden, and each has one meaning: heard, right, not that one, landed, finished.
- Banging on the keys gives no show, only "Slowly. With one finger."

## Learning
- A mistake is heard softly and never blamed. If the child waits long, help comes by itself.
- Praise effort and result ("You looked carefully"), not the person ("Super!"), and not every time.
- No stars, coins, streaks, chests or daily pressure. New levels, pieces of the story and outfits open by learning, never by chance.
- The day ends: six stops, then a thing to do away from the screen, then evening.
- One voice line at a time, short, polite, no shouting.

## Check
Take screenshots of every touched screen at 1366x768, 820x1180 and 412x860 and look at them. Run `tests/e2e.py`.
