"""Cuts the kitten out and lays all frames on one sheet size: python kittenfinal.py <raw> <kitten picture> <forest/kitten dir> name=rawname[:y of the lowest paw[:scale]] ...
The head was the same picture in every sketch, so it is found again in the painting and brought back to its planned place and size: nothing jumps from frame to frame."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
import gpu1figures as G
from forestcut import matte
RAW, BASE, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); G.cut_head(BASE); F = f"{OUT}/points.json"; pts = json.load(open(F)) if os.path.exists(F) else {}
S = .92; OX, OY = 8, 640 - G.GY * .92; W, H = 900, 700      # sketch -> sheet: his feet stand on y = 640
def fit(f, k):
    """scale and shift that bring the painted head onto the planned one"""
    tilt = G.K[k][4]; plan = (np.array(G.K[k][3]) * (1, -1) + (0, G.GY)).astype(float); best = (-1,); g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
    for s in np.arange(.9, 1.5, .03):
        for dt in (-6, -3, 0, 3, 6):
            n = int(345 * s); q = G.HEAD.rotate(-tilt + dt, Image.BICUBIC, center=(190, 205)).resize((n, n), Image.LANCZOS); w = Image.new("RGBA", q.size, G.BACK + (255,)); w.alpha_composite(q); x0, y0, x1, y1 = [int(v * n / 400) for v in (120, 110, 290, 305)]; t = cv2.cvtColor(np.array(w)[..., :3], cv2.COLOR_RGB2GRAY)[y0:y1, x0:x1]
            _, v, _, p = cv2.minMaxLoc(cv2.matchTemplate(cv2.GaussianBlur(g, (0, 0), 2), cv2.GaussianBlur(t, (0, 0), 2), cv2.TM_CCOEFF_NORMED))
            if v > best[0]: best = (v, s, dt, p[0] - x0 + 190 / 400 * n, p[1] - y0 + 205 / 400 * n)
    v, s, dt, cx, cy = best; return v, 1 / s, dt, np.array([cx, cy]), plan
for a in sys.argv[4:]:
    k, raw = a.split("="); raw, want, size = (raw + "::").split(":")[:3]; f = np.array(Image.open(f"{RAW}/{raw}.png").convert("RGB")); p = matte(f).astype(np.float32); v = np.clip((p[..., 2] - np.maximum(p[..., 1], p[..., 0] - 6) - 14) / 14, 0, 1); p[..., 3] *= 1 - cv2.GaussianBlur(cv2.morphologyEx(v, cv2.MORPH_OPEN, np.ones((3, 3))), (0, 0), .8)      # what is left of a violet shadow between his paws
    p[..., :3] *= p[..., 3:] / 255
    if size: ys, xs = np.where(p[..., 3] > 60); s = float(size); v, dt, c, plan = 1, 0, np.array([(xs.min() + xs.max()) / 2, ys.max()]), np.array([(W / 2 - OX) / S, G.GY])      # size measured by hand, he stands in the middle
    elif k in G.K: v, s, dt, c, plan = fit(f, k)
    else: v, s, dt, c, plan = 1, 1, 0, np.zeros(2), np.zeros(2)
    if v < .5: print("!! head not found", k, v); continue
    M = np.array([[S * s, 0, S * (plan[0] - c[0] * s) + OX], [0, S * s, S * (plan[1] - c[1] * s) + OY]]); q = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_AREA if S * s < 1 else cv2.INTER_CUBIC).clip(0, 255)
    q[..., :3] = np.where(q[..., 3:] > 1, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0).clip(0, 255); q = q.round().astype(np.uint8); m = q[..., 3] > 60; ys, xs = np.where(m); low = int(ys.max())
    n, l, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 30).astype(np.uint8)); q[(l != 1 + st[1:, 4].argmax()) & (l > 0)] = 0      # a whisker that lost its root
    if want: q = np.roll(q, int(want) - low, 0); low = int(want); m = q[..., 3] > 60; ys, xs = np.where(m)      # where his lowest paw has to be
    edge = bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()); Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6)
    pts[k] = dict(size=[W, H], ground=640, lowest=low, inAir=low < 630, body=[round(float(xs.mean())), round(float(ys.mean()))]); print(k, f"fit {v:.3f} scale {s:.2f} turn {dt} lowest {low}", "TOUCHES EDGE" if edge else "")
json.dump(pts, open(F, "w"), indent=1, default=int)
