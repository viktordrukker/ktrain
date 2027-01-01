"""A short moving test of the forest: all layers at their own speed. python forestshow.py <art-gen dir> <out.webp> [still.webp] ; the camera goes one way for 8 s"""
import json, os, sys
import numpy as np
from PIL import Image
A, OUT = sys.argv[1:3]; F = f"{A}/forest"; P = json.load(open(f"{F}/points.json")); W, H = 2560, 1600
I = lambda n, d=F: Image.open(f"{d}/{n}.webp").convert("RGBA")
def belt(im): c = Image.new("RGBA", (im.width + W, im.height)); [c.paste(im, (x, 0)) for x in range(0, c.width, im.width)]; return c
B = {n: belt(I(n)) for n in ("sky", "far", "mid", "near", "ground-top")}; T = {}
def thing(n, z=1.): 
    if (n, z) not in T: im = I(n); T[n, z] = im.resize((round(im.width * z), round(im.height * z)), 3)
    return T[n, z]
aya = json.load(open(f"{A}/aya-run/points.json")); run = [Image.open(f"{A}/aya-run/{n}.webp").convert("RGBA") for n in sorted(f[:-5] for f in os.listdir(f"{A}/aya-run") if f[:3] == "up-" and f.endswith(".webp"))]
GY = 1180; FOOT = GY + P["ground-top"]["foot"]; Z = .62
ROAD = [("bush-1", 300, .8), ("mushroom-1", 1500, .8), ("bush-3", 2150, .7), ("mushroom-2-lit", 2650, .8), ("turtle", 3500, .8), ("bush-4", 4100, .8), ("stump", 4700, .75), ("lantern-lit", 5300, .8)]
FRONT = [("front-2", 700), ("front-3", 1500), ("front-1", 3000), ("front-5", 4600)]
def frame(x, k):
    c = Image.new("RGBA", (W, H))
    for n, v in (("sky", .06), ("far", .2), ("mid", .42), ("near", .75)): c.alpha_composite(B[n].crop(((o := int(x * v) % I_W[n]), 0, o + W, H)))
    for n, X, z in ROAD:
        if os.path.exists(f"{F}/{n}.webp"):
            im = thing(n, z); q = P.get(n) or P[n.rsplit("-", 1)[0]]; b = q["base"] if "base" in q else q["root"][1]; l = int(X - x)
            if -im.width < l < W: c.paste(im, (l, int(FOOT - b * z) + 8), im)
    c.alpha_composite(B["ground-top"].crop(((o := int(x) % 2048), 0, o + W, 420)), (0, GY)); a = run[k % len(run)]; a = a.resize((round(a.width * Z), round(a.height * Z)), 3); c.paste(a, (1000, int(FOOT - 1040 * Z) + 6), a)
    for n, X in FRONT:
        im = thing(n, .7); l = int(X - x * 1.5); 
        if -im.width < l < W: c.paste(im, (l, 0 if "top" in P[n]["grows"] else H - im.height + 190), im)
    return c.convert("RGB")
I_W = {n: I(n).width for n in B}
if __name__ == "__main__":
    if len(sys.argv) > 3: frame(1100, 2).resize((1920, 1200), 3).save(sys.argv[3], quality=88, method=6)
    n = 96; fr = [frame(i * 34, i).resize((960, 600), 3) for i in range(n)]; fr[0].save(OUT, save_all=True, append_images=fr[1:], duration=83, loop=0, quality=72, method=4); print(OUT, os.path.getsize(OUT) // 1024, "KB")
