"""Puppets cut from the painted pictures: every part turns around its own joint, a hand can be sent to a point, eyes blink and look.
No part is invented: what the arm used to cover is filled with the colours around it. Positions are in the pixels of the source picture."""
import functools, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import scenes as sc
W, H = 1280, 720; rad = math.radians
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def R(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def S(x, y): return np.diag([x, y, 1.])
def at(M, p): q = M @ np.array([p[0], p[1], 1.]); return float(q[0]), float(q[1])
def pre(im): a = np.asarray(im.convert("RGBA"), "float32") / 255; a = a.copy(); a[..., :3] *= a[..., 3:]; return a
def shape(size, poly, soft=.6):
    m = Image.new("L", (size[0] * 2, size[1] * 2)); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in poly], fill=255); return np.asarray(m.resize(size, Image.BOX).filter(ImageFilter.GaussianBlur(soft)), "float32") / 255
def disc(size, c, r): x, y = np.meshgrid(np.arange(size[0]), np.arange(size[1])); return np.clip(r + .5 - np.hypot(x - c[0], y - c[1]), 0, 1).astype("float32")
def spread(a, hole, dark=.42, blur=5):
    """fills the hole with the colours of its border, ink lines do not count"""
    lum = a[..., :3].max(-1) / np.maximum(a[..., 3], 1e-3); good = (hole < .02) & (a[..., 3] > .95) & (lum > dark); i = ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True); f = a[i[0], i[1]]
    f = np.stack([ndimage.gaussian_filter(f[..., c], blur) for c in range(4)], -1); f /= np.maximum(f[..., 3:], 1e-3); h = np.minimum(1, ndimage.gaussian_filter(hole, .8) * 1.4)[..., None]; return a * (1 - h) + f * h
def lay(im, p, M):
    """premultiplied picture p on im through the matrix M, sub-pixel"""
    h, w = p.shape[:2]; q = [at(M, c) for c in ((0, 0), (w, 0), (w, h), (0, h))]; x0, y0 = max(0, math.floor(min(x for x, _ in q)) - 1), max(0, math.floor(min(y for _, y in q)) - 1); x1, y1 = min(im.width, math.ceil(max(x for x, _ in q)) + 1), min(im.height, math.ceil(max(y for _, y in q)) + 1)
    if x1 <= x0 or y1 <= y0: return im
    N = np.linalg.inv(M @ T(-.0, -.0)) @ T(x0 + .5, y0 + .5); c = [N[0, 0], N[0, 1], N[0, 2] - .5 * 0, N[1, 0], N[1, 1], N[1, 2]]; yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype("float32"); u, v = c[0] * xx + c[1] * yy + c[2] - .5, c[3] * xx + c[4] * yy + c[5] - .5
    u, v = u + 1, v + 1; b = np.pad(p, ((1, 2), (1, 2), (0, 0))); ok = (u >= 0) & (v >= 0) & (u < w + 1) & (v < h + 1); u, v = np.where(ok, u, 0), np.where(ok, v, 0); i, j = u.astype(int), v.astype(int); f, g = (u - i)[..., None], (v - j)[..., None]
    o = (b[j, i] * (1 - f) + b[j, i + 1] * f) * (1 - g) + (b[j + 1, i] * (1 - f) + b[j + 1, i + 1] * f) * g; o *= ok[..., None]; d = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB"), "float32") / 255; d = o[..., :3] + d * (1 - o[..., 3:])
    im.paste(Image.fromarray((d.clip(0, 1) * 255 + .5).astype("uint8")).convert("RGBA"), (x0, y0)); return im
