"""The opening of the first season (v2/STORY.md): the flying library, the Fog of Forgetting, the red scarf, the paper crane, the first cloud.
Pictures in parts/: library and hop-* are the painted world and the jump of Aya from the game, hands is a piece of the painted mother."""
import json, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage
import scenes as sc, alive, rig, puppets
from alive import gust, follow
from kit import Ink, INK, PAPER, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, lay, pre, at, T, R, S
F = "story-1-open/parts/"
class Paper(Ink):
    """as Ink, but without the grain: clean white paper"""
    def done(s):
        o = s.o.resize((W, H), Image.LANCZOS); a = o.getchannel("A"); s.im.paste(o.convert("RGB"), (0, 0), a if s.a >= 1 else a.point(lambda v: v * s.a)); return s.im

# ---------- things of this film
@once
def tile(seed):
    """soft noise that repeats, for the fog: 1280 x 768"""
    r = np.random.default_rng(seed); o = 0
    for s, a in ((90, .55), (42, .28), (18, .17)): n = ndimage.gaussian_filter(r.normal(0, 1, (768, 1280)), (s * .7, s), mode="wrap"); o = o + a * n / n.std()
    o = ndimage.zoom(o, .25, order=1, mode="grid-wrap", grid_mode=True); return ((o - o.min()) / (o.max() - o.min())).astype("float32")
def roll(n, dx, dy):
    """the tile moved by a part of a pixel"""
    i, f = int(math.floor(dx)), dx - math.floor(dx); a = np.roll(n, (round(dy), i), (0, 1)); b = np.roll(n, (round(dy), i + 1), (0, 1)); return a * (1 - f) + b * f
FOG = np.array([242, 238, 246], "float32")
def fog(im, t, k, front=None, c=FOG, low=0., v=46):
    """the Fog: pale and quiet, two layers that slide over each other. front = how far it has come from the left (pixels), low = thicker below"""
    if k <= 0: return im
    a = roll(tile(3), t * v / 4, 3 * math.sin(t * .3)) * .58 + roll(tile(8), t * v * .55 / 4 + 90, 2 * math.sin(t * .23 + 1)) * .42; a = a[:180]; y, x = np.mgrid[0:180, 0:320] * 4.
    m = np.clip((a - .30) * 2.1, 0, 1) * .62 + .38
    if low: m = m * (1 - low + low * np.clip((y - 120) / 460, 0, 1))
    if front is not None: m = m * (lambda q: q * q * (3 - 2 * q))(np.clip((front - x + 520 * (a - .5)) / 420, 0, 1))
    m = Image.fromarray((m.clip(0, 1) * k * 255).astype("float32")).resize((W, H), Image.BICUBIC); m = np.asarray(m)[..., None].clip(0, 255) / 255
    o = np.asarray(im.convert("RGB"), "float32"); return Image.fromarray((o * (1 - m) + np.asarray(c) * m + .5).clip(0, 255).astype("uint8")).convert("RGBA")
def veil(im, t, q, out=False, fc=None):
    """a wave of Fog that the wind carries from left to right: q from 0 to 1 it covers the picture, with out=True it goes away"""
    if q <= 0 and not out or q >= 1 and out: return im
    a = roll(tile(3), t * 30, 0) * .58 + roll(tile(8), t * 17 + 90, 0) * .42; a = a[:180]; x = np.mgrid[0:180, 0:320][1] * 4.; g = lambda f: (lambda s: s * s * (3 - 2 * s))(np.clip((f * (W + 1500) - x - 300 * (a - .5) - 150) / 1050, 0, 1)); m = g(q) if not out else 1 - g(q)
    big = lambda v: np.asarray(Image.fromarray(v.astype("float32")).resize((W, H), Image.BICUBIC))[..., None]; m = big(m).clip(0, 1); c = (FOG if fc is None else np.array(fc, "float32")) + big((a - .5) * 14); o = np.asarray(im.convert("RGB"), "float32"); return Image.fromarray((o * (1 - m) + c * m + .5).clip(0, 255).astype("uint8")).convert("RGBA")
def veiled(film, shots, fc=None):
    """between two shots there is a wave of Fog and never two Ayas: the first shot is fully covered before the next one is seen"""
    L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../media/film", film, "board.json")))["shots"]
    def one(f, sec, at0, first, last):
        def draw(t):
            im = f(t)
            if not first and t < 1.05: im = veil(im, at0 + t, max(0, (t - .30) / .75), True, fc)
            if not last and sec - .60 < t < sec + .6: im = veil(im, at0 + t, min(1, (t - sec + .60) / .75), fc=fc)
            return im
        return draw
    r, at0 = {}, 0
    for i, s in enumerate(L): r[f"{film}/{s['id']}"] = one(shots[s["id"]], s["sec"], at0, i == 0, i == len(L) - 1); at0 += s["sec"]
    return r
def tint(im, c, k):
    o = np.asarray(im.convert("RGB"), "float32"); return Image.fromarray((o * (1 - k) + o * np.array(c, "float32") / 255 * k).clip(0, 255).astype("uint8")).convert("RGBA")
@once
def feet(n):
    """a painted pose of the jump, premultiplied"""
    return rig.Part(pre(part(F + "hop-" + n)), (0, 0))
@once
def bird_p(i): return rig.Part(pre(part(F + f"crane-{i}")), (0, 0))
def piece(im, p, M, a=1.):
    z = abs(np.linalg.det(M[:2, :2])) ** .5; k, q = p.level(z); return lay(im, q * a if a < 1 else q, M @ T(p.x, p.y) @ S(1 / k, 1 / k))
def crane(im, x, y, s, t, tilt=0., flap=2.6, left=False, open_=1.):
    """the paper crane: four painted places of the wing one after another; it hangs a little lower when the wings go up"""
    q = t * flap * 6; i = (1, 4, 2, 3, 2, 4)[int(q) % 6]; dy = 5 * math.sin(2 * math.pi * t * flap) * s / 200; return piece(im, bird_p(i), T(x, y + dy) @ R(tilt) @ S(s / 358 * (-1 if left else 1), s / 358 * open_) @ T(-256, -285))

