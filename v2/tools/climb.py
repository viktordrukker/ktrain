"""Aya's climbing frames (900x1300) get air at both sides, so that they have the shape of the frames of a jump (9:11) and can go over into them.
art-gen/forest/aya-climb on the art branch -> public/assets/climb/sky/*.webp, places of hands, soles and knot as shares -> src/climb.json"""
import glob, json, os, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, D = f"{R}/public/assets/forest/aya-climb", f"{R}/public/assets/climb/sky"
os.makedirs(D, exist_ok=True)
P = json.load(open(f"{S}/points.json"))
out = {}
for name, p in P.items():
    im = Image.open(f"{S}/{name}.webp").convert("RGBA")
    w, h = im.size
    W = round(h * 900 / 1100); dx = (W - w) // 2
    c = Image.new("RGBA", (W, h)); c.paste(im, (dx, 0))
    a = np.array(c); a[a[..., 3] == 0] = 0
    Image.fromarray(a).save(f"{D}/{name}.webp", quality=90, alpha_quality=95, method=6, exact=True)
    share = lambda q: [round((q[0] + dx) / W, 4), round(q[1] / h, 4)]
    mid = lambda qs: [sum(q[0] for q in qs) / len(qs), sum(q[1] for q in qs) / len(qs)]
    e = {"knot": share(p["knot"]), "body": [share(p["body"])[0], share(p["body"])[1]], "foot": share([p["body"][0], p["lowest"]]), "k": round(1100 / h, 4)}
    if p.get("hands"): e["hands"] = share(mid(p["hands"]))
    out[name] = e
# seen from behind: the body stays in its place on the canvas, the hands and soles go down past it; she has no loose end of the scarf there
B = f"{R}/public/assets/forest/aya"
M = json.load(open(f"{R}/tools/motion/aya.json"))
back = []
for name, p in json.load(open(f"{B}/points.json")).items():
    n = name.replace("hang", "back")
    im = Image.open(f"{B}/{name}.webp").convert("RGBA")
    w, h = im.size
    W = round(h * 900 / 1100); dx = (W - w) // 2
    c = Image.new("RGBA", (W, h)); c.paste(im, (dx, 0))
    a = np.array(c); a[a[..., 3] == 0] = 0
    Image.fromarray(a).save(f"{D}/{n}.webp", quality=90, alpha_quality=95, method=6, exact=True)
    share = lambda q: [round((q[0] + dx) / W, 4), round(q[1] / h, 4)]
    out[n] = {"knot": [-3, -3], "body": share(p["body"]), "foot": share([p["body"][0], 1131]), "k": round(1100 / h, 4), "hands": share([(p["hands"][0][0] + p["hands"][1][0]) / 2, (p["hands"][0][1] + p["hands"][1][1]) / 2])}
    M[n] = [[x + dx, y] for x, y in [*p["hands"], *p["soles"], [450, 250], [450, 470], [370, 470], [530, 470], [450, 700], [390, 760], [510, 760]]]
    back.append(n)
pairs = [f"climb-{i}>climb-{i % 8 + 1}" for i in range(1, 9)] + ["back-1>back-2", "back-2>back-3"] + [f"back-2>climb-{i}" for i in range(1, 9)]
M["pairs"] = [q for q in M["pairs"] if "climb" not in q and "back" not in q] + pairs
json.dump(M, open(f"{R}/tools/motion/aya.json", "w"))
json.dump(out, open(f"{R}/src/climb.json", "w"), indent=1)
print(out)
