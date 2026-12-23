"""The four frames of the mother: python mamajoin.py <raw> <out dir>. Same canvas 832x1024, head and body in the same place."""
import os, sys
import cv2, numpy as np
from PIL import Image
from hopjoin import cut
from mama import FACE

def lids(f, eyes, skin, edge=None):
    """closed eyes: skin over the eye, a soft shade in the fold, a curved line of lashes. eyes: x, y of the middle, half width, half height, slope, side of the long lashes"""
    z = 4; h, w = f.shape[:2]; o = f.astype(np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m = np.zeros((h, w), np.float32)
    for x, y, a, b, sl, side in eyes: cv2.ellipse(m, (x, y), (a, b), 0, 0, 360, 1, -1)
    if edge: m[xx < edge[0] + (yy - edge[1]) * edge[2]] = 0   # the line of the cheek stays
    k = cv2.GaussianBlur(m, (0, 0), 1.3)[..., None]; rng = np.random.default_rng(3); g = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), .8)[..., None] * 5; tone = np.array(skin, np.float32) + g
    for x, y, a, b, sl, side in eyes: tone = tone - (np.exp(-((xx - x) / a) ** 2 - ((yy - y + b * .1) / (b * .55)) ** 2) * 1.0)[..., None] * np.array([5, 17, 17])
    o = o * (1 - k) + tone * k; big = cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); ink = (40, 30, 30)
    for x, y, a, b, sl, side in eyes:
        t = np.linspace(-1, 1, 30); X = x + a * .74 * t; Y = y + b * .34 + b * .22 * (1 - t * t) + sl * t; q = np.stack([X, Y], 1) * z
        for i in range(29): cv2.line(big, tuple(map(int, q[i])), tuple(map(int, q[i + 1])), ink, int(7 + 6 * (1 + side * t[i]) / 2), cv2.LINE_AA)
        for u in (.98, .74, .5): i = int((side * u + 1) / 2 * 29); cv2.line(big, tuple(map(int, q[i])), (int(q[i][0] + side * 6.5 * z), int(q[i][1] + (4.6 - 2 * (1 - u)) * z)), ink, 6, cv2.LINE_AA)
    s = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA); n = cv2.GaussianBlur(cv2.dilate(m, np.ones((21, 21), np.uint8)), (0, 0), 1.2)[..., None]; return np.clip(f * (1 - n) + s * n, 0, 255).astype(np.uint8)

EYES = [(302, 276, 27, 30, -1.0, -1), (404, 268, 39, 32, -1.5, 1)]
if __name__ == "__main__":
    raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); base = np.array(Image.open(f"{raw}/base/mama.png").convert("RGB")); al = cut(f"{raw}/base/mama.png", girl=False)
    def save(f, n, a=None): a = al if a is None else a; Image.fromarray(np.dstack([np.where(a[..., 3:] > 250, f, a[..., :3]), a[..., 3]]).astype(np.uint8)).save(f"{out}/{n}.webp", quality=90, method=6); print(n, os.path.getsize(f"{out}/{n}.webp") // 1000, "KB")
    save(base, "1-calm"); save(lids(base, EYES, (250, 216, 190), (283, 262, .26)), "4-blink")
    x0, y0, x1, y1 = FACE; p = f"{raw}/mama/smile.png"
    if os.path.exists(p):
        n = np.array(Image.open(p).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32); o = base[y0:y1, x0:x1].astype(np.float32); g = lambda i: cv2.cvtColor(i.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        (dx, dy), _ = cv2.phaseCorrelate(g(o), g(n), cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F)); print("smile shift", round(dx, 1), round(dy, 1)); n = cv2.warpAffine(n, np.float32([[1, 0, -dx], [0, 1, -dy]]), (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros(o.shape[:2], np.float32); cv2.ellipse(m, (355 - x0, 315 - y0), (112, 92), 0, 0, 360, 1, -1); n += np.median((o - n)[(m > 0) & (o.min(2) > 150)], 0); m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]; f = base.copy(); f[y0:y1, x0:x1] = np.clip(o * (1 - m) + n * m, 0, 255); save(f, "3-smile")
    p = f"{raw}/mama/hint.png"
    if os.path.exists(p):
        a = cut(p, girl=False); g = lambda i: cv2.cvtColor(np.ascontiguousarray(i[..., :3]), cv2.COLOR_RGB2GRAY); full = np.array(Image.open(p).convert("RGB"))
        t = g(base)[90:330, 270:520]; r = cv2.matchTemplate(g(full)[40:390, 200:600], t, cv2.TM_CCOEFF_NORMED); _, v, _, (x, y) = cv2.minMaxLoc(r); dx, dy = x + 200 - 270, y + 40 - 90; print("hint head", round(v, 2), dx, dy)
        h, w = a.shape[:2]; b = cv2.copyMakeBorder(a, 0, 60, 0, 0, cv2.BORDER_REPLICATE); M = np.float32([[1, 0, -dx], [0, 1, -dy]]); a = cv2.warpAffine(b, M, (w, h)); save(a[..., :3], "2-hint", a)