def strip(im, tex, pts, wd, a=1., flip=False):
    """a picture laid along a curve: a scarf. tex is premultiplied, its top is at the first point"""
    n = len(pts); h, w = tex.shape[:2]; P = [np.array(p, float) for p in pts]; L = np.cumsum([0] + [np.hypot(*(b - a)) for a, b in zip(P, P[1:])]); tg = [P[min(n - 1, i + 1)] - P[max(0, i - 1)] for i in range(n)]; nm = [np.array([-v[1], v[0]]) / max(1e-6, np.hypot(*v)) for v in tg]
    k = 2; x0, y0 = math.floor(min(p[0] for p in P) - wd), math.floor(min(p[1] for p in P) - wd); x1, y1 = math.ceil(max(p[0] for p in P) + wd), math.ceil(max(p[1] for p in P) + wd); src = Image.fromarray((tex * 255).clip(0, 255).astype("uint8"), "RGBA"); o = Image.new("RGBA", ((x1 - x0) * k, (y1 - y0) * k))
    for i in range(n - 1):
        l0, l1 = P[i] + nm[i] * wd / 2, P[i] - nm[i] * wd / 2; m0, m1 = P[i + 1] + nm[i + 1] * wd / 2, P[i + 1] - nm[i + 1] * wd / 2; e = tg[i] / max(1e-6, np.hypot(*tg[i])) * .7
        q = [((v[0] - x0) * k, (v[1] - y0) * k) for v in (l1, l0, m0 + e, m1 + e)]; bx = (math.floor(min(v[0] for v in q)) - 1, math.floor(min(v[1] for v in q)) - 1, math.ceil(max(v[0] for v in q)) + 1, math.ceil(max(v[1] for v in q)) + 1); u0, u1 = h * L[i] / L[-1], h * min(L[-1], L[i + 1] + .7) / L[-1]
        A = []; B = []
        for (X, Y), (u, v) in zip(q, ((0, u0), (w, u0), (w, u1), (0, u1))): X -= bx[0]; Y -= bx[1]; A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; B += [u, v]
        try: c = np.linalg.solve(np.array(A), np.array(B))
        except np.linalg.LinAlgError: continue
        g = src.transform((bx[2] - bx[0], bx[3] - bx[1]), Image.PERSPECTIVE, tuple(c), Image.BICUBIC); m = Image.new("L", g.size); ImageDraw.Draw(m).polygon([(X - bx[0], Y - bx[1]) for X, Y in q], fill=255); o.paste(g, bx[:2], m)
    q = np.asarray(o.resize((x1 - x0, y1 - y0), Image.BOX), "float32") / 255; return lay(im, q * a, T(x0, y0))
@once
def knit():
    """the free end of the scarf of the painted front view"""
    p = puppets.miss().p["tail"]; a = p.a; r = np.where(a[..., 3].max(1) > .5)[0]; c = np.where(a[40:-40, :, 3].mean(0) > .5)[0]; return a[r[0] + 6:r[-1] + 1, c[0]:c[-1] + 1]
@once
def knot():
    """the free end that belongs to the painted jump"""
    return pre(part(F + "scarf"))
