"""All animals beside the girl and a mushroom, to agree on their sizes. python lineup.py <forest dir> <girl's picture> <out.webp>
The sizes are written to beasts.json as "beside": how much to shrink a frame when the girl is 285 px tall."""
import json, sys
import numpy as np
from PIL import Image
F, A, O = sys.argv[1:4]; J = f"{F}/beasts.json"; P = json.load(open(J)); SIZE = dict(bunny=.42, squirrel=.34, hedgehog=.27, frog=.24, snail=.17, butterfly=.15)
P["beside"] = dict(SIZE, note="how much to shrink a frame when the girl is 285 px tall, sheet animals-sizes.webp"); json.dump(P, open(J, "w"), indent=1)
W, H, G = 1700, 520, 440; c = Image.new("RGB", (W, H), (226, 233, 222)); c.paste((170, 186, 136), (0, G, W, H))
def put(f, x, k, ground): im = f if isinstance(f, Image.Image) else Image.open(f).convert("RGBA"); im = im.resize((round(im.width * k), round(im.height * k)), 3); c.paste(im, (x, round(G - ground * k)), im); return x + im.width
m = json.load(open(f"{F}/points.json"))["mushroom-2"]; g = Image.open(A).convert("RGBA"); b = g.getbbox(); k = 285 / (b[3] - b[1])
put(g.crop(b), 40, k, b[3] - b[1]); put(f"{F}/mushroom-2.webp", 215, .42, m["base"])
x = 545
for a, n in (("bunny", "sit"), ("squirrel", "nibble-1"), ("hedgehog", "carry-1"), ("frog", "sit"), ("snail", "crawl-1")): x = put(f"{F}/{a}/{n}.webp", x, SIZE[a], P[a]["ground"]) - 5
put(f"{F}/butterfly/fly-1.webp", 1540, SIZE["butterfly"], 1100); c.save(O, quality=88)