LEVEL = (1., .8, .64, .5, .4, .32, .25, .2, .16, .12, .08)
class Part:
    def __init__(s, a, pivot, parent=None):
        ys, xs = np.where(a[..., 3] > .004); s.x, s.y = (int(xs.min()), int(ys.min())) if len(xs) else (0, 0); s.a = a[s.y:ys.max() + 1, s.x:xs.max() + 1] if len(xs) else a[:1, :1]; s.pivot, s.parent, s.lv = pivot, parent, {}
    def level(s, z, a=None):
        k = min([l for l in LEVEL if l >= z * .98] or [1.])
        if z > 1.15 and s.a.shape[0] > 8:                                                                      # a close view: the lines are made smooth, not only large
            if a is None and 3 in s.lv: return 3, s.lv[3]
            q = s.a if a is None else a; h, w = q.shape[:2]; b = np.pad(q, ((2, 2), (2, 2), (0, 0))); b = np.stack([np.asarray(Image.fromarray(b[..., c]).resize((3 * w + 12, 3 * h + 12), Image.BICUBIC)) for c in range(4)], -1)
            g = ndimage.gaussian_filter(b, (1.9, 1.9, 0)); b = (g + 1.5 * (g - ndimage.gaussian_filter(g, (2.6, 2.6, 0)))).clip(0, 1); al = ((b[..., 3] - .5) * 1.7 + .5).clip(0, 1); b[..., :3] = b[..., :3] / np.maximum(b[..., 3:], 1e-2) * al[..., None]; b[..., 3] = al; q = b.clip(0, 1)[6:-6, 6:-6].astype("float32")
            if a is None: s.lv[3] = q
            return 3, q
        if a is None and k in s.lv: return k, s.lv[k]
        q = s.a if a is None else a
        if k < 1: h, w = q.shape[:2]; n = (max(1, round(w * k)), max(1, round(h * k))); q = np.stack([np.asarray(Image.fromarray(q[..., c]).resize(n, Image.LANCZOS)) for c in range(4)], -1).clip(0, 1)
        if a is None: s.lv[k] = q
        return k, q
class Rig:
    """parts in the order of drawing; anchor is the point that stands on the ground"""
    def __init__(s, anchor, height): s.p, s.anchor, s.height, s.paint, s.arms = {}, anchor, height, {}, {}
    def add(s, name, a, pivot, parent=None): s.p[name] = Part(a, pivot, parent); return s
    def root(s, x, y, h, lean=0, sx=1, sy=1, flip=False): z = h / s.height; return T(x, y) @ R(lean) @ S(z * sx * (-1 if flip else 1), z * sy) @ T(-s.anchor[0], -s.anchor[1])
    def mat(s, M, pose, n):
        p = s.p[n]; a, dx, dy, kx, ky = (tuple(pose.get(n, (0,))) + (0, 0, 0, 1, 1)[len(pose.get(n, (0,))):]) if isinstance(pose.get(n, (0,)), (tuple, list)) else (pose[n], 0, 0, 1, 1)
        B = s.mat(M, pose, p.parent) if p.parent else M; return B @ T(p.pivot[0] + dx, p.pivot[1] + dy) @ R(a) @ S(kx, ky) @ T(-p.pivot[0], -p.pivot[1])
    def reach(s, M, pose, arm, target, bend=1):
        """turns the two bones of an arm so that the hand comes to the target (a point of the frame)"""
        up, fo, hand = s.arms[arm]; P = s.p[up]; B = s.mat(M, pose, P.parent) if P.parent else M; g = np.linalg.inv(B) @ np.array([*target, 1.]); A, E = np.array(P.pivot, float), np.array(s.p[fo].pivot, float); Hn = np.array(hand, float)
        l1, l2 = np.linalg.norm(E - A), np.linalg.norm(Hn - E); d = g[:2] - A; D = min(max(np.linalg.norm(d), abs(l1 - l2) + 1), l1 + l2 - .5); base = math.atan2(d[1], d[0]); q = math.acos(max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)))) * bend
        a1 = base + q; e = A + l1 * np.array([math.cos(a1), math.sin(a1)]); h = A + D * np.array([math.cos(base), math.sin(base)]); a2 = math.atan2(h[1] - e[1], h[0] - e[0]); r1 = a1 - math.atan2(*(E - A)[::-1]); r2 = a2 - math.atan2(*(Hn - E)[::-1])
        w = lambda v: (v + math.pi) % (2 * math.pi) - math.pi; return {**pose, up: w(r1), fo: w(r2 - r1)}
    def draw(s, im, M, pose, only=None, hide=()):
        z = abs(np.linalg.det(M[:2, :2])) ** .5
        for n, p in s.p.items():
            if (only and n not in only) or n in hide: continue
            a = None
            if n in s.paint: a = s.paint[n](p, pose)
            k, q = p.level(z, a); lay(im, q, s.mat(M, pose, n) @ T(p.x, p.y) @ S(1 / k, 1 / k))
        return im