def spring(pts, n=26):
    """a smooth curve through the points"""
    from kit import curve
    return curve(pts, max(3, n // max(1, len(pts) - 1)))

def sheet(k, x, y, w, h, a, b, c, bend=0., tone=(252, 249, 240), blot=0., z=1.):
    """a page in the air: turned by a (in the picture), b and c (towards us), bent like a sail. k is an Ink layer"""
    N = 7; g = []
    for i in range(N + 1):
        row = []
        for j in (-1, 1):
            u = (i / N * 2 - 1) * h / 2; v = j * w / 2; d = bend * h * .25 * (1 - (2 * i / N - 1) ** 2); p = np.array([v, u, d]); cb, sb, cc, s_c = math.cos(b), math.sin(b), math.cos(c), math.sin(c)
            p = np.array([p[0] * cb + p[2] * sb, p[1], -p[0] * sb + p[2] * cb]); p = np.array([p[0], p[1] * cc - p[2] * s_c, p[1] * s_c + p[2] * cc]); e = 1 + p[2] / 900; row.append((x + (p[0] * math.cos(a) - p[1] * math.sin(a)) * e, y + (p[0] * math.sin(a) + p[1] * math.cos(a)) * e))
        g.append(row)
    li = .90 + .10 * math.cos(b) * math.cos(c)
    for i in range(N): s = li * (1 - .10 * abs(bend) * (i / N)); k.poly([g[i][0], g[i][1], g[i + 1][1], g[i + 1][0]], tuple(int(v * s) for v in tone), None)
    k.line([r[0] for r in g] + [r[1] for r in g[::-1]] + [g[0][0]], INK, 1.7 * z); return g
def wooden(im, box, seed=5, c=(176, 128, 82), line=True):
    x0, y0, x1, y1 = [round(v) for v in box]; w, h = x1 - x0, y1 - y0; im.paste(plank(max(w, h), min(w, h), seed, c) if w >= h else plank(h, w, seed, c).rotate(90, expand=True), (x0, y0))
@once
def plank(w, h, seed, c):
    r = np.random.default_rng(seed); n = ndimage.gaussian_filter(r.normal(0, 1, (h, w)), (1.2, 46)); n = n / n.std() * 7 + ndimage.gaussian_filter(r.normal(0, 1, (h, w)), (9, 40)) * 90; y = np.arange(h)[:, None] / h
    a = np.array(c, "float32")[None, None] * (1.10 - .30 * y)[..., None] + n[..., None]; im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(im)
    for _ in range(max(1, w // 150)): x, v, l = r.integers(0, w), r.integers(4, max(5, h - 4)), r.integers(24, 90); d.line([(x, v), (x + l * .5, v + 1), (x + l, v)], fill=(104, 72, 48, 255), width=1)
    d.rectangle((0, 0, w - 1, h - 1), outline=(*INK, 255), width=2); return im

# ---------- the place where she stands: the balcony, seen from the air in front of it
@once
def far():
    """another wing of the library behind her, a little out of focus"""
    return Image.open(f"{sc.P}/{F}sky.webp").convert("RGB").crop((800, 40, 1920, 670)).resize((1600, 900), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.6))
class Cam:
    """a camera over the balcony: the place (x, y) of the scene comes to the middle, z is the size"""
    def __init__(s, x=640, y=360, z=1.): s.x, s.y, s.z = x, y, z
    def __call__(s, x, y): return 640 + (x - s.x) * s.z, 360 + (y - s.y) * s.z
    def back(s, im, t, deep=.35):
        z = 1 + (s.z - 1) * deep; w, h = 1280 / z * 1.12, 720 / z * 1.12; cx, cy = 800 + (s.x - 640) * deep * .9, 450 + (s.y - 360) * deep * .9 + 4 * math.sin(t * .7); cx, cy = min(max(cx, w / 2), 1600 - w / 2), min(max(cy, h / 2), 900 - h / 2)
        return im.resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)).convert("RGBA")
RAIL = 640
@once
def rail_im():
    """the hand rail in front of her, twice as large as the scene"""
    o = Image.new("RGBA", (3400, 420)); 
    for i, x in enumerate(range(60, 3400, 150)): wooden(o, (x, 70, x + 42, 420), 20 + i % 4, (158, 114, 74))
    wooden(o, (0, 0, 3400, 76), 9, (196, 148, 98)); return o
def rail(im, cam):
    x, y = cam(-210, RAIL); k = cam.z / 2; o = rail_im(); return lay(im, pre_rail(), T(x, y) @ S(k, k)) if k <= 1 else lay(im, pre_rail(), T(x, y) @ S(k, k))
@once
def pre_rail(): return pre(rail_im())
def elbows(X, Y, h, left, right):
    """when a hand is in front of the body the elbow hangs beside it and comes a little towards us"""
    o = {}
    for n, d, p in (("l", -1, left), ("r", 1, right)):
        if p: near = max(0, min(1, (.30 - abs(p[0] - X) / h) / .12)); sx, sy = X + d * .095 * h, Y - .70 * h; o["_el" + n] = (sx + d * .026 * h * near + (1 - near) * (p[0] - sx) * .5, sy + (.150 * near + .5 * (1 - near) * (p[1] - sy) / h) * h)
    return o
def aya(im, cam, t, left=None, right=None, x=560, h=880, foot=1010, **k):
    f = lambda p: cam(*p) if p else None; X, Y = cam(x, foot); hold = k.pop("hold", None); pose = {**elbows(X, Y, h * cam.z, f(left), f(right)), **k.pop("pose", {})}; return puppets.missy(im, X, Y, h * cam.z, t, left=f(left), right=f(right), hold=hold, shade=False, legs=cam.z < 1.3, pose=pose, **k)

# ---------- 1: the library in the clouds
def region(x, y, box, s):
    """1 inside the box, softly down to 0 outside over s pixels"""
    dx, dy = max(box[0] - x, 0, x - box[2]), max(box[1] - y, 0, y - box[3]); q = max(0, 1 - math.hypot(dx, dy) / s); return q * q * (3 - 2 * q)
def bob(t): return 6 * math.sin(t * .95 - .6)
@once
def rail_far():
    """the balcony of the painted library that must stay in front of her: only the light wood"""
    a = np.asarray(part(F + "library").convert("RGB").crop((1185, 462, 1365, 550)), "float32") / 255; y, x = np.mgrid[0:88, 0:180]; top = np.interp(x + 1185, (1192, 1322, 1360), (484, 476, 478)) - 462; lum = a.mean(-1); m = np.clip((lum - .40) / .12, 0, 1) * (y > top + 8); m = np.maximum(m, ((y > top) & (y < top + 13)) * 1.); m = np.maximum(m, (y > 62) * 1.)
    m = ndimage.gaussian_filter(m.astype("float32"), .5) * (x > 8) * (x < 174); return np.dstack([a * m[..., None], m]).astype("float32")
@once
def low_clouds():
    """the lower clouds of the painted sky as a layer of their own, rosy, twice as wide so that they can sail"""
    a = np.asarray(Image.open(f"{sc.P}/{F}sky.webp").convert("RGB").crop((0, 700, 1920, 1080)), "float32"); a = np.concatenate([a, a[:, ::-1]], 1); a = a * np.array([1.0, .955, .95]); lum = a.mean(-1); lum = (lum - lum.min()) / (lum.max() - lum.min()); y = np.arange(380)[:, None]
    n = np.tile(np.asarray(Image.fromarray(tile(5)).resize((1280, 768), Image.BICUBIC)), (1, 3))[:380, :3840]; m = np.clip((y - 40 - 170 * (1 - n)) / 80, 0, 1); return np.dstack([a / 255 * m[..., None], m]).astype("float32")
def s_home(t):
    """the library sails through rosy clouds, the sails breathe; the camera comes to the balcony where Aya reads"""
    lib = part(F + "library"); u = (1 - math.cos(math.pi * min(1, max(0, (t - .5) / 5.2)))) / 2; w = 1760 * (600 / 1760) ** u; h = w * .5625; cx = 900 + (1235 - 900) * u ** .8; cy = 497 + (452 - 497) * u; cx = min(max(cx, w / 2), 1780 - w / 2); cy = min(max(cy, h / 2), 1000 - h / 2); z = 1280 / w; ox, oy = cx - w / 2, cy - h / 2
    im = lib.convert("RGB").resize((W, H), Image.BICUBIC, box=(ox, oy, ox + w, oy + h)); g = gust(t, 200, 0); b = bob(t)
    def f(x, y):
        X, Y = x / z + ox, y / z + oy; k = region(X, Y, (930, 60, 1790, 800), 150); s = math.exp(-((X - 1010) / 62) ** 2 - ((Y - 245) / 78) ** 2); s2 = math.exp(-((X - 1140) / 42) ** 2 - ((Y - 215) / 70) ** 2); s3 = math.exp(-((X - 953) / 26) ** 2 - ((Y - 235) / 62) ** 2); p = 9 * (g - .45)
        return z * (p * (s + .7 * s2 + .6 * s3)), z * (-b * k - .35 * p * s)
    im = alive.sway(im, f, 20); P = lambda x, y: ((x - ox) * z, (y - oy + b) * z)
    # Aya on her balcony
    ax, ay = P(1283, 541); hh = 112 * z; bx, by = P(1283, 474); turn = max(0, math.sin((t - 3.9) * 2)) if 3.9 < t < 5.47 else 0
    def hold(o): k = Ink(o); book(k, bx, by, 15 * z, t, turn, line=max(.8, .55 * z)); k.done()
    lx = 8.5 * z; puppets.missy(im, ax, ay, hh, t, left=(bx - lx, by + 5 * z), right=(bx + lx, by + 5 * z), hold=hold, shade=False, legs=False, pose={**elbows(ax, ay, hh, (bx - lx, by), (bx + lx, by)), "_look": (.1, 1), "_nod": 1, "_lid": blink(t, 1.9, 4.6)})
    r = rail_far(); lay(im, r, T(*P(1185, 462)) @ S(z, z))
    # birds of paper far away, clouds in front
    for i, (x0, y0, v, s) in enumerate(((610, 235, 26, 1.), (690, 292, 26, .75), (380, 330, 22, .6))): crane(im, (x0 + v * t - ox) * z, (y0 + 7 * math.sin(t * .8 + i) - oy) * z, 62 * s * z, t + i * .37, -.06, 1.7)
    q = low_clouds(); lay(im, q, T((-900 + t * 15 - ox * 1.12) * z * .98, (745 - oy * 1.15) * z + 60 * (z - 1)) @ S(1.25 * z, 1.05 * z)); return fog(im, t, .16, low=.9, c=(255, 240, 236))

def book(k, x, y, s, t, turn=0., line=2.4, lose=0):
    """an open book held towards her: we see the two covers and the edges of the pages; turn 0..1 = a page goes over"""
    for d in (-1, 1): k.poly([(x, y - s * .60), (x + d * s * .94, y - s * .80), (x + d * s * .96, y - s * .72), (x, y - s * .50)], (250, 245, 230), INK, line * .7)
    if turn > .02: a = math.pi * turn; k.poly([(x, y - s * .58), (x + s * .9 * math.cos(a), y - s * .76 - s * .42 * math.sin(a)), (x + s * .9 * math.cos(a), y - s * .5 - s * .42 * math.sin(a)), (x, y - s * .45)], (252, 248, 236), INK, line * .6)
    for d, c in ((-1, (72, 98, 134)), (1, (62, 86, 120))): k.poly([(x, y - s * .53), (x + d * s, y - s * .74), (x + d * s, y + s * .60), (x, y + s * .80)], c, INK, line)
    k.poly([(x - s * .06, y - s * .54), (x + s * .06, y - s * .54), (x + s * .06, y + s * .81), (x - s * .06, y + s * .81)], (52, 72, 104), INK, line * .8)
    for d in (-1, 1): k.poly([(x + d * s * .34, y - s * .30), (x + d * s * .74, y - s * .39), (x + d * s * .74, y + s * .27), (x + d * s * .34, y + s * .36)], None, (214, 178, 104), line * .8)
    return k

# ---------- 2: the Fog comes, the wind takes the pages
LOST = [(2.35, 250, -120, .9, 1.7), (2.75, 330, -210, 1.0, 2.3), (3.05, 200, 40, 1.1, 1.3), (3.45, 380, -60, .8, 2.0), (3.8, 280, -260, 1.15, 1.6), (4.2, 340, 10, .95, 2.4)]
OUT = .42
def loose(k, cam, bx, by, t, inside):
    """the torn pages: inside=True those that still slide up out of the book, False those already in the air"""
    for i, (t0, vx, vy, z, w) in enumerate(LOST):
        u = t - t0
        if u <= 0 or (u < OUT) != inside: continue
        q = min(1, u / OUT); q = q * q * (3 - 2 * q); f = u - OUT * .75 if u >= OUT else (u / OUT) ** 4 * OUT * .25; v = max(0, u - OUT)
        x = bx + (34 if i % 2 else -34) + vx * f + 70 * f * f; y = by + 4 - 118 * q + (vy * f + 34 * (math.sin(u * w * 2 + i) - math.sin(OUT * w * 2 + i)) * min(1, v * 3)) * .8 + 12 * f * f; X, Y = cam(x, y)
        sheet(k, X, Y, 74 * z * cam.z * (.86 + .14 * q), 100 * z * cam.z * (.86 + .14 * q), (.12 + f * .9) * (1 if i % 2 else -.6) * q, .5 * math.sin(u * w * 2.2 + i) * q, (.75 * math.sin(u * w * 1.7 + i * 2) + .2) * q, .8 * math.sin(u * 4 + i) * q)
def s_fog(t):
    """the soft Fog comes from the left; the wind tears pages out of the book, they fly past her"""
    cam = Cam(640 - 8 * t, 372 + 1.5 * t, 1.02 + .012 * t); im = cam.back(far(), t); fr = -300 + 330 * max(0, t - .2) ** 1.05; im = fog(im, t, .93, front=fr); blow = key(t, (1.5, 0), (2.5, 1), (4.6, 1), (6.4, .55)); see = key(t, (1.35, 0), (1.75, 1)); chase = key(t, (2.5, 0), (3.0, 1))
    bx, by = 560 + 3 * math.sin(t), 512 - 14 * blow + 3 * math.sin(t * 7) * blow; X, Y = cam(bx, by); s = 78 * cam.z
    def hold(o): k = Ink(o); book(k, X, Y, s, t, (t * 2.2) % 1 if blow > .5 else 0); k.done()
    look = (-.9 * see * (1 - chase) + .95 * chase, .9 * (1 - see) - .35 * chase)
    aya(im, cam, t, left=(bx - 66, by + 38), right=(bx + 66, by + 38), hold=hold, lean=.035 * blow, pose={"_look": look, "_turn": -.7 * see * (1 - chase) + .8 * chase, "_nod": 1.0 * (1 - see), "_flat": key(t, (1.6, 0), (2.2, 1)), "_oh": .8 * key(t, (2.35, 0), (2.6, 1), (3.6, 1), (4.0, 0)), "_lid": blink(t, .8, 2.1, 4.5), "_hair": 5 * (gust(t, 560, .1) - .3) + 13 * follow(lambda q: key(q, (1.5, 0), (2.5, 1), (4.6, 1), (6.4, .55)) * (.8 + .3 * math.sin(q * 5)), t, 7), "_tail": 30 * blow + 9 * math.sin(t * 4.2) * blow, "_wave": 2 + 4 * blow, "head": .06 * chase - .03 * see * (1 - chase)})
    rail(im, cam); k = Paper(im)
    o = Image.new("RGBA", (W, H)); q = Paper(o); loose(q, cam, bx, by, t, True); q.done(); cut = Image.new("L", (W * 2, H * 2)); ImageDraw.Draw(cut).polygon([(2 * a, 2 * b) for a, b in ((0, 0), (W, 0), (W, Y - s * .74), (X + s, Y - s * .74), (X, Y - s * .53), (X - s, Y - s * .74), (0, Y - s * .74))], fill=255)
    o.putalpha(ImageChops.multiply(o.getchannel("A"), cut.resize((W, H), Image.LANCZOS))); im.alpha_composite(o); k = Paper(im)          # the pages come up from behind the edge of the cover, in front of the scarf
    loose(k, cam, bx, by, t, False)
    k.done(); return fog(im, t, .42, front=fr - 420, v=70, low=.35)

# ---------- 3: the empty page
@once
def picture():
    """what was painted on the page: a house, soft as a memory"""
    a = np.asarray(part(F + "home").convert("RGB").resize((150, 150), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1)), "float32") / 255; m = 1 - a.min(-1); m = np.clip((m - .04) * 1.6, 0, 1) * .8; return np.dstack([a * m[..., None], m]).astype("float32")
