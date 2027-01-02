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

Things of the forest game (`../forest`, points in `../forest/things.json`): sketches and prompts are in `things.py`, cutting and points in `thingsfinal.py`. Copy `things-pick.json` (the chosen paintings) into the work folder first.

```
python things.py <work> ../forest                              # sketches and jobs, in <work>/things-jobs
python thingsgen.py <work>/things-raw <work>/things-jobs       # paint; what is there already is skipped
python thingsfinal.py <work>/things-raw ../forest swings       # cut one group; the names are after STEP ==
```

- A second state (bud, half open) is drawn as a flat sketch over the finished painting and then painted: `fold()`. Words alone do not change it.
- Pale petals and wood are cut by `flood()`, all else by `cut()`. Look at every picture on green: holes show only there.
