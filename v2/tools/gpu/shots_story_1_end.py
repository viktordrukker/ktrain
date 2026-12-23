"""The finale of the first season (v2/STORY.md): the last clouds, ten doors, the picture of the home, one note, a lantern in the snowstorm.
Pictures in parts/: snow is the painted pass from the game, runa is the painted girl with the lantern. All the rest comes from the opening."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage
import scenes as sc, alive, rig
import shots_story_1_open as op
from alive import gust, follow
from kit import Ink, INK, once, part, shadow, glow, ease, along, W, H
from rig import key, blink, settle, lay, pre, T, R, S
F = "story-1-end/parts/"
Paper, fog, crane, strip, spring, feet, wooden, plank = op.Paper, op.fog, op.crane, op.strip, op.spring, op.feet, op.wooden, op.plank

# ---------- Aya who runs and hops: the painted poses of the game, by the numbers of WORLD-PHYSICS.md
AIR = .573
class Run:
    """hops = [(moment of leaving, x from, x to)], z = her size, y = the ground at the moment t for the place number i"""
    def __init__(s, hops, z, ground):
        s.hops, s.z, s.ground = hops, z, ground; p = [(-99, "01")]
        for i, (a, *_) in enumerate(hops):
            if i == 0 or a - hops[i - 1][0] > 1.9: p += [(a - .50, "03"), (a - .33, "04")]
            else: p += [(a - .34, "04")]
            p += [(a - .09, "05"), (a + .03, "06"), (a + .19, "07"), (a + .41, "08"), (a + AIR, "09"), (a + AIR + .08, "10")]
            if i == len(hops) - 1 or hops[i + 1][0] - a > 1.9: p += [(a + AIR + .36, "11"), (a + AIR + .63, "01")]
        s.poses = p
    def pose(s, t): return [p for q, p in s.poses if q <= t][-1]
    def fly(s, t): return any(a < t < a + AIR for a, *_ in s.hops)
    def at(s, t):
        n = 0; x = s.hops[0][1]
        for i, (a, x0, x1) in enumerate(s.hops):
            if t >= a + AIR: n, x = i + 1, x1
            elif t >= a: q = (t - a) / AIR; return x0 + (x1 - x0) * q, s.ground(i, a) * (1 - q) + s.ground(i + 1, a + AIR) * q - 212 * s.z * 4 * q * (1 - q)
        return x, s.ground(n, t)
    def corner(s, t):
        n = s.pose(t); x, y = s.at(t); f = op.FOOT.get(n, (.4733, .9455)); f = (.5, f[1]) if n in ("05", "06", "07", "08", "09") else (.49, f[1]); return x - f[0] * 900 * s.z, y - f[1] * 1100 * s.z
    def neck(s, t): n = s.pose(t); b = s.corner(t); k = op.KNOT.get(n, op.KNOT["01"]); return b[0] + k[0] * 900 * s.z, b[1] + k[1] * 1100 * s.z
    def bridge(s, t, d=.13):
        k = 1.
        for (_, a), (q, b) in zip(s.poses, s.poses[1:]):
            if abs(t - q) >= d or any(u - .1 < q < u + AIR + .05 for u, *_ in s.hops): continue
            g = (op.tall(b) / op.tall(a)) ** .5; e = 1 - abs(t - q) / d; e = e * e * (3 - 2 * e); k *= g ** e if t < q else g ** -e
        return k
    def draw(s, im, t, cam=0., wink=(), wind=1., c=None, still=.0):
        """cam = how far the camera has gone; c = the colour of the light on her"""
        z = s.z; e = z / .335; n = s.pose(t); bx, by = s.corner(t); nx, ny = s.neck(t); g = gust(t, nx - cam, .2) * wind + still
        vx = lambda q: (s.neck(q + .03)[0] - s.neck(q - .03)[0]) / .06; vy = lambda q: (s.neck(q + .03)[1] - s.neck(q - .03)[1]) / .06; dx = -follow(vx, t, 6, .3) * .13 + 12 * g * e; dy = -follow(vy, t, 6, .3) * .07; L = 88 * e
        end = np.array([dx, L + dy]); end = end / np.hypot(*end) * L; nx -= cam; pts = [(nx, ny), (nx + end[0] * .22, ny + end[1] * .36), (nx + end[0] * .58 + 3 * e * math.sin(t * 4), ny + end[1] * .70), (nx + end[0] + (4 + 3 * max(0, wind - 1)) * e * math.sin(t * (4 + wind) - 1), ny + end[1])]; nm = n
        if n == "01": b = blink(t, *wink); nm = "02" if b > .75 else "01-half" if b > .2 else "01"
        br = (1 + .006 * math.sin(t * 2)) * s.bridge(t); f = .9455 * 1100 * z; M = T(bx - cam, by) @ T(0, f) @ S(1, br) @ T(0, -f) @ S(z, z); p = feet(nm); k, q = p.level(z); kn = op.knot()
        if c is not None: m = np.array([*c, 1.], "float32"); q, kn = q * m, kn * m
        lay(im, q, M @ T(p.x, p.y) @ S(1 / k, 1 / k)); return strip(im, kn, spring(pts, 24), 25 * e)

# ---------- 1: the last clouds
STEP, FIRST, X0, N = 1.25, 1.0, 330, 4
DECKX = X0 + 258 * N
def hold_(u, v):
    """how deep a cloud is pressed: u after the landing, v after she has left it"""
    if u < 0: return 0.
    d = lambda q: 9 * (1 - math.exp(-6 * q)) + 24 * math.exp(-3.06 * q) * math.sin(8.47 * q); return d(u) if v < 0 else d(u - v) * math.exp(-5 * v) * math.cos(8 * v)
def when(i): return -9. if i == 0 else FIRST + STEP * (i - 1) + AIR
def left(i): return FIRST + STEP * i
def cloud_y(i, t): return 590 + (260 * (1 - key(t, (when(i) - 1.95, 0), (when(i) - .55, 1))) if i else 0) + 4 * math.sin(t * 1.4 + i * 1.7) + 9 * ((i * 7) % 3 - 1)
def ground1(i, t): return 566. + settle(t, when(N), 5, 3., 9) if i == N else cloud_y(i, t) - 5 + hold_(t - when(i), t - left(i))
@once
def runner(): return Run([(left(i), X0 + 258 * i, X0 + 258 * (i + 1) + (26 if i == N - 1 else 0)) for i in range(N)], .335, ground1)
@once
def porch():
    """the edge of the library: a deck, a wall of boards and an open door with light"""
    im = Image.new("RGBA", (1100, 760)); r = lambda b, *a: wooden(im, b, *a)
    for i in range(12): r((420 + i * 56, 0, 420 + i * 56 + 58, 566), 60 + i, (168 + 5 * (i % 3), 124 + 4 * (i % 3), 82))
    r((404, 0, 440, 566), 81, (134, 94, 62)); r((404, 128, 1100, 156), 82, (134, 94, 62)); a = plank(520, 34, 46, (120, 84, 56)).rotate(-38, Image.BICUBIC, expand=True); im.paste(a, (40, 616), a)
    r((14, 588, 1100, 640), 83, (150, 106, 68)); r((50, 636, 1100, 664), 84, (112, 78, 52)); r((0, 566, 1100, 594), 85, (198, 150, 100)); return im
def arch(x, foot, w, h, n=14): r = w / 2; return [(x - r, foot), *[(x - r * math.cos(math.pi * i / n), foot - h + r * .62 - r * .62 * math.sin(math.pi * i / n)) for i in range(n + 1)], (x + r, foot)]
def light_in(im, x, foot, w, h, a, m=None):
    """warm light that fills a doorway, brighter below its middle"""
    if a <= 0: return im
    o = Image.new("L", (W, H)); ImageDraw.Draw(o).polygon(arch(x, foot, w, h), fill=255); y = (np.mgrid[0:H, 0:W][0] - (foot - h)) / h; q = np.clip(y, 0, 1)[..., None]; c = np.array([255, 226, 160]) * (1 - q) + np.array([255, 246, 218]) * q; k = np.asarray(o.filter(ImageFilter.GaussianBlur(.6)), "float32")[..., None] / 255 * a
    d = np.asarray(im.convert("RGB"), "float32"); im.paste(Image.fromarray((d * (1 - k) + c * k).clip(0, 255).astype("uint8")).convert("RGBA"), (0, 0)); return im
def door(im, x, foot, w, h, op_, tone=(150, 98, 62), dark=1.):
    """a door with a round top: op_ from 0 (shut) to 1 (open towards us, on its left hinge)"""
    c = lambda v, m=1.: tuple(int(q * m * dark) for q in v); k = Paper(im); k.poly(arch(x, foot, w + 20 * w / 100, h + 11 * w / 100), c((116, 78, 52)), w=2); k.poly(arch(x, foot, w, h), c((58, 46, 50)), w=1.6); k.done(); light_in(im, x, foot, w, h, min(1, op_ * 1.6))
    a = op_ * math.radians(104); cs, sn = math.cos(a), math.sin(a); g = lambda px, py: (x - w / 2 + (px - (x - w / 2)) * cs, foot + (py - foot) * (1 + .16 * sn * (px - (x - w / 2)) / w) + 10 * w / 100 * sn * (px - (x - w / 2)) / w); m = 1 - .22 * sn; k = Paper(im); k.poly([g(*p) for p in arch(x, foot, w, h)], c(tone, m), w=1.8)
    for i in (1, 2, 3): q = x - w / 2 + w * i / 4; k.line([g(q, foot - 2), g(q, foot - h + w * .5 * .62 * (1 - math.sin(math.pi * i / 4)) + 2)], c((104, 68, 46), m), 1.3)
    for v in (.24, .72): k.line([g(x - w / 2 + 3, foot - h * v), g(x + w * .30, foot - h * v)], c((74, 60, 56), m), 3.2 * w / 100)
    p = g(x + w * .36, foot - h * .45); k.circle(*p, max(1.6, 4.4 * w / 100), (214, 172, 92) if dark > .8 else c((214, 172, 92)), w=1.2); k.done(); return im
def s_run(t):
    """she runs over the last clouds, each comes up in time and sinks under her; the crane flies beside; the library is near"""
    r = runner(); u = key(t, (.75, 0), (5.7, 1)); u = .5 * u + .5 * min(1, max(0, (t - .75) / 4.95)); cam = 820 * u; x0 = 330 + 172 * u
    im = Image.open(f"{sc.P}/{op.F}sky.webp").convert("RGB").resize((W, H), Image.BICUBIC, box=(x0, 110, x0 + 1340, 110 + 753.75)).convert("RGBA"); im = fog(im, t + 30, .34, low=.4, c=(255, 244, 240)); lay(im, op.low_clouds(), T(-700 - cam * .5 + t * 9, 520) @ S(1.05, .8))
    x, y = r.at(t)
    # the porch of the library
    dx = DECKX - 66 - cam
    if dx < W:
        im.alpha_composite(porch().crop((0, 0, min(1100, int(W - dx) + 1), 720)), (max(0, round(dx)), 0)) if dx >= 0 else None; q = dx + 640; k = Paper(im); k.poly(arch(q, 566, 196, 372), (116, 78, 52), w=2.5); k.done(); light_in(im, q, 566, 164, 352, 1.); glow(im, q, 420, 150, (255, 232, 176), .35 + .04 * math.sin(t * 2.1)); wooden(im, (max(0, round(dx + 520)), 566, max(1, min(W, round(dx + 760))), 572), 7, (232, 196, 140)) if dx + 540 < W else None
    # the crane
    c = lambda s: r.at(s)[0]; cx = follow(c, t, 3.4, .8) + 205 + 24 * math.sin(t * .9); cy = 214 + 24 * math.sin(t * 1.25) - 30 * ease(t, 4.8, 6.4); crane(im, cx - cam, cy, 128, t, -.05 + .05 * math.cos(t * 1.25), 2.3)
    fronts = []
    for i in range(N):
        X = X0 + 258 * i - cam
        if not -260 < X < W + 260 or t < when(i) - 2: continue
        sk = hold_(t - when(i), t - left(i)); p = op.cloud(1 + i % 2); a = p.a; z = .74; w = 420 * z; h_, w_ = a.shape[:2]
        if abs(sk) > .3: yy, xx = np.mgrid[0:h_, 0:w_]; m = np.exp(-((xx + p.x - 214) / 74) ** 2); a = rig.warp(a, 0, m * (1 - yy / h_) * sk * .85 / z - (1 - m) * .06 * sk)
        M = T(X + 4 - w / 2, cloud_y(i, t) - 34 + sk * .45) @ S(z, z) @ T(p.x, p.y); lay(im, a, M)
        if when(i) < t < left(i) or i == 0 and t < left(0): b = a.copy(); b[:round(h_ * .26)] = 0; e = slice(round(h_ * .26), round(h_ * .42)); b[e] *= np.linspace(0, 1, e.stop - e.start)[:, None, None]; fronts.append((b, M))
    if not r.fly(t): shadow(im, x + 5 - cam, y + 2, 42, 6, .20)
    r.draw(im, t, cam, wink=(.5, 6.2))
    for i in range(1, N): im = alive.puff(im, X0 + 258 * i - cam, cloud_y(i, t) + 4, t - when(i), .55, (255, 250, 250), 5, 4 + i, .9)
    [lay(im, b, M) for b, M in fronts]; return fog(im, t + 40, .16, v=50, low=.8, c=(255, 244, 240))

# ---------- 2: ten doors
LOW, UP, TEN = [330, 470, 610, 750], [750, 610, 470, 330, 190], 1040
OPEN = [(x, 620, 88, 214, 2.7 + .36 * i) for i, x in enumerate(LOW)] + [(x, 352, 84, 196, 4.14 + .36 * i) for i, x in enumerate(UP)] + [(TEN, 620, 190, 410, 6.35)]
def books(im, box, seed):
    x0, y0, x1, y1 = box; r = np.random.default_rng(seed); d = ImageDraw.Draw(im); d.rectangle(box, fill=(84, 60, 48, 255), outline=(*INK, 255), width=2); n = max(1, round((y1 - y0) / 46)); s = (y1 - y0) / n
    for i in range(n):
        x = x0 + 4; foot = y0 + s * (i + 1) - 5
        while x < x1 - 9:
            w = int(r.integers(6, 12)); h = s * r.uniform(.56, .80); c = [(150, 72, 62), (86, 106, 128), (178, 142, 88), (96, 122, 98), (132, 98, 78), (196, 176, 138)][r.integers(0, 6)]
            if x + w < x1 - 3 and r.random() > .08: d.rectangle((x, foot - h, x + w, foot), fill=(*c, 255), outline=(*INK, 255), width=1)
            x += w + 1
        d.rectangle((x0, foot, x1, foot + 5), fill=(168, 122, 80, 255), outline=(*INK, 255), width=1)
@once
def hall():
    im = Image.new("RGBA", (W, H), (150, 116, 84, 255)); r = lambda b, *a: wooden(im, b, *a)
    for i in range(23): r((i * 56, 0, i * 56 + 58, 624), 100 + i, (176 + 5 * (i % 3), 136 + 4 * (i % 3), 96))
    books(im, (32, 172, 116, 340), 11); books(im, (20, 440, 118, 616), 12); books(im, (1184, 250, 1268, 616), 13)
    r((0, 0, W, 44), 130, (134, 94, 62)); r((0, 352, 868, 384), 131, (150, 106, 70)); r((0, 380, 868, 394), 132, (112, 78, 52)); r((856, 44, 894, 624), 133, (134, 94, 62))
    for i, y in enumerate((620, 642, 668, 698)): r((-4, y, W + 4, (642, 668, 698, 730)[i]), 150 + i, (186 - 6 * i, 142 - 5 * i, 98 - 4 * i))
    return im
@once
def rail2():
    im = Image.new("RGBA", (W, H)); [wooden(im, (x, 304, x + 9, 352), 160 + x % 5, (150, 108, 72)) for x in range(8, 860, 27)]; wooden(im, (0, 294, 868, 308), 170, (198, 150, 100)); return im
@once
def runner2(): return Run([(.45, -70, 70), (1.7, 70, 205)], .182, lambda i, t: 640.)
def crane_flat(im, x, y, s, t, turn):
    """the crane turns round in the air: for a moment we see it from its narrow side"""
    a, b = Image.new("RGBA", (W, H), (255, 255, 255, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 255)); crane(a, 640, 360, s, t, 0., 2.8, left=turn < 0); crane(b, 640, 360, s, t, 0., 2.8, left=turn < 0); q = [np.asarray(v.convert("RGB").crop((540, 260, 740, 460)), "float32") / 255 for v in (a, b)]; al = (1 - (q[0] - q[1]).mean(-1)).clip(0, 1); p = np.dstack([q[1], al]).astype("float32"); k = max(.16, abs(turn)); return lay(im, p, T(x, y) @ S(k, 1) @ T(-100, -100))
def s_doors(t):
    """the crane flies along the doors and they open one after another; the light comes out of each; the tenth is the largest"""
    ops = [key(t, (a, 0), (a + (.62 if i < 9 else 1.1), 1)) for i, (*_, a) in enumerate(OPEN)]; k = (sum(ops[:9]) * .055 + ops[9] * .5); lit = np.array([.50, .50, .64]) * (1 - k) + np.array([1.02, .98, .92]) * k
    a = np.asarray(hall().convert("RGB"), "float32") * lit; im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); r = runner2(); dk = .56 + .44 * k
    for (x, y, w, h, _), o in zip(OPEN, ops):
        if o > 0: glow(im, x, y - h * .5, w * 1.5, (255, 216, 150), .26 * o)
        door(im, x, y, w, h, o, (158, 104, 66) if w < 100 else (150, 84, 60), dk)
        if o > 0 and y > 600:                                                      # the light lies on the floor
            q = Image.new("L", (W, H)); ImageDraw.Draw(q).polygon([(x - w * .46, y + 1), (x + w * .46, y + 1), (x + w * .95, H + 20), (x - w * .75, H + 20)], fill=round(150 * o)); q = q.filter(ImageFilter.GaussianBlur(7)); m = np.asarray(q, "float32") / 255; m[:y] = 0; d = np.asarray(im.convert("RGB"), "float32"); im = Image.fromarray((d + (np.array([255, 236, 190]) - d) * (m * .62)[..., None]).clip(0, 255).astype("uint8")).convert("RGBA")
    q = np.asarray(rail2(), "float32") / 255; q = q * np.array([*lit.clip(0, 1), 1]); q[..., :3] *= q[..., 3:]; lay(im, q.astype("float32"), T(0, 0))
    x, y = r.at(t); shadow(im, x + 3, 642, 24, 4, .24) if not r.fly(t) else None; r.draw(im, t, wink=(3.4, 5.6, 7.6), wind=.35, c=(lit * .9 + .1).clip(0, 1))
    P = [(0, (-60, 470)), (1.6, (130, 400)), (2.6, (290, 470))] + [(a + .1, (x, y - h * .56)) for x, y, w, h, a in OPEN[:4]] + [(a + .1, (x, y - h * .62)) for x, y, w, h, a in OPEN[4:9]] + [(6.4, (760, 230)), (7.3, (930, 300)), (9.6, (980, 330))]
    i = max(j for j, p in enumerate(P) if p[0] <= t); i = min(i, len(P) - 2); g = lambda j: np.array(P[min(len(P) - 1, max(0, j))][1], float); T0 = lambda j: P[min(len(P) - 1, max(0, j))][0]; u = (t - T0(i)) / (T0(i + 1) - T0(i)); d = T0(i + 1) - T0(i)
    v = lambda j: (g(j + 1) - g(j - 1)) / max(.2, T0(j + 1) - T0(j - 1)); p = (2 * u ** 3 - 3 * u * u + 1) * g(i) + (u ** 3 - 2 * u * u + u) * d * v(i) + (3 * u * u - 2 * u ** 3) * g(i + 1) + (u ** 3 - u * u) * d * v(i + 1); sp = (6 * u * u - 6 * u) * g(i) / d + (3 * u * u - 4 * u + 1) * v(i) + (6 * u - 6 * u * u) * g(i + 1) / d + (3 * u * u - 2 * u) * v(i + 1)
    glow(im, *p, 34, (255, 246, 220), .30); turn = max(-1, min(1, sp[0] / 160)); o = Image.new("RGBA", (W, H), (236, 236, 240, 0)); crane_flat(im, p[0], p[1] + 4 * math.sin(t * 3), 74, t, turn)
    z = 1 + .05 * ease(t, 1.5, 8.5); w, h = W / z, H / z; ox, oy = (W - w) * .62, (H - h) * .7; return im.resize((W, H), Image.BICUBIC, box=(ox, oy, ox + w, oy + h)).convert("RGBA")

# ---------- 3: the picture
PX, PY, PS = 862, 330, 400
WIN = [(131, 262, 180, 322), (336, 262, 388, 322)]
@once
def home_im():
    """the little house of the page from the opening: the same drawing, in an evening light"""
    a = np.asarray(part(op.F + "home").convert("RGB").resize((800, 800), Image.LANCZOS), "float32") / 255; y = np.linspace(0, 1, 800)[:, None, None]; c = np.array([.80, .82, .97]) * (1 - y) + np.array([1.0, .92, .84]) * y; return a * c
@once
def room():
    """a quiet wall of boards, twice the size of the frame of a film"""
    im = Image.new("RGBA", (2000, 1125)); [wooden(im, (i * 104, 0, i * 104 + 106, 900), 200 + i, (206 + 4 * (i % 3), 172 + 3 * (i % 3), 130)) for i in range(20)]; wooden(im, (0, 890, 2000, 930), 230, (158, 112, 74)); wooden(im, (0, 926, 2000, 1125), 231, (176, 130, 88)); return im
def wall(cam):
    x, y = cam(-360, -200); k = cam.z; return room().resize((W, H), Image.BICUBIC, box=(-x / k, -y / k, (W - x) / k, (H - y) / k)).convert("RGBA")
def painting(im, cam, t, clear, lamp):
    """clear 0..1: the Fog on the picture goes away from the place she touches; lamp 0..1: the light in the windows"""
    n = 400; a = np.asarray(Image.fromarray((home_im() * 255).astype("uint8")).resize((n, n), Image.LANCZOS), "float32") / 255; yy, xx = np.mgrid[0:n, 0:n].astype("float32"); f = 512 / n
    if lamp > 0:
        m = np.zeros((n, n), "float32")
        for x0, y0, x1, y1 in WIN: m = np.maximum(m, ((xx * f > x0) & (xx * f < x1) & (yy * f > y0) & (yy * f < y1)) * 1.)
        lum = a.mean(-1); pane = ndimage.gaussian_filter(m * (lum > .55), .5); fl = lamp * (1 + .03 * math.sin(t * 5.1) + .02 * math.sin(t * 8.3)); a = a * (1 - pane[..., None] * fl) + np.array([1., .86, .48]) * pane[..., None] * fl; g = ndimage.gaussian_filter(m, 20) * 1.1 + ndimage.gaussian_filter(m, 7) * .35; a = 1 - (1 - a) * (1 - np.array([1., .74, .34]) * (g * .55 * fl)[..., None]); step = np.exp(-((xx * f - 254) / 40) ** 2 - ((yy * f - 386) / 16) ** 2); a = 1 - (1 - a) * (1 - np.array([1., .8, .45]) * (step * .30 * fl)[..., None])
    q = op.tile(3); q = np.asarray(Image.fromarray(np.roll(q, int(t * 5), 1)[:192, :192]).resize((n, n), Image.BICUBIC)); d = np.hypot(xx + 10, yy - 262) / n; m = 1 - np.clip((clear * 1.75 - d - .34 * (q - .5) + .06) / .34, 0, 1); m = m * m * (3 - 2 * m); c = np.array([.90, .885, .92]) + ((q - .5) * .10)[..., None]; m = m * (.93 + .1 * (q - .5)) ; a = a * (1 - m[..., None]) + c * m[..., None]
    z = cam.z * PS / n; X, Y = cam(PX - PS / 2, PY - PS / 2); b = 26 * cam.z; x0, y0, x1, y1 = X - b, Y - b, X + PS * cam.z + b, Y + PS * cam.z + b; s = Image.new("RGBA", (W, H)); ImageDraw.Draw(s).rectangle((x0 + 8, y0 + 12, x1 + 10, y1 + 16), fill=(60, 40, 30, 90)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(9)))
    if lamp > 0: glow(im, *cam(PX, PY + 20), 330 * cam.z, (255, 222, 160), .22 * lamp)
    k = Paper(im); [k.poly(p, c, w=1.8) for p, c in (([(x0, y0), (x1, y0), (x1 - b, y0 + b), (x0 + b, y0 + b)], (184, 132, 82)), ([(x0, y1), (x1, y1), (x1 - b, y1 - b), (x0 + b, y1 - b)], (150, 102, 64)), ([(x0, y0), (x0 + b, y0 + b), (x0 + b, y1 - b), (x0, y1)], (170, 120, 76)), ([(x1, y0), (x1 - b, y0 + b), (x1 - b, y1 - b), (x1, y1)], (160, 112, 70)))]; k.done()
    return lay(im, np.dstack([a.clip(0, 1), np.ones((n, n))]).astype("float32"), T(X, Y) @ S(z, z))
def s_picture(t):
    """behind the tenth door there is a picture in the Fog. She touches it and the Fog goes: her home, with a light in the window"""
    u = key(t, (4.6, 0), (7.6, 1)); cam = op.Cam(640 + 112 * u, 372 - 22 * u, 1.02 + .02 * math.sin(t * .3) + .28 * u); im = wall(cam); cl = key(t, (2.35, 0), (5.3, 1)); lamp = key(t, (5.4, 0), (6.7, 1)); painting(im, cam, t, cl, lamp); x = 404; up = key(t, (1.35, 0), (2.25, 1), (7.0, 1), (7.9, .0)); see = key(t, (.5, 0), (.95, 1))
    R_ = (x + 146 + 96 * up, 640 - 262 * up + 2 * math.sin(t * 1.4)); joy = key(t, (5.8, 0), (6.8, 1)); g = .5 * gust(t, 430, .1)
    if up < .03: R_ = None
    op.aya(im, cam, t, x=x, right=R_, pose={"_look": (.95 * see, .4 * (1 - see) + .12 * see), "_turn": .8 * see, "_flat": 1 - joy, "_oh": .5 * key(t, (2.6, 0), (3.2, 1), (4.9, 1), (5.6, 0)), "_open": .45 * joy, "_lid": blink(t, 1.2, 3.7, 6.0, 8.3), "head": .05 * see + .03 * joy, "_hair": 3 * g, "_tail": 5 * g, "body": (0, 0, -3 * joy, 1, 1 + .008 * math.sin(t * 2))})
    a = np.asarray(im.convert("RGB"), "float32"); k = np.array([.90, .89, .97]) * (1 - lamp) + np.array([1.03, .985, .92]) * lamp; return Image.fromarray((a * k).clip(0, 255).astype("uint8")).convert("RGBA")

# ---------- 4: one note
@once
def night():
    """the pass at night without its lights: every warm spot becomes blue and quiet"""
    a = np.asarray(part(F + "snow").convert("RGB"), "float32") / 255; warm = np.clip((a[..., 0] - a[..., 2] + .02) * 4, 0, 1); warm = ndimage.gaussian_filter(ndimage.maximum_filter(warm, 7), 5); l = a.mean(-1); l = l * (1 - warm) + np.minimum(l, .36) * warm; c = np.array([.66, .78, 1.02]); b = l[..., None] * c * .80 + np.array([.03, .05, .10]); b = b * .75 + a * np.array([.55, .62, .85]) * .25 * (1 - warm[..., None]) + b * .25 * warm[..., None]; return Image.fromarray((b * 255).clip(0, 255).astype("uint8"))
FLAKES = [(np.random.default_rng(70 + i), v, s, n) for i, (v, s, n) in enumerate(((120, 1.3, 150), (230, 2.2, 90), (400, 3.8, 34)))]
SEEDS = [(r.uniform(0, 1500, n), r.uniform(0, 900, n), r.uniform(0, 6.3, n), r.uniform(.7, 1.3, n)) for r, v, s, n in FLAKES]
@once
def deep():
    """the same pass seen from high above: a tall sky over it"""
    a = np.asarray(night(), "float32"); top = a[:240][::-1]; top = np.dstack([ndimage.gaussian_filter(top[..., i], (30, 60)) for i in range(3)]); f = np.linspace(0, 1, 90)[:, None, None]; b = np.concatenate([top, a]); lo = np.dstack([ndimage.gaussian_filter(b[..., i], (30, 60)) for i in range(3)]); b[240:330] = lo[240:330] * (1 - f) + b[240:330] * f; return Image.fromarray(b.clip(0, 255).astype("uint8"))
def snowing(im, t, k=1., box=None, c=(240, 244, 255)):
    """snow in one wind, three depths"""
    o = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(o)
    for (r, v, s, n), (xs, ys, ph, q) in zip(FLAKES, SEEDS):
        for x, y, p, e in zip(xs, ys, ph, q): X = (x + t * v * e) % 1500 - 100; Y = (y + t * v * .42 * e + 14 * math.sin(t * 1.3 + p)) % 900 - 60; z = s * e; d.ellipse(((X - z) * 2, (Y - z) * 2, (X + z) * 2, (Y + z) * 2), fill=round((210 if s < 3 else 130) * k))
    o = o.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.9))
    if box: m = Image.new("L", (W, H)); ImageDraw.Draw(m).rectangle(box, fill=255); o = ImageChops.multiply(o, m)
    im.paste(c, (0, 0), o); return im
def s_note(t):
    """a small bell in the window rings once by itself. She listens and looks out: it is snowing far below"""
    u = ease(t, .5, 5.5); cam = op.Cam(640 + 20 * u, 340, 1.10 + .06 * u); im = wall(cam); a, b = cam(700, 60), cam(1090, 560); box = tuple(round(v) for v in (*a, *b)); w, h = box[2] - box[0], box[3] - box[1]
    n = night().resize((w, h), Image.BICUBIC, box=(640, 120, 640 + 640 * w / h * .78, 760)).convert("RGBA"); im.paste(n, box[:2]); q = im.copy(); q = fog(q, t + 3, .55, c=(190, 204, 232), v=80); snowing(q, t + 3, .9); im.paste(q.crop(box), box[:2]); k = Paper(im); e = 20 * cam.z
    for p in ((box[0] - e, box[1] - e, box[2] + e, box[1]), (box[0] - e, box[3], box[2] + e, box[3] + e * 1.5), (box[0] - e, box[1] - e, box[0], box[3] + e), (box[2], box[1] - e, box[2] + e, box[3] + e)): wooden(im, p, 240 + round(p[0]) % 2, (150, 104, 68))
    # the bell on its cord
    ring = 1.35; sw = -.05 + .03 * math.sin(t * 1.5) + (.42 * math.exp(-.85 * (t - ring)) * math.sin(3.9 * (t - ring)) if t > ring else 0); hx, hy = cam(895, 62); L = 128 * cam.z; bx, by = hx + L * math.sin(sw), hy + L * math.cos(sw); gl = key(t, (ring, 0), (ring + .35, 1), (ring + 2.6, 0)); glow(im, bx, by + 30, 120 + 60 * gl, (255, 226, 156), .55 * gl); k = Ink(im); z = cam.z * 1.0; sb = sw * 1.25; f = lambda x, y: (bx + (x * math.cos(sb) - y * -math.sin(sb)) * z, by + (-x * math.sin(sb) + y * math.cos(sb)) * z); k.line([(hx, hy), (bx, by)], (120, 62, 52), 3.2)
    cl = sb - .55 * (.42 * math.exp(-.85 * (t - ring)) * math.sin(3.9 * (t - ring) + 1.2) if t > ring else 0); k.line([f(0, 30), f(46 * math.sin(cl - sb) * 1.2, 66)], (92, 66, 40), 3); k.circle(*f(46 * math.sin(cl - sb) * 1.2, 68), 7 * z, (150, 108, 56), w=2)
    pts = [(-9, 0), (-20, 8), (-26, 26), (-29, 44), (-38, 58), (38, 58), (29, 44), (26, 26), (20, 8), (9, 0)]; k.poly([f(*p) for p in pts], (222, 176, 92), w=2.4); k.poly([f(*p) for p in ((-14, 10), (-19, 28), (-21, 44), (-13, 44), (-10, 26), (-7, 10))], (246, 214, 142), None); k.line([f(-31, 48), f(31, 48)], (150, 108, 56), 2); k.circle(*f(0, -5), 6 * z, (190, 144, 74), w=2); k.done()
    x = 430; hear = key(t, (ring + .12, 0), (ring + .42, 1), (3.5, 1), (4.0, .82)); out = key(t, (3.6, 0), (4.1, 1)); g = .4 * gust(t, 430, .1); op.aya(im, cam, t, x=x, pose={"_look": (.95 * hear, .35 * (1 - hear) - .75 * hear * (1 - out) + .55 * out), "_turn": .75 * hear, "_nod": -.45 * hear * (1 - out) + .35 * out, "_flat": key(t, (1.4, 0), (1.8, 1)) * .8, "_oh": .6 * key(t, (1.6, 0), (1.95, 1), (4.6, 1), (5.4, .6)), "_lid": blink(t, .6, 3.55, 5.2), "head": .06 * hear - .02 * out, "_hair": 3 * g, "_tail": 4 * g, "body": (0, 0, 2 * settle(t, ring + .2, 1, 1.2, 3), 1, 1 + .009 * math.sin(t * 2))})
    a = np.asarray(im.convert("RGB"), "float32") * np.array([.97, .955, .97]); return Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")

# ---------- 5: a lantern in the snowstorm
@once
def girl():
    """the girl far below without her lantern and the arm that holds it"""
    a = pre(part(F + "runa")).copy(); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; a[(x < 128) & (y > 210) & (y < 560) & (x < 60 + .22 * (y - 210) * 0 + 62)] = 0; return a
@once
def lamp_im(): a = pre(part(F + "runa")); return a[385:535, 0:118].copy()
@once
def watcher(): return Run([(99, 250, 251)], .335, lambda i, t: 566.)
def s_lantern(t):
    """deep below in the snowstorm somebody waves a lantern. Aya stands on the edge, the crane is with her"""
    u = ease(t, 1, 9); z = 1 + .10 * u; w, h = 1920 / z * .92, 1080 / z * .92; ox, oy = (1920 - w) * .5 + 60 * u, 62 * u; im = deep().resize((W, H), Image.BICUBIC, box=(ox, oy, ox + w, oy + h)).convert("RGBA"); im = fog(im, t * 1.5 + 5, .62, c=(172, 188, 222), v=90); m = W / w; gx, gy = (1180 - ox) * m, (930 - oy) * m; s = .092 * z
    # the small figure and its light: it waves, and the snow hides it now and then
    see = key(t, (1.5, 0), (2.4, 1)); wv = math.sin((t - 2.2) * 2.5) * key(t, (2.2, 0), (2.8, 1)); a = 1.15 + .55 * wv; sx, sy = gx - 14 * s * 1. - 6, gy - 590 * s; L = 250 * s; hx, hy = sx - L * math.sin(a), sy - L * math.cos(a) * 1.; q = girl() * np.array([.42, .50, .70, 1.]); lay(im, (q * see * .95).astype("float32"), T(gx - 190 * s, gy - 880 * s) @ S(s, s))
    k = Paper(im, see * .95); k.line([(sx, sy), (sx + (hx - sx) * .55, sy + (hy - sy) * .5 + 2), (hx, hy)], (36, 56, 74), 5.4 * z); k.done(); fl = see * (.80 + .12 * math.sin(t * 6.3) + .08 * math.sin(t * 9.7 + 1)) * (.62 + .38 * math.sin(t * 1.15 + .4) ** 2); lx, ly = hx + 3 * math.sin(t * 4), hy + 13; glow(im, lx, ly, 120, (255, 206, 128), .30 * fl); glow(im, lx, ly, 44, (255, 216, 140), .80 * fl); k = Paper(im, see); k.box(lx - 5, ly - 7, lx + 5, ly + 7, (255, 240, 190), 2, (96, 70, 48), 1.4); k.done()
    im = fog(im, t * 1.6 + 25, .34, c=(188, 202, 232), v=130, low=.3); glow(im, lx, ly, 86, (255, 210, 134), .34 * fl); glow(im, lx, ly, 26, (255, 236, 180), .85 * fl); snowing(im, t * 1.35, .95); snowing(im, t * 1.5 + 41, .75)
    # the edge of the library, she and the crane
    d = op.deck() * np.array([.66, .66, .82, 1.]); lay(im, d.astype("float32"), T(-28, 566 - 170)); r = watcher(); shadow(im, 254, 569, 44, 6, .3); r.draw(im, t, wink=(1.1, 4.4, 7.4), wind=1.7, c=(.80, .78, .90), still=.9)
    glow(im, -30, 380, 300, (255, 214, 150), .30); hang = 7 * math.sin(t * 1.3); go = key(t, (5.2, 0), (8.6, 1)); crane(im, 408 + 9 * math.sin(t * .8) + 235 * go, 290 + hang + 105 * go * go, 104 - 40 * go, t, -.10 + .03 * math.sin(t) + .20 * math.sin(math.pi * go), 2.5)
    return fog(im, t * 1.7 + 50, .16, c=(206, 216, 240), v=170, low=.5)

SHOTS = op.veiled("story-1-end", dict(run=s_run, doors=s_doors, picture=s_picture, note=s_note, lantern=s_lantern))
POSTER = {"story-1-end": "picture"}
AI = {}