def held(im, x, y, w, h, tilt, turn, shown, z, bend=.12):
    """a page in her hands; turn from 0 to 1 = it is turned over once"""
    k = Paper(im); c = math.cos(math.pi * turn); sheet(k, x, y, w * max(.04, abs(c)), h, tilt, 0, .12, bend, z=1.2); k.done()
    if shown > .02 and c > 0: q = w * .84 / 150; lay(im, picture() * shown, T(x, y - 2 * z) @ R(tilt) @ S(q * abs(c), q) @ T(-75, -75))
    return im
def s_blank(t):
    """she catches a page; the little house on it melts away in the Fog. She turns the page over: nothing. Her face: she does not remember"""
    u = key(t, (3.1, 0), (4.7, 1)); cam = Cam(600 - 44 * u, 352 - 118 * u, 1.10 + 1.20 * u); im = cam.back(far(), t); im = fog(im, t + 6, .90); C = 1.45; q = min(1, t / C); e = 1 - (1 - q) ** 1.7
    x = key(t, (-.6, 90), (.55, 385), (C, 560)); y = 120 + 372 * q ** 1.25 + 30 * math.sin(q * math.pi * 2.2) * (1 - q); sway_ = .55 * math.sin(t * 4.1) * (1 - e); y += 9 * settle(t, C, 1, 1.6, 4) + 2.5 * math.sin(t * 1.9); sh = 1 - key(t, (1.75, 0), (2.7, 1)); tn = key(t, (2.75, 0), (3.35, 1)); g = key(t, (.55, 0), (1.35, 1))
    w, h = 124, 156; X, Y = cam(x, y); hand = lambda s: (560 + s * (145 - 80 * g), 640 - (640 - (y + 34)) * g); lk = key(t, (.0, 0), (.3, 1)); down = key(t, (1.2, 0), (1.6, 1), (4.0, 1), (4.45, 0)); side = key(t, (4.5, 0), (4.8, 1), (5.5, 1), (5.85, -1))
    pose = {"_look": (-.8 * lk * (1 - down) * (t < 2) + .75 * side, -.5 * lk * (1 - down) * (t < 2) + .95 * down), "_turn": -.5 * lk * (1 - down) * (t < 2) + .5 * side, "_flat": 1, "_oh": .55 * key(t, (4.6, 0), (4.9, 1), (6.0, 1), (6.4, .5)), "_nod": 1.1 * down, "_lid": blink(t, 1.2, 2.0, 4.05, 4.5, 6.0), "head": .035 * down + .05 * side + .01 * math.sin(t), "_hair": 5 * gust(t, 560, .1) + 2, "_tail": 12 * gust(t, 560, .3), "body": (0, 0, 2.5 * settle(t, C, 1, 1.6, 4), 1, 1 + .008 * math.sin(t * 2))}
    page = lambda o: held(o, X, Y, w * cam.z, h * cam.z, sway_, tn, sh, cam.z, .12 + .5 * (1 - e))
    if t < C - .1: aya(im, cam, t, left=hand(-1), right=hand(1), pose=pose); rail(im, cam); page(im)
    else: aya(im, cam, t, left=hand(-1), right=hand(1), pose=pose, hold=page); rail(im, cam)
    return fog(im, t + 3, .30, v=60, low=.5)