def hand(rig, M, pose, arm): up, fo, h = rig.arms[arm]; return at(rig.mat(M, pose, fo), h)
def mix(a, b, k):
    """between two poses; angles only"""
    g = lambda p, n: p.get(n, 0) if not isinstance(p.get(n, 0), tuple) else p[n][0]; return {n: (g(a, n) * (1 - k) + g(b, n) * k) for n in {*a, *b} if not n.startswith("_") } | {n: a.get(n, b.get(n)) for n in {*a, *b} if n.startswith("_")}

# ---------- time
ease = sc.ease
def key(t, *k):
    """smooth way through (time, value) points"""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: q = ease(t, a, b); return x + (y - x) * q if not isinstance(x, tuple) else tuple(i + (j - i) * q for i, j in zip(x, y))
    return k[-1][1]
def settle(t, t0, amp, freq=2.6, damp=3.2):
    """small swing that dies out after the moment t0"""
    return 0 if t < t0 else amp * math.exp(-damp * (t - t0)) * math.sin(2 * math.pi * freq * (t - t0))
def fall(t, t0, t1, h, back=.10):
    """height over the place: a heavy thing speeds up, touches at t1 and makes one small bounce"""
    if t < t0: return h
    if t < t1: q = (t - t0) / (t1 - t0); return h * (1 - q * q)
    d = (t1 - t0) * 2 * back ** .5
    if not d: return 0
    q = (t - t1) / d; return h * back * 4 * q * (1 - q) if q < 1 else 0
def blink(t, *when, d=.26):
    """how far the lids are closed: 0..1"""
    return max([max(0, 1 - abs((t - w) / d * 2 - 1) ** 2 * 1.0) if w < t < w + d else 0 for w in when] or [0])

