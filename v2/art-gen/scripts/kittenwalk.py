"""The kitten walks: python kittenwalk.py <jobs/ref> <forest/kitten dir>      walk-1..8
The painter kept adding a fifth leg, so the painted legs of the standing kitten are bent smoothly: the top stays joined to the body, a standing paw slides back evenly and level, a lifted one folds and comes forward. Order as in a real cat: hind, front of the same side, hind, front of the other."""
import json, sys
import cv2, numpy as np
from PIL import Image
from forestcut import matte
REF, OUT = sys.argv[1:3]; W, H, GROUND = 900, 700, 640; N = 8; STAND, REACH, LIFT = .65, 46, 40
src = np.array(matte(np.array(Image.open(f"{REF}/kitten-stand-done.png").convert("RGB")))).astype(np.float32); h, w = src.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
def poly(p, soft=.7): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(p)], 255, cv2.LINE_AA); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), soft)
FORE = [(520, 490), (600, 490), (606, 545), (589, 566), (590, 600), (600, 632), (626, 634), (632, 690), (566, 690), (553, 655), (536, 612), (521, 592), (506, 556), (512, 530)]
HIND = [(290, 490), (400, 490), (416, 520), (413, 556), (392, 584), (371, 604), (380, 632), (424, 634), (428, 700), (360, 700), (345, 672), (326, 645), (312, 622), (290, 600)]
def layer(m): q = src.copy(); q[..., 3] *= m; return q
fore, hind = layer(poly(FORE)), layer(poly(HIND))
keep = np.ones((h, w), np.float32); keep -= poly([(285, 516), (318, 530), (404, 540), (404, 720), (290, 720)], 5); keep -= poly([(516, 540), (597, 540), (590, 720), (516, 720)], 5); keep *= 1 - poly([(290, 578), (680, 578), (680, 720), (290, 720)], 1); body = layer(keep.clip(0, 1))
def warp(q, D):
    """every point p of the picture goes to p + D(p)"""
    sx, sy = xx.copy(), yy.copy()
    for _ in range(14): dx, dy = D(sx, sy); sx, sy = xx - dx, yy - dy
    p = q.copy(); p[..., :3] *= p[..., 3:] / 255; return cv2.remap(p, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC, borderValue=0)
def foot(t):
    t %= 1
    if t < STAND: return REACH - 2 * REACH * t / STAND, 0., 0.
    k = (t - STAND) / (1 - STAND); return -REACH + 2 * REACH * k * k * (3 - 2 * k), LIFT * np.sin(np.pi * k) ** 1.2, np.sin(np.pi * k)
def leg(q, t, bob, back, low):
    x, up, fold = foot(t); xc = 395 if back else 590
    def D(a, b):
        u = np.clip((b - 512) / (low - 40 - 512), 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; bend = np.sin(np.pi * np.clip((b - 512) / (low - 512), 0, 1)) * fold * (16 if back else -13); tilt = np.clip((b - low + 62) / 40, 0, 1) * (a - xc) * .32 * fold * (1 if back else 1.2)
        return x * u + bend, bob * (1 - u) - up * u + tilt
    return warp(q, D)
def over(a, b): A = b[..., 3:] / 255; return b + a * (1 - A)
def shade(q): q = q.copy(); q[..., :3] *= np.array((.90, .875, .885), np.float32); return q
def move(q, dx, dy): return cv2.warpAffine(q, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))
if __name__ == "__main__":
    f = f"{OUT}/points.json"; D = json.load(open(f)); S = D["stand"]; k0 = np.where((np.array(Image.open(f"{OUT}/stand.webp").convert("RGBA"))[..., 3] > 60)); kx = (src[..., 3] > 60); X = np.where(kx.any(0))[0]; s = (k0[1].max() - k0[1].min()) / (X.max() - X.min()); ox = k0[1].min() - X.min() * s; print("scale", round(s, 3))
    for i in range(N):
        t = i / N; bob = 2.5 * np.cos(4 * np.pi * t); sway = 9 * np.sin(2 * np.pi * t)
        b = warp(body, lambda a, c: (sway * np.clip((470 - c) / 170, 0, 1) ** 1.5 * np.clip((345 - a) / 40, 0, 1), np.full_like(c, bob)))
        p = over(move(shade(leg(hind, t + .5, bob, 1, 690)), 30, -12), move(shade(leg(fore, t + .25, bob, 0, 682)), 24, -10)); p = over(p, b); p = over(p, leg(hind, t, bob, 1, 690)); p = over(p, leg(fore, t + .75, bob, 0, 682))
        q = cv2.warpAffine(p, np.float32([[s, 0, ox], [0, s, GROUND - 688 * s]]), (W, H), flags=cv2.INTER_AREA); q[..., :3] = np.where(q[..., 3:] > 1, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0); q = q.clip(0, 255).round().astype(np.uint8); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/walk-{i + 1}.webp", quality=90, method=6, exact=True); ys, xs = np.where(q[..., 3] > 60); D[f"walk-{i + 1}"] = dict(size=[W, H], ground=GROUND, body=[int(xs.mean()), int(ys.mean())], step=round(2 * REACH / STAND / N * s, 1))
    json.dump(D, open(f, "w"), indent=1)