# ---------- 4: the scarf
@once
def knitting():
    """the hands of the mother, softly cut out of the picture: the edges are lost in the Fog"""
    a = pre(part(F + "hands")); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; m = np.clip(1.0 - np.hypot((x - 205) / 300, (y - 245) / 236), 0, .36) / .36; m = m * m * (3 - 2 * m); c = np.array([1.04, .97, .88]); q = a * m[..., None]; q[..., :3] = np.minimum(q[..., :3] * c, q[..., 3:]); return q.astype("float32")
def mother(im, x, y, z, t, a):
    """the two hands move against each other, stitch after stitch; the work goes down"""
    q = knitting(); h, w = q.shape[:2]; v, u = np.mgrid[0:h, 0:w]; l = np.exp(-((u - 90) / 95) ** 2 - ((v - 165) / 130) ** 2); r = np.exp(-((u - 235) / 95) ** 2 - ((v - 260) / 105) ** 2); s = math.sin(t * 5.2); c = math.cos(t * 5.2)
    q = rig.warp(q, l * 7 * s - r * 6 * s, l * 5 * c + r * 5 * s); return lay(im, q * a, T(x, y) @ S(z, z) @ T(-w / 2, -h / 2))
def s_scarf(t):
    """only the warm scarf is left. For a moment the hands that knitted it can be seen in the Fog"""
    u = ease(t, 0, 6.5); cam = Cam(640 + 10 * u, 330 - 8 * u, 1.18 + .05 * u); im = cam.back(far(), t); im = fog(im, t + 12, .93); a = key(t, (1.7, 0), (3.0, 1), (4.3, 1), (5.4, 0)); x = 430
    if a > .01: im = glow(im, 930, 340, 400, (246, 240, 240), .80 * a); im = glow(im, 930, 350, 330, (255, 228, 186), .50 * a); mother(im, 940, 330 + 8 * math.sin(t * .8), 1.12, t, .90 * a); im = fog(im, t * 1.2 + 4, .34 + .3 * (1 - a), v=60)
    see = key(t, (1.9, 0), (2.4, 1), (4.7, 1), (5.2, 0)); st = math.sin(t * 1.7); b_ = 3 * math.sin(t * 1.1); L_, R_ = (x - 14 + 3 * st, 448 + b_ + 9 * st), (x + 92, 516 + b_)
    def hold(o):
        g = gust(t, 560, .3); p = [cam(x + 1, 288), cam(x + 2, 360), cam(x + 14, 430 + b_), cam(x + 44, 498 + b_), cam(x + 66 + 3 * math.sin(t * 1.3), 566 + b_), cam(x + 74 + 7 * math.sin(t * 1.3 - .6) + 7 * g, 640 + b_)]; strip(o, knit(), spring(p, 60), 74 * cam.z)
    aya(im, cam, t, x=x, left=L_, right=R_, hold=hold, tail=False, pose={"_look": (.85 * see, .95 * (1 - see) - .1 * see), "_turn": .7 * see, "_flat": 1 - .75 * key(t, (2.6, 0), (3.6, 1)), "_nod": 1.1 * (1 - see), "_lid": blink(t, 1.6, 3.4, 5.0), "head": .06 * see - .02 * (1 - see), "_hair": 4 * gust(t, 560, .1)})
    rail(im, cam); return fog(im, t + 9, .26, v=60, low=.6)

