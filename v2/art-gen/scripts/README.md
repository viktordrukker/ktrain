# Making a picture again

Needs Python 3.11+, about 15 GB of memory and 16 GB of disk. No graphics card.

```
python -m venv venv && . venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install diffusers transformers accelerate safetensors rembg onnxruntime opencv-python-headless pillow
python primer.py > jobs.json                         # prompts and seeds -> list of jobs
python gen.py jobs.json raw --only fox,owl           # paints into raw/, skips what is there
python finish.py primer raw ../primer                # right size and weight
```

Weights (16 GB) are fetched from Hugging Face at the first start. The same seed gives the same picture on the same kind of processor; elsewhere small details may differ.

| File | What it holds |
|---|---|
| `gen.py` | the painter: job list in, PNG out; can be stopped and started again |
| `heroes_draft.py` | four designs for every hero |
| `moods.py` | the chosen designs and their four moods |
| `worlds.py`, `primer.py`, `words.py` | backgrounds, ideas, words of the reading game |
| `finish.py` | cutting out, sizes, weight, calm middle for backgrounds |
| `sheet.py` | contact sheets |

Valley pieces and things for the experiments: `python extras.py valley|things > jobs.json`, paint with `gen.py jobs.json <raw>`, then `python finish.py word <raw> ../valley` (or `../things`).

Worlds with a painted path (`paths.py`): a sketch of the path is laid over the finished world, only the lower part is painted again from it, and only the surroundings of the path are blended back.

```
python paths.py guide ../worlds guides > paths.json      # sketches and jobs
python gen.py paths.json raw
python paths.py join ../worlds raw ../worlds-path        # finished pictures and points.json
```

Real centres of the stops are in `MOVED`, seeds in `SEED`, boxes where the old picture stays in `KEEP`.

Birds of the forest. The model paints only the resting picture of each bird (`birds.py sit`, `birds.py fix`, `birdsit.py`) and the same bird without its wing; these eight masters are in `../jobs/birds`. Every frame is made from them without the model, about two minutes for all 69:

```
mkdir -p work/raw && cp ../jobs/birds/*.png work/raw/
for b in chick duck goose dove; do python birdfinal.py work ../forest $b & done; wait    # one frame: birdfinal.py work ../forest duck fly-1
python birdshow.py ../forest ../sheets          # birds.json and the moving sheets
```

Poses are numbers in `birdframes.py`: tilt of the body, place of the head, feet, and the angles of the wings. Look at the moving sheet after every change.

Things of the air and of the routes (butterflies, leaves, nest, scarf, clouds). `air.py` writes the jobs for the model, the painted pictures are kept in `../jobs/air`, `airfinal.py` cuts them and writes the points; the big crane is drawn by `bigcrane.py` without the model:

```
mkdir -p work/raw && cp ../jobs/air/*.png work/raw/
python airfinal.py work ../forest               # or some groups: airfinal.py work ../forest scarf clouds
```

The big sister without the pie, sitting down and turning round (painted pictures and her older frames are kept in `../jobs/sister`), and the turns of the birds and the bunny (pictures in `../jobs/birds`, copied to `work/raw` like above):

```
python sisterfree.py ../jobs/sister/sis-free-1.png ../jobs/sister ../forest    # free, free-1..8
python sisterposes.py ../jobs/sister ../jobs/sister ../forest                   # put-3, put-4, down-1, down-2, stool, turn-1..3
python sistershow.py ../forest ../jobs/sister ../sheets                         # points and moving sheets
python turn.py frames work ../forest duck chick bunny goose dove
```

Section H, run in `scripts/`:
```
python hedgehogturn.py ../jobs/hedgehog ../forest ../sheets/hedgehog-turn.webp
python craneturn.py ../forest ../sheets/crane-turn.webp
python album2.py <assets of the branch v2: v2/public/assets> ../forest
```
