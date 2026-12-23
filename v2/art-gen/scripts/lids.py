"""Blinking heroes: <hero>-calm-half.webp and <hero>-calm-shut.webp beside every <hero>-calm.webp. Only the eyes change.
python lids.py <heroes dir> [hero ...]      needs no neural network"""
import os, sys
import cv2, numpy as np
from PIL import Image
Z = 6
# middle of the eye x, y, half width, half height (with lashes), outer side, slope of the lid
EYES = {"snow": [(168, 125, 17, 17, -1, -.12), (234, 117, 19, 16, 1, -.12)],
        "sound": [(116, 154, 15, 13, -1, 0), (166, 151, 14.5, 13.5, 1, 0), (349, 98, 15, 13.5, -1, 0), (398, 98, 13.5, 13.5, 1, 0), (554, 155.5, 13.5, 12.5, -1, 0), (605, 152, 12, 12.5, 1, 0)],
        "swift": [(322, 111, 18, 15.5, -1, 0), (379, 113, 13.5, 15.5, 1, 0)],
        "steppe": [(377, 122, 16, 13, -1, 0), (425, 125, 10.5, 13, 1, 0), (510, 362, 13, 13, -1, 0), (559, 360, 12.5, 13, 1, 0), (742.5, 283.5, 11.5, 14, -1, 0), (789, 282, 12.5, 14, 1, 0), (754, 148, 19, 14, 0, .22)],
        "cubs": [(238, 211, 17.5, 20.5, 0, 0), (324.5, 212, 15, 20, 0, 0), (535, 247, 15.5, 19.5, 0, 0), (618, 247, 17, 19.5, 0, 0), (815.5, 163, 16, 20.5, 0, 0), (905, 160, 19, 20.5, 0, 0)]}
# glass of the lamps: x, y, half width, half height
LAMPS = {"spark": [(220, 557, 50.5, 49), (363, 552, 50.5, 49), (604, 163, 37, 45.5), (711, 170, 41, 47)]}
FUR = {"cubs": ((200, 116, 66), (170, 92, 70))}   # upper and lower part of a furry lid

def ring(f, x, y, a, b, up):
    """colour of the skin or fur right above or below the eye, without lines and hair"""
    h, w = f.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - x) / a, (yy - y) / b); m = (r > 1.08) & (r < 1.45) & ((yy < y) if up else (yy > y)) & (np.abs(xx - x) < a * .8) & (f[..., 3] > 250); p = f[m][:, :3].astype(np.float32); return p