# ---------- 5: the page becomes a crane
def fold(k, x, y, s, u, t):
    """u from 0 to 4: a sheet folds to a square, a triangle, a narrow kite and opens as a bird. Each fold is one flap that turns over"""
    W_, D_, B_ = (252, 249, 240), (226, 224, 226), (240, 238, 236); n = min(3, int(u)); q = ease(u - n, .05, .85); P = lambda a, b: (x + a * s, y + b * s); c = math.cos(math.pi * q)
    mix = lambda a, b, m: tuple(int(v + (w - v) * m) for v, w in zip(a, b))
    if n == 0 and q < .004: k.poly([P(-.5, -.65), P(.5, -.65), P(.5, .65), P(-.5, .65)], W_, w=1.8)
    elif n == 0:                                                                     # the lower part of the page goes up: a square is left
        k.poly([P(-.5, -.65), P(.5, -.65), P(.5, .35), P(-.5, .35)], W_, w=1.8); y1 = .35 + .30 * c; k.poly([P(-.5, .35), P(.5, .35), P(.5 - .05 * math.sin(math.pi * q), y1), P(-.5 + .05 * math.sin(math.pi * q), y1)], W_ if c > 0 else D_, w=1.8)
    elif n == 1:                                                                     # it turns onto its corner and the lower corner goes up: a triangle
        a = math.pi / 4 * ease(u - 1, 0, .45); r = .7071; q = ease(u - 1, .45, .95); c = math.cos(math.pi * q); v = [np.array([r * math.sin(a + math.pi / 4 + i * math.pi / 2), -.15 + r * math.cos(a + math.pi / 4 + i * math.pi / 2)]) for i in range(4)]
        if u < 1.45:
            m = ease(u - 1, .1, .42); k.poly([P(*p) for p in v], W_, w=1.8)
            if m < 1: k.poly([P(*v[0]), P(*v[3]), P(*(v[3] + (v[2] - v[3]) * .3)), P(*(v[0] + (v[1] - v[0]) * .3))], mix(D_, W_, m), mix(INK, W_, m), w=1.8); k.poly([P(*p) for p in v], None, w=1.8)
        else: k.poly([P(-r, -.15), P(0, -.15 - r), P(r, -.15)], W_, w=1.8); k.poly([P(-r, -.15), P(r, -.15), P(0, -.15 + r * c)], W_ if c > 0 else D_, w=1.8)
    elif n == 2:                                                                     # both sides go to the middle: a narrow kite; at the end it turns its edge to us
        r = .7071; q = ease(u - 2, .0, .62); c = math.cos(math.pi * q); th = max(.05, math.cos(math.pi / 2 * ease(u - 2, .66, 1))); P = lambda a, b: (x + a * s * th, y + b * s); m = .30; low = -.15 + .25 * q
        k.poly([P(-m, -.15), P(0, -.15 - r), P(m, -.15), P(0, low)], D_, w=1.8)
        for d in (-1, 1): tip = m + (r - m if c > 0 else m) * c; k.poly([P(0, -.15 - r), P(d * m, -.15), P(d * tip, -.15 + .10 * math.sin(math.pi * q))], D_ if c > 0 else W_, w=1.8)
    return k
