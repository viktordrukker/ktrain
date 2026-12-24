"""The opening of the fifth season (v2/STORY.md): a forest where all paths come back to the same stump; three trackers with a map that is upside down; Aya reads the first syllable.
Pictures: story-4-end/parts/forest is the world of the forest from the game; parts/<mood> are the three trackers."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig, crowd
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_4_end as e4
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-5-open/parts/"; HAZE = (206, 220, 204)
Paper, fog, crane, push, Cam = op.Paper, op.fog, op.crane, o3.push, op.Cam
CUTS = (322, 548)

OV = 150; P_ = W - OV
@once
def long_wood():
    """the forest that goes on: its right trunk grows into its left trunk"""
    a = np.asarray(e4.wood().convert("RGB"), "float32"); o = np.zeros((H, 2 * P_ + W, 3), "float32"); u = np.clip((np.arange(OV) - 30) / (OV - 60), 0, 1); u = (u * u * (3 - 2 * u))[None, :, None]
    for i in range(3): x = i * P_; b = a.copy(); b[:, :OV] = b[:, :OV] * u + o[:, x:x + OV] * (1 - u) if i else b[:, :OV]; o[:, x:x + W] = b[:, :o.shape[1] - x]
    return Image.fromarray(o.clip(0, 255).astype("uint8"))
def pan(x): x %= P_; return long_wood().transform((W, H), Image.AFFINE, (1, 0, x, 0, 1, 0), Image.BILINEAR).convert("RGBA")
def tuft(k, x, y, s, t, i):
    """blades of grass, wide below and sharp above"""
    for j in range(7):
        a = (j - 3) * .21 + .09 * math.sin(t * 1.4 + i + j * .5) + .08 * math.sin(i * 3.1 + j); l = (30 + 11 * ((j * 7 + i) % 4)) * s; bx = x + (j - 3) * 7 * s; m = (bx + math.sin(a) * l * .5, y - math.cos(a) * l * .55); e = (bx + math.sin(a * 1.6) * l, y - math.cos(a * 1.3) * l); c = ((112, 142, 96), (134, 160, 104), (98, 130, 90), (148, 170, 112))[(i + j) % 4]; k.poly([(bx - 3.6 * s, y + 6), (m[0] - 2.6 * s, m[1]), e, (m[0] + 2.6 * s, m[1]), (bx + 3.6 * s, y + 6)], c, None)
def grass(im, t, off=0., y=704, n=22, s=1.25):
    """tall grass in front: it hides the shoes"""
    k = Paper(im); step = 74.
    for i in range(int(off // step) - 1, int(off // step) + n): x = i * step - off + 17 * math.sin(i * 2.4); -60 < x < W + 60 and tuft(k, x, y + 8 * math.sin(i * 1.7), s, t, i % 40)
    k.done(); return im
def stump(im, x, y, s, t):
    """the old stump with rings, moss and three red mushrooms: easy to know again"""
    shadow(im, x + 6 * s, y, 122 * s, 15 * s, .30); k = Paper(im); g = lambda u, v: (x + u * s, y + v * s); w = 2.6 * s ** .5
    k.poly([g(*p) for p in [(-122, 6), (-92, -14), (-78, -50), (-76, -112), (76, -112), (78, -52), (94, -16), (128, 4), (80, 0), (52, 12), (10, 2), (-34, 12), (-70, 1)]], (134, 98, 72), w=w); k.poly([g(*p) for p in [(30, -108), (76, -112), (78, -52), (94, -16), (128, 4), (80, 0), (52, 12), (40, -40)]], (112, 80, 62), None); [k.line([g(u, -96), g(u - 3, -58), g(u + (5 if u > 0 else -7), -18)], (98, 70, 56), 2.2 * s) for u in (-56, -30, -4, 22, 52)]
    e = lambda r, q=1.: [g(r * 76 * math.cos(a) + 2 * q, -112 + r * 23 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]; k.poly(e(1), (226, 190, 140), w=w); [k.line(e(r, 2), (180, 138, 96), 2.2 * s) for r in (.78, .56, .34, .14)]; k.poly([g(*p) for p in [(-78, -104), (-60, -96), (-36, -92), (-30, -74), (-44, -66), (-54, -78), (-66, -60), (-80, -56)]], (134, 162, 88), w=w * .7)
    for u, v, r in ((104, 4, 1.), (134, 10, .7), (-112, 10, .8)): k.poly([g(u - 6 * r, v), g(u - 5 * r, v - 26 * r), g(u + 5 * r, v - 26 * r), g(u + 6 * r, v)], (244, 234, 212), w=w * .8); k.poly([g(u + 24 * r * math.cos(a), v - 24 * r - 22 * r * math.sin(a)) for a in np.linspace(0, math.pi, 18)], (206, 74, 58), w=w * .9); [k.circle(*g(u + p * r, v - q * r), 3.3 * r * s, (252, 240, 224), None) for p, q in ((-10, 32), (4, 38), (13, 30))]
    k.done(); return im
stump = o4.grained(stump)

# ---------- 1: the same stump
def s_loop(t):
    """the girls go along the path, the stump stays behind, and in a moment the same stump is before them again"""
    walk = lambda v: 1 if v < 5.0 else max(0., 1 - (v - 5.0) / .9); d = 5.0 + .45 if t > 5.9 else t if t < 5 else 5 + (t - 5) - (t - 5) ** 2 / 1.8; V = 380.; off = V * d; end = V * 5.45; im = pan(off * .92 + 150); im = fog(im, t + 5, .30, c=(226, 238, 232), v=34 + 60 * walk(t), low=.5); on = walk(t); see = key(t, (5.0, 0), (5.3, 1)); st = d * 2.5
    for x in (900., 960. + end): u = x - off; -260 < u < W + 260 and stump(im, u, 640, 1.12, t)
    X = 470; girl_ = dict(_look=(.9, .1 + .45 * see), _turn=.8, _nod=.5 * see, _open=.25 * (1 - see), _oh=.8 * key(t, (5.3, 0), (5.6, 1), (7.2, 1), (7.6, 0)), _flat=.7 * key(t, (7.4, 0), (7.8, 1)), _lid=blink(t, 1.7, 3.9, 5.05, 7.3), _hair=-5 * on, _tail=-10 * on)
    rx = 270; b2 = 5 * abs(math.sin(math.pi * st * .97 + .8)) * on; o4.runa(im, rx, 690 - b2, 480, t, look=(.9, .1 + .4 * see), lid=blink(t, 1.1, 3.2, 5.15, 7.0), turn=.6, oh=.6 * key(t, (5.5, 0), (5.8, 1), (7.2, 1), (7.6, 0)), wind=.2 + .8 * on, swing=.09 * math.sin(math.pi * st) * on)
    o4.girl(im, X, 694 - 5 * abs(math.sin(math.pi * st)) * on, 510, t, step=st if on else 0, stride=.62 * on, pose=girl_); a = min(1, max(0, (t - 5.2) / 1.5)); a = a * a * (3 - 2 * a); sx, sy = 960 + end - off, 640 - 1.12 * 112 - 26; x, y = 660 + 26 * math.sin(t * 1.1), 180 + 16 * math.sin(t * 1.9); land = t > 6.7; crane(im, x + (sx - x) * a, y + (sy - y) * a - 40 * math.sin(math.pi * a), 92, t, .05, .8 if land else 2.6); return push(grass(im, t, off * 1.12, 716), t, 5, 8.6, 1.0, 1.07, .6, .8)

# ---------- 2: three trackers
def cubs(im, x, foot, h, t, moods, lids=None, sway=1., talk=()):
    """the three trackers; talk = [(who, from, to)..]: the one who speaks nods and leans"""

    def mv(X, Y):
        dx, dy = np.zeros_like(X), np.zeros_like(X); up = np.clip((420 - Y) / 300, 0, 1); e = [0, *CUTS, 900]
        for i, a, b in talk: v = key(t, (a, 0), (a + .25, 1), (b - .2, 1), (b, 0)); m = np.clip((X - e[i]) / 26 + .5, 0, 1) * np.clip((e[i + 1] - X) / 26 + .5, 0, 1); dx = dx + m * up * v * 9 * math.sin((t - a) * 5.2); dy = dy + m * up * v * 7 * abs(math.sin((t - a) * 7.8))
        tail = np.exp(-((X - 860) / 60) ** 2 - ((Y - 440) / 120) ** 2) + np.exp(-((X - 40) / 50) ** 2 - ((Y - 520) / 90) ** 2); return dx + tail * 9 * math.sin(t * 1.6), dy
    shadow(im, x, foot - 6, h * .60, 13, .32); return crowd.group(im, F + "cubs", CUTS, x, foot, h, t, moods, lids, wind=.2, move=mv, sway=sway)
def s_cubs(t):
    """at the stump three trackers argue, each in his turn; the girls come up and listen"""
    im = e4.forest(t + 9, .9); stump(im, 164, 612, .95, t); cubs(im, 470, 690, 470, t, [[(0, "calm"), (3.2, "think"), (6.9, "calm")], [(0, "think"), (2.6, "calm"), (4.6, "think")], [(0, "think"), (4.4, "calm"), (6.4, "think")]], [(1.6, 5.2), (1.1, 3.9, 6.6), (2.1, 5.6)], talk=[(0, .8, 2.5), (1, 2.6, 4.3), (2, 4.4, 6.2)]); who = -.9; a = key(t, (0, 0), (2.4, 1)); st = 5 * a; on = t < 2.4
    look = (-.9, .30); o4.girl(im, 1330 - 350 * a, 694 - 5 * abs(math.sin(math.pi * st)) * on, 500, t, step=st if on else 0, stride=.6 * on, pose={"_look": look, "_turn": -.8, "_open": .5 * key(t, (6.2, 0), (6.7, 1)), "_lid": blink(t, 1.9, 4.35, 6.3), "head": -.05 * key(t, (3.0, 0), (3.6, 1), (5.4, 1), (6.0, 0)), "_hair": 4 * (1 - a), "_tail": 8 * (1 - a)}); o4.runa(im, 1530 - 370 * a, 690 - 4 * abs(math.sin(math.pi * st + .7)) * on, 470, t, look=(-.95, .2), lid=blink(t, 1.3, 3.6, 6.5), turn=-.6, smile=key(t, (5.0, 0), (5.6, 1))); return push(grass(im, t, 30, 716), t, .2, 7.6, 1.0, 1.06, .35, .7)

# ---------- 3: the map
MW, MH = 760, 470
@once
def chart():
    """the map: a river, a mountain, trees, a stump, a path of dots to a house"""
    im = Image.new("RGBA", (MW, MH)); k = Paper(im); k.poly([(8, 14), (250, 6), (500, 16), (752, 8), (746, 240), (754, 458), (500, 462), (250, 454), (10, 464), (16, 230)], (244, 230, 194), w=3); k.poly([(40, 330), (130, 300), (240, 330), (330, 300), (470, 330), (560, 300), (720, 320), (724, 430), (500, 436), (250, 430), (40, 436)], (206, 218, 164), None)
    k.line([(300, 24), (318, 90), (286, 160), (330, 230), (300, 310), (352, 380), (334, 446)], (136, 182, 200), 22); k.poly([(90, 190), (170, 70), (250, 190)], (158, 172, 190), (96, 104, 120), 3); k.poly([(146, 108), (170, 70), (196, 108), (180, 118), (168, 106), (156, 120)], (250, 250, 246), None)
    for x, y in ((420, 170), (476, 140), (454, 214), (92, 300), (150, 330), (540, 210)): k.line([(x, y), (x, y + 34)], (120, 86, 64), 8); k.poly([(x - 28, y + 12), (x, y - 46), (x + 28, y + 12)], (112, 152, 96), (70, 96, 70), 2.6)
    k.poly([(98, 412), (104, 384), (150, 384), (156, 412)], (164, 120, 84), w=2.6); k.poly([(127 + 24 * math.cos(a), 384 + 8 * math.sin(a)) for a in np.linspace(0, 6.3, 24)], (226, 190, 140), w=2.2)
    k.poly([(610, 250), (610, 180), (700, 180), (700, 250)], (252, 244, 226), w=3); k.poly([(594, 184), (655, 122), (716, 184)], (196, 84, 66), w=3); k.poly([(644, 250), (644, 212), (666, 212), (666, 250)], (150, 98, 62), w=2.4); P = [(176, 396), (230, 372), (290, 356), (352, 340), (410, 318), (470, 312), (528, 298), (584, 280), (632, 268)]; [k.line([p, (p[0] + 20, p[1] - 6)], (192, 84, 66), 7) for p in P]; k.done(); a = np.asarray(im).copy(); f = np.linspace(0, 1, MW)[None]; sh = 1 - .07 * np.exp(-((f - .33) / .012) ** 2) - .07 * np.exp(-((f - .66) / .012) ** 2) + .025 * np.sin(f * 3 * 2 * math.pi); a[..., :3] = (a[..., :3] * sh[..., None]).clip(0, 255); a[..., :3] = (a[..., :3] * (1 + .10 * o3.speck()[:MH, :MW, None])).clip(0, 255); return Image.fromarray(a), im.getchannel("A")
@once
def chart_p(): c, al = chart(); a = np.asarray(c, "float32").copy() / 255; a[..., 3] = np.asarray(al, "float32") / 255; a[..., :3] *= a[..., 3:]; return a
def paw(im, x, y, a, s=1.):
    """a dark paw that holds the edge of the map"""
    k = Paper(im); cs, sn = math.cos(a), math.sin(a); g = lambda u, v: (x + (u * cs - v * sn) * s, y + (u * sn + v * cs) * s); k.poly([g(*p) for p in [(-560, -44), (-60, -46), (-14, -52), (22, -44), (40, -20), (44, 8), (30, 34), (-10, 48), (-60, 44), (-560, 50)]], (84, 62, 58), w=3); [k.line([g(6, v), g(30, v + 1), g(42, v + 3)], (52, 38, 38), 3) for v in (-22, 2, 24)]; [k.line([g(-300 + 40 * i, -30 + 14 * (i % 3)), g(-284 + 40 * i, -28 + 14 * (i % 3))], (106, 80, 72), 3) for i in range(7)]; k.done(); return im
def s_map(t):
    """a close view: the house on the map stands on its roof. The paws turn the map round, and all falls into place"""
    im = e4.wood().resize((W, H), Image.BICUBIC, box=(250, 210, 1030, 649)).filter(ImageFilter.GaussianBlur(5)).convert("RGBA"); im = fog(im, t + 3, .22, c=(226, 238, 232), v=34); u = key(t, (2.2, 0), (4.2, 1)); u = u * u * (3 - 2 * u); a = math.pi * (1 - u) + .02 * math.sin(t * 1.3) + .05 * math.sin(math.pi * u) + settle(t, 4.2, .04); X, Y = 640, 324 + 4 * math.sin(t * 1.7); z = .98 - .10 * math.sin(math.pi * u); lit = key(t, (4.6, 0), (5.3, 1))
    L = Image.new("RGBA", (W, H)); q = Paper(L); c, s_ = math.cos(a), math.sin(a); q.poly([(X + 10 + (p * c - r * s_) * z, Y + 20 + (p * s_ + r * c) * z) for p, r in ((-370, -225), (370, -225), (370, 225), (-370, 225))], (40, 50, 40), None); q.done(); L = L.filter(ImageFilter.GaussianBlur(14)); L.putalpha(L.getchannel("A").point(lambda v: int(v * .34))); im.alpha_composite(L); rig.lay(im, chart_p(), T(X, Y) @ R(a) @ S(z, z) @ T(-MW / 2, -MH / 2))
    M = T(X, Y) @ R(a) @ S(z, z)
    if lit > 0: hx, hy = rig.at(M, (655 - MW / 2, 196 - MH / 2)); glow(im, hx, hy, 130, (255, 214, 130), .55 * lit * (1 + .06 * math.sin(t * 3)))
    # the paws let go one after another and take the other edge
    for d in (-1, 1):
        v = 40 + d * 60 * math.sin(math.pi * u); g = lambda n, b, o: (b * z - math.copysign(1, n) * o) / max(1e-3, abs(n)); e = min(g(d * c, 370, v * s_), g(-d * s_, 225, v * c)); paw(im, X + d * (e + 9), Y + v, (0 if d < 0 else math.pi) + (.10 if d < 0 else -.10), 1.12)
    return push(im, t, .2, 6.8, 1.0, 1.06, .62, .4)

# ---------- 4: the first syllable
def board(im, x, y, s, a1, a2, clear, t):
    """a big board on a post: M and A come out of the Fog one after another"""
    e4.wooden(im, (round(x - 20 * s), round(y - 60 * s), round(x + 20 * s), 760), 31, (138, 98, 68)); k = Paper(im); g = lambda u, v: (x + u * s, y + v * s); k.poly([g(*p) for p in [(-190, -84), (170, -84), (252, 0), (170, 84), (-190, 84), (-180, 30), (-192, -20)]], (200, 154, 106), w=3.4); [k.line([g(-176, v), g(-20, v + 3), g(176 - abs(v) * .2, v)], (166, 122, 84), 2) for v in (-56, -30, 34, 60)]; [k.circle(*g(-164, v), 6 * s, (92, 68, 56), None) for v in (-58, 58)]; k.done()
    for i, (ch, a) in enumerate((("M", a1), ("A", a2))): cx, cy = g(-66 + 124 * i, 0); c0 = np.array([150, 112, 82.]) * (1 - clear) + np.array([112, 80, 62]) * clear; c = tuple(int(v) for v in c0 * (1 - a) + np.array([255, 236, 172]) * a); a > 0 and glow(im, cx, cy, 120 * s, (255, 206, 116), .55 * a); k = Paper(im); e2.letter(k, ch, cx + 2, cy + 4, 118 * s, 0, 1, (104, 74, 58)) if a > 0 else None; e2.letter(k, ch, cx, cy, 118 * s * (1 + .06 * math.sin(math.pi * min(1, a))), 0, 1, c); k.done()
    return im
def s_sign(t):
    """Aya points at the letters, first M, then A, and reads: MA"""
    cam = Cam(640, 360, 1.0 + .05 * ease(t, .3, 8)); im = e4.wood().resize((W, H), Image.BICUBIC, box=(330 + 10 * ease(t, 0, 8), 150, 1194 + 10 * ease(t, 0, 8), 636)).filter(ImageFilter.GaussianBlur(3)).convert("RGBA"); im = fog(im, t + 17, .26, c=(226, 238, 232), v=34, low=.3); cl = key(t, (.9, 0), (2.4, 1)); m, a = key(t, (2.6, 0), (3.1, 1)), key(t, (4.1, 0), (4.6, 1)); bx, by = cam(900, 300); board(im, bx, by, 1.12 * cam.z, m, a, cl, t); under = im.copy()
    if cl < 1: q = fog(im, t * 1.4 + 70, .9 * (1 - cl), c=(230, 240, 234), v=70); y, x = np.mgrid[0:H, 0:W]; mk = np.clip(1.25 - np.hypot((x - bx - 20) / 330, (y - by) / 190), 0, 1)[..., None]; im = Image.fromarray((np.asarray(im.convert("RGB"), "float32") * (1 - mk) + np.asarray(q.convert("RGB"), "float32") * mk).astype("uint8")).convert("RGBA")
    X = 380; up = key(t, (1.9, 0), (2.6, 1), (5.4, 1), (6.2, 0)); mv = key(t, (3.5, 0), (4.1, 1)); rest = np.array([X + 118., 690]); tip = np.array([X + 300. + 14 * mv, 424 - 6 * mv + 4 * math.sin(t * 2.2)]); R_ = tuple(rest + (tip - rest) * up) if up > .02 else None; say = max(key(t, (2.8, 0), (2.95, 1), (3.35, 1), (3.5, 0)) * .55, key(t, (4.3, 0), (4.45, 1), (5.2, 1), (5.4, 0))); joy = key(t, (5.8, 0), (6.4, 1))
    op.aya(im, cam, t, x=X, foot=1050, right=R_, pose={"_look": (.9 - .8 * key(t, (6.0, 0), (6.3, 1)), -.25 + .2 * joy), "_turn": .8 - .7 * key(t, (6.0, 0), (6.4, 1)), "_flat": (1 - key(t, (2.2, 0), (2.7, 1))) * .8, "_open": max(say, .65 * joy), "_lid": blink(t, 1.3, 3.55, 6.05, 7.6), "head": .04 - .02 * joy, "_hair": 3 * gust(t, 380, .1), "_tail": 4 * gust(t, 380, .2)}); ex = Paper(im); ex.done(); a_ = t * .9; crane(im, *cam(930 + 26 * math.sin(a_), 142 + 14 * math.sin(t * 1.7)), 96, t, .06 * math.sin(a_), 2.2, left=True); return fog(im, t + 33, .06, c=(236, 244, 232), v=46, low=.8)

# ---------- 5: the letters show the way
def s_go(t):
    """the board shines, the Fog leaves the path; the trackers are happy, the crane flies on along the path"""
    go = key(t, (.8, 0), (3.6, 1)); im = e4.wood().copy(); glow(im, 640, 330, 420, (255, 240, 190), .42 * go); im = fog(im, t + 5, .62 * (1 - go) + .10, c=(226, 238, 232), v=50, low=.3); e4.signpost(im, 724, 616, .98, t, seed=31, lit=go); glow(im, 784, 616 - 152 * .98, 110, (255, 214, 130), .60 * go); a = max(0, t - 1.4); u = min(1, a / 4.4); x, y = 724 - 40 * u + 90 * math.sin(u * 5), 616 - 330 - 24 + 90 * u - 60 * math.sin(math.pi * u); s = 96 - 66 * u; crane(im, x, y + settle(t, 0, 3), s, t, .10 * math.sin(u * 5), .8 if a <= 0 else 2.7, left=math.cos(u * 5) < 0)
    hop = 7 * abs(math.sin(t * 4.2)) * key(t, (1.6, 0), (2.0, 1), (4.6, 1), (5.0, 0)); cubs(im, 312, 692 - hop, 430, t, [[(0, "think"), (1.4, "cheer"), (4.8, "happy")], [(0, "calm"), (1.7, "cheer"), (4.5, "happy")], [(0, "think"), (1.9, "happy"), (3.0, "cheer"), (5.2, "happy")]], [(5.6,), (.8, 5.9), (5.4,)], sway=1.4)
    hb = 480; X = 990; j = key(t, (1.4, 0), (2.0, 1)); o4.girl(im, X, 694 - .6 * hop, hb, t, pose={"_look": (-.75, -.2), "_turn": -.7, "_open": .75 * j, "_lid": blink(t, 1.3, 3.6, 5.6), "_hair": 3 * math.sin(t * 4.2) * (hop > .1), "head": -.03}); o4.runa(im, 1164, 690, 460, t, look=(-.9, -.15), lid=blink(t, .9, 3.1, 5.2), smile=j); return push(grass(im, t, 55, 716), t, .2, 6.3, 1.0, 1.08, .5, .55)

SHOTS = op.veiled("story-5-open", dict(loop=s_loop, cubs=s_cubs, map=s_map, sign=s_sign, go=s_go), HAZE)
POSTER = {"story-5-open": "cubs"}
AI = {}
