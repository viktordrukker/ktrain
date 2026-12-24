"""The finale of the seventh season and of the whole story (v2/STORY.md): the Fog asks what they remember; each friend answers; seven notes become a lullaby and home answers;
the door, mother, a table for all; in the morning the library is a school. Pictures: the friends of all seasons, from the parts of their films."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import puppets, rig, crowd
import shots_lever as lv
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_4_end as e4, shots_story_5_open as o5, shots_story_5_end as e5, shots_story_6_open as o6, shots_story_6_end as e6, shots_story_7_open as o7
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, lay, pre, T, R, S
HAZE = (232, 222, 226); FOGC = o7.FOGC
Paper, fog, crane, push, Cam, wooden = op.Paper, op.fog, op.crane, o3.push, op.Cam, op.wooden
def over(im, L, a): L.putalpha(L.getchannel("A").point(lambda v: int(v * min(1, max(0, a))))); im.alpha_composite(L); return im
def sound(im, x, foot, h, t, moods, lids=None): shadow(im, x, foot - 4, h * .40, 11, .30); return crowd.group(im, o3.F + "sound", (248, 470), x, foot, h, t, moods, lids, wind=.4)

# ---------- 1: the question
def face_(im, x, y, s, t, a, smile=0.):
    """the Fog has soft eyes, it is not bad"""
    L = Image.new("RGBA", (W, H), (126, 126, 168, 0)); k = Paper(L); l = 1 - .94 * blink(t, 1.3, 3.9, 5.6)
    for d in (-1, 1): k.poly([(x + d * 112 * s + 25 * s * math.cos(q), y + 36 * s * l * math.sin(q)) for q in np.linspace(0, 6.283, 40)], (126, 126, 168), None)
    k.line([(x + 46 * s * v, y + 92 * s - (12 + 16 * smile) * s * v * v + 8 * s) for v in np.linspace(-1, 1, 20)], (126, 126, 168), 7 * s); k.done(); m = ndimage.gaussian_filter(np.asarray(L.getchannel("A"), "float32") / 255, 3.2 * s); im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), v, "uint8") for v in (120, 120, 164)] + [(m * 175 * a).clip(0, 255).astype("uint8")])))
    if l > .5: [glow(im, x + d * 112 * s - 7 * s, y - 13 * s, 15 * s, (255, 255, 255), .9 * a) for d in (-1, 1)]
    [glow(im, x + d * 186 * s, y + 62 * s, 60 * s, (250, 196, 196), .34 * a) for d in (-1, 1)]; return im
def s_ask(t):
    """two big soft eyes open in the Fog; it asks; the girls look up at it"""
    im = o7.field(t + 20, (0, 60, 1173, 720)); im = o7.thick(im, t, 1.12, v=30); y = 250 + 8 * math.sin(t * .9); [glow(im, 640 + u, y + v, r, (250, 248, 255), .42) for u, v, r in ((0, 0, 330), (-240, 60, 240), (240, 60, 240), (0, -110, 260))]; a = key(t, (.9, 0), (2.2, 1)); face_(im, 640, y, 1.16, t, a, key(t, (3.0, 0), (4.0, 1))); o7.adrift(im, t + 3, .30, (0, 5, 6, 7), 60); u = key(t, (1.2, 0), (1.9, 1)); im = fog(im, t + 90, .12, c=(240, 238, 246), v=44)
    o4.girl(im, 250, 704, 500, t, pose={"_look": (.8 * u, -.75 * u), "_turn": .6 * u, "_nod": -.5 * u, "_oh": .75 * key(t, (1.6, 0), (2.0, 1), (4.2, 1), (4.7, 0)), "_open": .4 * key(t, (4.8, 0), (5.2, 1)), "_lid": blink(t, .8, 2.9, 4.75)}); o4.runa(im, 1030, 698, 470, t, look=(-.8 * u, -.7 * u), lid=blink(t, .6, 3.3, 5.0), turn=-.6, wind=.3, smile=key(t, (4.4, 0), (5, 1))); return push(o5.grass(im, t, 40, 718), t, .2, 6.3, 1.0, 1.05, .5, .3)

# ---------- 2: the answers
GOLD = (255, 214, 128)
def sign(im, i, x, y, s, a, t):
    """what they remember: a song, a gear, a letter, a star, a road"""
    if a <= 0: return
    y -= 12 * a + 4 * math.sin(t * 1.6 + i); glow(im, x, y, 120 * s, (255, 236, 184), .85 * a); L = Image.new("RGBA", (W, H)); k = Paper(L); g = e5.place(x, y, .06 * math.sin(t * 1.2 + i), s); w = 3; ink = (128, 88, 62)
    if i == 0: [k.poly([g(u + 13 * math.cos(b), 26 + 9 * math.sin(b) - (6 if u > 0 else 0)) for b in np.linspace(0, 6.283, 26)], GOLD, ink, w) for u in (-22, 22)]; k.poly([g(-13, 24), g(-13, -32), g(35, -40), g(35, 18), g(29, 18), g(29, -24), g(-7, -16), g(-7, 24)], GOLD, ink, w)
    if i == 1: k.poly([g(r * math.cos(b), r * math.sin(b)) for b, r in ((2 * math.pi * (j + d) / 9 + t * .5, r) for j in range(9) for d, r in ((-.2, 40), (.2, 40), (.3, 30), (.7, 30)))], GOLD, ink, w); k.circle(*g(0, 0), 13 * s, (250, 244, 236), ink, w)
    if i == 2: k.poly([g(-30, 36), g(-7, -36), g(7, -36), g(30, 36), g(17, 36), g(11, 17), g(-11, 17), g(-17, 36)], GOLD, ink, w); k.poly([g(-7, 6), g(7, 6), g(0, -16)], (250, 244, 236), ink, 2)
    if i == 3: k.poly([g(r * math.sin(b), -r * math.cos(b)) for b, r in ((math.pi * j / 5, 42 if j % 2 == 0 else 19) for j in range(10))], GOLD, ink, w)
    if i == 4: k.poly([g(-5, -34), g(5, -34), g(5, 42), g(-5, 42)], (206, 160, 100), ink, w); k.poly([g(-26, -28), g(22, -28), g(40, -14), g(22, 0), g(-26, 0)], GOLD, ink, w); k.line([g(-12, -14), g(18, -14)], (150, 106, 70), 3 * s)
    k.done(); over(im, L, a)
def s_tell(t):
    """we go along the friends of all seasons: over each of them comes what he remembers; the Fog becomes light"""
    p = key(t, (.5, 0), (8.0, 1)); p = p * p * (3 - 2 * p) * .35 + p * .65; o = 1290 * p; im = o7.field(t + 30, (420 * p, 150, 420 * p + 850, 628)); im = o7.thick(im, t, 1.0 - .5 * p, v=30); X = [330 - o, 850 - o, 1330 - o, 1770 - o, 2190 - o]; A = [key(t, (a, 0), (a + .6, 1)) for a in (.7, 2.0, 3.6, 5.0, 6.2)]; M = lambda i, n: [[(0, "calm"), (.9 + 1.35 * i + .16 * j, "happy"), (1.7 + 1.35 * i + .2 * j, "cheer" if (i + j) % 2 else "happy"), (3.2 + 1.35 * i + .1 * j, "happy")] for j in range(n)]; see = lambda x, w: -w < x < W + w
    if see(X[0], 300): sound(im, X[0], 700, 520, t, M(0, 3), [(.5, 2.8), (3.2,), (2.4, 4.0)])
    if see(X[1], 280): q = X[1]; [lv.who(im, n, q + u, 692, h, {"_look": (.1, -.55 * A[1] + .3), "_lid": blink(t, 1.2 + d, 2.9 + d, 4.7 + d), "_low": .42 * A[1]}, [], 692, sy=lv.breath(t, d)) for n, u, h, d in (("bolt", -100, 290, 0), ("pin", 96, 470, .5))]
    if see(X[2], 300): o5.cubs(im, X[2], 698, 410, t, M(2, 3), [(1.1, 3.0, 6.2), (2.0, 5.8), (1.6, 6.6)])
    if see(X[3], 240): o6.vega(im, X[3], 702, 530, t, M(3, 1)[0], (1.5, 3.8, 7.6), wind=.6)
    if see(X[4], 320): o7.riders(im, X[4], 700, 520, t, M(4, 3), [(2.0, 4.9), (3.1, 5.6), (4.0, 7.9)])
    [sign(im, i, x, y, 1.15, a, t) for i, (x, y, a) in enumerate(zip(X, (120, 150, 200, 110, 112), A)) if see(x, 60)]; im = fog(im, t + 90, .10, c=(240, 238, 246), v=60, low=.6); return o5.grass(im, t, o * 1.12 + 40, 720)

# ---------- 3: Aya
def bubble(im, x, y, r, a, f):
    """a picture that comes out of the Fog, with a soft round edge"""
    if a <= 0: return
    q = f(); yy, xx = np.mgrid[0:H, 0:W]; n = np.asarray(Image.fromarray(op.tile(3)[:360, :640]).resize((W, H), Image.BICUBIC)); m = np.clip((1 - np.hypot(xx - x, yy - y) / r + .16 * (n - .5)) * 4.2, 0, 1); m = m * m * (3 - 2 * m) * a; glow(im, x, y, r * 1.5, (255, 240, 206), .5 * a); im.paste(q.convert("RGB"), (0, 0), Image.fromarray((m * 255).astype("uint8")))
def s_mine(t):
    """Aya holds her scarf; her mother and her home come out of the Fog, clear and warm"""
    im = o7.thick(o7.field(t + 50), t, 1.0 - .3 * key(t, (4, 0), (6, 1)), v=26); a, b = key(t, (1.0, 0), (2.3, 1)), key(t, (2.8, 0), (4.1, 1)); sm = key(t, (3.0, 0), (3.6, 1))
    def ma(): q = Image.new("RGBA", (W, H), (248, 228, 196, 255)); glow(q, 260, 260, 340, (255, 240, 206), .6); e2.mother(q, 262, 566, .50, t * .7, 1., 1., sm, blink(t, 2.9, 5.3)); return q
    def ho(): q = o2.grade(o7.field(t, (300, 200, 900, 537)), (1.0, .96, .92)); shadow(q, 1016, 400, 190, 14, .2); lay(q, e6.house() / np.array([.80, .80, .98, 1], "float32") * np.array([1, .97, .92, 1], "float32"), T(1016, 170) @ S(.78, .78) @ T(-256, -160)); glow(q, 1016, 260, 260, (255, 226, 170), .25); return q
    bubble(im, 262, 300, 232, a, ma); bubble(im, 1018, 282, 232, b, ho); cam = Cam(640, 360, 1.0 + .03 * ease(t, 0, 6.5)); lx = -.8 * key(t, (1.0, 0), (1.4, 1), (2.7, 1), (3.1, 0)) + .8 * key(t, (2.8, 0), (3.2, 1), (4.6, 1), (5.0, 0)); hd = key(t, (.4, 0), (1.2, 1))
    op.aya(im, cam, t, x=640, h=820, foot=1010, pose={"_look": (lx, -.1), "_turn": .8 * lx, "_oh": .7 * key(t, (1.1, 0), (1.5, 1), (2.6, 1), (3.0, 0)), "_open": .8 * key(t, (3.4, 0), (4.0, 1)), "_lid": max(blink(t, .7, 2.75, 4.65), key(t, (5.2, 0), (5.4, 1), (6.1, 1), (6.3, 0))), "head": .03 * math.sin(t * 1.2), "_hair": 3 * gust(t, 600, .1), "_tail": 5 * gust(t, 600, .2)}); return fog(im, t + 90, .10, c=(240, 238, 246), v=44, low=.8)

# ---------- 4: the lullaby
def note_(im, x, y, s, a, t, i):
    if a <= 0: return
    glow(im, x, y, 66 * s, (255, 232, 170), .8 * a); L = Image.new("RGBA", (W, H)); k = Paper(L); g = e5.place(x, y, .10 * math.sin(t * 1.4 + i), s); c = (255, 240, 196); k.poly([g(-3 + 13 * math.cos(b), 14 + 9.5 * math.sin(b)) for b in np.linspace(0, 6.283, 28)], c, None); k.line([g(8, 12), g(8, -28)], c, 4.6 * s); k.line([g(8, -28), g(20, -18), g(20, -6)], c, 4.6 * s); k.done(); over(im, L, a)
def s_song(t):
    """evening; the Fog goes to the sides. Seven notes rise one after another and make a melody; a window at home lights up, the same melody goes back"""
    u = key(t, (0, 0), (3.2, 1)); u = u * u * (3 - 2 * u); im = o2.grade(o7.field(t + 60), (.62, .60, .84)); glow(im, 640, 330, 520, (255, 196, 150), .30); lamp = key(t, (4.5, 0), (4.9, 1)); hx, hy = 640, 296; shadow(im, hx, 452, 150, 9, .10); e6.home(im, hx, hy, .60, 1, lamp, t); q = im.copy(); q = fog(fog(q, t + 11, .85, c=(196, 190, 218), v=30), t + 60, .75, c=(206, 200, 226), v=22); y, x = np.mgrid[0:H, 0:W]; n = np.asarray(Image.fromarray(op.tile(3)[:360, :640]).resize((W, H), Image.BICUBIC)); m = np.clip((np.hypot((x - hx) / 1.5, y - 330) - 620 * u + 190 * (n - .5)) / 170, 0, 1); m = m * m * (3 - 2 * m); im.paste(q.convert("RGB"), (0, 0), Image.fromarray((m * 255 * (1 - .35 * u)).astype("uint8")))
    for i in range(7): a = key(t, (.5 + .46 * i, 0), (.9 + .46 * i, 1)); v = i / 6; ux, uy = 230 + 820 * v, 150 - 62 * math.sin(math.pi * v) - 16 * (i % 2) + 5 * math.sin(t * 1.5 + i); r = 1 - (1 - a) ** 2; f = 1 + .25 * math.exp(-max(0, t - 4.9 - .12 * i) * 3) * (t > 4.9 + .12 * i); note_(im, 640 + (ux - 640) * (.4 + .6 * r), 520 + (uy - 520) * r, 1.12 * f, a, t, i)
    for i in range(3):
        w = (t - 4.7 - .5 * i) / 2.2
        if 0 < w < 1: e4.ring_(im, hx, 340, 50 + 470 * w, .42 * (1 - w), w=5)
    was = im.copy(); jo = key(t, (4.8, 0), (5.3, 1)); o4.girl(im, 240, 704, 440, t, pose={"_look": (.7, -.7 + .3 * jo), "_turn": .6, "_nod": -.35, "_open": max(.5 * abs(math.sin(t * 3.2)) * key(t, (.5, 0), (.8, 1), (3.8, 1), (4.1, 0)), .8 * jo), "_lid": blink(t, 1.6, 3.6, 4.75, 6.4), "_hair": 3 * gust(t, 200, .1)}); o4.runa(im, 1050, 700, 416, t, look=(-.8, -.6), lid=blink(t, 1.1, 3.2, 5.6), smile=jo, turn=-.6, wind=.4)
    im = o6.moonlit(im, was, np.array([.76, .72, .88]) + np.array([.10, .06, 0]) * lamp); lx, ly = o2.lamp_at(1050, 700, 416, .03 * math.sin(t * 1.5)); glow(im, lx, ly, 80, (255, 222, 150), .45); return push(im, t, .1, 7.3, 1.0, 1.06, .5, .45)

# ---------- 5: the door
@once
def front():
    """the wall of the white house at the door, close"""
    im = Image.new("RGBA", (W, H), (236, 224, 216, 255)); k = Paper(im); r = np.random.default_rng(5)
    for _ in range(60): x, y = r.uniform(0, W), r.uniform(0, H); k.line([(x, y), (x + r.uniform(20, 60), y + r.uniform(-3, 3))], (224, 210, 204), 3)
    k.poly([(0, 0), (W, 0), (W, 40), (0, 40)], (150, 74, 64), w=2.6); [k.line([(x, 0), (x + 6, 40)], (118, 56, 52), 2.4) for x in range(20, W, 62)]; k.poly([(0, 40), (W, 40), (W, 56), (0, 56)], (128, 88, 62), w=2.2)
    for x, y, c in [(r.uniform(1010, 1270), r.uniform(520, 700), c) for c in ((214, 92, 80), (238, 190, 96), (150, 130, 190)) * 9]: k.line([(x, y), (x + 6, 740)], (110, 146, 92), 5); [k.circle(x + 11 * math.cos(b), y + 11 * math.sin(b), 8, c, w=1.4) for b in np.linspace(0, 5.03, 5)]; k.circle(x, y, 6, (250, 226, 150), None)
    k.done(); return o3.grain(im, Image.new("RGBA", (W, H)), .10)
def s_door(t):
    """the door opens, warm light comes out; mother stands there; Aya looks at her"""
    im = front().copy(); X, FT, WD, HT = 770, 760, 340, 640; o_ = key(t, (.5, 0), (2.3, 1)); o_ = o_ * o_ * (3 - 2 * o_); en.door(im, X, FT, WD, HT, o_, (150, 98, 66), 1.); a = key(t, (1.7, 0), (2.7, 1)); sm = key(t, (3.0, 0), (3.5, 1))
    if a > 0: q = im.copy(); glow(q, X, 380, 330, (255, 226, 160), .7); e2.mother(q, X + 30 - 14 * a, 806, .66, t * .6, 1., 1., sm, blink(t, 2.95, 4.6)); L = Image.new("L", (W, H)); ImageDraw.Draw(L).polygon([tuple(p) for p in en.arch(X, FT, WD, HT)], fill=255); x0 = X - WD / 2 + WD * max(0, math.cos(o_ * math.radians(104))); ImageDraw.Draw(L).rectangle((0, 0, x0 + 3, H), fill=0); im.paste(q.convert("RGB"), (0, 0), L.filter(ImageFilter.GaussianBlur(.8)).point(lambda v: int(v * a)))
    glow(im, 640, 480, 560, (255, 220, 150), .30 * o_); im = o2.grade(im, np.array([.84, .80, .92]) * (1 - o_) + np.array([1.0, .97, .93]) * o_); cam = Cam(640, 360, 1.0 + .05 * ease(t, 1, 5.5)); jo = key(t, (3.1, 0), (3.6, 1)); op.aya(im, cam, t, x=300, h=800, foot=1060, pose={"_look": (.95, -.35), "_turn": .9, "_flat": .6 * (1 - key(t, (1.4, 0), (1.8, 1))), "_oh": .9 * key(t, (1.6, 0), (2.1, 1), (2.9, 1), (3.2, 0)), "_open": .9 * jo, "_lid": blink(t, .7, 2.0, 3.15, 4.8)}); return im

# ---------- 6: the embrace
@once
def ma_():
    """mother without the wool: she has put it away"""
    o = {}
    for m in ("calm", "smile"): q = e2.mama(m).copy(); h, w = q.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.clip((x - 172) / 5, 0, 1); q *= np.where(y > 470, e, 1)[..., None].astype("float32"); o[m] = q
    return o
@once
def cloth(): q = e2.mama("calm"); return np.concatenate([q[620:790, 520:610], q[620:790, 520:610][::-1], q[620:790, 520:610]])
def s_hug(t):
    """mother holds Aya; both shut their eyes"""
    im = e4.home_(t, 7, .1).resize((W, H), Image.BICUBIC, box=(250, 60, 1050, 510)).filter(ImageFilter.GaussianBlur(5)).convert("RGBA"); glow(im, 640, 330, 560, (255, 226, 160), .40); s = .5 * math.sin(t * 1.15); u = key(t, (0, 0), (1.6, 1)); u = u * u * (3 - 2 * u); l = max(blink(t, .7), key(t, (1.7, 0), (2.1, 1))); d = ma_(); q = e2.wink(d["smile"], l) if l > .04 else d["smile"]; h, w = q.shape[:2]; z = .98; an = -.05 * u + .012 * s; mx, my = 716 - 10 * u + 5 * s, 1000
    lay(im, q, T(mx, my) @ R(an) @ S(z, z) @ T(-w / 2, -h)); X = 560 + 5 * s; cam = Cam(640, 360, 1.); op.aya(im, cam, t, x=X, h=900, foot=1190, pose={"_look": (.5, -.6), "_turn": .5 * u, "head": .10 * u + .012 * s, "_open": .45 * key(t, (.3, 0), (.9, 1)), "_lid": max(blink(t, .9), key(t, (1.9, 0), (2.3, 1))), "_hair": 1})
    P = op.spring([(886, 520), (878, 630), (800, 676), (690, 672), (590 + 6 * (1 - u), 650)], 40); P = [(x + 5 * s, y + 24 * (1 - u)) for x, y in P]; L = Image.new("RGBA", (W, H)); k = Paper(im); g = lambda a, b: (P[-1][0] + a, P[-1][1] + b); k.poly([g(*p) for p in [(16, -30), (-20, -34), (-52, -30), (-84, -20), (-92, -8), (-82, 0), (-90, 10), (-80, 20), (-72, 26), (-44, 32), (-10, 32), (16, 28)]], (252, 220, 198), w=3); [k.line([g(-84, v), g(-50, v - 2)], (206, 150, 128), 2.4) for v in (0, 19)]; k.poly([g(-14, -30), g(-40, -44), (g(-56, -36)), g(-44, -24)], (252, 220, 198), w=2.6); k.done()
    N = [(P[min(len(P) - 1, i + 1)][0] - P[max(0, i - 1)][0], P[min(len(P) - 1, i + 1)][1] - P[max(0, i - 1)][1]) for i in range(len(P))]; N = [(-b / math.hypot(a, b), a / math.hypot(a, b)) for a, b in N]; k = Paper(im); wd = [62 - 20 * i / len(P) for i in range(len(P))]; ed = [(p[0] + n[0] * v, p[1] + n[1] * v) for p, n, v in zip(P, N, wd)], [(p[0] - n[0] * v, p[1] - n[1] * v) for p, n, v in zip(P, N, wd)]; op.strip(im, cloth(), P, 104); q0 = 7; [k.line(v[q0:], INK, 3.4) for v in ed]; e = P[-5:]; k.poly([ed[0][-6], ed[0][-1], ed[1][-1], ed[1][-6]], (98, 130, 74), w=3); [k.line([ed[0][j], ed[1][j]], (80, 108, 60), 2) for j in (-2, -3, -4, -5)]; k.done(); return push(im, t, .1, 5.3, 1.0, 1.06, .5, .3)

# ---------- 7: a table for all
@once
def boy(m):
    """the brother of Runa: the same painted face, another coat and a knitted hat with ears"""
    q = np.asarray(part(f"story-2-open/parts/runa-{m}").convert("RGBA"), "float32") / 255; c = q[..., :3].copy(); r, g, b = c[..., 0], c[..., 1], c[..., 2]; y = np.mgrid[0:c.shape[0], 0:c.shape[1]][0]; coat = np.clip((np.minimum(g, b) - r - .02) * 9, 0, 1) * (y > 170); v = c.max(-1, keepdims=True); c = c * (1 - coat[..., None]) + v * np.array([1.32, .92, .56]) * coat[..., None]; red = np.clip((r - g - .16) * 7, 0, 1) * np.clip((r - .30) * 6, 0, 1) * (y > 168) * (y < 300) * np.maximum(np.hypot((np.arange(c.shape[1])[None] - 196) / 66, (y - 128) / 78) > 1, np.clip((r - g - .33) * 9, 0, 1)); c = c * (1 - red[..., None]) + v * np.array([.62, .78, .98]) * red[..., None]
    im = Image.fromarray((np.dstack([c, q[..., 3]]).clip(0, 1) * 255).astype("uint8")); big = Image.new("RGBA", (W, H)); big.paste(im.crop((0, 0, 375, 700)), (300, 20)); k = Paper(big); X, Y = 300, 20; hat = (86, 116, 150); g = lambda u, w: (X + u, Y + w); ink = (52, 44, 50)
    for P in ([(112, 86), (96, 120), (96, 168), (108, 196), (126, 194), (136, 160), (134, 100)], [(290, 86), (312, 120), (314, 168), (302, 198), (282, 194), (272, 160), (274, 100)]): k.poly([g(*p) for p in P], (74, 102, 136), ink, 3)
    k.circle(*g(204, -2), 19, (244, 236, 222), ink, 3); k.poly([g(204 + 100 * math.cos(a), 84 - 78 * math.sin(a)) for a in np.linspace(0, math.pi, 40)], hat, ink, 3.2); [k.line([g(204 + 100 * math.cos(a) * f, 84 - 78 * math.sin(a) * (1 - .0 * f)) for a in (math.pi / 2,) for f in (0,)] + [g(204 + u, 70)], (70, 98, 132), 2.4) for u in (-66, -34, 0, 34, 66)]; k.poly([g(*p) for p in [(98, 62), (150, 50), (204, 46), (258, 50), (310, 62), (312, 90), (258, 78), (204, 74), (150, 78), (96, 90)]], (240, 232, 216), ink, 3); [k.line([g(u, 52 + abs(u - 204) * .10), g(u, 74 + abs(u - 204) * .10)], (214, 202, 184), 2.2) for u in range(116, 300, 16)]; k.done(); return pre(big.crop((300, 0, 675, 720)))
def bro(im, x, top, s, t, mood, lid):
    q = boy(mood); q = boy("calm-shut") if lid > .72 else boy("calm-half") if lid > .2 else q; return lay(im, q, T(x, top + 1.5 * math.sin(t * 1.7 + 2)) @ R(.02 * math.sin(t * 1.1 + 1)) @ S(s, s) @ T(-204, 0))
def s_table(t):
    """all friends are at the table: two rows; mother is at the end, Runa sits beside her brother"""
    im = e4.home_(t, 7, .15 + t * .002); glow(im, 640, 300, 640, (255, 222, 150), .22); B = [[(0, "happy"), (1.4 + .5 * j, "cheer"), (3.6 + .4 * j, "happy")] for j in range(3)]; sound(im, 200, 640, 460, t, B, [(1.0, 5.0), (.7, 3.0), (2.4, 5.6)]); lv.who(im, "pin", 452, 640, 450, {"_look": (.2, .5), "_lid": blink(t, 1.3, 3.4, 5.4), "_low": .42}, [], 640, sy=lv.breath(t)); o6.vega(im, 850, 650, 470, t, [(0, "happy"), (2.2, "cheer"), (4.4, "happy")], (1.2, 5.6), wind=.1); crowd.group(im, o7.F + "riders", (400, 578), 1130, 640, 450, t, [B[1], B[0], B[2]], [(1.8, 5.2), (.8, 4.4), (2.9, 6.1)], wind=.1)
    lk = lambda a, b: .8 * math.sin(t * .9 + a) * b; o5.cubs(im, 262, 706, 380, t, [B[2], B[0], B[1]], [(1.6, 4.9), (2.1, 5.8), (.9, 3.3)]); lv.who(im, "bolt", 1196, 690, 236, {"_look": (-.6, .3), "_lid": blink(t, .9, 2.9, 4.9), "_low": .42}, [], 690, flip=True, sy=lv.breath(t, .5)); o2.runa(im, 548, 850, 580, t, light=0, lamp=True, look=(.8, 0), lid=blink(t, 1.5, 3.9, 6.0), smile=1, turn=.6, wind=0); bro(im, 668, 286, .64, t, "happy" if t > .6 else "calm", blink(t, 1.1, 3.0, 5.1)); e2.mother(im, 962, 730, .455, t * .3, 1., 1., 1., blink(t, 2.0, 4.7)); op_ = .7 * key(t, (.5, 0), (1, 1)); puppets.missy(im, 806, 890, 590, t, shade=False, pose={"_look": (.7 * math.sin(t * .8), 0), "_turn": .5 * math.sin(t * .8), "_open": op_, "_lid": blink(t, .8, 2.6, 5.5), "_hair": 0, "_tail": 0})
    k = Paper(im); k.poly([(142, 690), (1138, 690), (1130, 724), (150, 724)], (134, 92, 66), None); k.done(); e4.table(im, t); k = Paper(im); [e4.bowl(k, x, y, .84, c) for x, y, c in ((372, 636, (150, 140, 180)), (590, 636, (120, 160, 170)), (694, 636, (226, 184, 110)), (900, 636, (206, 130, 110)))]; k.done(); cr = t * .7; crane(im, 640 + 330 * math.sin(cr - 1), 150 + 24 * math.sin(t * 1.7), 78, t, .05 * math.cos(cr), 2.4, left=math.cos(cr - 1) < 0); return push(im, t, .2, 6.8, 1.09, 1.0, .5, .62)

# ---------- 8: the school
@once
def yard():
    """the library has come down behind the meadow of the house"""
    a = part(op.F + "library").convert("RGB").resize((1282, 720), Image.LANCZOS).crop((0, 0, W, H)); m = part("story-6-end/parts/steppe").convert("RGB").resize((W, H), Image.LANCZOS); m = np.asarray(m, "float32"); g = m[455:640]; g = np.asarray(Image.fromarray(g.astype("uint8")).resize((W, 300), Image.BICUBIC), "float32") * np.array([.97, 1.0, .92]); o = np.asarray(a, "float32").copy(); x = np.arange(W); top = 520 + 22 * np.sin(x / 210. + .6) - 14 * np.cos(x / 95.); y = np.arange(H)[:, None]; k = np.clip((y - top) / 5, 0, 1)[..., None]; G = np.zeros((H, W, 3), "float32"); G[H - 300:] = g; G[:H - 300] = g[:1]; q = o * (1 - k) + G * k; im = Image.fromarray(q.clip(0, 255).astype("uint8")).convert("RGBA"); p = Paper(im)
    for i in range(34): u = i * 39 + 10 * math.sin(i * 2.7); o5.tuft(p, u, 520 + 22 * math.sin(u / 210 + .6) - 14 * math.cos(u / 95) + 6, .62, 0, i)
    p.poly([(330, 640), (420, 640), (640, 590), (840, 560), (930, 556), (930, 546), (830, 548), (620, 570), (440, 606)], (228, 206, 166), None); p.done(); return im
def s_school(t):
    """morning: the library stands at the doorstep. The bell on the post rings; the crane flies to the door"""
    im = yard().copy(); shadow(im, 292, 640, 220, 16, .22); lay(im, e6.house() / np.array([.80, .80, .98, 1], "float32"), T(292, 360) @ S(1.04, 1.04) @ T(-256, -160)); glow(im, 80, 60, 520, (255, 236, 180), .40); im = fog(im, t + 20, .14 * (1 - .6 * ease(t, 0, 4)), c=(250, 240, 226), v=24, low=.5); on = key(t, (1.4, 0), (1.8, 1), (4.6, 1), (6.2, .3)); an = .42 * on * math.sin((t - 1.4) * 5.2); bx, by = 700, 392; wooden(im, (bx - 74, by - 24, bx - 58, 640), 77, (150, 102, 68)); wooden(im, (bx - 86, by - 32, bx + 44, by - 16), 78, (168, 116, 76)); k = Paper(im); g = e5.place(bx, by - 16, an, 1.5); c = g(5 * math.sin((t - 1.4) * 5.2 - .8) * on * 1.6, 50); k.circle(*c, 8, (150, 108, 60), w=2); k.poly([g(*p) for p in [(-7, 4), (7, 4), (17, 14), (21, 34), (29, 46), (-29, 46), (-21, 34), (-17, 14)]], (232, 188, 96), w=2.8); k.line([g(-12, 16), g(-15, 34)], (252, 228, 160), 4); k.line([g(0, -2), g(0, 6)], INK, 5); k.done()
    for i in range(4):
        w = (t - 1.6 - .75 * i) / 1.7
        if 0 < w < 1: e4.ring_(im, bx, by + 30, 50 + 230 * w, .50 * (1 - w), w=5)
    a = min(1, t / 6.2); x, y = 210 + 620 * a, 260 - 90 * math.sin(math.pi * a) + 10 * math.sin(t * 2); crane(im, x, y, 92 - 30 * a, t, -.05 + .2 * a, 2.4); o4.girl(im, 470, 702, 330, t, pose={"_look": (.8, -.5), "_turn": .7, "_open": .85 * key(t, (1.7, 0), (2.1, 1)), "_lid": blink(t, 1.0, 1.75, 3.7, 5.4), "_hair": 3 * gust(t, 400, .1)}); o4.runa(im, 880, 700, 316, t, look=(-.7, -.4), lid=blink(t, 1.3, 3.1, 5.0), smile=key(t, (1.8, 0), (2.2, 1)), turn=-.6, light=0., wind=.4); return push(o5.grass(im, t, 20, 722), t, .2, 6.3, 1.0, 1.05, .55, .5)

# ---------- 9: the free desk
@once
def klass():
    """a quiet class in the library: a big window with the morning, shelves with books, a desk"""
    im = Image.new("RGBA", (W, H), (244, 224, 190, 255)); wooden(im, (0, 0, W, 470), 41, (222, 186, 140)); wooden(im, (0, 470, W, 492), 42, (168, 118, 80)); wooden(im, (0, 492, W, H), 43, (190, 140, 96)); s = o7.field(0, (330, 60, 950, 410)).resize((560, 330)); im.paste(s.convert("RGB"), (400, 70)); k = Paper(im)
    for a, b, c, d in ((384, 54, 976, 74), (384, 396, 976, 414), (384, 54, 404, 414), (956, 54, 976, 414), (585, 60, 597, 404), (768, 60, 780, 404), (390, 172, 970, 182)): k.poly([(a, b), (c, b), (c, d), (a, d)], (156, 106, 72), w=2)
    k.poly([(366, 412), (994, 412), (1004, 430), (356, 430)], (186, 132, 90), w=2.4); r = np.random.default_rng(8)
    for x0 in (40, 1050):
        k.poly([(x0, 60), (x0 + 200, 60), (x0 + 200, 440), (x0, 440)], (134, 90, 62), w=2.6)
        for j in range(3):
            y = 170 + 126 * j; x = x0 + 12
            while x < x0 + 176: w, h = r.uniform(13, 24), r.uniform(70, 98); c = ((188, 92, 78), (110, 140, 120), (206, 166, 96), (112, 124, 160), (222, 206, 176))[r.integers(5)]; k.poly([(x, y - h), (x + w, y - h), (x + w, y), (x, y)], c, w=1.8); k.line([(x + 3, y - h + 14), (x + w - 3, y - h + 14)], (246, 232, 200), 2); x += w + 1
            k.poly([(x0 + 4, y), (x0 + 196, y), (x0 + 196, y + 11), (x0 + 4, y + 11)], (166, 114, 78), w=1.8)
    k.done(); return im
@once
def desk():
    """the desk that is free: a copybook, a pencil, a red apple; a chair waits"""
    im = Image.new("RGBA", (W, H)); k = Paper(im); [k.poly([(a, 440), (b, 440), (b, 560), (a, 560)], (142, 94, 62), w=2.6) for a, b in ((540, 556), (724, 740))]; k.poly([(528, 384), (752, 384), (744, 446), (536, 446)], (176, 122, 80), w=2.8); k.line([(548, 404), (732, 404)], (206, 154, 108), 4); k.poly([(330, 560), (950, 560), (1030, 662), (250, 662)], (222, 172, 116), w=3); k.poly([(250, 662), (1030, 662), (1030, 690), (250, 690)], (180, 126, 80), w=3); [k.poly([(a, 690), (a + 34, 690), (a + 30, 730), (a + 4, 730)], (150, 102, 66), w=2.8) for a in (276, 970)]; [k.line([(330 - 80 * v + 20, 560 + 102 * v), (950 + 80 * v - 20, 560 + 102 * v)], (208, 156, 102), 2) for v in (.3, .62)]
    k.poly([(498, 584), (640, 578), (640, 640), (478, 648)], (253, 249, 238), w=2.4); k.poly([(782, 584), (640, 578), (640, 640), (802, 648)], (255, 252, 243), w=2.4); [k.line([(640 + d * 14, 590 + 11 * i), (640 + d * (132 + 3 * i), 594 + 11 * i)], (196, 206, 226), 1.8) for i in range(5) for d in (-1, 1)]; k.line([(858, 640), (934, 600)], INK, 13); k.line([(858, 640), (934, 600)], (232, 178, 84), 9); k.poly([(858, 634), (846, 646), (863, 644)], (246, 224, 190), w=1.6); k.circle(392, 598, 25, (208, 84, 70), w=2.6); k.line([(392, 576), (398, 560)], (110, 76, 52), 4); k.poly([(398, 566), (418, 556), (424, 566), (408, 574)], (122, 158, 92), w=1.8); k.circle(384, 590, 5, (246, 178, 160), None); k.done(); return im
def s_desk(t):
    """a sunbeam lies on the free desk at the window; the crane sits down on the sill and waits. The end of the story: the place is for the child who plays"""
    im = klass().copy(); u = key(t, (0, 0), (4, 1)); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); [d.polygon([(a, 74), (b, 74), (b + 90, 720), (a - 120, 720)], fill=(255, 238, 186, int(66 * (.5 + .5 * u)))) for a, b in ((410, 580), (602, 764), (784, 952))]; m = np.asarray(L.getchannel("A"), "float32"); m = ndimage.gaussian_filter(m, 14) * (1 + .06 * math.sin(t * .9)); beam = Image.fromarray(np.dstack([np.full((H, W), v, "uint8") for v in (255, 238, 186)] + [m.clip(0, 255).astype("uint8")])); im.alpha_composite(beam); q = desk(); shadow(im, 640, 708, 360, 12, .25); im.alpha_composite(q); im.alpha_composite(Image.fromarray((np.asarray(beam, "float32") * np.array([1, 1, 1, .5])).astype("uint8"))); glow(im, 640, 600, 330, (255, 240, 196), .26 * u)
    r = np.random.default_rng(3); k = Paper(im)
    for i in range(20): x, y, p = r.uniform(380, 980), r.uniform(90, 640), r.uniform(0, 6); k.circle(x + 16 * math.sin(t * .5 + p), y - 9 * t + 10 * math.sin(t * .7 + p), 1.5 + (i % 3) * .5, (255, 248, 222), None)
    k.done(); a = key(t, (.4, 0), (3.2, 1)); a = a * a * (3 - 2 * a); x, y = 1180 + (866 - 1180) * a, 210 + (376 - 210) * a - 60 * math.sin(math.pi * a); crane(im, x, y, 84, t, .08 * (1 - a), 2.5 * (1 - a) + .12, left=True); return push(im, t, .3, 6.4, 1.0, 1.10, .5, .72)

SHOTS = op.veiled("story-7-end", dict(ask=s_ask, tell=s_tell, mine=s_mine, song=s_song, door=s_door, hug=s_hug, table=s_table, school=s_school, desk=s_desk), HAZE)
POSTER = {"story-7-end": "table"}
AI = {}
