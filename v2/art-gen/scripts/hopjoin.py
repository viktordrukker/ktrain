"""Painted poses -> frames on one canvas. Cuts out without a neural cutter: the wall is plain and every figure has a closed pencil outline."""
import cv2, numpy as np
from PIL import Image

def cut(path, t=13):
    f = np.array(Image.open(path).convert("RGB")); h, w = f.shape[:2]
    # the wall is not quite even: its colour is estimated from the border, row by row and column by column
    s = cv2.GaussianBlur(f, (0, 0), 1.0).astype(np.float32); bg = np.median(np.concatenate([s[:20].reshape(-1, 3), s[:, :20].reshape(-1, 3), s[:, -20:].reshape(-1, 3)]), 0)
    d = np.abs(s - bg).max(2); wall = d < t
    # pencil shadow on the floor: grey, no colour, lighter than the ink and near the bottom of the figure
    fig = ~wall; ys = np.where(fig.sum(1) > 12)[0]; low = int(ys.max() - 0.16 * h) if len(ys) else h
    sat = s.max(2) - s.min(2); shade = (sat < 13) & (s.mean(2) > 92); shade[:low] = False
    legs = (sat < 15) & (s.mean(2) > 165) & (d < 34); wall = wall | legs & (s.mean(2) < bg.mean() + 7)   # the wall seen between legs or behind the strap is a little darker
    free = (wall | shade).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(free, connectivity=4); out = np.zeros((h, w), bool)
    for i in range(1, n):
        x, y, a, b, area = st[i]; edge = x == 0 or y == 0 or x + a == w or y + b == h
        if edge or (area > (28 if y < 250 and x > 470 else 130) and not (190 < y < 300 and 380 < x < 520)): out |= l == i   # also the closed gaps, e.g. between arm and bag, but not the white collar
    m = (~out).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, 4])); m = (l == k).astype(np.uint8)
    a = np.clip(cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8), 0, 1)[..., None]
    rgb = np.where(a > .98, f, np.clip((f - bg * (1 - a)) / np.maximum(a, .35), 0, 255)); return np.dstack([rgb, a * 255]).astype(np.uint8)

HEAD = (318, 50, 545, 250)  # the head in <raw>/base/hop.png
def head_fit(ref, im):
    """scale and place of the head of `ref` in `im` by looking for the face at several scales and angles"""
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY), (0, 0), 1.5); x0, y0, x1, y1 = HEAD; T = g(ref)[y0:y1, x0:x1]; I = g(im); best = (-1,)
    for a in range(-16, 17, 4):
        for z in np.arange(.80, 1.14, .02):
            h, w = T.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), a, z); t = cv2.warpAffine(T, M, (w, h), borderValue=215); m = 12
            r = cv2.matchTemplate(I, t[m:-m, m:-m], cv2.TM_CCOEFF_NORMED); _, v, _, p = cv2.minMaxLoc(r)
            if v > best[0]: best = (v, z, a, p[0] - m + w / 2, p[1] - m + h / 2)
    return best

# lower edge of the scarf ring in base/hop.png; above it lies the head that is the same in every frame
RING = [(328, 288), (333, 308), (352, 293), (372, 292), (400, 307), (430, 322), (460, 327), (480, 323), (498, 305), (501, 288), (494, 270), (600, 262), (600, 0), (260, 0), (260, 262), (330, 262)]
def head_patch(ref):
    m = np.zeros(ref.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(RING)], 255, cv2.LINE_AA); p = ref.copy(); p[..., 3] = (ref[..., 3].astype(np.float32) * (m / 255.)).astype(np.uint8); return p

def lift(p, k, back=0.0):
    """the hair at the back goes up by k (0..1) while she falls and to the left by `back` while she flies; face, collar and scarf stay"""
    if not k and not back: return p
    h, w = p.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c = p[..., :3].astype(np.int16); q = cv2.medianBlur(p[..., :3], 5).astype(np.int16)
    m = (p[..., 3] > 0) & (q.max(2) - q.min(2) < 30) & (q.mean(2) < 112) & (xx < 402) & (yy < 249); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) * (p[..., 3] > 0); m[:, 402:] = 0
    n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()) & (np.hypot((xx - 387) / 13, (yy - 186) / 24) > 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)[..., None]
    hair, rest = p.astype(np.float32), p.copy(); hair[..., 3:] *= m; rest[..., 3] = (rest[..., 3] * (1 - m[..., 0])).astype(np.uint8)
    d = np.hypot(xx - 440, yy - 70); f = np.clip((d - 62) / 120, 0, 1) ** 1.7 / (1 + np.exp((xx - 366) / 9)); dx, dy = (-20 * k - 34 * back) * f, (-40 * k - 8 * back) * f
    hair[..., :3] *= hair[..., 3:] / 255; o = cv2.remap(hair, xx - dx, yy - dy, cv2.INTER_CUBIC); o[..., :3] /= np.maximum(o[..., 3:] / 255, .02); return over(rest, o.clip(0, 255).astype(np.uint8))

def over(a, b):
    """b laid on a, both RGBA"""
    A, B = a.astype(np.float32), b.astype(np.float32); ba = B[..., 3:] / 255; aa = A[..., 3:] / 255; o = ba + aa * (1 - ba)
    return np.dstack([(B[..., :3] * ba + A[..., :3] * aa * (1 - ba)) / np.maximum(o, 1e-3), o * 255]).clip(0, 255).astype(np.uint8)

def rehead(fr, ref, at, turn=0, hair=0., back=0.):
    """takes the painted head away and lays the known one there; `at` is the head centre found by head_fit"""
    r, g, b = (fr[..., i].astype(np.int16) for i in range(3)); y, x = np.mgrid[0:fr.shape[0], 0:fr.shape[1]]; zone = (np.abs(x - at[0]) < 190) & (y < at[1] + 128)
    q = cv2.medianBlur(fr[..., :3], 7).astype(np.int16); red = ((q[..., 0] - q[..., 1]) > .36 * q[..., 0]) & (q[..., 1] - q[..., 2] < 40); och = (q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 26)
    body = cv2.morphologyEx(((red | och) & (y > at[1] + 40) | (red & (x < at[0] - 100))).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); body = cv2.dilate(body, np.ones((9, 9), np.uint8)) > 0
    o = fr.copy(); o[zone & ~body & (np.hypot((x - at[0]) / 1.35, y - at[1]) < 135), 3] = 0
    p = lift(head_patch(ref), hair, back); M = cv2.getRotationMatrix2D((432, 290), -turn, 1); M[:, 2] += (at[0] - 431.5, at[1] - 150)
    pm = p.astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255; pm = cv2.warpAffine(pm, M, (fr.shape[1], fr.shape[0]), flags=cv2.INTER_CUBIC); pm[..., :3] = pm[..., :3] / np.maximum(pm[..., 3:] / 255, .02); return over(o, pm.clip(0, 255).astype(np.uint8))
