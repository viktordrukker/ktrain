"""A small drawing kit for mannequins of animals: everything is a chain of circles, and the known head is laid on top.
Angles: 0 straight down, + to the right (forward)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
Z = 2; INK = (62, 42, 36); WALL = (200, 168, 240)

def rot(p, l, a): t = np.deg2rad(a); return np.array([p[0] + l * np.sin(t), p[1] + l * np.cos(t)])

def curve(P, n=14):
    """a smooth way through the points (any number of values per point)"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])

class Man:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGB", (w * Z, h * Z), WALL); s.d = ImageDraw.Draw(s.im)
    def chain(s, P, c, ink=2.2, smooth=True):
        """P: (x, y, radius)...; ink=0: no outline, used for light patches"""
        P = curve(P) if smooth and len(P) > 2 else np.array([np.array(P[0]) * (1 - t) + np.array(P[-1]) * t for t in np.linspace(0, 1, 24)])
        P = np.array([P[0]] + [q for a, b in zip(P[:-1], P[1:]) for q in (a + (b - a) * t for t in (.25, .5, .75, 1))])
        for g, col in ((ink, INK), (0, c)) if ink else ((0, c),):
            for x, y, r in P: r = max(r, .5) + g; s.d.ellipse([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=col)
    def patch(s, rgba, src, dst, turn=0., k=1.):
        """a cut-out piece whose point src comes to dst; turn: degrees, + nose down when it looks to the right"""
        M = cv2.getRotationMatrix2D((float(src[0]), float(src[1])), -turn, k * Z); M[:, 2] += np.array(dst, float) * Z - np.array(src, float)
        q = rgba.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M, s.im.size, flags=cv2.INTER_AREA if k * Z < 1 else cv2.INTER_CUBIC).clip(0, 255); a = q[..., 3:] / 255
        s.im = Image.fromarray((np.array(s.im) * (1 - a) + q[..., :3]).clip(0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def done(s): return s.im.resize((s.w, s.h), Image.LANCZOS)
    def dot(s, x, y, r, c, ry=None, ink=0): 
        ry = ry or r
        for g, col in ((ink, INK), (0, c)) if ink else ((0, c),): s.d.ellipse([(x - r - g) * Z, (y - ry - g) * Z, (x + r + g) * Z, (y + ry + g) * Z], fill=col)
    def line(s, P, w=2.4, c=INK): P = curve(P) if len(P) > 2 else np.array(P, float); s.d.line([(x * Z, y * Z) for x, y in P], fill=c, width=round(w * Z), joint="curve")
    def eye(s, x, y, r, ring=None):
        if ring: s.dot(x, y, r + 4.5, ring, ink=1.5)
        s.dot(x, y, r, (40, 30, 32)); s.dot(x + r * .22, y - r * .38, r * .34, (255, 253, 248)); s.dot(x - r * .3, y + r * .4, r * .16, (190, 170, 165))

def coat(m, B, col, dark, n=420, size=46, seed=3, line_y=None, ball=False):
    """a soft brush over the body B (chain of circles): long blunt strokes lying back, light and dark, without hard outlines"""
    rng = np.random.default_rng(seed); C = curve(B); m.chain(B, dark); T = []; c0 = C[len(C) // 2, :2]
    for _ in range(n * 8):
        i = rng.integers(len(C)); a = rng.uniform(0, 2 * np.pi); k = np.sqrt(rng.uniform(0, 1)); p = C[i, :2] + C[i, 2] * k * np.array([np.cos(a), np.sin(a)])
        if line_y and p[1] > line_y(p[0]) or any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < (size * .24) ** 2 for q in T): continue
        T.append(p)
    for p in sorted(T, key=lambda p: p[0] - .25 * p[1]):
        o = (p - c0) / np.array([1.3, 1.]); o /= np.hypot(*o) + 1e-6; u = np.array([-.9, .75 * max(0, -o[0]) - .45 * max(0, o[0])]) * (1 - ball) + ball * (np.array([-o[1], o[0]]) * .9 + o * .45) + rng.normal(0, .07, 2); u /= np.hypot(*u); q = p + u * size * rng.uniform(.8, 1.1); t = rng.uniform(0, 1)
        m.chain([(*p, size * .09), (*((p + q) / 2), size * .085), (*q, size * .05)], tuple(int(x * (1 - t * .5) + y * t * .5) for x, y in zip(col, dark)), ink=.9, smooth=False)
