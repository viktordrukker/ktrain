"""points.json from the single frames and hop.webp, the test show: 12 pictures a second, the flight along an arc.
python hopshow.py <raw> <out dir>"""
import json, os, sys
from PIL import Image
raw, out = sys.argv[1:3]
NAMES = {f[:2]: 0 for f in sorted(os.listdir(out)) if f.endswith(".webp") and f[:2].isdigit()}
P = {k: json.load(open(f"{raw}/hop-auto-{k}.json")) for k in NAMES}
json.dump(dict(size=[900, 1100], note="all points are shares of width and height; near = leg on the side of the bag; foot = lowest point of the soles, always on one line; air = how high the game lifts the frame, 0..1 of the arc; the red of <frame>-wind.png stays in front of the loose end of the scarf", frames=P), open(f"{out}/points.json", "w"), indent=1)
SHOW = "01 01 01 01 02 01 01 03 03 04 04 05 06 07 07 08 09 10 10 11 01 12 12 12 12 01 01".split(); X = dict(zip(range(len(SHOW)), [0] * 11 + [10, 70, 150, 190, 270, 300] + [310] * 10)); fr = []
for i, k in enumerate(SHOW):
    if k not in P: continue
    b = Image.new("RGBA", (640, 660), (214, 226, 222, 255)); a = Image.open(f"{out}/{k}.webp").convert("RGBA").resize((405, 495), Image.LANCZOS); b.alpha_composite(a, (int(-20 + X[i] * .8), int(150 - P[k]["air"] * 105))); fr.append(b.convert("RGB"))
fr[0].save(f"{out}/hop.webp", save_all=True, append_images=fr[1:], duration=83, loop=0, quality=80); print(len(P), "frames", os.path.getsize(f"{out}/hop.webp") // 1000, "KB")
