"""stand and walk-1..8 of the big sister -> forest/sister, and the moving test on the lawn. python sisterfinal.py <work dir>/sister <forest dir> <sheet.webp>"""
import json, os, sys
import numpy as np
from PIL import Image
from forestcut import resize
D, F, OUT = sys.argv[1:4]; H = 880; J = f"{F}/beasts.json"; P = json.load(open(J)); os.makedirs(f"{F}/sister", exist_ok=True); N = ["stand"] + [f"walk-{i}" for i in range(1, 9)]; I = {}
for n in N:
    p = np.array(Image.open(f"{D}/{n}.png")); z = H / p.shape[0]; p = resize(p, round(p.shape[1] * z), H); I[n] = Image.fromarray(p)
    for q in (92, 86, 80): I[n].save(f"{F}/sister/{n}.webp", quality=q, method=6, alpha_quality=95); k = os.path.getsize(f"{F}/sister/{n}.webp"); \
        print(n, q, k // 1024, "KB") if k < 60000 or q == 80 else 0
    
ys = np.where((np.array(I["stand"])[..., 3] > 128).sum(1) > 2)[0]; z = H / 1112
P["sister"] = dict(size=list(I["stand"].size), foot=[round(330 * z), round(1050 * z)], ground=round(1050 * z), tall=int(ys.max() - ys.min()), head=[round(318 * z), round(110 * z)], pie=[round(430 * z), round(405 * z)], stride=[round(200 * .86 * z), round(68 * .86 * z)], frames=N, note="walk-1..8 is one even cycle of two steps; stride: how far to the right and towards us she goes in one cycle")
json.dump(P, open(J, "w"), indent=1)
O = P["home"]["home-1"]; bg = Image.new("RGB", (2400, 1300), (206, 224, 220)); g = Image.open(f"{F}/ground-top.webp").convert("RGBA"); bg.paste(g, (-1696, O["top"]), g); h = Image.open(f"{F}/home/home-1-open.webp").convert("RGBA"); bg.paste(h, (352, 0), h); R = []; T = 40; sx, sy = O["step"]
for i in range(T):   # out of the door, along the path, nearer and bigger
    s = i / (T - 1); k = .30 + .17 * s; im = I[f"walk-{i % 8 + 1}"]; im = im.resize((round(im.width * k), round(im.height * k)), 3); f = P["sister"]["foot"]; x, y = 352 + sx - 6 + 150 * s ** 1.1, sy - 8 + (O["ground"] - sy) * s; c = bg.copy(); c.paste(im, (round(x - f[0] * k), round(y - f[1] * k)), im); R.append(c.crop((700, 360, 2100, 1160)).resize((1050, 600), 3))
R[0].save(OUT, save_all=True, append_images=R[1:], duration=[95] * (T - 1) + [900], loop=0, quality=72, method=4); print(OUT, os.path.getsize(OUT) // 1024, "KB")
