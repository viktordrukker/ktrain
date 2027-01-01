"""Small corrections by hand on painted pictures. python touchup.py <raw dir>
Extra legs and tails are covered with the wall, a closed mouth is laid over an open one, tear-like spots go."""
import sys
import numpy as np, cv2
from PIL import Image
R = sys.argv[1]; get = lambda n: np.array(Image.open(f"{R}/{n}.png").convert("RGB")); put = lambda a, n: Image.fromarray(a).save(f"{R}/{n}.png")
def at(o, z, P): return np.array([(o[0] + x / z, o[1] + y / z) for x, y in P])
def mask(a, P, soft=1.): m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(P))], 255); return cv2.GaussianBlur(m, (0, 0), soft)[..., None] / 255.
def wall(a, P, soft=.7):
    """the wall right round the spot: its median"""
    x0, y0 = np.int32(P.min(0)) - 25; x1, y1 = np.int32(P.max(0)) + 25; c = a[max(y0, 0):y1, max(x0, 0):x1].reshape(-1, 3).astype(int); c = c[(c[:, 2] > c[:, 1] + 30) & (c[:, 2] > c[:, 0] + 12)]; k = mask(a, P, soft); return (a * (1 - k) + np.median(c, 0) * k).round().astype(np.uint8)
def spots(a, S): m = np.zeros(a.shape[:2], np.uint8); [cv2.circle(m, (round(x), round(y)), round(r), 255, -1) for x, y, r in S]; return cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA)
LEG = [(285, 441), (312, 418), (330, 540), (360, 600), (442, 612), (450, 712), (414, 704), (404, 676), (368, 643), (331, 624), (307, 575), (289, 515), (279, 450)]
for n in (1, 2): put(wall(get(f"bunny-scratch-{n}"), at((380, 330), 2.34, LEG)), f"bunny-scratch-{n}c")
a, b = get("bunny-joy-1"), get("bunny-joy-1b"); k = mask(a, at((400, 200), 2.5, [(392, 352), (440, 335), (508, 345), (530, 395), (512, 462), (400, 458)]), 2); put((a * (1 - k) + b * k).round().astype(np.uint8), "bunny-joy-1c")
a = wall(get("bunny-joy-2"), at((170, 500), 2, [(168, 134), (232, 133), (186, 256), (120, 260), (116, 220), (158, 146)]))
h, w = a.shape[:2]; put(cv2.warpAffine(a, np.float32([[.95, 0, 425 * .05], [0, .95, 671 * .05]]), (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), "bunny-joy-2c")   # so tall that the ears would leave the frame
a = spots(get("bunny-wash-2b"), [(380 + 247 / 2.31, 180 + 305 / 2.31, 8), (380 + 254 / 2.31, 180 + 388 / 2.31, 7), (380 + 308 / 2.31, 180 + 406 / 2.31, 5)]); put(wall(a, at((380, 180), 2.31, [(443, 230), (475, 228), (475, 270), (446, 268)])), "bunny-wash-2c")
put(wall(get("hedgehog-curl-b"), at((380, 300), 2.73, [(468, 300), (492, 300), (492, 334), (464, 334)])), "hedgehog-curl-c")
Q = [(262, 100), (284, 165), (312, 222), (350, 272), (396, 308), (441, 332)]; a = wall(get("squirrel-joy-2b"), at((40, 330), 2.31, Q + [(441, 400), (380, 470), (0, 560), (0, 100)]), 1.2); E = at((40, 330), 2.31, Q); rng = np.random.default_rng(3)
big = cv2.resize(a, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
for t in np.linspace(.03, .93, 30):   # the cut edge gets its fur back
    i = t * (len(E) - 1); j = int(i); p = E[j] + (E[j + 1] - E[j]) * (i - j); d = (E[j + 1] - E[j]) / np.hypot(*(E[j + 1] - E[j])); o = np.array((-d[1], d[0])); L = rng.uniform(9, 17); q = p + o * L * .45 - d * L * .8; s = p - o * 7 + d * 7; w = p + o * 1.5
    cv2.fillPoly(big, [np.int32(np.array([p - d * 3 - o * 3, q, p + d * 4 - o * 3]) * 4)], (226, 118, 62), cv2.LINE_AA); cv2.polylines(big, [np.int32(np.array([s, w, q]) * 4)], False, (70, 36, 28), 3, cv2.LINE_AA)
put(cv2.resize(big, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA), "squirrel-joy-2c")