def lid(f, e, kind, fur=None):
    x, y, a, b, side, sl = e; h, w = f.shape[:2]; lo = ring(f, x, y, a, b, False); lo = np.median(lo[lo.mean(1) >= np.percentile(lo.mean(1), 40)], 0); up = ring(f, x, y, a, b, True); up = up[np.abs(up - lo).max(1) < 60]; up = np.median(up, 0) if len(up) > 25 else lo * .95
    if side: up = lo * .7 + up * .3 if up.mean() > lo.mean() * .93 else lo * .97   # skin, not the shadow of the hair
    if fur: up, lo = (np.array(c, np.float32) for c in fur)
    x0, y0, x1, y1 = int(x - a - 14), int(y - b - 10), int(x + a + 14), int(y + b + 14); c = f[y0:y1, x0:x1, :3].astype(np.float32); big = cv2.resize(c, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC); H, W = big.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx / Z + x0 - x) / a; v = (yy / Z + y0 - y - sl * a * u) / b
    m = (u * u + v * v < 1).astype(np.float32); line = lambda q: (.40 + .26 * (1 - q * q)) if kind == "shut" else (.16 - .30 * (1 - q * q))
    if kind == "half": m *= v < line(u)
    m = cv2.GaussianBlur(m, (0, 0), 3.2)[..., None]; t = np.clip((v + 1) / 2, 0, 1)[..., None]; tone = up * (1 - t) + lo * t; tone = tone * (1 - .10 * np.exp(-((v + .28) / .22) ** 2 - (u / .8) ** 2))[..., None]
    rng = np.random.default_rng(5); g = cv2.resize(cv2.GaussianBlur(rng.standard_normal((y1 - y0, x1 - x0)).astype(np.float32), (0, 0), .7), (W, H)) * 5; big = big * (1 - m) + (tone + g[..., None]) * m
    ink = (34, 27, 28); q = np.linspace(-.93, .93, 40); P = np.stack([(x + a * q - x0) * Z, (y + sl * a * q + b * line(q) - y0) * Z], 1); th = max(1.5, a * .13) * Z
    for i in range(39): r = .45 + .55 * np.sin(np.pi * (i + 4) / 47) if side == 0 else .4 + .6 * (1 + side * q[i]) / 2; cv2.line(big, tuple(map(int, P[i])), tuple(map(int, P[i + 1])), ink, max(2, int(th * r)), cv2.LINE_AA)
    if side:
        for s, l in ((.92, 1), (.7, .85), (.48, .6)): i = int((side * s / .93 + 1) / 2 * 39); d = (side * a * .24 * l, b * (.24 if kind == "shut" else .02) * l + 1); cv2.line(big, tuple(map(int, P[i])), (int(P[i][0] + d[0] * Z), int(P[i][1] + d[1] * Z)), ink, max(2, int(th * .36)), cv2.LINE_AA)
    f[y0:y1, x0:x1, :3] = np.clip(cv2.resize(big, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8)

def shutter(f, e, kind):
    """brass lids of the machines"""
    x, y, a, b = e; x0, y0, x1, y1 = int(x - a - 6), int(y - b - 6), int(x + a + 6), int(y + b + 6); c = f[y0:y1, x0:x1, :3].astype(np.float32); big = cv2.resize(c, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC); H, W = big.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx / Z + x0 - x) / a; v = (yy / Z + y0 - y) / b
    edge = lambda q: (.34 if kind == "shut" else -.18) + .16 * (1 - q * q); inside = (u * u + v * v < 1); e1 = edge(u); up = np.array([196, 150, 84.]) * (1.18 - .32 * np.abs(v + .45) - .25 * np.abs(u + .25))[..., None]; lo = np.array([170, 124, 66.]) * (1.1 - .3 * np.abs(u))[..., None]
    rng = np.random.default_rng(5); g = cv2.resize(cv2.GaussianBlur(rng.standard_normal((y1 - y0, x1 - x0)).astype(np.float32), (0, 0), .8), (W, H))[..., None] * 9
    m = cv2.GaussianBlur((inside & (v < e1)).astype(np.float32), (0, 0), 2.5)[..., None]; big = big * (1 - m) + (up + g) * m
    if kind == "shut": m = cv2.GaussianBlur((inside & (v >= e1)).astype(np.float32), (0, 0), 2.5)[..., None]; big = big * (1 - m) + (lo + g) * m
    q = np.linspace(-1, 1, 60); k = np.array([np.sqrt(max(0, 1 - t * t)) for t in q]); P = [((x + a * t - x0) * Z, (y + b * edge(t) - y0) * Z) for t in q if t * t + edge(t) ** 2 < 1]
    for i in range(len(P) - 1): cv2.line(big, tuple(map(int, P[i])), tuple(map(int, P[i + 1])), (70, 44, 26), int(2.2 * Z), cv2.LINE_AA)
    f[y0:y1, x0:x1, :3] = np.clip(cv2.resize(big, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    d = sys.argv[1]; out = os.environ.get("OUT", d)
    for h in sys.argv[2:] or [*EYES, *LAMPS]:
        for kind in ("half", "shut"):
            f = np.array(Image.open(f"{d}/{h}-calm.webp").convert("RGBA")); o = f.copy()
            for e in EYES.get(h, []): t = f.copy(); lid(t, e, kind, FUR.get(h)); w = (t != f).any(2); o[w] = t[w]
            for e in LAMPS.get(h, []): shutter(o, e, kind)
            Image.fromarray(o).save(f"{out}/{h}-calm-{kind}.webp", quality=92, method=6)
