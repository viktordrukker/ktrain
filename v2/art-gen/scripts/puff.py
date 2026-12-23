"""Six frames of small shreds of cloud that a boot pushes out when it lands. Drawn by code. python puff.py <out dir>
The boot stands in the middle of the lower edge: point (256, 236) of 512x256."""
import math, os, sys
import cv2, numpy as np
from PIL import Image
Z, W, H, GX, GY = 2, 512, 256, 256, 236
rng = np.random.default_rng(12); gr = cv2.GaussianBlur(rng.standard_normal((H * Z, W * Z)).astype(np.float32), (0, 0), 2.4); gr /= gr.std()
def noise(seed, k):
    n = np.random.default_rng(seed).standard_normal((H * Z, W * Z)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), k * Z); return n / n.std()
WARP = [noise(1, 9), noise(2, 9), noise(3, 3.2), noise(4, 3.2), noise(5, 7)]
yy, xx = np.mgrid[0:H * Z, 0:W * Z].astype(np.float32) / Z
# shreds: direction (left -, right +), reach, start size, height, delay, shape
P = [(-1, 150, 30, 30, 0, 1), (1, 165, 32, 26, 0, 2), (-1, 95, 26, 62, .06, 3), (1, 105, 25, 70, .05, 4), (-1, 205, 17, 14, .1, 5), (1, 215, 18, 18, .08, 6), (-.25, 60, 20, 88, .12, 7)]
def shred(cx, cy, r, seed, thin):
    """a little cumulus: several round lobes, flat below, torn when it gets old"""
    g = np.random.default_rng(seed); d = np.full((H * Z, W * Z), 1e3, np.float32); q = .10 + .22 * thin; X = xx + (WARP[0] * q + WARP[2] * q * .45) * r; Y = yy + (WARP[1] * q * .7 + WARP[3] * q * .4) * r   # the edge is torn, more and more
    for i in range(7):
        a = math.pi * (i / 6) + g.uniform(-.2, .2); k = g.uniform(.42, .62) * r; x, y = cx + math.cos(a) * r * 1.0, cy - abs(math.sin(a)) * r * .52
        d = np.minimum(d, np.hypot(X - x, (Y - y) * 1.12) - k * (1 - .45 * thin * g.random()))
    d = np.minimum(d, np.hypot((X - cx) / 1.5, Y - cy + r * .12) - r * .5 * (1 - .5 * thin)); return d
def frame(t):
    rgb = np.zeros((H * Z, W * Z, 3), np.float32); al = np.zeros((H * Z, W * Z), np.float32)
    for s, reach, r0, up, delay, seed in P:
        u = np.clip((t - delay) / (1 - delay), 0, 1)
        if u <= 0: continue
        e = 1 - (1 - u) ** 2.4; reach *= .84; soft = 2.2 + 7 * u; r = r0 * (.45 + .75 * min(1, e * 1.5)) * (1 - .42 * u ** 2.5); x, y = GX + s * (26 + reach * e), GY - r * .42 - up * e * (1 - .22 * u); d = shred(x, y, r, seed, u ** 1.5)
        a = np.clip(.5 - (d + soft * .3) / soft, 0, 1) ** .9 * np.clip(.93 + WARP[4] * (.05 + .22 * u), .15, 1) * (1 if u < .5 else 1 - ((u - .5) / .5) ** 1.5 * .8)
        v = np.clip((yy - y + r * .5) / (r * 1.1), 0, 1)[..., None]; c = np.array([255, 252, 246]) * (1 - v) + np.array([214, 208, 226]) * v; c = c + gr[..., None] * 1.8
        line = np.clip(1 - np.abs(d + .9) / .95, 0, 1) * (.30 + WARP[4] * .28 + gr * .05).clip(0, .6) * (1 - .8 * u); c = c * (1 - line[..., None]) + np.array([146, 128, 140]) * line[..., None]
        k = a[..., None]; n = k + al[..., None] * (1 - k); rgb = (c * k + rgb * al[..., None] * (1 - k)) / np.maximum(n, 1e-3); al = n[..., 0]
    o = cv2.resize(np.dstack([rgb * al[..., None], al * 255]), (W, H), interpolation=cv2.INTER_AREA); k = o[..., 3:] / 255; o[..., :3] /= np.maximum(k, .01); return Image.fromarray(o.clip(0, 255).astype(np.uint8), "RGBA")
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for n, t in enumerate((.14, .3, .46, .63, .8, .94), 1): frame(t).save(f"{sys.argv[1]}/{n:02}.webp", quality=90, method=6)
