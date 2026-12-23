"""The paper crane, four frames of one wing beat, drawn by code so that nothing but the wings moves. python crane.py <out dir>"""
import math, os, sys
import numpy as np, cv2
from PIL import Image
Z, N = 3, 512
rng = np.random.default_rng(4)
wob = cv2.GaussianBlur(rng.standard_normal((N * Z, N * Z, 2)).astype(np.float32), (0, 0), 40); wob = wob / wob.std() * 1.3   # the hand is not a ruler
grain = cv2.GaussianBlur(rng.standard_normal((N * Z, N * Z)).astype(np.float32), (0, 0), 3); grain /= grain.std()
stain = cv2.GaussianBlur(rng.standard_normal((N, N)).astype(np.float32), (0, 0), 22); stain = cv2.resize(stain / stain.std(), (N * Z, N * Z))
INK = np.array([74, 58, 54], np.float32)

def frame(a, dy):
    rgb = np.zeros((N * Z, N * Z, 3), np.float32); al = np.zeros((N * Z, N * Z), np.float32); yy, xx = np.mgrid[0:N * Z, 0:N * Z].astype(np.float32)
    def poly(p, light, dark, to):
        """a sheet that runs from light at its first point to dark in the direction `to`, with a pencil outline"""
        q = np.array([(x, y + dy) for x, y in p], np.float32) * Z; m = np.zeros((N * Z, N * Z), np.uint8); cv2.fillPoly(m, [np.int32(q)], 255, cv2.LINE_AA)
        d = np.array([to[0] - p[0][0], to[1] - p[0][1]], np.float32) * Z; t = np.clip(((xx - q[0][0]) * d[0] + (yy - q[0][1]) * d[1]) / (d @ d), 0, 1)[..., None]
        c = np.array(light, np.float32) * (1 - t) + np.array(dark, np.float32) * t + stain[..., None] * 2.2 + grain[..., None] * 2.0; k = (m / 255.)[..., None]
        rgb[:] = rgb * (1 - k) + c * k; al[:] = np.maximum(al, k[..., 0]); lines([p + [p[0]]], 1.9)
    def lines(ps, w, s=.92):
        for p in ps:
            m = np.zeros((N * Z, N * Z), np.uint8); cv2.polylines(m, [np.int32(np.array([(x, y + dy) for x, y in p]) * Z)], False, 255, max(1, round(w * Z)), cv2.LINE_AA)
            k = (m / 255. * np.clip(s + grain * .10, 0, 1))[..., None]; rgb[:] = rgb * (1 - k) + INK * k; al[:] = np.maximum(al, m / 255.)
    W, C, B = (252, 249, 241), (226, 222, 218), (196, 198, 208)   # lit paper, paper in half light, fold in the shade
    s, c = math.sin(a), math.cos(a); L = 178
    far = (262 + 62 * c, 288 - L * s - 58 * c); near = (208 - 52 * c, 292 - L * 1.2 * s + 66 * c)
    poly([(226, 292), far, (304, 290)], C, B, (290, 300))                                   # far wing
    poly([(222, 322), (92, 176), (250, 286)], W, C, (92, 176)); lines([[(92, 176), (236, 304)]], 1.1, .5)   # tail
    poly([(286, 324), (396, 168), (270, 286)], W, C, (396, 168)); lines([[(396, 168), (279, 304)]], 1.1, .5)  # neck
    poly([(396, 168), (446, 206), (385, 187)], C, B, (446, 206))                            # head and beak
    poly([(188, 300), (256, 262), (322, 300), (256, 352)], W, C, (256, 352)); lines([[(256, 262), (256, 352)]], 1.1, .45)  # body
    under = s < .2   # the wing below the horizon shows its upper side, in the light
    poly([(200, 300), near, (308, 302)], W if under else (244, 241, 236), C if under else B, near if under else (270, 306))
    mid = (252, 301); lines([[mid, near]], 1.1, .5)
    m = np.dstack([xx + wob[..., 0], yy + wob[..., 1]]); o = np.dstack([rgb * al[..., None], al * 255]); o = cv2.remap(o, m, None, cv2.INTER_LINEAR); o = cv2.resize(o, (N, N), interpolation=cv2.INTER_AREA)
    k = o[..., 3:] / 255; o[..., :3] = np.where(k > .01, o[..., :3] / np.maximum(k, .01), 0); return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), "RGBA")

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n, (deg, dy) in enumerate(((60, 6), (0, 0), (-24, -8), (36, 0)), 1):   # up, on the way down, down (the body lifts), on the way up
        frame(math.radians(deg), dy + 10).save(f"{out}/{n:02}.webp", quality=92, method=6)
