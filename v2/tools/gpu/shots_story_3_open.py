"""The opening of the third season (v2/STORY.md): the city without letters, the band that cannot play, the letter A that is warm, the door that knows its owner.
Pictures in parts/: sound-* are Mio, Dana and Sol from the game. The street comes from the finale of the second season."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import crowd, puppets, rig
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle
F = "story-3-open/parts/"
Paper, fog, crane, Cam, wooden = op.Paper, op.fog, op.crane, op.Cam, op.wooden
DUSK = (120, 112, 168); NIGHT = np.array([.80, .76, .90])

# ---------- the people of the city
def lantern(im, x, y, s, t, a=1.):
    """a hand lantern with a small warm light"""
    k = Paper(im); k.line([(x, y - 11 * s), (x, y - 4 * s)], (60, 48, 50), 2 * s); k.poly([(x - 7 * s, y - 4 * s), (x + 7 * s, y - 4 * s), (x + 8 * s, y + 14 * s), (x - 8 * s, y + 14 * s)], (255, 236, 176), (74, 56, 52), 1.8 * s); k.poly([(x - 9 * s, y - 3 * s), (x + 9 * s, y - 3 * s), (x, y - 11 * s)], (74, 56, 52), None); k.done(); v = a * (.92 + .08 * math.sin(t * 6 + x)); glow(im, x, y + 5 * s, 88 * s, (255, 210, 134), .42 * v); return glow(im, x, y + 5 * s, 24 * s, (255, 234, 180), .7 * v)
def curve(P, n=9):
    """a smooth closed line through the points"""
    P = np.asarray(P, float); o = []
    for i in range(len(P)): a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]; u = (np.arange(n) / n)[:, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return [tuple(v) for v in np.concatenate(o)]
def person(im, x, y, s, t, coat, hat, side=1, step=0., lift=0., turn=0., shawl=None):
    """somebody of the city seen from behind: a coat and a hat, or an old lady in a shawl and a kerchief; a lantern in the hand. s = 1 is 150 points high"""
    w = math.sin(math.pi * step); b = -2.5 * abs(w); dk = lambda c, m: tuple(int(v * m) for v in c); shadow(im, x + 3 * s, y, 30 * s, 5 * s, .32); f = lambda u, v: (x + (u + 1.8 * w * (-v / 150)) * s, y + (v + b) * s); C = lambda *P: curve([f(*v) for v in P]); lw = lambda v: max(1.1, v * s ** .3)
    ax, ay = side * (29 + 9 * lift), -60 - 42 * lift; lx, ly = f(ax, ay + 19); glow(im, lx, ly, 95 * s ** .8, (255, 210, 134), .34 if s < 2 else .10); was = im.copy() if shawl else None; k = Paper(im); sw = 2 * w + 1.2 * math.sin(t * 1.3 + x)
    for d in (-1, 1): up = max(0, d * w) * 5; k.poly(C((d * 9 - 7, -14 - up), (d * 9 + 7, -14 - up), (d * 9 + 8, -1 - up), (d * 9, 1 - up), (d * 9 - 8, -1 - up)), (66, 48, 46), w=lw(1.5))
    k.poly(C((-12, -106), (12, -106), (19, -84), (22, -50), (28 + sw, -13), (12 + sw, -8), (-12 + sw, -8), (-28 + sw, -13), (-22, -50), (-19, -84)), coat, w=lw(1.8))
    for u in ((-9, -8, -15), (0, 1, 1), (9, 9, 16)): k.line([f(u[0], -66), f(u[1], -38), f(u[2] + sw * .8, -15)], dk(coat, .72), lw(1.2))
    sx = side * 17; k.poly(C((sx - side * 5, -100), (sx + side * 5, -96), (ax + side * 5, (ay - 90) / 2 + 4), (ax + side * 5, ay + 2), (ax - side * 5, ay + 3), (sx - side * 1, (ay - 84) / 2 + 6)), dk(coat, .88), w=lw(1.7)); k.circle(*f(ax, ay + 5), 4.6 * s, (226, 184, 160), w=lw(1.3)); q = turn * 4
    if shawl:
        k.poly(C((-9, -114), (9, -114), (22, -102), (28, -80), (25, -66), (12, -56), (0, -47), (-12, -56), (-25, -66), (-28, -80), (-22, -102)), shawl, w=lw(1.8)); red = (168, 82, 66)
        for v in range(-24, 25, 6): m = -48 - abs(v) * .72; k.line([f(v, m - 1), f(v + sw * .4, m + 6)], dk(shawl, .74), lw(1.3))
        k.line([f(-23, -73), f(-11, -64), f(0, -56), f(11, -64), f(23, -73)], red, lw(1.7)); [k.line([f(d * 16, -100), f(d * 13, -82), f(d * 6, -66)], dk(shawl, .78), lw(1.1)) for d in (-1, 1)]
        k.poly(C((q - 4, -112), (q + 4, -112), (q + 10, -95), (q, -91), (q - 10, -95)), dk(hat, .84), w=lw(1.5)); k.poly(C((q, -149), (q + 13, -144), (q + 18, -129), (q + 13, -114), (q, -108), (q - 13, -114), (q - 18, -129), (q - 13, -144)), hat, w=lw(1.8)); k.poly([f(q + 13, -143), *C((q + 13, -144), (q + 18, -129), (q + 13, -114), (q + 2, -108), (q + 10, -122))[3:30]], dk(hat, .86), None)
        for u, v, z in ((-9, -141, 1), (6, -143, .9), (13, -132, .8), (-13, -127, .9), (-1, -130, 1.1), (8, -121, .9), (-7, -117, .8)):
            [k.circle(*f(q + u + 2.1 * z * math.cos(m * 1.257), v + 2.1 * z * math.sin(m * 1.257)), 1.25 * z * s, (244, 214, 170), None) for m in range(5)]; k.circle(*f(q + u, v), 1.1 * z * s, (214, 150, 70), None); k.line([f(q + u + 3.6 * z, v + 2), f(q + u + 5.2 * z, v + 3.4)], (96, 116, 84), lw(1.3))
        for u in (-10, -4, 4, 10): k.line([f(q + u * .25, -112), f(q + u * .8, -117 - abs(10 - abs(u)) * .5)], dk(hat, .66), lw(1.0))
        k.circle(*f(q, -111), 3.2 * s, dk(hat, .92), w=lw(1.3)); [k.line([f(q + u * .3, -107), f(q + u, -97)], dk(hat, .62), lw(1.0)) for u in (-5, 0, 5)]
        for u in range(-24, 25, 8): k.circle(*f(u + sw * .9, -18 + abs(u) * .04), 1.7 * s, (226, 176, 120), None); k.circle(*f(u + 4 + sw * .9, -21), 1.0 * s, (236, 214, 176), None) if u < 24 else None
        k.line([f(-26 + sw, -26), f(0 + sw, -25), f(26 + sw, -26)], dk(coat, 1.35), lw(1.4)); [k.line([f(d * 25, -84), f(d * 19, -68), f(d * 9, -59)], dk(shawl, .82), lw(1.0)) for d in (-1, 1)]
    else:
        k.poly(C((q - 13, -124), (q + 13, -124), (q + 12, -111), (q, -106), (q - 12, -111)), (62, 48, 50), w=lw(1.6)); k.poly(C((-13, -110), (0, -106), (13, -110), (15, -101), (0, -96), (-15, -101)), dk(coat, 1.2), w=lw(1.6)); k.poly(C((q - 12, -126), (q - 11, -142), (q - 3, -147), (q + 5, -146), (q + 12, -141), (q + 12, -126)), hat, w=lw(1.6)); k.poly(C((q - 21, -124), (q, -128), (q + 21, -124), (q + 14, -119), (q, -118), (q - 14, -119)), dk(hat, .9), w=lw(1.5))
    k.done(); im = grain(im, was, .10) if shawl else im; return lantern(im, lx, ly, s ** .9 * .95, t, .75 if s < 2 else .30)
@once
def speck(): return ndimage.gaussian_filter(np.random.default_rng(9).normal(0, 1, (H, W)), 1.0).astype("float32")
def grain(im, before, k=.2):
    """the grain of paper on all that has been painted since `before`"""
    a = np.asarray(im.convert("RGB"), "float32"); b = np.asarray(before.convert("RGB"), "float32"); m = np.clip(np.abs(a - b).max(-1) / 24, 0, 1)[..., None]; n = speck(); return Image.fromarray((a * (1 + n[..., None] * k * m)).clip(0, 255).astype("uint8")).convert("RGBA")

# ---------- 1: the street
WALK = [((176, 636), (300, 566), .95, 1., (112, 84, 78), (82, 62, 70)), ((770, 512), (850, 524), .52, 1., (84, 104, 100), (62, 72, 78)), ((566, 492), (520, 500), .40, -1, (128, 106, 76), (84, 66, 58)), ((1120, 640), (980, 584), 1., -1, (78, 88, 122), (58, 62, 84))]
def s_street(t):
    """the letters lie on the stones; people with small lanterns go from door to door and cannot read the signs"""
    im = e2.s_city(60 + t); d = sorted(range(4), key=lambda i: WALK[i][0][1])
    for i in d:
        (x0, y0), (x1, y1), s, side, coat, hat = WALK[i]; a = .3 + .35 * i; u = key(t, (a, 0), (a + 2.8, 1)); go = u * math.dist((x0, y0), (x1, y1)) / (24 * s); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; s = s * (y - 440) / (y0 - 440) * 1.0 if i in (0, 3) else s; look = key(t, (a + 2.9, 0), (a + 3.5, 1), (a + 5.0, 1), (a + 5.6, .25)); no = math.sin((t - a - 4.0) * 7) * key(t, (a + 4.0, 0), (a + 4.2, 1), (a + 5.0, 1), (a + 5.2, 0))
        im = person(im, x, y, s * 1.05, t, coat, hat, side, go, look, no)
    im = fog(im, t * .7 + 20, .12, c=DUSK, v=40, low=.6); z = 1 + .06 * ease(t, .5, 8); w, h = W / z, H / z; return im.resize((W, H), Image.BICUBIC, box=((W - w) * .5, (H - h) * .8, (W - w) * .5 + w, (H - h) * .8 + h)).convert("RGBA")

# ---------- 2: the band
def street(box, blur=1.6):
    x0, y0, x1, y1 = box; return part(e2.F + "street").convert("RGB").resize((W, H), Image.BICUBIC, box=box).filter(ImageFilter.GaussianBlur(blur)).convert("RGBA")
@once
def cart():
    """the wagon of the orchestra: a striped roof, a board without a name, two wheels"""
    im = Image.new("RGBA", (W, H)); k = Paper(im)
    for x in (300, 812): k.poly([(x, 210), (x + 16, 210), (x + 16, 520), (x, 520)], (112, 76, 56), w=2.4)
    n = 9; x0, x1 = 262, 866
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; u, v = 312 + (816 - 312) * i / n, 312 + (816 - 312) * (i + 1) / n; k.poly([(u, 118), (v, 118), (b, 204), *[(b + (a - b) * j / 6, 204 + 17 * math.sin(math.pi * j / 6)) for j in range(7)], (a, 204)], (164, 76, 66) if i % 2 else (232, 208, 168), w=2.2)
    k.done(); wooden(im, (276, 470, 852, 560), 61, (138, 92, 64)); wooden(im, (276, 456, 852, 476), 62, (170, 118, 78)); k = Paper(im); k.poly([(430, 236), (700, 236), (700, 304), (430, 304)], (92, 60, 46), w=2.6); k.poly([(438, 244), (692, 244), (692, 296), (438, 296)], (54, 48, 74), (168, 122, 76), 2)
    for u in (470, 660): k.line([(u, 214), (u, 236)], (60, 44, 44), 3)
    for cx in (370, 760):
        k.circle(cx, 570, 62, (104, 70, 52), w=2.8); k.circle(cx, 570, 50, (74, 62, 88), w=2); [k.line([(cx, 570), (cx + 50 * math.cos(a), 570 + 50 * math.sin(a))], (128, 88, 62), 7) for a in np.arange(8) * math.pi / 4]; k.circle(cx, 570, 13, (170, 118, 78), w=2.2)
    k.done(); return im
def stand(im, x, y, t, g):
    """a music stand; the pages on it are white, the wind turns one"""
    k = Paper(im); k.line([(x, y), (x, y - 190)], (66, 54, 58), 5); [k.line([(x, y - 34), (x + d * 34, y)], (66, 54, 58), 4) for d in (-1, 1)]; k.poly([(x - 58, y - 196), (x + 58, y - 196), (x + 64, y - 186), (x - 64, y - 186)], (112, 76, 56), w=2)
    for d in (-1, 1): k.poly([(x, y - 192), (x + d * 54, y - 197), (x + d * 50, y - 276), (x, y - 268)], (246, 240, 226), w=1.9)
    a = math.pi * g; k.poly([(x, y - 192), (x + 53 * math.cos(a), y - 197 - 20 * math.sin(a)), (x + 49 * math.cos(a), y - 276 - 22 * math.sin(a)), (x, y - 268)], (252, 248, 236), w=1.8) if .01 < g < .99 else None; k.done(); return im
def s_band(t):
    """Mio, Dana and Sol stand at the wagon of the orchestra. The pages are white. Mio tries a beat, they look at each other"""
    u = ease(t, 0, 8); im = street((430 + 50 * u, 360 + 24 * u, 1500 - 10 * u, 961 - 10 * u)); im = fog(im, t * .6 + 8, .16, c=DUSK, v=36); shadow(im, 566, 634, 330, 16, .34); im.alpha_composite(cart()); [glow(im, 330 + 90 * i, 226 + 9 * math.sin(i * 1.1), 34, (255, 218, 142), .55 + .06 * math.sin(t * 3 + i)) for i in range(6)]; k = Paper(im); [k.circle(330 + 90 * i, 226 + 9 * math.sin(i * 1.1) + 1.5 * math.sin(t * 1.4 + i), 8, (255, 238, 186), (110, 76, 56), 1.4) for i in range(6)]; k.done()
    tap = sum(math.exp(-((t - b) / .07) ** 2) for b in (1.5, 1.9, 2.3)); pl = key(t, (1.1, 0), (1.4, 1), (2.5, 1), (2.9, 0)); mv = lambda X, Y: (0 * X, -14 * crowd.spot(X, Y, 150, 412, 34) * pl + 20 * tap * crowd.spot(X, Y, 150, 412, 34)); shadow(im, 566, 668, 200, 11, .34)
    crowd.group(im, F + "sound", (248, 470), 566, 676, 520, t, [[(0, "calm"), (2.75, "think")], [(0, "calm"), (3.2, "think")], [(0, "calm"), (3.7, "think")]], [(.8, 4.6, 6.6), (1.2, 4.9, 6.9), (.5, 5.4, 7.2)], move=mv, wind=.6)
    g = key(t, (4.0, 0), (4.9, 1)); im = stand(im, 962, 690, t, g); im = fog(im, t * .8 + 40, .10, c=(150, 138, 190), v=46, low=.8); return im

# ---------- 3: the letter is warm
def tile(im, x, y, s, a, warm, t, flat=1.):
    """the letter A of wood; when it is warm a light lives in it"""
    if warm > 0: glow(im, x, y, 2.1 * s, (255, 206, 124), .50 * warm * (1 + .05 * math.sin(t * 4))); glow(im, x, y, 1.0 * s, (255, 226, 160), .40 * warm)
    k = Paper(im); e2.letter(k, "A", x, y, s, a, flat, tuple(int(p + (q - p) * warm) for p, q in zip((226, 206, 164), (255, 236, 172)))); k.done(); return im
def s_pick(t):
    """Aya bends down and takes a letter from the stones: it is warm. Runa holds the light"""
    u = ease(t, 0, 7.5); dip = 236 * key(t, (.7, 0), (1.55, 1), (2.0, 1), (3.0, 0)); up = key(t, (2.0, 0), (3.0, 1)); warm = key(t, (3.1, 0), (4.6, 1)); cam = Cam(640, 350 - 10 * u, 1.05 + .06 * u); im = street((360 + 30 * u, 300 + 10 * u, 1400 + 30 * u, 885 + 10 * u), 2.4); im = fog(im, t * .6 + 28, .22, c=DUSK, v=36); X = 470; lt = .82 + .06 * math.sin(t * 5); fx, fy = cam(912, 1010); rh = 830 * cam.z; lx, ly = o2.lamp_at(fx, fy, rh, .03 * math.sin(t * 1.6)); glow(im, lx, ly, 420, (255, 214, 146), .34 * lt); see = key(t, (3.2, 0), (3.7, 1)); joy = key(t, (4.3, 0), (5.0, 1))
    o2.runa(im, fx, fy, rh, t, light=lt, look=(-.95, .9 * (1 - .3 * up)), lid=blink(t, .5, 3.1, 5.6), smile=joy, oh=.6 * key(t, (3.3, 0), (3.6, 1), (4.3, 1), (4.6, 0)), turn=-.7, nod=.8 - .3 * up, swing=.03 * math.sin(t * 1.6), wind=.4); glow(im, lx, ly, 120, (255, 214, 140), .30 * lt)
    hx, hy = X + 6, 520 + dip * 1.05 + 40 * key(t, (.7, 0), (1.5, 1), (2.1, 1), (2.9, 0)); s = 104; hold_ = t > 1.8; g0 = key(t, (.55, 0), (1.3, 1)); hand = lambda d: (X + d * (150 + (54 - 150) * g0), 640 + dip * .9 + (hy + 14 - 640 - dip * .9) * g0)
    def show(o): x, y = cam(hx, hy); tile(o, x, y, s * cam.z, .05 * math.sin(t * 1.3), warm, t) if hold_ else None
    op.aya(im, cam, t, x=X, foot=1010 + dip, left=hand(-1), right=hand(1), hold=show, lean=.02 * math.sin(math.pi * min(1, dip / 236)), pose={"_look": (.55 * see * key(t, (4.9, 0), (5.2, 1), (6.4, 1), (6.7, 0)), .95 - .55 * key(t, (4.9, 0), (5.2, 1), (6.4, 1), (6.7, 0)) * see), "_nod": 1. - .5 * key(t, (4.9, 0), (5.2, 1), (6.4, 1), (6.7, 0)), "_turn": .6 * key(t, (4.9, 0), (5.2, 1), (6.4, 1), (6.7, 0)), "_flat": 1 - joy, "_oh": .7 * key(t, (3.2, 0), (3.5, 1), (4.2, 1), (4.5, 0)), "_open": .5 * joy, "_lid": blink(t, .4, 1.5, 2.8, 4.8, 6.5), "_hair": 3 * gust(t, 430, .1) - .02 * dip})
    im = fog(im, t * .8 + 60, .08, c=(150, 138, 190), v=46, low=.8); return im

# ---------- 4, 5: the door
DX, DF, DW, DH = 776, 640, 236, 544; PX, PY, PR = 572, 296, 50
@once
def house():
    """a wall of old bricks, steps of stone, a lamp"""
    r = np.random.default_rng(3); im = Image.new("RGBA", (W * 2, H * 2), (70, 52, 62, 255)); d = ImageDraw.Draw(im)
    for j in range(23):
        for i in range(-1, 21): x = i * 132 + (66 if j % 2 else 0); y = j * 58; m = r.uniform(.84, 1.10); c = np.array([134, 82, 78]) * m + r.uniform(-5, 5, 3); d.rounded_rectangle((x + 3, y + 3, x + 129, y + 55), 7, fill=tuple(int(v) for v in c) + (255,), outline=(58, 42, 52, 255), width=2); [d.line((x + a, y + b, x + a + r.uniform(10, 30), y + b), fill=tuple(int(v * .82) for v in c) + (255,), width=2) for a, b in zip(r.uniform(8, 90, 2), r.uniform(12, 46, 2))]
    im = im.resize((W, H), Image.LANCZOS); n = op.tile(5); n = np.asarray(Image.fromarray(n[:180, :320]).resize((W, H), Image.BICUBIC))[..., None]; a = np.asarray(im.convert("RGB"), "float32") * (.84 + .30 * n); im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); k = Paper(im); k.poly([(0, 640), (W, 640), (W, H), (0, H)], (92, 86, 116), w=2.4)
    for i in range(12): x = i * 118 - 30; k.line([(x + (x - 640) * .0, 640), (x + (x - 640) * .22, H)], (66, 62, 88), 2)
    k.line([(0, 676), (W, 676)], (66, 62, 88), 2); k.poly([(DX - 140, 640), (DX + 140, 640), (DX + 156, 664), (DX - 156, 664)], (140, 130, 150), w=2.4); k.done(); return im
def plaque(im, warm, on, t):
    if warm > 0: glow(im, PX, PY, 190, (255, 210, 134), .55 * warm)
    k = Paper(im); k.circle(PX, PY, PR + 7, (104, 70, 52), w=2.6); k.circle(PX, PY, PR, tuple(int(p + (q - p) * warm) for p, q in zip((54, 48, 74), (126, 84, 62))), (176, 130, 80), 2.6)
    if on: pass
    else: e2.letter(k, "A", PX, PY, 52, 0, 1, (76, 70, 100))
    k.done(); return tile(im, PX, PY, 58, 0, max(.55, warm), t) if on else im
def scene(t, open_, warm, on, lit=0.):
    im = house().copy(); k = Paper(im); k.done(); v = np.asarray(im.convert("RGB"), "float32"); y, x = np.mgrid[0:H, 0:W]; m = .30 * np.exp(-((x - 250) / 330) ** 2 - ((y - 170) / 260) ** 2) + .62 + .30 * lit * np.exp(-((x - DX) / 330) ** 2 - ((y - 480) / 300) ** 2); v = v * m[..., None] * np.array([1.02, .95, 1.0]); im = Image.fromarray(v.clip(0, 255).astype("uint8")).convert("RGBA")
    if open_ > 0: glow(im, DX, 440, 380, (255, 220, 150), .40 * open_)
    en.door(im, DX, DF, DW, DH, open_, (110, 128, 132), .92)
    if open_ > 0: q = Image.new("L", (W, H)); ImageDraw.Draw(q).polygon([(DX - 104, 646), (DX + 108, 646), (DX + 230, H + 10), (DX - 190, H + 10)], fill=round(150 * min(1, open_ * 1.4))); q = np.asarray(q.filter(ImageFilter.GaussianBlur(9)), "float32")[..., None] / 255; q[:642] = 0; a = np.asarray(im.convert("RGB"), "float32"); im = Image.fromarray((a + (np.array([255, 232, 180]) - a) * q * .7).clip(0, 255).astype("uint8")).convert("RGBA")
    return plaque(im, warm, on, t)
def push(im, t, a, b, z0, z1, px=.5, py=.4): z = z0 + (z1 - z0) * ease(t, a, b); w, h = W / z, H / z; return im.resize((W, H), Image.BICUBIC, box=((W - w) * px, (H - h) * py, (W - w) * px + w, (H - h) * py + h)).convert("RGBA")
def pair(im, t, hand, hold=None, aya={}, runa={}, hb=560):
    ax, rx, fy = 424, 1062, 676; lt = .85 + .05 * math.sin(t * 5); rh = 524; sw = .03 * math.sin(t * 1.5); lx, ly = o2.lamp_at(rx, fy, rh, sw); glow(im, lx, ly, 330, (255, 214, 146), .34 * lt); shadow(im, ax, fy - 2, 82, 9, .30); shadow(im, rx + 8, fy - 2, 74, 9, .30); o2.runa(im, rx, fy, rh, t, **{**dict(light=lt, swing=sw, wind=.3, turn=-.6), **runa}); glow(im, lx, ly, 96, (255, 214, 140), .30 * lt); puppets.missy(im, ax, fy, hb, t, shade=False, right=hand, hold=hold, **aya); return im
def s_place(t):
    """she lifts the letter to the round plate at the door: it fits and begins to shine"""
    on = t > 2.55; warm = key(t, (2.55, 0), (3.6, 1)); up = key(t, (.7, 0), (2.4, 1)); back = key(t, (3.1, 0), (4.2, 1)); im = scene(t, 0, warm, on, .5 * warm); r0 = np.array(puppets.hands(424, 676, 560, 1)); p0 = np.array([506., 452.]); p1 = np.array([PX - 14, PY + 26.]); c = np.array([590., 420.]); h = p0 * (1 - up) ** 2 + 2 * c * up * (1 - up) + p1 * up ** 2; h = h + (r0 - h) * back; joy = key(t, (3.3, 0), (3.9, 1)); fy_ = (h[1] - 300) / 180; us = key(t, (4.8, 0), (5.1, 1))
    look = (.8, .9 * max(-.5, min(1, fy_)) if t < 2.6 else -.35 * (1 - us) + .1 * us); im = pair(im, t, tuple(h), aya=dict(pose={"_look": look, "_turn": .7, "_nod": max(-.4, min(1, fy_)) if t < 2.6 else -.4 * (1 - us), "_flat": .6 * (1 - joy), "_open": .5 * joy, "_lid": blink(t, .4, 2.9, 4.85, 6.2), "_hair": 2 * gust(t, 430, .1), "_tail": 5 * gust(t, 430, .3), "head": .04}), runa=dict(look=(-.95, -.1 - .3 * up), lid=blink(t, .9, 3.4, 5.6), smile=joy, oh=.6 * key(t, (2.7, 0), (3.0, 1), (3.4, 1), (3.7, 0))))
    if not on: tile(im, h[0] + 14, h[1] - 26, 58, .25 * (1 - up), .55, t)
    return push(im, t, .3, 6.5, 1.04, 1.13, .36, .3)
def s_door(t):
    """the door opens by itself, the light comes out. An old lady with a lantern has found her home"""
    o = key(t, (.9, 0), (2.5, 1)); im = scene(t, o, 1, True, .5 + .5 * o); joy = 1; go = key(t, (2.3, 0), (5.6, 1)); inn = key(t, (5.2, 0), (6.7, 1)); x = 1440 - 640 * go - 22 * inn; y = 716 - 48 * go - 16 * inn; s = 3.75 - .25 * go - .22 * inn; step = 7 * go + 2 * inn; wave = key(t, (6.9, 0), (7.4, 1))
    look = lambda f: max(-1, min(1, (x - f) / 260)); im = pair(im, t, None, aya=dict(pose={"_look": (.85 if t < 2.6 else .9 * look(424), .1), "_turn": .75, "_open": .55, "_oh": .6 * key(t, (1.2, 0), (1.5, 1), (2.3, 1), (2.6, 0)), "_lid": blink(t, .6, 2.7, 4.6, 7.0), "_hair": 2 * gust(t, 430, .1), "_tail": 5 * gust(t, 430, .3), "head": .04}), runa=dict(look=(-.9, .05), lid=blink(t, .5, 3.3, 5.2, 7.2), smile=joy))
    im = person(im, x, y, s, t, (104, 74, 104), (158, 66, 62), -1, step, .10 + .55 * key(t, (4.6, 0), (5.3, 1), (6.3, 1), (6.9, .2)), 0, (214, 186, 138)); return push(im, t, .3, 8, 1.13, 1.04, .36, .3)

SHOTS = op.veiled("story-3-open", dict(street=s_street, band=s_band, pick=s_pick, place=s_place, door=s_door), (150, 140, 188))
POSTER = {"story-3-open": "place"}
AI = {}
