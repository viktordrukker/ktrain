"""The opening of the seventh season (v2/STORY.md): the last Fog, not a bad one: forgotten things float in it. Nobody can pass alone, so all hold the red scarf.
Pictures: story-6-end/parts/steppe is the world of the steppe; parts/riders-<mood> are Alp, Timur and Yara with a horse."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig, crowd
import shots_story_1_open as op, shots_story_2_open as o2, shots_story_3_open as o3, shots_story_4_open as o4, shots_story_5_open as o5, shots_story_5_end as e5, shots_story_6_end as e6
from scipy import ndimage
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-7-open/parts/"; HAZE = (226, 226, 236)
Paper, fog, crane, push, Cam = op.Paper, op.fog, op.crane, o3.push, op.Cam
FOGC = (228, 228, 238); SKIN = (250, 220, 200)

def field(t, box=None): im = e6.sway_(t); return im if box is None else im.resize((W, H), Image.BICUBIC, box=box).convert("RGBA")
def thick(im, t, k, v=26, low=0.): return fog(fog(im, t + 11, .72 * k, c=FOGC, v=v, low=low), t * .8 + 60, .62 * k, c=(236, 234, 242), v=v * .7, low=low)
def riders(im, x, foot, h, t, moods, lids=None, sway=1., bob=0.):
    """Alp, Timur and Yara; the horse stands behind them, it moves its ears, its head and its tail"""
    def mv(X, Y):
        ear = crowd.spot(X, Y, 685, 45, 48); head = np.clip((X - 600) / 60, 0, 1) * np.clip((190 - Y) / 60, 0, 1); tail = np.exp(-((X - 50) / 48) ** 2) * np.clip((Y - 260) / 280, 0, 1); f = max(0, math.sin(t * 1.1 + 1)) ** 8; return ear * 7 * f * math.sin(t * 16) + tail * 16 * math.sin(t * 1.3) + 0 * head, head * 5 * math.sin(t * .8) + bob * 0
    shadow(im, x, foot - 6, h * .52, 13, .30); return crowd.group(im, F + "riders", (400, 578), x, foot, h, t, moods, lids, wind=.4, move=mv, sway=sway)

# ---------- 1: the last Fog
def s_fog(t):
    """the girls come to a wall of Fog in the middle of the steppe; the crane turns round before it"""
    im = field(t); u = ease(t, 0, 7); front = np.mgrid[0:H, 0:W][1]; q = thick(thick(im, t, 1.2), t + 33, 1.0); m = np.clip((front - 560 + 40 * math.sin(t * .5) + 60 * (np.asarray(Image.fromarray(np.roll(op.tile(3), int(t * 6), 0)[:180, :320]).resize((W, H), Image.BICUBIC)) - .5) * 4) / 280, 0, 1); m = (m * m * (3 - 2 * m))[..., None] * .97; im = Image.fromarray((np.asarray(im.convert("RGB"), "float32") * (1 - m) + np.asarray(q.convert("RGB"), "float32") * m).astype("uint8")).convert("RGBA"); im = fog(im, t + 40, .16, c=FOGC, v=24, low=.6)
    w = key(t, (.2, 0), (3.4, 1)); st = 7 * w; on = t < 3.4; b = lambda p: 5 * abs(math.sin(math.pi * (st + p))) * on; x = 40 + 420 * w; see = key(t, (3.2, 0), (3.6, 1)); s2 = key(t, (5.4, 0), (5.8, 1)); o4.runa(im, x - 200, 692 - b(.6), 470, t, look=(.9, -.05), lid=blink(t, 1.9, 4.4, 5.9), turn=.6, wind=.3, oh=.5 * key(t, (3.8, 0), (4.2, 1), (5.6, 1), (6, 0))); o4.girl(im, x, 696 - b(0), 500, t, step=st if on else 0, stride=.62 * on, pose={"_look": (.85 - 1.5 * s2, -.05 - .25 * see * (1 - s2)), "_turn": .8 - 1.4 * s2, "_open": .3 * (1 - see), "_oh": .8 * key(t, (3.4, 0), (3.8, 1), (5.2, 1), (5.5, 0)), "_flat": .6 * see, "_lid": blink(t, 1.3, 3.3, 5.45, 6.8), "_hair": -4 * on, "_tail": -8 * on})
    a = key(t, (.6, 0), (6.6, 1)); an = math.pi * (1.15 - 1.5 * a); crane(im, 760 + 170 * math.cos(an), 250 - 90 * math.sin(an) * .7, 96, t, -.05, 2.5, left=math.sin(an) < 0); return push(o5.grass(im, t, 12, 716), t, .2, 7.2, 1.06, 1.0, .3, .6)

# ---------- 2: forgotten things
def ball(k, g, s): k.poly([g(40 * math.cos(a), 40 * math.sin(a)) for a in np.linspace(0, 6.283, 44)], (214, 96, 78), w=2.6 * s); k.poly([g(40 * math.cos(a), 11 * math.sin(a) + 2) for a in np.linspace(0, math.pi, 22)] + [g(40 * math.cos(a), 11 * math.sin(a) - 16) for a in np.linspace(math.pi, 0, 22)], (246, 232, 204), w=1.8 * s); k.poly([g(-22, -27), g(-10, -32), g(-20, -18)], (236, 150, 130), None)
def mitten(k, g, s): k.poly([g(*p) for p in [(-24, 34), (-27, -6), (-22, -34), (-4, -44), (14, -36), (20, -10), (32, -20), (42, -12), (36, 6), (20, 18), (20, 34)]], (96, 138, 168), w=2.6 * s); k.poly([g(*p) for p in [(-28, 32), (24, 32), (24, 50), (-28, 50)]], (236, 226, 208), w=2.4 * s); [k.line([g(-20 + 11 * i, 34), g(-20 + 11 * i, 48)], (190, 178, 160), 2 * s) for i in range(5)]; k.poly([g(-4, -18), g(6, -8), g(-4, 2), g(-14, -8)], (240, 226, 196), None)
def boat(k, g, s): k.poly([g(-52, 4), g(52, 4), g(28, 32), g(-28, 32)], (248, 244, 232), w=2.6 * s); k.poly([g(-24, 4), g(0, -44), g(24, 4)], (236, 228, 212), w=2.4 * s); k.line([g(0, -44), g(0, 30)], (190, 182, 170), 2 * s); k.line([g(-52, 4), g(-12, 30)], (206, 198, 184), 2 * s); k.line([g(52, 4), g(12, 30)], (206, 198, 184), 2 * s)
def cup(k, g, s): k.poly([g(26, -16), g(48, -14), g(46, 14), g(24, 16)], (226, 178, 96), w=2.4 * s); k.poly([g(30, -8), g(40, -6), g(38, 8), g(29, 8)], FOGC, w=1.8 * s); k.poly([g(-30, -30), g(30, -30), g(25, 32), g(-25, 32)], (236, 190, 106), w=2.6 * s); [k.circle(*g(u, v), 5.4 * s, (250, 240, 214), None) for u, v in ((-14, -10), (8, -12), (-3, 10), (15, 12), (-17, 18))]
def brolly(k, g, s): k.line([g(0, -40), g(0, 44), g(6, 54), g(16, 52), g(18, 42)], INK, 7 * s); k.line([g(0, -40), g(0, 44), g(6, 54), g(16, 52), g(18, 42)], (170, 118, 78), 4 * s); P = [g(60 * math.cos(a), -52 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [g(-60 + 40 * i / 1, 0 + (-8 if i % 1 else 0)) for i in (0,)] + [g(-40, -9), g(-20, 0), g(0, -9), g(20, 0), g(40, -9), g(60, 0)]; k.poly(P, (120, 156, 116), w=2.6 * s); [k.line([g(0, -52), g(u, -2)], (88, 122, 88), 2 * s) for u in (-20, 20)]
def album(k, g, s): k.poly([g(-44, -30), g(-2, -24), g(-2, 32), g(-44, 26)], (250, 244, 228), w=2.4 * s); k.poly([g(44, -30), g(-2, -24), g(-2, 32), g(44, 26)], (250, 244, 228), w=2.4 * s); [k.line([g(d * 10, -14 + 10 * i), g(d * 36, -18 + 10 * i)], (176, 170, 190), 2.4 * s) for i in range(4) for d in (-1, 1) if not (d < 0 and i > 1)]; k.poly([g(-36, 18), g(-26, 2), g(-14, 20)], (206, 110, 84), None)
def keyed(k, g, s): x, y = g(0, 0); u, v = g(1, 0); o4.door_key(k, x, y, .92 * s, math.atan2(v - y, u - x))
THINGS = [(ball, 190, 300, 1.25, 0, 1.3), (boat, 420, 190, 1.05, 1.1, .8), (brolly, 640, 316, 1.55, 2.3, 1.5), (mitten, 860, 196, 1.15, 3.1, .9), (cup, 1010, 366, 1.3, 4.4, 1.35), (album, 330, 440, 1.15, 5.2, 1.1), (keyed, 1140, 214, 1.0, 6.4, .8), (boat, 812, 470, .8, 7.7, .7)]
def adrift(im, t, a=1., only=None, dy=0.):
    """each thing comes out of the Fog and goes back into it, at its own time"""
    for i, (f, x, y, s, ph, v) in enumerate(THINGS):
        if only is not None and i not in only: continue
        see = a * min(1, max(0, .72 + .55 * math.sin(t * .75 + ph))); X, Y, an = x + 22 * v * (t - 4) + 12 * math.sin(t * .6 + ph), y + dy + 13 * math.sin(t * .9 + ph * 1.7), .20 * math.sin(t * .55 + ph)
        if see <= 0: continue
        L = Image.new("RGBA", (W, H)); k = Paper(L); f(k, e5.place(X, Y, an, s), s); k.done(); q = np.asarray(L, "float32").copy(); fc = np.array(FOGC); d = .34 + .14 / v; q[..., :3] = q[..., :3] * (1 - d) + fc * d; q[..., 3] *= see; im.alpha_composite(Image.fromarray(q.clip(0, 255).astype("uint8")))
    return im
def s_things(t):
    """inside the Fog: a ball, a mitten, a paper boat, a cup float by, all of them soft and pale; Aya looks at them and is not afraid"""
    im = thick(field(t), t, 1.02, v=30); adrift(im, t, key(t, (.3, 0), (1.6, 1))); im = fog(im, t + 90, .22, c=(238, 236, 244), v=44); cam = Cam(640, 360, 1.); X = 640; lx = .85 * math.sin(t * .8 - 1.2); op.aya(im, cam, t, x=X, h=640, foot=1120, pose={"_look": (lx, -.35 + .2 * math.sin(t * 1.1)), "_turn": .6 * lx, "_flat": .4 * (1 - key(t, (2.4, 0), (3.0, 1))), "_oh": .7 * key(t, (1.0, 0), (1.5, 1), (3.0, 1), (3.5, 0)), "_open": .35 * key(t, (4.4, 0), (5.0, 1)), "_lid": blink(t, .8, 2.7, 4.35, 6.4), "_hair": 4 * gust(t, 600, .1), "_tail": 6 * gust(t, 600, .2)}); im = fog(im, t + 130, .15, c=(238, 236, 244), v=60, low=.9); return push(im, t, .2, 7.7, 1.0, 1.05, .5, .5)

# ---------- 3: three more friends
def s_friends(t):
    """three friends and a horse come out of the Fog; the girls are glad"""
    c = key(t, (.3, 0), (3.2, 1)); im = field(t + 3); im = thick(im, t, .92, v=30, low=.2); L = im.copy(); hb = 4 * abs(math.sin(t * 4.6)) * (t < 3.2); riders(L, 300 + 130 * c, 696 - hb, 560, t, [[(0, "calm"), (3.6, "happy")], [(0, "think"), (3.2, "happy"), (4.6, "cheer"), (6.4, "happy")], [(0, "calm"), (4.0, "happy")]], [(1.6, 5.4), (1.2,), (2.2, 5.9)]); im = Image.blend(im.convert("RGB"), L.convert("RGB"), .12 + .88 * c).convert("RGBA"); w = key(t, (3.2, 0), (4.0, 1), (6.0, 1), (6.7, 0)); X, FT, HB = 950, 698, 500; r0 = np.array(puppets.hands(X, FT, HB, -1)); tip = np.array([X - 128 + 12 * math.sin(t * 7) * w, 400.]); g = key(t, (2.9, 0), (3.4, 1))
    o4.girl(im, X, FT, HB, t, left=tuple(r0 + (tip - r0) * w) if w > .02 else None, pose={"_look": (-.9, -.05), "_turn": -.8, "_oh": .8 * key(t, (.9, 0), (1.3, 1), (2.9, 1), (3.2, 0)), "_open": .75 * g, "_lid": blink(t, .7, 3.0, 5.2, 6.8)}); o4.runa(im, 1130, 694, 466, t, look=(-.95, -.05), lid=blink(t, 1.5, 3.4, 6.0), smile=g, turn=-.6, wind=.3); im = fog(im, t + 90, .10, c=(238, 236, 244), v=44, low=.8); return push(o5.grass(im, t, 30, 716), t, .2, 7.2, 1.0, 1.06, .45, .6)

# ---------- 4: alone
def s_alone(t):
    """Aya goes into the Fog alone; it is quiet; then she comes out at the same place and does not understand"""
    im = field(t + 9); im = thick(im, t, .95, v=30, low=.2); riders(im, 330, 696, 540, t, [[(0, "calm"), (2.2, "think"), (5.4, "calm")], [(0, "happy"), (2.0, "think"), (5.6, "calm")], [(0, "calm"), (2.5, "think"), (5.8, "happy")]], [(1.2, 4.0, 6.6), (3.4, 7.0), (1.7, 4.6)]); o4.runa(im, 660, 692, 450, t, look=(.9, 0), lid=blink(t, 1.4, 3.6, 6.2), turn=.6, oh=.6 * key(t, (2.2, 0), (2.7, 1), (5.2, 1), (5.7, 0)), wind=.3); was = im.copy()
    a = key(t, (.5, 0), (2.7, 1)); b = key(t, (4.0, 0), (6.0, 1)); back = t > 3.4; x = 800 + 400 * a - 330 * b; st = 5 * a + 4 * b; on = .5 < t < 2.7 or 4.0 < t < 6.0; hid = key(t, (1.2, 0), (2.6, 1), (4.0, 1), (5.3, 0)); d = -1 if back else 1; z = 1 - .07 * a + .07 * b; o4.girl(im, x, 698 - 26 * (1 - z) / .07 * .5 - 5 * abs(math.sin(math.pi * st)) * on, 495 * z, t, step=st if on else 0, stride=.6 * on, pose={"_look": (.85 * d * (1 - 1.0 * key(t, (6.1, 0), (6.4, 1))), -.05), "_turn": .8 * d * (1 - .9 * key(t, (6.1, 0), (6.4, 1))), "_flat": .8 * back, "_oh": .8 * key(t, (4.9, 0), (5.4, 1), (6.8, 1), (7.2, 0)), "_lid": blink(t, .6, 5.6, 6.15, 7.3), "head": .05 * key(t, (6.3, 0), (6.8, 1))}); im = Image.blend(im.convert("RGB"), was.convert("RGB"), hid).convert("RGBA")
    a_ = t * .9; crane(im, 640 + 24 * math.sin(a_), 170 + 12 * math.sin(t * 1.9), 88, t, .04 * math.sin(a_), 2.4); im = fog(im, t + 90, .10, c=(238, 236, 244), v=44, low=.8); return push(o5.grass(im, t, 70, 716), t, .2, 7.7, 1.0, 1.05, .6, .6)

# ---------- 5: the red scarf
@once
def wool(n=7): a = op.knit(); m = a[14:max(40, a.shape[0] - 70)]; return np.concatenate([m if i % 2 == 0 else m[::-1] for i in range(n)] + [a[-70:]])
BODY = [[(228, 440), (216, 480), (206, 500), (208, 506), (248, 526), (244, 558), (250, 562), (250, 640), (407, 640), (407, 440)], [(626, 480), (626, 520), (614, 592), (606, 632), (850, 632), (840, 608), (806, 516), (806, 480)]]
FIST = [[(406, 578), (430, 568), (441, 574), (442, 586), (434, 595), (408, 588)], [(541, 568), (563, 565), (564, 580), (552, 587), (540, 582)]]
def held(im, on, q, hands):
    """the scarf goes behind the bodies and through the painted hands: they stay in front of it. hands = (x, y, radius) of hands that are found by their colour"""
    m = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(m); [d.polygon([tuple(2 * v for v in q(*p)) for p in P], fill=255) for P in BODY + FIST]; m = np.asarray(m.resize((W, H), Image.BOX), "float32") / 255; a = np.asarray(im.convert("RGB"), "float32"); Y, X = np.mgrid[0:H, 0:W]
    for x, y, r, dark in hands: c = a[..., 0] - a[..., 1] > (22 if dark else 13); c = ndimage.binary_dilation(ndimage.binary_opening(c & (np.hypot(X - x, Y - y) < r)), iterations=2); m = np.maximum(m, ndimage.gaussian_filter(c * 1., .7) * (np.hypot(X - x, Y - y) < r + 3))
    im.paste(on, (0, 0), Image.fromarray(((1 - m) * 255).clip(0, 255).astype("uint8"))); return im
def s_scarf(t):
    """the scarf of her mother has become long: all hold it and go together, and the Fog lets them pass"""
    on = key(t, (.0, .7), (1.6, 1)); d = 34 * min(t, 9.0); u = key(t, (3.5, 0), (8.6, 1)); im = field(t, (40 + d * .5, 60, 1120 + d * .5, 667.5)); adr = thick(im, t, .98 - .42 * u, v=60, low=.1); im = adrift(adr, t + 2, .55, (1, 3, 6), -40); glow(im, 1180, 300, 420, (255, 236, 190), .34 * u); st = t * 1.9; b = lambda p: 6 * abs(math.sin(math.pi * (st + p) / 1.)); hb = b(.3) * .8; GX, GH = 520, 540
    rx = 128; o4.runa(im, rx, 694 - b(.7), 450, t, look=(.9, .1), lid=blink(t, 1.6, 4.2, 7.0), smile=key(t, (2, 0), (3, 1)), turn=.6, wind=.6, swing=.07 * math.sin(math.pi * st)); riders(im, GX, 698 - hb, GH, t, [[(0, "calm"), (2.4, "happy"), (5.4, "calm")], [(0, "happy"), (3.4, "cheer"), (5.2, "happy")], [(0, "calm"), (3.0, "happy")]], [(1.3, 4.6, 7.4), (1.9, 7.0), (1.6, 5.0, 7.7)], sway=.6); AX, AF, AH = 1010, 698 - b(0), 505; hx, hy = AX - 118, 500 - b(0) + 6 * math.sin(math.pi * st)
    z = GH / 813; q = lambda X, Y: (GX + (X - 450) * z, 698 - hb - (813 - Y) * z); RH = (rx + 2, 694 - b(.7) - 180); G = [RH, q(262, 545), q(424, 583), q(552, 578), q(650, 572), q(800, 556), (hx + 10, hy - 26)]; SAG = (18, 4, 20, 9, 2, 14); pts = []
    for i, (p, r) in enumerate(zip(G, G[1:])):
        for j in range(8): v = j / 8; pts.append((p[0] + (r[0] - p[0]) * v, p[1] + (r[1] - p[1]) * v + (SAG[i] + 2.5 * math.sin(t * 2.4 + i * 1.3)) * 4 * v * (1 - v)))
    pts.append(G[-1]); e = G[0]; tail = [(e[0] - 3 * j + 2 * math.sin(t * 2.6 - j * .7), e[1] + 13 * j) for j in range(5, 0, -1)]; e = G[-1]; sw = 2 * math.sin(t * 2.6); end = [(e[0] + 7, e[1] + 2), (e[0] + 12, e[1] + 9), (e[0] + 14 + .3 * sw, e[1] + 20), (e[0] + 14 + .6 * sw, e[1] + 34), (e[0] + 13 + sw, e[1] + 50), (e[0] + 12 + 1.5 * sw, e[1] + 66)]
    o4.girl(im, AX, AF, AH, t, step=st, stride=.6, left=(hx + 6, hy), pose={"_look": (.85 - 1.6 * key(t, (3.6, 0), (3.9, 1), (5.4, 1), (5.7, 0)), 0), "_turn": .8 - 1.5 * key(t, (3.6, 0), (3.9, 1), (5.4, 1), (5.7, 0)), "_open": .5 * key(t, (2.4, 0), (3.0, 1)), "_lid": blink(t, 1.4, 3.65, 5.45, 7.4), "_hair": -5, "_tail": -10}); L = im.copy(); op.strip(L, wool(), (tail + pts + end)[::-1], 25); held(im, L, q, ((*RH, 24, True), (hx + 14, hy - 30, 34, False)))
    a = t * .8; crane(im, 1080 + 60 * math.sin(a), 170 + 14 * math.sin(t * 1.9) - 20 * u, 92, t, -.05, 2.5); im = fog(im, t + 90, .10 * (1 - .5 * u), c=(238, 236, 244), v=80, low=.8); return push(o5.grass(im, t, 60 + 150 * t, 718), t, .2, 8.7, 1.0, 1.04, .7, .6)

SHOTS = op.veiled("story-7-open", dict(fog=s_fog, things=s_things, friends=s_friends, alone=s_alone, scarf=s_scarf), HAZE)
POSTER = {"story-7-open": "scarf"}
AI = {}