# ---------- the robots
def _oval(d, c, rx, ry, k, **a): d.ellipse(((c[0] - rx) * k, (c[1] - ry) * k, (c[0] + rx) * k, (c[1] + ry) * k), **a)
@functools.lru_cache(4000)
def eye(rx, ry, gx, gy, lid, low):
    """a lamp eye: iris, pupil, light and brass lids. Returns a premultiplied picture around the middle"""
    k = 3; w, h = math.ceil(rx) + 3, math.ceil(ry) + 3; im = Image.new("RGBA", (2 * w * k, 2 * h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (w, h)
    for i in range(12): q = 1 - i / 14; _oval(d, c, rx * q, ry * q, k, fill=tuple(round(a + (b - a) * i / 11) for a, b in zip((238, 140, 28), (255, 206, 86))) + (255,))
    p = (w + gx * rx * .46, h + gy * ry * .46); _oval(d, p, rx * .47, ry * .45, k, fill=(38, 30, 30, 255)); _oval(d, (p[0] + rx * .26, p[1] - ry * .26), rx * .17, ry * .15, k, fill=(255, 252, 240, 255))
    def lidded(f, top):
        m = Image.new("L", im.size); e = ImageDraw.Draw(m); y = (h - ry + 2 * ry * f) if top else (h + ry - 2 * ry * f); b = ry * .20 * (1 - abs(2 * f - 1) * .6) * (1 if top else -1); pts = [(x, y + b * (1 - ((x - w) / rx) ** 2)) for x in np.linspace(w - rx - 3, w + rx + 3, 25)]; e.polygon([(x * k, yy * k) for x, yy in pts] + ([(3 * w * k, -9), (-9, -9)] if top else [(3 * w * k, 9 * h * k), (-9, 9 * h * k)]), fill=255)
        im.paste((190, 152, 88, 255) if top else (198, 160, 96, 255), (0, 0), m); d.line([(x * k, yy * k) for x, yy in pts], fill=(62, 46, 34, 255), width=round(2.6 * k))
    if low > .01: lidded(low, False)
    if lid > .01: lidded(lid, True)
    m = Image.new("L", im.size); _oval(ImageDraw.Draw(m), c, rx, ry, k, fill=255); _oval(d, c, rx, ry, k, outline=(62, 46, 34, 255), width=round(2.2 * k)); im.putalpha(m); return pre(im.resize((2 * w, 2 * h), Image.LANCZOS))
def eyes(spots):
    def paint(p, pose):
        a = p.a.copy(); gx, gy = pose.get("_look", (0, 0)); L = pose.get("_lid", 0); l = tuple(L) if isinstance(L, (tuple, list)) else (L, L); lo = pose.get("_low", 0); r = lambda v: round(v * 24) / 24
        for (cx, cy, rx, ry), lid in zip(spots, l):
            e = eye(rx, ry, r(gx), r(gy), r(lid), r(lo)); h, w = e.shape[:2]; x, y = round(cx - w / 2) - p.x, round(cy - h / 2) - p.y; q = a[y:y + h, x:x + w]; a[y:y + h, x:x + w] = e + q * (1 - e[..., 3:])
        return a
    return paint
def _src(mood="calm"): return Image.open(os.path.abspath(f"{sc.HERE}/../../public/assets/heroes/spark-{mood}.webp")).convert("RGBA")
def _far(a, k=.86): b = a[:, ::-1].copy(); b[..., :3] *= k; return b
def ball(a, c, r):
    """a clean round joint over the cut"""
    h, w = a.shape[:2]; m = disc((w, h), c, r - 2); col = (a[..., :3] * m[..., None]).sum((0, 1)) / max(1e-3, (a[..., 3] * m).sum()); y, x = np.mgrid[0:h, 0:w]; l = 1.12 - .30 * np.clip(((x - c[0]) * .5 + (y - c[1]) * .8) / r + .3, 0, 1.3)
    o = np.dstack([np.clip(col * l[..., None], 0, 1), np.ones((h, w))]).astype("float32"); ink = np.array([.2, .17, .16, 1], "float32"); d1, d2 = disc((w, h), c, r)[..., None], disc((w, h), c, r - 2.6)[..., None]; b = ink * (d1 - d2) + o * d2; return b + a * (1 - d1)
def robot(cut, body_x, near, legs, spots, anchor, height, far, drop):
    """near = (shoulder, r, elbow, r, hand, upper polygon, lower polygon), legs = [(pivot, polygon)], far = shoulder of the hidden arm: it is the mirrored near arm"""
    im = _src(); a = pre(im); n = im.size; keep = np.zeros(n[::-1], "float32"); keep[:, body_x[0]:body_x[1]] = 1; a *= keep[..., None]
    for q in drop: a *= (1 - ndimage.grey_dilation(shape(n, q), 3))[..., None]                       # the painted far arm goes away, the mirrored one takes its place
    A, ra, E, re, Hn, pu, pf = near; mu, mf = shape(n, pu), shape(n, pf); body = a.copy()
    up = a * np.maximum(mu * (1 - mf), disc(n, A, ra) * mu)[..., None]; up = np.where((disc(n, E, re) > 0)[..., None], a * np.maximum(mu, mf)[..., None] * disc(n, E, re)[..., None] + up * (1 - disc(n, E, re)[..., None]), up); fo = ball(a * mf[..., None], E, re); up = ball(up, A, ra)
    body *= (1 - ndimage.grey_dilation(np.maximum(mu, mf), 5))[..., None]; r = Rig(anchor, height); X = n[0] - 1; f = lambda p: (X - p[0], p[1]); d = (far[0] - f(A)[0], far[1] - A[1])
    g = lambda q: ndimage.shift(_far(q), (round(d[1]), round(d[0]), 0), order=0); m = lambda p: (f(p)[0] + round(d[0]), p[1] + round(d[1]))
    r.add("fup", g(up), far); r.add("ffo", g(fo), m(E), "fup"); r.arms["far"] = ("fup", "ffo", m(Hn))
    for i, (pv, poly) in enumerate(legs): ml = shape(n, poly); r.add(f"leg{i}", a * ml[..., None], pv); md = ndimage.grey_dilation(ml, 5); md[:int(pv[1]) + 22] = ml[:int(pv[1]) + 22]; body *= (1 - md)[..., None]
    r.add("body", body, anchor); r.paint["body"] = eyes(spots); r.add("up", up, A, "body"); r.add("fo", fo, E, "up"); r.arms["near"] = ("up", "fo", Hn); r.p["fup"].parent = "body"; return r
@functools.lru_cache(None)
def bolt():
    return robot("bolt", (0, 492), ((81, 484), 19, (27, 559), 18, (72, 690), [(60, 468), (76, 458), (95, 463), (99, 508), (84, 511), (48, 556), (44, 578), (6, 580), (4, 545), (16, 536)], [(5, 541), (42, 538), (49, 556), (47, 576), (64, 622), (84, 638), (96, 668), (91, 708), (44, 708), (34, 650), (8, 578)]),
                 [((311, 742), [(288, 737), (322, 737), (336, 765), (334, 784), (284, 784), (284, 766)]), ((180, 735), [(150, 714), (206, 727), (206, 752), (194, 762), (192, 842), (130, 842), (130, 812), (156, 800), (152, 745)]), ((352, 728), [(322, 727), (372, 704), (372, 738), (386, 793), (409, 804), (409, 823), (346, 823), (346, 800), (353, 790), (338, 748), (322, 738)])],
                 [(206, 527.5, 46, 51.5), (348.5, 524, 44.5, 50)], (255, 838), 515, (408, 470),
                 [[(401, 441), (432, 441), (432, 481), (423, 481)], [(434, 512), (454, 508), (500, 500), (500, 692), (449, 692), (447, 625), (443, 590), (442, 560), (438, 530)]])
@functools.lru_cache(None)
def pin():
    return robot("pin", (480, 900), ((784, 329), 19, (842, 418), 17, (858, 625), [(766, 311), (786, 306), (808, 318), (810, 335), (848, 393), (864, 404), (864, 434), (838, 438), (820, 426), (820, 405), (784, 353), (768, 348)], [(820, 403), (846, 396), (866, 410), (862, 432), (882, 510), (888, 530), (898, 560), (894, 602), (867, 646), (846, 646), (849, 620), (842, 607), (821, 608), (818, 590), (834, 552), (844, 535), (846, 515), (830, 440)]),
                 [((600, 664), [(584, 657), (616, 657), (618, 680), (614, 745), (622, 758), (630, 792), (560, 820), (510, 814), (510, 795), (538, 764), (578, 753)]), ((725, 664), [(708, 657), (742, 655), (744, 690), (746, 765), (782, 798), (798, 815), (796, 834), (745, 844), (704, 832), (704, 790), (712, 768)])],
                 [(567.5, 158.5, 34, 45), (668.5, 161.5, 38.5, 46)], (662, 838), 828, (556, 318),
                 [[(530, 292), (557, 292), (555, 330), (554, 412), (549, 440), (537, 470), (533, 480), (531, 505), (531, 560), (533, 625), (533, 700), (470, 700), (470, 500), (492, 490), (505, 420), (515, 385)]])
def cheer(spots_from):
    """the glowing happy eyes of the painted hero, for the end"""
    b = pre(_src("cheer"))
    def paint(p, pose):
        a = p.a.copy(); k = pose["_joy"]; h, w = a.shape[:2]; c = b[p.y:p.y + h, p.x:p.x + w]; m = sum(disc((w, h), (x - p.x, y - p.y), max(rx, ry) + 3) for x, y, rx, ry in spots_from).clip(0, 1)[..., None] * k; return a * (1 - m) + c * m
    return paint
def walk(t, step=.5, swing=.42):
    """legs of a robot that walks: angles and the height of the body"""
    q = math.pi * t / step; return dict(leg1=swing * math.sin(q), leg2=-swing * math.sin(q), leg0=-swing * .7 * math.sin(q)), abs(math.sin(q))
def warp(a, dx, dy=0):
    """moves every point of a premultiplied picture by its own amount (arrays or numbers), sub-pixel"""
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype("float32"); u, v = np.clip(x - dx, 0, w - 1.001), np.clip(y - dy, 0, h - 1.001); i, j = u.astype(int), v.astype(int); f, g = (u - i)[..., None], (v - j)[..., None]
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
def cloth(p, dx, y0=0, wave=0., phase=0., pad=0, power=1.7):
    """a hanging piece: from the line y0 down it leans by dx pixels at the end, with a small wave running along it"""
    h, w = p.a.shape[:2]; k = np.clip((np.arange(h) + p.y - y0) / max(1, h + p.y - y0), 0, 1)[:, None]; return warp(p.a, dx * k ** power + wave * k * np.sin(phase - 5 * k), abs(dx) * .12 * k ** 2 * -1)
