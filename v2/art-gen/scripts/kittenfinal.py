"""Cuts the kitten out and lays all frames on one sheet size: python kittenfinal.py <raw> <kitten picture> <forest/kitten dir> name=rawname ...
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
    for s in np.arange(.84, 1.17, .02):
        for dt in (-6, -3, 0, 3, 6):
            n = int(345 * s); q = np.array(G.HEAD.rotate(-tilt + dt, Image.BICUBIC, center=(190, 205)).resize((n, n), Image.LANCZOS)); m = (q[..., 3] > 200).astype(np.uint8); ys, xs = np.where(m); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max(); t = cv2.cvtColor(q[..., :3], cv2.COLOR_RGB2GRAY)[y0:y1, x0:x1]; r = cv2.matchTemplate(g, t, cv2.TM_CCORR_NORMED, mask=m[y0:y1, x0:x1]); r2 = cv2.matchTemplate(g.astype(np.float32), t.astype(np.float32), cv2.TM_CCOEFF_NORMED); _, v, _, p = cv2.minMaxLoc(r2)
            if v > best[0]: best = (v, s, dt, p[0] - x0 + 190 * 345 / 400 * s, p[1] - y0 + 205 * 345 / 400 * s)
    v, s, dt, cx, cy = best; return v, 1 / s, dt, np.array([cx, cy]), plan
for a in sys.argv[4:]:
    k, raw = a.split("="); f = np.array(Image.open(f"{RAW}/{raw}.png").convert("RGB")); p = matte(f).astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    if k in G.K: v, s, dt, c, plan = fit(f, k)
    else: v, s, dt, c, plan = 1, 1, 0, np.zeros(2), np.zeros(2)
    if v < .5: print("!! head not found", k, v); continue
    M = np.array([[S * s, 0, S * (plan[0] - c[0] * s) + OX], [0, S * s, S * (plan[1] - c[1] * s) + OY]]); q = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_AREA if S * s < 1 else cv2.INTER_CUBIC).clip(0, 255)
    q[..., :3] = np.where(q[..., 3:] > 1, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0).clip(0, 255); q = q.round().astype(np.uint8); m = q[..., 3] > 60; ys, xs = np.where(m); low = int(ys.max())
    edge = bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()); Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6)
    pts[k] = dict(size=[W, H], ground=640, lowest=low, body=[round(float(xs.mean())), round(float(ys.mean()))]); print(k, f"fit {v:.3f} scale {s:.2f} turn {dt} lowest {low}", "TOUCHES EDGE" if edge else "")
json.dump(pts, open(F, "w"), indent=1, default=int)
