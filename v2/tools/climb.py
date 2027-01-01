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
json.dump(out, open(f"{R}/src/climb.json", "w"), indent=1)
print(out)
