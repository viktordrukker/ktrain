"""The test show of the run: the leg that carries her stands on its step.  python runshow.py <out dir> up|down"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
out, n = sys.argv[1:3]; P = json.load(open(f"{out}/points.json"))["frames"]; W, H = 900, 1100; UP = -1 if n == "up" else 1; SX, SY = (300, 105) if n == "up" else (205, 100)
mid = lambda k, l: (np.array(P[k][l]["heel"]) + P[k][l]["toe"]) / 2 * (W, H); step = lambda i: np.array([330 + SX * i, (900 if UP < 0 else 560) + UP * SY * i], float); pos = []
for c in range(2):
    for i in range(8):
        k = f"{n}-{i + 1:02d}"; s = c * 2 + i // 4
        if P[k]["on"]: pos.append((k, step(s) - mid(k, P[k]["on"])))
        else: pos.append((k, None))
for j, (k, p) in enumerate(pos):
    if p is None:
        a = pos[j - 1][1]; b = pos[j + 1][1] if j + 1 < len(pos) else a + (SX * .5, UP * SY * .7); q = (a + b) / 2 + (0, -14); pos[j] = (k, q)
Z = .42; fr = []; size = (int((330 + SX * 5) * Z), int((1500 if UP < 0 else 1650) * Z)); off = np.array([0, 330 if UP < 0 else 480])
for k, p in pos:
    b = Image.new("RGBA", size, (214, 226, 222, 255)); d = ImageDraw.Draw(b)
    for i in range(-1, 6): x, y = (step(i) + off) * Z; d.rectangle((x - SX * Z * .5, y, x + SX * Z * .5, size[1]), fill=(206, 186, 156), outline=(120, 96, 74))
    a = Image.open(f"{out}/{k}.webp").convert("RGBA").resize((int(W * Z), int(H * Z)), Image.LANCZOS); q = ((p + off) * Z).round().astype(int); t = Image.new("RGBA", size); t.paste(a, tuple(int(v) for v in q)); b.alpha_composite(t); fr.append(b.convert("RGB"))
fr[0].save(f"{out}/run-{n}.webp", save_all=True, append_images=fr[1:], duration=95, loop=0, quality=80); print(len(fr), size)