def s_crane(t):
    """the page folds itself, opens its wings and flies up; Aya smiles for the first time"""
    u = ease(t, .2, 6.6); cam = Cam(620 + 20 * u, 350 - 26 * u, 1.16 - .04 * u); clear = key(t, (3.6, 0), (6.2, 1)); im = cam.back(far(), t); im = fog(im, t + 18, .90 - .34 * clear); x = 520; T0, T1 = .9, 3.7
    up = key(t, (.5, 0), (1.1, 1)); px, py = x + 6, 486 - 46 * up - 6 * math.sin(t * 2) * up; f = 3 * min(1, max(0, (t - T0) / (T1 - T0))); born = ease(t, T1 - .18, T1 + .25); s = 150; fly = max(0, t - 4.3)
    p0 = np.array([px, py]); way = [(4.3, (px, py)), (5.1, (x + 120, 330)), (5.9, (x + 285, 250)), (6.9, (x + 560, 90))]; from kit import along
    if fly > 0:
        q = min(1, (t - 4.3) / 2.7); q = q * q * (3 - 2 * q) * .55 + q * .45; c = spring([w_[1] for w_ in way], 60); px, py = along(c, q)
    hand = lambda d: (x + d * (62 + 18 * up), 512 + 20 * up + 3 * math.sin(t * 1.6 + d) - 6 * settle(t, 4.3, 1, 1.4, 3)); fx = (px - x) / 300; joy = key(t, (3.9, 0), (4.5, 1)); eyes_ = (max(-1, min(1, 1.6 * fx)), max(-1, min(1, (py - 300) / 170)))
    X, Y = cam(px, py)
    def show(o):
        if t < T1: k = Paper(o); fold(k, X, Y + 14 * cam.z, s * cam.z, min(2.999, f), t); k.done(); return
        w = ease(t, T1, T1 + .45)
        if w < 1: piece(o, bird_p(4 if w > .5 else 1), T(X, Y) @ S(cam.z * (190 / 358) * max(.06, w), cam.z * 190 / 358 * (1.12 - .12 * w)) @ T(-256, -285))
        else: crane(o, X, Y, 190 * cam.z, t - T1 - .45, -.16 * min(1, fly), 1.5 + .9 * min(1, fly))
    aya(im, cam, t, x=x, left=hand(-1), right=hand(1), pose={"_look": eyes_, "_turn": max(-1, min(1, 1.1 * fx)), "_flat": 1 - joy, "_oh": .6 * key(t, (1.3, 0), (1.6, 1), (3.0, 1), (3.5, 0)), "_open": .62 * key(t, (4.4, 0), (4.9, 1)), "_nod": max(-.6, min(1, (py - 330) / 110)), "_lid": blink(t, .4, 2.6, 5.6), "head": .10 * fx - .03 * joy * 0, "_hair": 4 * gust(t, 560, .1), "body": (0, 0, -4 * joy, 1, 1 + .008 * math.sin(t * 2))})
    rail(im, cam)
    show(im)
    return fog(im, t + 9, .24 * (1 - .6 * clear), v=60, low=.6)

# ---------- 6: the first cloud
@once
def way():
    """the sky between the two wings of the library"""
    return Image.open(f"{sc.P}/{F}sky.webp").convert("RGB").crop((492, 130, 1455, 671)).resize((1408, 792), Image.LANCZOS)
@once
def deck():
    """the open end of the balcony: planks, a beam, a post with the last piece of the rail"""
    o = Image.new("RGBA", (420, 480)); r = lambda b, *a: wooden(o, b, *a); r((36, 0, 64, 176), 41, (150, 106, 70)); r((150, 0, 178, 176), 42, (146, 102, 68)); r((84, 40, 98, 170), 43, (136, 96, 64)); r((116, 40, 130, 170), 44, (136, 96, 64)); r((0, 14, 190, 40), 45, (198, 150, 100))
    a = plank(520, 34, 46, (120, 84, 56)).rotate(38, Image.BICUBIC, expand=True); o.alpha_composite(a, (-96 + 96, 236)) if False else o.paste(a, (-110, 226), a); r((0, 188, 372, 240), 31, (150, 106, 68)); r((0, 236, 330, 262), 33, (112, 78, 52)); r((0, 166, 392, 192), 30, (198, 150, 100)); return pre(o)
@once
def cloud(i): return rig.Part(pre(part(F + f"cloud-{i}")), (0, 0))
POSE = [(-99, "01"), (4.55, "03"), (4.72, "04"), (4.96, "05"), (5.08, "06"), (5.24, "07"), (5.46, "08"), (5.62, "09"), (5.70, "10"), (5.98, "11"), (6.25, "01")]
SCALE = .335
FOOT = {"04": (.37, .9464), "05": (.5978, .9455), "06": (.32, .9464), "07": (.5889, .9464), "08": (.6156, .9464), "09": (.5244, .9455), "10": (.4978, .9455)}; KNOT = {"01": (.5433, .3445), "03": (.5433, .3382), "04": (.5418, .3811), "05": (.5572, .3609), "06": (.5728, .4055), "07": (.5572, .4591), "08": (.5506, .41), "09": (.5565, .3525), "10": (.5528, .4445), "11": (.5433, .3591)}; BODY = {"05": (.4933, .5127), "06": (.5, .5373), "07": (.5122, .5764), "08": (.5, .5627), "09": (.4956, .5173)}
DECK, AIR, LAND, X0, X1, Y0 = 566, 5.05, 5.623, 262, 520, 566
def cloud_at(t):
    """the small cloud: it wakes below, rises to the edge, sinks under her weight and swings"""
    y = 575 + 260 * (1 - key(t, (2.5, 0), (4.2, 1))) + 4 * math.sin(t * 1.4) * (1 if t < LAND else .5) - 7 * settle(t, 4.0, 1, .8, 2.2); u = t - LAND; sink = 0 if u < 0 else 9 * (1 - math.exp(-6 * u)) + 24 * math.exp(-3.06 * u) * math.sin(8.47 * u); return y, sink
def place(t):
    """pose, x and y of the foot"""
    n = [p for s, p in POSE if s <= t][-1]
    if t < AIR: return n, X0, Y0
    if t < LAND: q = (t - AIR) / (LAND - AIR); return n, X0 + (X1 - X0) * q, Y0 + 4 * q - 71 * 4 * q * (1 - q)
    c, s = cloud_at(t); return n, X1, 570 + s + (c - 575)
