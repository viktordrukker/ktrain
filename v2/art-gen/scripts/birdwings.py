"""Open wings of the birds, feather by feather: long flight feathers fanned from the hand, a second and a third short row over them, soft down on the arm. A wing is one chain of angles, so it beats without changing its feathers."""
import cv2, numpy as np
from birdlegs import INK, Q, tube
S = 2
#  long feathers, second row, third row, arm; n of long feathers, width
LOOK = {"duck": ((206, 191, 176), (190, 173, 158), (210, 195, 179), (196, 180, 164), 13, .118), "goose": ((216, 214, 212), (196, 195, 197), (226, 222, 218), (217, 213, 210), 13, .118),
        "dove": ((254, 250, 243), (247, 241, 232), (254, 249, 241), (254, 249, 240), 13, .118), "chick": ((254, 240, 160), (253, 234, 146), (254, 242, 170), (254, 238, 156), 7, .25)}
D = lambda a: np.array([np.cos(np.deg2rad(a)), -np.sin(np.deg2rad(a))])
class Wash:
    grain = .035   # clouds in the colour
    pen = tuple(INK)
    warm = (.7, 1, 1.25)   # a shadow is warmer than the colour itself
    def __init__(s, seed): s.im = np.zeros((Q * S, Q * S, 4), np.float32); r = np.random.RandomState(seed); n = cv2.GaussianBlur(r.rand(Q // 3, Q // 3).astype(np.float32), (0, 0), 2.2); s.noise = cv2.resize((n - n.mean()) / n.std(), (Q * S, Q * S)); s.r = r
    def shape(s, pts, col, line=2.2, soft=3., dark=.22, creases=(), fade=None, ink=.86):
        """fade: (point, direction, length): the colour grows darker that way"""
        q = np.array(pts, float) * S; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 24, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 24, Q * S)
        if x1 - x0 < 4 or y1 - y0 < 4: return
        z = lambda p: np.round((np.array(p, float) * S - (x0, y0)) * 16).astype(np.int32); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [z(pts)], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; h = cv2.GaussianBlur(m, (0, 0), soft * S); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5); li = gx * .6 + gy * .8; li = np.clip(li / (np.abs(li).max() + 1e-6), -1, 1)
        nz = s.noise[y0:y1, x0:x1]; k = 1 + .06 * np.clip(li, 0, 1) + dark * np.clip(li, -1, 0) + s.grain * nz
        if fade: yy, xx = np.mgrid[y0:y1, x0:x1] / S; k = k * (1 - fade[3] * np.clip(((xx - fade[0][0]) * fade[1][0] + (yy - fade[0][1]) * fade[1][1]) / fade[2], 0, 1))
        f = np.minimum(np.array(col, np.float32) * (1 + (k[..., None] - 1) * np.array(s.warm, np.float32)), 254); ed = np.zeros_like(m, np.uint8); line and cv2.polylines(ed, [z(pts)], True, 255, max(1, int(line * S)), cv2.LINE_AA, 4)
        for c, w, v in creases: cv2.polylines(ed, [z(c)], False, int(v), max(1, int(w * S)), cv2.LINE_AA, 4)
        e = (ed / 255. * (ink + .12 * np.clip(nz, -1, 1)))[..., None].astype(np.float32); f = f * (1 - e) + np.array(s.pen, np.float32) * e; a = np.maximum(m, ed / 255.).astype(np.float32)[..., None]; p = s.im[y0:y1, x0:x1]; s.im[y0:y1, x0:x1] = p * (1 - a) + np.dstack([f * a, a[..., 0] * 255])
    def done(s): return cv2.resize(s.im, (Q, Q), interpolation=cv2.INTER_AREA)
