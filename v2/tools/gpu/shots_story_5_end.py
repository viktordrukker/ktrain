"""The finale of the fifth season (v2/STORY.md): the forest is behind, the crane brings a letter, Aya reads it herself; the fifth note; roofs and stars.
In the letter only A is a real letter: the film is one for three languages, the words are in the caption."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_4_end as e4, shots_story_5_open as o5
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
HAZE = (224, 208, 190)
Paper, fog, crane, push, Cam = op.Paper, op.fog, op.crane, o3.push, op.Cam
MIST = (240, 230, 208)

# ---------- the letter
def place(x, y, a, s): cs, sn = math.cos(a), math.sin(a); return lambda u, v: (x + (u * cs - v * sn) * s, y + (u * sn + v * cs) * s)
def envelope(im, x, y, s, a=0., up=0.):
    """an envelope with a red seal, 100 x 66; up = how far the flap is open"""
    g = place(x, y, a, s); k = Paper(im); w = max(1.2, 2.2 * s ** .6); f = lambda v: -33 + (38 - 72 * up) * v
    if up > .5: k.poly([g(-50, -33), g(0, f(1)), g(50, -33)], (232, 216, 184), w=w)
    k.poly([g(-50, -33), g(50, -33), g(50, 33), g(-50, 33)], (250, 240, 218), w=w); [k.line([g(d * 50, 33), g(d * 6, 0)], (206, 188, 156), w * .8) for d in (-1, 1)]
    if up <= .5: k.poly([g(-50, -33), g(0, f(1)), g(50, -33)], (242, 228, 198), w=w)
    if up < .1: k.circle(*g(0, 4), 8.5 * s, (200, 78, 62), w=w * .8); k.circle(*g(0, 4), 4.6 * s, (222, 112, 90), None)
    k.done(); return im
@once
def words():
    """lines of small waves like a quick hand"""
    o = []
    for i in range(5):
        r = np.random.default_rng(40 + i); x, l = (-96 + (46 if i == 0 else 0)), []
        while x < (90 if i < 4 else 20):
            n = r.uniform(16, 34)
            if x + n > 106: break
            m = int(n / 2.4); l.append([(x + n * j / m, -5.5 * abs(math.sin(j * 1.35 + i)) * (1.5 if j % 5 == 0 else 1)) for j in range(m + 1)]); x += n + 9
        o.append(l)
    return o
def sheet(im, x, y, s, a, read, t, fold=1.):
    """the sheet, 240 x 300: a big A, lines, and a small house below; read 0..1 = how far she has read: these words are warm"""
    g0 = place(x, y, a, s); g = lambda u, v: g0(u, v * fold); w = max(1.2, 2.4 * s ** .5); k = Paper(im); k.poly([g(-120, -150), g(0, -153), g(120, -148), g(118, 0), g(121, 150), g(0, 153), g(-121, 149), g(-118, 0)], (252, 245, 228), w=w); k.line([g(-115, 0), g(115, 0)], (232, 220, 196), 2 * s); ink, hot = np.array([112, 108, 138.]), np.array([206, 116, 60.]); q = read * 5
    for i, l in enumerate(words()):
        for j, p in enumerate(l): v = min(1, max(0, (q - i - (j + (i == 0)) / (len(l) + (i == 0))) * 3)); k.line([g(u, -98 + i * 30 + d) for u, d in p], tuple(int(c) for c in ink + (hot - ink) * v), 3.1 * s)
    k.done(); v = min(1, max(0, q * 5)); v > 0 and glow(im, *g(-84, -112), 42 * s, (255, 206, 120), .5 * v); k = Paper(im); e2.letter(k, "A", *g(-82, -114), 36 * s, a, fold, tuple(int(c) for c in ink + (np.array([214, 112, 52.]) - ink) * v))
    k.poly([g(-26, 128), g(-26, 86), g(34, 86), g(34, 128)], (252, 240, 216), w=w * .8); k.poly([g(-38, 88), g(4, 50), g(46, 88)], (206, 92, 74), w=w * .8); k.poly([g(-6, 128), g(-6, 102), g(10, 102), g(10, 128)], (156, 106, 70), w=w * .7); k.poly([g(16, 96), g(28, 96), g(28, 108), g(16, 108)], (255, 214, 118) if read > .6 else (190, 206, 214), w=w * .6); [k.line([g(-70 + 9 * i, 128), g(-68 + 9 * i, 120)], (120, 156, 96), 2.4 * s) for i in range(4)]; [k.line([g(56 + 9 * i, 128), g(58 + 9 * i, 120)], (120, 156, 96), 2.4 * s) for i in range(4)]; k.done()
    if read > .7: b = min(1, (read - .7) / .3); glow(im, *g(22, 102), 60 * s, (255, 214, 130), .5 * b)
    return im
def bearer(im, x, y, s, t, a=0., left=True, swing=0., load=True):
    """the crane with the letter on a thread"""
    if load: lx, ly = x + swing * 40, y + s * .92; k = Paper(im); k.line([(x, y + s * .12), (lx, ly - 26 * s / 100)], (206, 92, 74), 2); k.done(); envelope(im, lx, ly, .72 * s / 100, .25 * swing)
    return crane(im, x, y, s, t, a, 2.7, left=left)
def warm(im, k=1.): return o2.grade(im, np.array([1.06, .99, .90]) ** k)

# ---------- 1: the edge of the forest
def s_out(t):
    """the last trees; there is much light in front of them. The trackers are glad; the crane comes with a letter"""
    im = warm(e4.wood()); glow(im, 640, 330, 520, (255, 236, 178), .46 + .10 * ease(t, 0, 5)); im = fog(im, t + 5, .16, c=MIST, v=30, low=.4); hop = 6 * abs(math.sin(t * 4.0)) * key(t, (.6, 0), (1., 1), (3.2, 1), (3.6, 0)); a = key(t, (3.0, 0), (6.6, 1)); a_ = a * a * (3 - 2 * a) * .4 + a * .6; see = key(t, (3.5, 0), (3.9, 1))
    o5.cubs(im, 316, 692 - hop, 450, t, [[(0, "cheer"), (3.4, "happy")], [(0, "happy"), (.9, "cheer"), (4.0, "happy")], [(0, "happy"), (1.4, "cheer"), (3.7, "happy")]], [(5.0, 7.1), (5.6,), (5.2, 7.4)], sway=1.3); X = 764
    hr = key(t, (5.6, 0), (6.5, 1)); r0 = np.array(puppets.hands(X, 694, 500, 1)); tip = np.array([X + 150., 430]); o4.girl(im, X, 694 - .5 * hop, 500, t, right=tuple(r0 + (tip - r0) * hr) if hr > .02 else None, pose={"_look": (-.7 + 1.5 * see, -.1 - .75 * see + .5 * hr), "_turn": -.6 + 1.2 * see, "_nod": -.45 * see * (1 - hr), "_open": .75 - .35 * see + .35 * hr, "_lid": blink(t, 1.6, 3.55, 5.4, 7.3), "_hair": 3 * math.sin(t * 4) * (hop > .1)}); o4.runa(im, 1120, 690, 468, t, look=(-.8 + .9 * see, -.1 - .7 * see), lid=blink(t, 2.1, 3.7, 6.3), smile=1)
    x, y = 1380 - 462 * a_, 60 + 235 * a_ - 40 * math.sin(math.pi * a_) + 7 * math.sin(t * 2.2); a > 0 and bearer(im, x, y, 116, t, -.05, True, .5 * math.sin(t * 2.4) * (1 - .6 * a)); return push(o5.grass(im, t, 20, 716), t, .2, 8.2, 1.0, 1.07, .62, .5)

# ---------- 2: a letter for Aya
def soft(t, dx=0.): im = e4.wood().resize((W, H), Image.BICUBIC, box=(230 + dx, 130, 1130 + dx, 636)).filter(ImageFilter.GaussianBlur(4)).convert("RGBA"); im = warm(im); glow(im, 700, 260, 520, (255, 236, 186), .30); return fog(im, t + 17, .16, c=MIST, v=30, low=.3)
def hold2(X, y, d=88): return (X - d, y), (X + d, y)
def s_letter(t):
    """the envelope comes down into her hands; the seal opens, and a sheet comes out"""
    cam = Cam(640, 360, 1.02 + .05 * ease(t, .3, 7)); im = soft(t); X = 640; land = key(t, (.5, 0), (2.2, 1)); fl = key(t, (3.1, 0), (3.8, 1)); sh = key(t, (3.7, 0), (5.2, 1)); away = key(t, (2.3, 0), (4.6, 1)); joy = key(t, (4.6, 0), (5.3, 1)); up = key(t, (.5, 0), (1.5, 1)); ey = 560 - 4 * math.sin(t * 1.6); lr = [(X - 118, 690), (X + 118, 690)]; q = [(X - 84, ey + 26), (X + 84, ey + 26)]; L_, R_ = [tuple(np.array(a) * (1 - up) + np.array(b) * up) for a, b in zip(lr, q)]
    ex, ey0 = X + 210 * (1 - land), 330 + (ey - 330) * land - 30 * math.sin(math.pi * land)
    def show(o):
        if t < 2.2: return
        x, y = cam(X, ey); s = 1.75 * cam.z
        if fl > .5: envelope(o, x, y, s, 0, fl); sh > 0 and part_sheet(o, x, y, s, sh, t)
        else: envelope(o, x, y, s, 0, fl)
    op.aya(im, cam, t, x=X, foot=1050, left=L_, right=R_, hold=show, pose={"_look": (.55 * (1 - land), -.35 + 1.05 * land - .2 * joy), "_turn": .4 * (1 - land), "_nod": .30 * land, "_oh": .75 * key(t, (.8, 0), (1.2, 1), (3.0, 1), (3.4, 0)), "_open": .7 * joy, "_lid": blink(t, .6, 2.35, 4.55, 6.4), "_hair": 3 * gust(t, 600, .1), "_tail": 4 * gust(t, 600, .2)})
    if t < 2.2: envelope(im, *cam(ex, ey0), (1.0 + .75 * land) * cam.z, .20 * (1 - land) * math.sin(t * 3))
    fl_ = key(t, (1.0, 0), (3.0, 1)); crane(im, *cam(ex + 20 + 190 * fl_ + 20 * math.sin(t * 1.3), 200 - 40 * fl_ + 8 * math.sin(t * 2.1)), 120, t, -.06, 2.6, left=True); return fog(im, t + 33, .05, c=MIST, v=46, low=.8)
def part_sheet(o, x, y, s, u, t):
    """the sheet rises out of the envelope: its lower part is hidden by the front of the envelope"""
    top = Image.new("RGBA", (W, H)); z = .28 * s; sheet(top, x, y - 33 * s + 150 * z - 146 * z * u, z, 0, 0, t); m = np.asarray(top).copy(); m[int(y - 33 * s) + 1:] = 0; o.alpha_composite(Image.fromarray(m)); k = Paper(o); k.line([(x - 50 * s, y - 33 * s), (x + 50 * s, y - 33 * s)], INK, 2.6); k.done()

# ---------- 3: she reads
def arm(im, x, y, d):
    """her sleeve and hand at the edge of the sheet; d = -1 left, 1 right"""
    g = lambda u, v: (x - d * u, y + v); k = Paper(im); k.poly([g(*p) for p in [(-26, 330), (-74, 120), (-66, 40), (-14, 32), (40, 60), (96, 330)]] if False else [g(*p) for p in [(-150, 420), (-86, 86), (-70, 58), (-6, 58), (12, 88), (10, 420)]], (222, 174, 82), w=3.2); k.poly([g(*p) for p in [(-84, 92), (-74, 50), (-4, 50), (12, 92)]], (202, 154, 72), w=3); [k.line([g(-68 + 15 * i, 56), g(-72 + 17 * i, 88)], (164, 120, 56), 2.2) for i in range(5)]
    k.poly([g(*p) for p in [(-66, 54), (-68, 18), (-52, -14), (-28, -26), (10, -40), (30, -38), (34, -24), (22, -14), (-4, -6), (2, 16), (-8, 52)]], (252, 224, 204), w=2.8); k.line([g(-30, -8), g(-10, -10)], (214, 160, 140), 2.2); k.poly([g(16, -36), g(29, -36), g(31, -26), g(20, -22)], (255, 238, 226), None); k.done(); return im
def s_read(t):
    """a close view of the letter: the words become warm one after another; a light comes on in the window of the painted house"""
    im = soft(t, 40).filter(ImageFilter.GaussianBlur(5)).convert("RGBA"); rd = key(t, (1.2, 0), (6.2, 1)); y = 330 + 4 * math.sin(t * 1.5); a = .012 * math.sin(t * 1.1); L = Image.new("RGBA", (W, H)); k = Paper(L); k.poly([(434, y - 250), (870, y - 250), (870, y + 300), (434, y + 300)], (70, 56, 50), None); k.done(); L = L.filter(ImageFilter.GaussianBlur(18)); L.putalpha(L.getchannel("A").point(lambda v: int(v * .30))); im.alpha_composite(L); was = im.copy(); sheet(im, 640, y, 1.80, a, rd, t); im = o3.grain(im, was, .05); [arm(im, 640 + d * 214, y + 96, d) for d in (-1, 1)]
    k = Paper(im); [(lambda b, r: 0 < b < 1 and k.circle(640 + r.uniform(-190, 190), y + 140 - 60 * r.random() - 170 * b, 3.4 * math.sin(math.pi * b), (255, 222, 146), None))((t - 5.2 - i * .16) / 2.2, np.random.default_rng(i)) for i in range(14)]; k.done(); return push(im, t, .2, 8.2, 1.0, 1.10, .5, .30)

# ---------- 4: the fifth note
def s_note(t):
    """she holds the letter to her heart: a note comes from it, and she knows it"""
    cam = Cam(640, 352, 1.05 + .06 * ease(t, .2, 5.6)); im = soft(t, -30); X = 560; N = .9; ring = key(t, (N, 0), (N + .15, 1), (3.6, 1), (5.4, .3)); joy = key(t, (2.7, 0), (3.4, 1)); sh = key(t, (3.3, 0), (3.5, 1), (4.7, 1), (4.95, 0)); y = 548 + 3 * math.sin(t * 1.5); gx, gy = cam(X, y); glow(im, gx, gy - 30, 420, (255, 226, 156), .20 + .32 * ring)
    for i in range(3):
        u = (t - N - .55 * i) / 2.4
        if 0 < u < 1: e4.ring_(im, gx, gy - 30, 120 + 400 * u, .40 * (1 - u), w=6)
    fx, fy = cam(980, 1010); rh = 820 * cam.z; o2.runa(im, fx, fy, rh, t, light=.6, look=(-.95, .3 - .3 * joy), lid=blink(t, .6, 2.9, 4.6), smile=joy, oh=.5 * ring * (1 - joy), turn=-.7, swing=.03 * math.sin(t * 1.6), wind=.4)
    def show(o): sheet(o, *cam(X, y), .66 * cam.z, .03 * math.sin(t * 1.2), 1, t)
    op.aya(im, cam, t, x=X, foot=1030, left=(X - 84, y + 66), right=(X + 84, y + 66), hold=show, pose={"_look": (0, .8 * (1 - key(t, (N + .1, 0), (N + .5, 1)))), "_nod": .6 * (1 - ring), "_oh": .6 * key(t, (N + .1, 0), (N + .4, 1), (2.6, 1), (2.9, 0)), "_open": .6 * joy, "_lid": max(blink(t, .5, 2.75), sh), "head": .03 * math.sin(t * 1.3) * joy, "_hair": 3 * gust(t, 600, .1), "_tail": 4 * gust(t, 600, .2)}); return fog(im, t + 33, .05, c=MIST, v=46, low=.8)

# ---------- 5: roofs and stars
@once
def dark():
    """another part of the city at night: no lamp is lit yet"""
    a = np.asarray(part("story-3-end/parts/roofs").convert("RGB").resize((W, H), Image.LANCZOS), "float32"); from scipy import ndimage as nd; y, x = np.mgrid[0:H, 0:W]; off = np.clip((a[..., 0] - a[..., 2] + 6) / 40, 0, 1) * np.clip((y - 304) / 14, 0, 1); off = nd.gaussian_filter(nd.grey_dilation(off, 5), 2)[..., None]; g = a.mean(-1, keepdims=True); q = a * (1 - off) + (g * .42 + 12) * np.array([.62, .74, 1.12]) * off; return (q * np.array([.74, .80, .98]))[:, ::-1].copy()
def night(t, s=1.):
    im = Image.fromarray(dark().clip(0, 255).astype("uint8")).convert("RGBA"); g = Image.new("RGBA", (W, H)); q = Paper(g); [q.circle(x, y, r * (.8 + .35 * math.sin(t * 2.2 + p)), (240, 244, 255), None) for x, y, r, p in e4.starfield()]; q.done(); s < 1 and g.putalpha(g.getchannel("A").point(lambda v: int(v * s))); im.alpha_composite(g); return im
def s_roofs(t):
    """evening is over, stars come out above the dark roofs; the crane flies on"""
    n = key(t, (.0, 0), (3.6, 1)); im = night(t, n); u = min(1, t / 7.2); x, y = -60 + 900 * u, 330 - 190 * u + 26 * math.sin(u * 7); glow(im, x, y, 130, (220, 230, 255), .30); crane(im, x, y, 120 - 50 * u, t, -.10 + .06 * math.cos(u * 7), 2.5); return push(im, t, 0, 7.4, 1.14, 1.0, .5, .3)

SHOTS = op.veiled("story-5-end", dict(out=s_out, letter=s_letter, read=s_read, note=s_note, roofs=s_roofs), HAZE)
POSTER = {"story-5-end": "note"}
AI = {}
