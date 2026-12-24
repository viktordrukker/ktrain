"""The finale of the sixth season (v2/STORY.md): the stars stand in rows, then they make the roof of a house; Aya knows it; the sixth note; a wide steppe.
Pictures: story-1-open/parts/home is her house, the stars stand exactly on its roof; parts/steppe is the world of the steppe from the game."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig
import shots_story_1_open as op, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_4_end as e4, shots_story_5_end as e5, shots_story_5_open as o5, shots_story_6_open as o6
from scipy import ndimage
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-6-end/parts/"; HAZE = (92, 108, 160)
Paper, fog, crane, push, Cam, NIGHT, moonlit = op.Paper, op.fog, op.crane, o3.push, op.Cam, o6.NIGHT, o6.moonlit
# nine stars: the corners of the roof in the picture of the house (512 x 512)
ROOF = [(145, 92), (285, 106), (283, 80), (322, 78), (324, 113), (378, 118), (75, 240), (230, 238), (445, 240)]
LINES = [(6, 0), (0, 7), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 8), (7, 8)]

def star(im, x, y, r, a, t, i=0):
    """a big soft star"""
    if a <= 0: return
    f = 1 + .08 * math.sin(t * 2.1 + i * 1.9); glow(im, x, y, r * 4.6 * f, (255, 236, 190), .40 * a); L = Image.new("RGBA", (W, H)) if a < 1 else im; k = Paper(L); p = [(x + math.cos(b) * q * r * f, y + math.sin(b) * q * r * f) for b, q in ((-math.pi / 2 + math.pi / 4 * j, 1.7 if j % 2 == 0 else .62) for j in range(8))]; k.poly(p, (255, 250, 226), None); k.circle(x, y, r * .74, (255, 252, 236), None); k.done()
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(L)
def on_roof(x, y, s): return [(x + (u - 256) * s, y + (v - 160) * s) for u, v in ROOF]
def lines(im, P, n, a=1.):
    """threads of light from star to star; n = how many of them are ready"""
    L = Image.new("RGBA", (W, H), (255, 226, 158, 0)); k = Paper(L)
    for i, (p, q) in enumerate(LINES):
        u = min(1, max(0, n - i)); p, q = P[p], P[q]
        if u > 0: k.line([p, (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)], (255, 230, 168), 3.4)
    k.done(); al = np.asarray(L.getchannel("A"), "float32") / 255; g = ndimage.gaussian_filter(al, 6) * 1.5; al = np.clip(al * .85 + g * .55, 0, 1) * a; im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), v, "uint8") for v in (255, 230, 168)] + [(al * 255).astype("uint8")]))); return im
@once
def sky():
    """much sky, and a strip of roofs below"""
    a = np.asarray(Image.fromarray(e5.dark().clip(0, 255).astype("uint8")).resize((1600, 900), Image.BICUBIC), "float32"); o = np.zeros((H, W, 3), "float32"); top = a[4:12, 160:1440].mean(0, keepdims=True); up = 270; v = np.linspace(.80, 1, up)[:, None, None]; o[:up] = top.mean(1, keepdims=True) * v; o[up:] = a[:H - up, 160:1440]; b = 90; m = np.linspace(0, 1, b)[:, None, None]; o[up:up + b] = top.mean(1, keepdims=True) * (1 - m) + o[up:up + b] * m; return o
@once
def field(): r = np.random.default_rng(21); return [(r.uniform(0, W), r.uniform(0, 440) ** 1.0, r.uniform(.7, 1.9), r.uniform(0, 6)) for _ in range(120)]
def heaven(t, k=1.):
    im = Image.fromarray(sky().clip(0, 255).astype("uint8")).convert("RGBA"); g = Image.new("RGBA", (W, H)); q = Paper(g); [q.circle(x, y, r * (.8 + .35 * math.sin(t * 2.2 + p)), (226, 234, 255), None) for x, y, r, p in field()]; q.done(); g.putalpha(g.getchannel("A").point(lambda v: int(v * k))); im.alpha_composite(g); return im

# ---------- 1: rows of stars
def grid(x, y, d): return [(x + (i % 3 - 1) * d, y + (i // 3 - 1) * d * .74) for i in range(9)]
def s_rows(t):
    """Vega lifts her telescope: the stars light up row by row, three and three and three"""
    im = o6.roofs(t + 40, 1.); glow(im, 790, 580, 320, (255, 206, 130), .20); [star(im, *p, 6.5, key(t, (1.6 + 1.35 * (i // 3) + .34 * (i % 3), 0), (2.0 + 1.35 * (i // 3) + .34 * (i % 3), 1)), t, i) for i, p in enumerate(grid(850, 104, 104))]; was = im.copy(); up = key(t, (.5, 0), (1.4, 1)); o6.vega(im, 250, 700, 520, t, [(0, "calm"), (1.5, "happy"), (6.0, "cheer")], (.8, 3.6, 5.2), lift=1.6 * up); n = min(2, max(0, (t - 1.6) / 1.35)); see = key(t, (.9, 0), (1.3, 1)); sw = math.sin((t - 1.6) * 2 * math.pi / 1.35 - 1) * key(t, (1.6, 0), (1.9, 1), (5.6, 1), (5.9, 0)); pt = key(t, (1.1, 0), (1.7, 1), (6.0, 1), (6.8, 0)); X = 560; r0 = np.array(puppets.hands(X, 704, 460, 1)); tip = np.array([X + 142 + 8 * sw, 380. + 9 * n])
    o4.girl(im, X, 704, 460, t, right=tuple(r0 + (tip - r0) * pt) if pt > .02 else None, pose={"_look": (.85, -.75 * see + .06 * n), "_turn": .75 * see, "_nod": -.45 * see, "_open": max(.55 * abs(math.sin((t - 1.6) * 4.6)) * key(t, (1.6, 0), (1.8, 1), (5.4, 1), (5.6, 0)), .7 * key(t, (5.8, 0), (6.3, 1))), "_lid": blink(t, .7, 2.9, 4.4, 6.6), "_hair": 3 * gust(t, 560, .1)}); o4.runa(im, 836, 700, 440, t, look=(.85, -.75 * see), lid=blink(t, 1.2, 3.3, 5.8), smile=key(t, (3.0, 0), (3.6, 1)), light=1., wind=.7); im = moonlit(im, was, NIGHT * .90 + np.array([.10, .06, -.02])); lx, ly = o6.lantern(im, 836, 700, 440, t); glow(im, lx, ly, 44, (255, 226, 150), .4); return push(im, t, .2, 7.7, 1.0, 1.05, .6, .3)

# ---------- 2: the roof
def s_roof(t):
    """nine stars leave their rows, slowly, and stop; threads of light go from star to star: it is a roof with a chimney"""
    im = heaven(t, 1 - .45 * key(t, (.5, 0), (2.5, 1))); a, b = grid(640, 236, 150), on_roof(640, 246, 1.42); P = []
    for i, (p, q) in enumerate(zip(a, b)): u = key(t, (.9 + .10 * i, 0), (3.0 + .10 * i, 1)); u = u * u * (3 - 2 * u); P.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u - 22 * math.sin(math.pi * u)))
    n = 9 * key(t, (3.9, 0), (6.7, 1)) if t > 3.9 else 0; n > 0 and lines(im, P, n); [star(im, *p, 8.5, 1, t, i) for i, p in enumerate(P)]; f = key(t, (6.6, 0), (7.4, 1)); f > 0 and glow(im, 640, 290, 420, (255, 226, 160), .14 * f); a = t / 8.5; crane(im, 170 + 210 * a, 520 - 50 * a + 10 * math.sin(t * 2), 92, t, -.05, 2.3); return push(im, t, .2, 8.2, 1.08, 1.0, .5, .3)

# ---------- 3: it is my home
@once
def house():
    """her house, cut out of the page"""
    a = np.asarray(part(op.F + "home").convert("RGB"), "float32") / 255; paper = a[4:20, 4:20].mean((0, 1)); d = np.abs(a - paper).max(-1); l, n = ndimage.label(d < .055); e = np.zeros(n + 1); [e.__setitem__(v, 1) for v in np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]])]; e[0] = 0; m = ndimage.gaussian_filter(ndimage.binary_erosion(1 - e[l] > .5) * 1., .7); c = a * np.array([.80, .80, .98]); q = np.dstack([c * m[..., None], m]).astype("float32"); return q
def home(im, x, y, s, a, lamp, t):
    """the house comes out of the light under its roof of stars; then there is a lamp in the window"""
    if a <= 0: return im
    q = house() * a; rig.lay(im, q, T(x, y) @ S(s, s) @ T(-256, -160)); f = lamp * (1 + .03 * math.sin(t * 5.1))
    if f > 0:
        for u, v, w, h in ((155, 288, 40, 54), (359, 287, 44, 52)): k = Paper(im); c = (255, 222, 140); L = Image.new("RGBA", (W, H), c + (0,)); k = Paper(L); [k.poly([(x + (u + i * w / 4 - w / 4 * .8 - 256) * s, y + (v + j * h / 4 - h / 4 * .8 - 160) * s), (x + (u + i * w / 4 + w / 4 * .8 - 256) * s, y + (v + j * h / 4 - h / 4 * .8 - 160) * s), (x + (u + i * w / 4 + w / 4 * .8 - 256) * s, y + (v + j * h / 4 + h / 4 * .8 - 160) * s), (x + (u + i * w / 4 - w / 4 * .8 - 256) * s, y + (v + j * h / 4 + h / 4 * .8 - 160) * s)], c, None) for i in (-1, 1) for j in (-1, 1)]; k.done(); L.putalpha(L.getchannel("A").point(lambda z: int(z * min(1, .92 * f)))); im.alpha_composite(L); glow(im, x + (u - 256) * s, y + (v - 160) * s, 90 * s, (255, 206, 116), .5 * f)
    return im
def s_home(t):
    """Aya looks at the roof of stars; under it her house comes out of the dark, with a light in the window"""
    cam = Cam(640, 360, 1.0 + .04 * ease(t, .2, 7.7)); im = heaven(t + 9, .55); P = on_roof(880, 206, 1.05); a = key(t, (2.0, 0), (4.2, 1)); a = a * a * (3 - 2 * a); lamp = key(t, (4.6, 0), (5.4, 1)); C = lambda p: cam(*p); hx, hy = C((880, 206)); glow(im, hx, hy + 90, 400, (255, 226, 168), .22 * a); home(im, hx, hy, 1.05 * cam.z, .96 * a, lamp, t); Q = [C(p) for p in P]; lines(im, Q, 9, 1 - .55 * a); [star(im, *p, 7.5, 1 - .25 * a, t, i) for i, p in enumerate(Q)]; was = im.copy(); joy = key(t, (4.7, 0), (5.3, 1)); X = 340; hug = key(t, (4.9, 0), (5.7, 1)); 
    op.aya(im, cam, t, x=X, foot=1060, pose={"_look": (.85, -.5 + .35 * a), "_turn": .75, "_nod": -.25 * (1 - a), "_flat": .8 * (1 - key(t, (1.0, 0), (1.5, 1))), "_oh": .9 * key(t, (1.4, 0), (1.9, 1), (4.2, 1), (4.6, 0)), "_open": .8 * joy, "_lid": blink(t, .8, 3.1, 4.65, 6.6), "head": .03 + .02 * math.sin(t * 1.3) * joy, "_hair": 4 * gust(t, 300, .1), "_tail": 6 * gust(t, 300, .2)}); im = moonlit(im, was, NIGHT * .92 + np.array([.12, .08, -.02]) * lamp); return im

# ---------- 4: the sixth note
def s_note(t):
    """the stars sound: a ring of light goes from them over the roofs; all listen"""
    im = o6.roofs(t + 60, 1., .6); N = .9; ring = key(t, (N, 0), (N + .15, 1), (3.6, 1), (5.4, .3)); joy = key(t, (2.8, 0), (3.5, 1)); sh = key(t, (3.4, 0), (3.6, 1), (4.8, 1), (5.05, 0)); P = on_roof(640, 104, .66); glow(im, 640, 130, 420, (255, 232, 176), .12 + .30 * ring)
    for i in range(3):
        u = (t - N - .55 * i) / 2.4
        if 0 < u < 1: e4.ring_(im, 640, 130, 150 + 420 * u, .36 * (1 - u), w=5)
    lines(im, P, 9, .8 + .2 * ring); [star(im, *p, 5.2 * (1 + .25 * ring), 1, t, i) for i, p in enumerate(P)]; glow(im, 850, 580, 320, (255, 206, 130), .22); was = im.copy(); hear = key(t, (N + .1, 0), (N + .5, 1)); o6.vega(im, 280, 702, 500, t, [(0, "calm"), (2.6, "happy")], (.6, 4.4), lift=.5); o4.girl(im, 640, 704, 440, t, pose={"_look": (0, -.9 * hear * (1 - joy)), "_nod": -.8 * hear * (1 - joy), "_oh": .7 * hear * (1 - joy), "_open": .6 * joy, "_lid": max(blink(t, .5, 2.85), sh), "head": .03 * math.sin(t * 1.3) * joy, "_hair": 3 * gust(t, 600, .1)}); o4.runa(im, 900, 700, 420, t, look=(-.6, -.8 * hear * (1 - .5 * joy)), lid=blink(t, .7, 3.0, 4.7), smile=joy, light=1., wind=.7); im = moonlit(im, was, NIGHT * .90 + np.array([.12, .08, -.02]) * ring); lx, ly = o6.lantern(im, 900, 700, 420, t); glow(im, lx, ly, 42, (255, 226, 150), .4); return push(im, t, .1, 5.8, 1.0, 1.06, .5, .3)

# ---------- 5: the steppe
@once
def steppe(): return part(F + "steppe").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
def sway_(t):
    """the painted tulips in the corners and the smoke move in the wind"""
    a = np.dstack([np.asarray(steppe().convert("RGB"), "float32") / 255, np.ones((H, W), "float32")]); y, x = np.mgrid[0:H, 0:W].astype("float32"); m = np.clip((720 - y) / 190, 0, 1) * np.clip((y - 490) / 50, 0, 1) * np.clip(np.maximum(220 - x, x - 1060) / 60, 0, 1); s = np.exp(-((x - 120) / 80) ** 2 - ((y - 140) / 90) ** 2) + np.exp(-((x - 1190) / 60) ** 2 - ((y - 150) / 80) ** 2); q = rig.warp(a, (m * 9 * np.sin(t * 1.3 + x * .012) + s * 6 * np.sin(t * .8 + y * .03)).astype("float32"), (s * 4 * np.sin(t * .6 + x * .02)).astype("float32")); return Image.fromarray((q[..., :3] * 255).clip(0, 255).astype("uint8")).convert("RGBA")
def s_steppe(t):
    """the sun comes up over the steppe; smoke goes up from the round houses, tulips sway; the crane flies to the mountains"""
    u = key(t, (0, 0), (4.5, 1)); im = o2.grade(sway_(t), np.array([.86, .80, .90]) * (1 - u) + np.array([1.02, 1., .97]) * u); glow(im, 650, 372 - 40 * u, 460, (255, 226, 160), .30 + .22 * u); im = fog(im, t + 5, .26 * (1 - .6 * u), c=(246, 232, 216), v=26, low=.6)
    a = min(1, t / 7.2); x, y = -60 + 760 * a, 420 - 220 * a + 26 * math.sin(a * 7); crane(im, x, y, 130 - 78 * a, t, -.12 + .06 * math.cos(a * 7), 2.5); return push(im, t, 0, 7.4, 1.14, 1.0, .5, .45)

SHOTS = op.veiled("story-6-end", dict(rows=s_rows, roof=s_roof, home=s_home, note=s_note, steppe=s_steppe), HAZE)
POSTER = {"story-6-end": "home"}
AI = {}