def neck(t): n, x, y = place(t); b = pose_at(n, x, y); return b[0] + (KNOT.get(n, KNOT["01"])[0] * 900) * SCALE, b[1] + KNOT.get(n, KNOT["01"])[1] * 1100 * SCALE
def pose_at(n, x, y): f = FOOT.get(n, (.4733, .9455)); f = (.5, f[1]) if n in ("05", "06", "07", "08", "09") else (.49, f[1]); return x - f[0] * 900 * SCALE, y - f[1] * 1100 * SCALE
@once
def tall(n): a = feet(n).a; return FOOT.get(n, (0, .9455))[1] * 1100 - feet(n).y - np.nonzero(a[..., 3].max(1) > .5)[0][0]
def bridge(t, d=.13):
    """the height of the body between two drawn poses changes smoothly: each pose is stretched a little towards its neighbour"""
    k = 1.
    for (_, a), (s, b) in zip(POSE, POSE[1:]):
        if AIR - .1 < s < LAND + .05 or abs(t - s) >= d: continue
        g = (tall(b) / tall(a)) ** .5; q = 1 - abs(t - s) / d; q = q * q * (3 - 2 * q); k *= g ** q if t < s else g ** -q
    return k
def s_step(t):
    """the crane flies to a far window with light. A small cloud rises to the edge, Aya hops onto it, it sinks under her and holds"""
    u = ease(t, 0, 7.5); im = way().resize((W, H), Image.BICUBIC, box=(40 * u, 12 - 8 * u, 1320 + 40 * u, 732 - 8 * u)).convert("RGBA"); im = fog(im, t + 30, .40, low=.2); wx, wy = 1046 - 26 * u, 262
    # the window far away: a house one can only guess, and its light
    p = .86 + .08 * math.sin(t * 1.1) + .04 * math.sin(t * 2.7); lay(im, distant(), T(wx - 90, wy - 96)); im = fog(im, t + 22, .34, low=0); glow(im, wx, wy + 4, 150, (255, 220, 140), .34 * p); glow(im, wx, wy + 4, 44, (255, 226, 150), .85 * p); k = Paper(im, .95); [k.box(wx - 13 + 14 * i, wy - 10 + 14 * j, wx - 1 + 14 * i, wy + 2 + 14 * j, (255, 251, 226), 1, None) for i in (0, 1) for j in (0, 1)]; k.done()
    q = low_clouds(); lay(im, q, T(-700 + t * 9, 505) @ S(1.05, .8))
    # the crane
    c = spring([(330, 300), (470, 236), (620, 250), (760, 300), (850, 296)], 60); from kit import along; f = min(1, t / 4.4); f = f * (2 - f); cx, cy = along(c, f); hang = ease(t, 3.8, 4.6); crane(im, cx + 6 * math.sin(t * .9) * hang, cy + 7 * math.sin(t * 1.3) * hang, 112 - 26 * f, t, -.10 * (1 - f), 2.3 - .7 * hang)
    # the cloud under the foot
    cy_, sk = cloud_at(t); n, x, y = place(t); P_ = cloud(1); a = P_.a; z = .74; w_ = 420 * z
    if t > LAND: h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; m = np.exp(-((xx + P_.x - 214) / 74) ** 2); d = m * (1 - yy / h) * sk * .85 / z - (1 - m) * .06 * sk; a = rig.warp(a, 0, d)
    lay(im, deck(), T(-28, DECK - 170)); cl = lambda: lay(im, a, T(X1 + 4 - w_ / 2, cy_ - 34 + sk * .45) @ S(z, z) @ T(P_.x, P_.y)); cl()
    # her shadow, her scarf, she herself
    if t < AIR: shadow(im, x + 4, DECK + 3, 44, 6, .26)
    elif t > LAND: shadow(im, x + 6, y + 1, 42, 6, .20)
    g = gust(t, x, .2); nx, ny = neck(t); vx = lambda s: (neck(s + .03)[0] - neck(s - .03)[0]) / .06; vy = lambda s: (neck(s + .03)[1] - neck(s - .03)[1]) / .06; dx = -follow(vx, t, 6, .3) * .13 + 12 * g; dy = -follow(vy, t, 6, .3) * .07; L = 88
    end = np.array([dx, L + dy]); end = end / np.hypot(*end) * L; pts = [(nx, ny), (nx + end[0] * .22, ny + end[1] * .36), (nx + end[0] * .58 + 3 * math.sin(t * 4), ny + end[1] * .70), (nx + end[0] + 4 * math.sin(t * 4 - 1), ny + end[1])]; bx, by = pose_at(n, x, y); nm = n
    if n == "01": nm = "02" if blink(t, 1.4, 6.9) > .75 else "01-half" if blink(t, 1.4, 6.9) > .2 else "01"
    br = (1 + .006 * math.sin(t * 2)) * bridge(t); M = T(bx, by) @ T(0, .9455 * 1100 * SCALE) @ S(1, br) @ T(0, -.9455 * 1100 * SCALE) @ S(SCALE, SCALE); piece(im, feet(nm), M); strip(im, knot(), spring(pts, 24), 25)
    if t > LAND:                                                                     # wisps of cloud fly from under the sole
        im = alive.puff(im, x, y + 4, t - LAND, .55, (255, 250, 250), 5, 4, .9)
    if t > LAND: l = .62; h = a.shape[0]; b = a.copy(); b[:round(h * .26)] = 0; b[round(h * .26):round(h * .42)] *= np.linspace(0, 1, round(h * .42) - round(h * .26))[:, None, None]; lay(im, b, T(X1 + 4 - w_ / 2, cy_ - 34 + sk * .45) @ S(z, z) @ T(P_.x, P_.y))
    return fog(im, t + 40, .20, v=50, low=.8, c=(255, 244, 240))
@once
def distant():
    """the shape of a house in the haze, no detail"""
    a = np.asarray(part(F + "home").convert("RGB").resize((180, 180), Image.LANCZOS), "float32") / 255; m = ndimage.gaussian_filter(np.clip((1 - a.min(-1) - .05) * 6, 0, 1), 1.6); m = ndimage.binary_fill_holes(m > .5) * 1.; m = ndimage.gaussian_filter(m, 2.2) * .62; c = np.array([.66, .62, .74]) * .75 + ndimage.gaussian_filter(a, (2, 2, 0)) * .25; return np.dstack([c * m[..., None], m]).astype("float32")

SHOTS = veiled("story-1-open", dict(home=s_home, fog=s_fog, blank=s_blank, scarf=s_scarf, crane=s_crane, step=s_step))
POSTER = {"story-1-open": "crane"}
AI = {}