def feather(w, root, a, l, wid, col, bend=0, line=1.4, tip=.9, dark=.10, shade=.07, crease=150):
    """a pen: narrow at the root, widest beyond the middle, a round tip; bend: how much the tip turns"""
    t = np.linspace(0, 1, 30); an = a + bend * t ** 1.6; st = np.cumsum(np.array([D(x) for x in an]), 0) * l / 30; path = np.array(root) + st; ws = wid * np.interp(t, (0, .25, .6, .85, 1), (.62, .85, 1, tip * .97, tip * .9)) * np.sqrt(np.clip(1 - np.clip((t - .84) / .165, 0, 1) ** 2, .02, 1))
    w.shape(tube(path, ws), col, line, 2.2, dark, [(path[4:25], 1.0, crease)], (path[4], D(a), l, shade))
def wing(name, sh, far, a1, l1, a2, l2, fan, back, chord=.62, L=150, curl=0):
    """the numbers of birdpose.wing, in the picture: sh shoulder, L length of the wing; curl: tips bent by the air"""
    chick = name == "chick"; c1, c2, c3, c4, n, wd = [np.array(x, np.float32) if isinstance(x, tuple) else x for x in LOOK[name]]; k = np.array((.90, .88, .91) if name != "chick" else (.97, .9, .8), np.float32) if far else 1; w = Wash(5 + far); w.warm = (.1, .75, 1.5) if chick else w.warm; w.pen = (150, 100, 40) if chick else w.pen; sh = np.array(sh, float); wr = sh + D(a1) * L * l1; hand = wr + D(a2 + fan * .1) * L * l2 * .3
    def row(m, lo, size, wid, col, arm0=.06, **kw):
        for i in reversed(range(m)) if lo else range(m):
            t = i / (m - 1); s = t * 1.0                     # 0 at the shoulder, 1 at the tip of the hand
            if s < .55: u = s / .55; p = sh + (wr - sh) * (arm0 + (1 - arm0) * u); a = back + (a2 + fan - back) * u; l = chord * (.66 + .2 * u)
            else: u = (s - .55) / .45; p = wr + (hand - wr) * u; a = a2 + fan * (1 - u); l = chord * .86 + (l2 * .78 - chord * .86) * min(1, u * 1.35) if l2 * .78 > chord * .86 else chord * .86 + (l2 * .78 - chord * .86) * u
            feather(w, p, a, L * l * size, L * wid, col * k if not callable(col) else col(t) * k, bend=curl * max(0, t - .3), **kw)
    row(n, False, 1, wd, c1, shade=.10, tip=.82 if name != "chick" else 1)
    if name == "duck" and not far:    # the blue place with its white edge
        for t in (.16, .24, .32, .40, .48): p = sh + (wr - sh) * t / .55; a = back + (a2 + fan - back) * t / .55; feather(w, p, a, L * .50, L * .085, np.array((240, 236, 228)), line=1.4, shade=0, crease=0); feather(w, p, a, L * .455, L * .085, np.array((88, 124, 188)), line=1.2, shade=.1, crease=0)
    row(max(6, n - 3), False, .62 if name != "chick" else .62, wd * 1.1, c2, tip=1, crease=110);
    if not chick: row(max(5, n - 4), False, .38 if name != "chick" else .45, wd * 1.05, c3, tip=1, crease=70)
    t = np.linspace(0, 1, 18)[:, None]; path = (1 - t) ** 2 * sh + 2 * t * (1 - t) * (2 * wr - (sh + hand) / 2) * 1 + t ** 2 * hand; ws = L * np.interp(t[:, 0], (0, .06, .14, .3, .6, 1), (.10, .19, .24, .25, .18, .06)); ou = tube(path, ws); g = np.gradient(path, axis=0); nn = np.c_[-g[:, 1], g[:, 0]] / np.hypot(*g.T)[:, None]; tk = []
    for i in range(26): j = w.r.randint(1, 15); o = w.r.uniform(-.34, .34); p = path[j] + nn[j] * ws[j] * o; d = D(back + (a2 + fan - back) * t[j, 0] + w.r.uniform(-14, 14)) * L * .045; tk.append((np.array([p, p + d]), 1.0, 150))
    w.shape(ou, c4 * k, 1.3, 5, .14, tk, ink=.7); return w.done()
