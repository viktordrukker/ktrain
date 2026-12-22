---
name: calm-kids-design
description: Design rules for ktrain v2, a learning game for a four-year-old. Use before changing any screen, activity, picture, sound, voice line or reward in v2/. Kind hand-painted world, no sensory overload, every effect must teach or inform.
---

# Calm design for a small child

Adapted from the `frontend-design` skill (ground the design in the subject, spend boldness in one place, move only with a reason) for one reader: a girl of four who talks well, builds with blocks and looks through books on how cars work. Her father asked for useful skills, not extra sensory load; a kind, hand-painted, anime-countryside feeling; nothing pop.

## Do not underestimate her
Her father has corrected this four times ("she knew what stairs are a year ago"). Calm does not mean babyish. No naming of animals, no "find the frog", no counting to three. The default is reading syllables and words, sums within ten and then twenty, typing words and lines, cutaway pictures of real things with their real names (gearbox, radiator, gullet), stories with a real choice. Never ask where a thing is or what it is called; ask why, what broke, what comes first, and give a hint she can check herself. If a task has nothing to work out, raise the level or drop it. A right answer must move the level fast: she should meet something new within a few minutes. Let her act on things: drive, weigh, build, take apart. Text on the screen is welcome: it is what she is learning to read.

## The one memorable thing
The painted place (`tools/art-paint/paint.js`): meadow, forest, sea, winter, evening, garden. Everything else stays quiet so the place can breathe. During an activity the place is blurred and veiled: attention belongs to the task.

## A game at every step, without points
- A round leaves a thing: the word she read, the sum she solved, the part she found goes to the row on top.
- A stop leaves a find for "My valley", which she builds herself over months.
- The book of discoveries shows the known in colour and the rest as shadows.
- No coins, scores, streaks, ranks or random prizes, nothing that can be lost.
- A mistake tells something: what was chosen, which way to look, how to check it. The checklist per activity is `v2/PEDAGOGY.md`.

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
- Under half a second, only as an answer to her action. No idle loops, no bouncing, no confetti.
- Finished task: up to eight leaves fall. Nothing else.
- Sounds are quiet and wooden, and each has one meaning: heard, not that one, right, finished.
- Banging on the keys gives no show, only "Slowly. With one finger."

## Learning
- A mistake costs nothing and is never shown as a score. After the second miss the answer lights up.
- About four answers in five should be right; `learn.ts` steps back when it gets hard.
- Praise effort and result ("You looked carefully"), not the person ("Super!"), and not every time.
- No stars, coins, streaks, chests or daily pressure. The garden grows by one plant she chose herself.
- The day ends: six stops, then a thing to do away from the screen, then evening.
- One voice line at a time, short, polite, no shouting.

## Check
Take screenshots of every touched screen at 1366x768, 820x1180 and 412x860 and look at them. Run `tests/e2e.py`.
