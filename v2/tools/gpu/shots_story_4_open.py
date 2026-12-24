"""The opening of the fourth season (v2/STORY.md): the big clock has stopped, Bolt and Pin mend it, Tuk does exactly what he is told.
Pictures: parts/room is the world of the clock tower from the game; one of its gears is taken out and is put back in the finale."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import puppets, rig
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3, shots_story_3_end as e3
import shots_lever as lv
from alive import gust, puff
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink, settle, T, R, S
F = "story-4-open/parts/"; HAZE = (206, 158, 118)
Paper, fog, crane, push = op.Paper, op.fog, op.crane, o3.push
INK2 = (62, 46, 34)

# ---------- 1: the sun on the edge
def s_sun(t):
    """a close view of the tower: the long hand trembles, tries to go and falls back"""
    tick = sum(.028 * key(t, (a, 0), (a + .22, 1), (a + .30, 1), (a + .62, 0)) for a in (1.6, 3.5)); im = e3.sunset(t + 9, (6 + 47 / 60, 47 / 60. + tick)); im = fog(im, t * .5 + 16, .08, c=(236, 190, 166), v=30, low=.5); z = 1.34 + .30 * ease(t, .2, 6.6); w, h = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - w) * .46, 0, (W - w) * .46 + w, h)).convert("RGBA"); k = Paper(im)
    for i in range(3): u = t * .055 + .12 + i * .06; x = 1330 - 1500 * u; y = 250 + 34 * i + 14 * math.sin(t * .8 + i); f = math.sin(t * 5.2 + i * 1.3); [k.line([(x, y), (x + d * 9, y - 5 - 4 * f), (x + d * 19, y - 2 + 6 * f)], (92, 64, 84), 2.6) for d in (-1, 1)]
    k.done(); return im

# ---------- the room behind the clock
CX, CY, CR = 647, 227, 79; GX, GY, GR = 451, 439, 88
@once
def room_im(): return part(F + "room").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
@once
def gear():
    """the gear that has fallen out: cut from the painted room"""
    a = np.asarray(room_im(), "float32").copy() / 255; n = 2 * GR + 8; q = a[GY - n // 2:GY + n // 2, GX - n // 2:GX + n // 2].copy(); y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2, y - n / 2); th = np.arctan2(y - n / 2, x - n / 2); lum = q[..., :3].mean(-1); teeth = np.clip((GR - 1 - r) * 1.0, 0, 1) * np.clip((np.cos(th * 44) + .35) * 2.2, 0, 1); m = np.maximum(np.clip(GR - 7.5 - r, 0, 1), teeth); hole = np.zeros((n, n))
    for i in range(6): p = th - (math.radians(-88) + i * math.pi / 3); d = r * np.sin(p); c = np.cos(p); hole = np.maximum(hole, 0 * d + 0)
    q[..., 3] = m; q[..., :3] *= m[..., None]; return rig.Part(q.astype("float32"), (0, 0)), n
def gear_at(im, x, y, a, s=1., a_=1.): p, n = gear(); k, q = p.level(s); return rig.lay(im, q * a_ if a_ < 1 else q, T(x, y) @ R(a) @ S(s, s) @ T(-n / 2 + p.x, -n / 2 + p.y) @ S(1 / k, 1 / k))
def spindle(im, x=GX, y=GY):
    k = Paper(im); [k.circle(x, y, r, c, INK2, 1.8) for r, c in ((17, (134, 100, 58)), (11, (186, 148, 88)), (5, (222, 190, 126)))]; k.done(); return im
@once
def empty():
    """the room without the gear: a round dark niche with a spindle"""
    im = room_im().copy(); a = np.asarray(im.convert("RGB"), "float32"); y, x = np.mgrid[0:H, 0:W]; r = np.hypot(x - GX, y - GY); n = op.tile(5)[:H, :W] if op.tile(5).shape[0] >= H else np.asarray(Image.fromarray(op.tile(5)).resize((W, H))); q = Image.new("RGB", (W, H), (70, 50, 44)); k = Paper(q.convert("RGBA")); d = ImageDraw.Draw(q)
    for i in range(-5, 6): d.line([(GX + i * 21 + 4, GY - 100), (GX + i * 21, GY + 100)], fill=(48, 34, 34), width=2)
    q = np.asarray(q, "float32") * (.8 + .4 * n[..., None]) * (.72 + .5 * np.clip((y - GY + 90) / 180, 0, 1))[..., None]; m = np.clip(GR + 2 - r, 0, 1)[..., None]; a = a * (1 - m) + q * m; im = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA"); k = Paper(im); ring = lambda rr: [(GX + rr * math.cos(v), GY + rr * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 60)]; k.line(ring(GR + 3), (128, 92, 56), 7); k.line(ring(GR + 7), INK2, 2); k.line(ring(GR - 1), INK2, 2); k.done(); return spindle(im)
def dial(im, h, m, tone=(255, 214, 150)):
    """the clock seen from inside: everything is mirrored. h, m = turns of the short and of the long hand; tone = the light behind it"""
    glow(im, CX, CY, 210, tone, .34); k = Paper(im); k.circle(CX, CY, CR + 3, tuple(int(v * .5 + 127) for v in tone), None); k.done(); glow(im, CX, CY + 24, CR, (255, 250, 232), .30); k = Paper(im); ln = tuple(int(v * .62) for v in tone)
    for i in range(12): a = i * math.pi / 6; k.line([(CX + math.sin(a) * CR * r, CY - math.cos(a) * CR * r) for r in (.76, .93)], ln, 6 if i % 3 == 0 else 3)
    for a, l, w in ((-h * 2 * math.pi, .52, 7.5), (-m * 2 * math.pi, .78, 5)): k.line([(CX - math.sin(a) * CR * .14, CY + math.cos(a) * CR * .14), (CX + math.sin(a) * CR * l, CY - math.cos(a) * CR * l)], (104, 72, 56), w)
    k.circle(CX, CY, 7, (104, 72, 56), None); k.done(); return im
def dust(im, t, n=26, c=(255, 226, 170)):
    k = Paper(im)
    for i in range(n): r = np.random.default_rng(i); x = 220 + (r.uniform(0, 860) + 13 * t * r.uniform(-1, 1)) % 860; y = 120 + (r.uniform(0, 460) + 9 * t) % 460; k.circle(x + 9 * math.sin(t * .7 + i), y, r.uniform(1, 2.3), c, None) if math.sin(t * .8 + i * 2) > -.2 else None
    k.done(); return im
H0, M0 = (6 + 47 / 60) / 12, 47 / 60
def hall(t, whole=False, h=H0, m=M0, tone=(255, 206, 138), low=.86):
    im = (room_im() if whole else empty()).copy(); im = o2.grade(im, np.array([1.02, .95, .90]) * low); dial(im, h, m, tone); return im

# ---------- Tuk
TEAL, TEAL2, BRASS, BRASS2 = (120, 178, 166), (90, 146, 140), (206, 164, 96), (170, 128, 74)
def door_key(k, x, y, s, a):
    """a big old key of a door"""
    cs, sn = math.cos(a), math.sin(a); g = lambda u, v: (x + (u * cs - v * sn) * s, y + (u * sn + v * cs) * s); c = (228, 184, 96)
    for w, col in ((17, INK2), (11.5, c)): k.line([g(-20, 0), g(58, 0)], col, w * s); [k.line([g(u, 0), g(u, l)], col, w * s) for u, l in ((40, 20), (56, 24))]; k.line([g(-40 + 20 * math.cos(v), 20 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 26)], col, w * s)
    k.line([g(-14, -3), g(50, -3)], (250, 220, 150), 2.4 * s)
def wrench(k, x, y, s, a):
    """a wrench for nuts"""
    cs, sn = math.cos(a), math.sin(a); g = lambda u, v: (x + (u * cs - v * sn) * s, y + (u * sn + v * cs) * s); c = (176, 184, 192)
    P = [(-46, -8), (30, -8), (40, -20), (62, -22), (54, -8), (46, -6), (46, 6), (54, 8), (62, 22), (40, 20), (30, 8), (-46, 8), (-53, 0)]; k.poly([g(*p) for p in P], c, INK2, 2.4 * s); k.line([g(-40, -3), g(30, -3)], (222, 228, 232), 2.4 * s); k.circle(*g(-43, 0), 3.6 * s, INK2, None)
def tuk(im, x, foot, h, t, look=(0, 0), lid=0., low=0., joy=0., lamp=0., step=None, lean=0., side=1, left=None, right=None, hold=None, tilt=0., squash=0.):
    """Tuk, a small helper of tin: a box with two eyes like lamps, a cap of brass and a bulb on a spring. left, right = where the hands are"""
    s = h / 200; st = 0 if step is None else math.sin(math.pi * step); up = (3 * abs(st) if step is not None else 0) - 10 * squash; M = T(x, foot) @ S(s, s); sh = M @ T(0, -up) @ R(lean + .05 * st); g = lambda u, v: rig.at(sh, (u, v)); w = max(1.4, 2.6 * s ** .7); shadow(im, x, foot, 60 * s, 8 * s, .32); br = 1 + .012 * math.sin(t * 2.6); Y = lambda v: v * br
    k = Paper(im); hip = lambda d: g(d * 24, -34)
    for d in (-1, 1):
        lift = max(0, d * st) * 13; a = hip(d); b = (x + (d * 25 + 9 * st * d * side * 0) * s, foot - (8 + lift) * s); k.line([a, b], INK2, 15 * s); k.line([a, b], BRASS2, 10 * s); u, v = b; k.poly([(u - 19 * s, v + 8 * s), (u - 17 * s, v - 3 * s), (u - 6 * s, v - 9 * s), (u + 7 * s, v - 9 * s), (u + 18 * s, v - 3 * s), (u + 20 * s, v + 8 * s)], BRASS, INK2, w)
    H_ = {}
    for d, to in ((-1, left), (1, right)): A = np.array(g(d * 58, Y(-92))); to = np.array(to if to is not None else g(d * 76, Y(-46) + 2 * math.sin(t * 1.7 + d))); D = to - A; n = np.linalg.norm(D); L = 40 * s; n2 = min(n, 2 * L * .99); q = D / max(n, 1e-3); to = A + q * n2; e = A + q * n2 / 2 + np.array([-q[1], q[0]]) * math.sqrt(max(0, L * L - n2 * n2 / 4)) * (-d if q[1] > -.3 else d); H_[d] = (A, e, to)
    def arm(d):
        A, e, to = H_[d]; k.line([tuple(A), tuple(e), tuple(to)], INK2, 13 * s); k.line([tuple(A), tuple(e), tuple(to)], (170, 176, 176), 8.5 * s); k.circle(*e, 7 * s, BRASS, INK2, w * .8); v = (to - e) / max(1e-3, np.linalg.norm(to - e)); n = np.array([-v[1], v[0]]); [k.line([tuple(to), tuple(to + v * 10 * s + n * o * 8 * s), tuple(to + v * 19 * s + n * o * 4 * s)], c, z * s) for c, z in ((INK2, 9), (BRASS, 5.5)) for o in (-1, 1)]; k.circle(*to, 8 * s, BRASS, INK2, w * .8)
    sp = [(4 * math.sin(i * 1.6), -170 - i * 3.2) for i in range(9)]; sw = tilt + settle(t % 7, 3., .10) + .06 * st; tip = g(0 + 26 * sw * 3, Y(-206)); k.line([g(u + 26 * sw * 3 * i / 9, Y(v)) for i, (u, v) in enumerate(sp)] + [tip], INK2, 3 * s)
    for P, c in (([(-48, -44), (-56, -60), (-58, -122), (-50, -136), (50, -136), (58, -122), (56, -60), (48, -44)], TEAL),): k.poly([g(u, Y(v)) for u, v in P], c, INK2, w * 1.15)
    k.poly([g(u, Y(v)) for u, v in [(28, -46), (47, -46), (54, -60), (56, -122), (49, -134), (34, -134)]], TEAL2, None); k.poly([g(u, Y(v)) for u, v in [(-52, -136), (-42, -156), (-18, -168), (18, -168), (42, -156), (52, -136)]], BRASS, INK2, w); k.line([g(-36, Y(-152)), g(-14, Y(-162))], (244, 212, 146), 3 * s); k.poly([g(u, Y(v)) for u, v in [(-57, -138), (57, -138), (57, -130), (-57, -130)]], BRASS2, INK2, w * .8); k.poly([g(u, Y(v)) for u, v in [(-52, -52), (52, -52), (48, -42), (-48, -42)]], BRASS2, INK2, w * .8); [k.circle(*g(u, Y(v)), 2.4 * s, BRASS2, INK2, 1) for u in (-48, 48) for v in (-122, -62)]
    mo = [(-15, -72), (15, -72), (15, -62), (-15, -62)] if joy < .5 else [(-17, -74), (17, -74), (12, -62), (-12, -62)]; k.poly([g(u, Y(v)) for u, v in mo], (72, 58, 52), INK2, w * .7); [k.line([g(u, Y(-71)), g(u, Y(-63))], (210, 172, 108), 1.7 * s) for u in (-9, -3, 3, 9)]; k.line([g(-46, Y(-126)), g(-46, Y(-84))], (178, 218, 208), 3 * s)
    [k.circle(*g(d * 58, Y(-92)), 9 * s, BRASS, INK2, w * .8) for d in (-1, 1)]; k.circle(*tip, 9 * s, tuple(int(a + (b - a) * lamp) for a, b in zip((214, 150, 92), (255, 240, 176))), INK2, w * .8); k.done(); lamp > 0 and glow(im, *tip, 58 * s, (255, 226, 140), .75 * lamp)
    for d in (-1, 1):
        ex, ey = g(d * 23, Y(-103)); r = 19.5
        if joy > .5: k = Paper(im); k.circle(ex, ey, r * s, (56, 42, 36), INK2, w); k.line([(ex + 10 * s * math.cos(v), ey + 4 * s - 11 * s * math.sin(v)) for v in np.linspace(.25, math.pi - .25, 12)], (255, 206, 96), 4.4 * s); k.done(); glow(im, ex, ey, 26 * s, (255, 206, 96), .25); continue
        q = lambda v: round(v * 24) / 24; e = rig.eye(20, 20, q(look[0]), q(look[1]), q(lid), q(low)); p = rig.Part(e, (0, 0)); kk, a = p.level(s); rig.lay(im, a, T(ex, ey) @ R(lean) @ S(s, s) @ T(-e.shape[1] / 2 + p.x, -e.shape[0] / 2 + p.y) @ S(1 / kk, 1 / kk))
    if hold: hold(im, tuple(H_[-1][2]), tuple(H_[1][2]))
    k = Paper(im); [arm(d) for d in (-1, 1)]; k.done(); return im
def grained(f):
    """draws with f and puts the grain of paper on what it has drawn"""
    def g(im, *a, **k): was = im.copy(); return o3.grain(f(im, *a, **k), was, .12)
    return g
tuk = grained(tuk)
def girl(im, x, foot, h, t, **k): shadow(im, x, foot - 2, h * .15, 9, .30); return puppets.missy(im, x, foot, h, t, shade=False, **k)
def runa(im, x, foot, h, t, **k): shadow(im, x + 6, foot - 2, h * .14, 9, .30); sw = .03 * math.sin(t * 1.5); lx, ly = o2.lamp_at(x, foot, h, sw); glow(im, lx, ly, h * .5, (255, 214, 146), .22); return o2.runa(im, x, foot, h, t, **{**dict(light=.7, swing=sw, wind=.2, turn=-.6), **k})

# ---------- 2: the room of the clock
def s_room(t):
    """one place among the gears is empty. Pin tries the nut with bare fingers, Bolt holds the gear; Aya and Runa come in"""
    im = hall(t); walk_ = key(t, (.2, 0), (2.6, 1)); go = t < 2.6; tw = key(t, (1.0, 0), (1.5, 1), (4.0, 1), (4.7, 0)); wr = math.sin(t * 7) * key(t, (1.4, 0), (1.8, 1), (3.6, 1), (3.9, 0)); no = key(t, (4.2, 0), (4.8, 1)); g = (GX + 34 * math.cos(wr * .5), GY + 6 + 26 * math.sin(wr * .5)); rest = (330 + 94, 660 - 120)
    lv.who(im, "pin", 316, 664, 430, {"_look": (.7 * (1 - no) + .95 * no, .1 + .15 * no), "_lid": blink(t, .7, 2.3, 4.25, 6.4), "_low": .25 * tw * (1 - no)}, [("near", (rest[0] + (g[0] - rest[0]) * tw, rest[1] + (g[1] - rest[1]) * tw), -1)], 664, lean=.02 * wr, sy=lv.breath(t))
    r = .03 * math.sin(t * 1.3); shadow(im, 575, 668, 76, 9, .3); gear_at(im, 575, 580, .4 + r, 1.); spindle_ = Paper(im); spindle_.circle(575, 580, 12, (58, 42, 38), INK2, 2); spindle_.done()
    lv.who(im, "bolt", 712, 668, 236, {"_look": (-.8 + 1.5 * key(t, (2.4, 0), (2.8, 1)) - .9 * key(t, (4.6, 0), (4.9, 1)), -.4 + .3 * key(t, (2.4, 0), (2.8, 1))), "_lid": blink(t, 1.4, 2.42, 4.6, 6.6)}, [("near", (642, 556), 1), ("far", (650, 610), 1)], 668, flip=False, lean=-.03 + r * .5, sy=lv.breath(t, .5))
    x = 1430 - 480 * walk_; st = 7 * walk_; bob = 5 * abs(math.sin(math.pi * st)) if go else 0; girl(im, x, 676 - bob, 470, t, step=st if go else 0, stride=.6 if go else 0, pose={"_look": (-.9, -.1 - .3 * key(t, (3.0, 0), (3.4, 1))), "_turn": -.75, "_open": .35 * key(t, (4.8, 0), (5.4, 1)), "_oh": .7 * key(t, (2.9, 0), (3.3, 1), (4.4, 1), (4.8, 0)), "_lid": blink(t, 1.6, 3.0, 5.2, 7.0), "_hair": 5 * (1 - walk_), "_tail": 9 * (1 - walk_)})
    x2 = 1660 - 510 * key(t, (.4, 0), (2.9, 1)); st2 = 7 * key(t, (.4, 0), (2.9, 1)); runa(im, x2, 672 - 5 * abs(math.sin(math.pi * st2)) * (t < 2.9), 440, t, look=(-.95, -.2), lid=blink(t, 2.2, 4.0, 6.2), oh=.6 * key(t, (3.2, 0), (3.6, 1), (4.6, 1), (5.0, 0)), smile=0)
    dust(im, t); return push(im, t, .3, 7.5, 1.0, 1.06, .35, .6)

# ---------- 3: bring the key
def s_ask(t):
    """Aya asks, Tuk listens to the end, his bulb lights up; he turns and runs"""
    im = hall(t + 8); say = key(t, (.7, 0), (.9, 1), (2.3, 1), (2.5, 0)); mouth = say * (.45 + .55 * abs(math.sin(t * 7.5))); pt = key(t, (.6, 0), (1.1, 1), (2.5, 1), (3.1, 0)); X, FT, HB = 400, 676, 540; r0 = np.array(puppets.hands(X, FT, HB, 1)); up_ = np.array([X + 190., 452 + 7 * math.sin(t * 6) * say]); hr = r0 + (up_ - r0) * pt
    girl(im, X, FT, HB, t, right=tuple(hr), pose={"_look": (.85, .45), "_turn": .75, "_nod": .35, "_open": mouth, "_flat": 0, "_lid": blink(t, .45, 2.6, 4.3, 6.0), "head": .05 + .02 * math.sin(t * 6) * say, "_hair": 2 * math.sin(t), "_tail": 2 * math.sin(t * .8)})
    lamp = key(t, (2.6, 0), (2.75, 1), (6, .8)); hop = 16 * math.sin(math.pi * min(1, max(0, (t - 2.75) / .36))); sal = key(t, (3.1, 0), (3.35, 1), (3.9, 1), (4.15, 0)); run = max(0, t - 4.35); x = 800 + 205 * run ** 1.5; st = run * 4.6 if run > 0 else None; s = 252; k_ = 1 if run <= 0 else 1
    tuk(im, x, 672 - hop - (4 * abs(math.sin(math.pi * st)) if st else 0), s, t, look=(-.85 if t < 4.2 else .9, -.55 if t < 4.2 else 0), lid=blink(t, 1.2, 4.12, 5.2), lamp=lamp, step=st, lean=.10 * min(1, run * 4), side=1, tilt=-.3 * min(1, run * 2) + .25 * math.exp(-max(0, t - 3.1) * 3) * math.sin(14 * (t - 3.1)) * (t > 3.1), right=(x + 74 + (62 - 74) * sal, 672 - hop - 60 - 118 * sal) if sal > 0 else None, squash=.8 * key(t, (4.15, 0), (4.33, 1), (4.45, 0)))
    if run > 0: [puff(im, 790 + 26 * i, 670, run - .08 * i, .5, c=(196, 156, 118), n=4, seed=i, a=.5) for i in range(5)]
    dust(im, t + 5); return push(im, t, .2, 6.6, 1.10, 1.16, .42, .9)

# ---------- 4: a key!
LINE = dict(pin=(196, 664, 430), bolt=(394, 668, 226))
def s_key(t):
    """Tuk comes back and proudly lifts a key: a huge key of a door. For a moment all are silent, then everybody laughs"""
    im = hall(t + 16); arr = key(t, (.5, 0), (2.5, 1)); x = 1440 - 500 * arr; st = 9 * arr if t < 2.5 else None; lift = key(t, (2.6, 0), (3.1, 1)); wow = key(t, (3.2, 0), (3.5, 1), (4.7, 1), (5.0, 0)); fun = key(t, (4.9, 0), (5.3, 1)); ha = fun * abs(math.sin(t * 8)); eye_ = lambda u: max(-1, min(1, (x - u) / 420)); up = -.55 * lift
    for n, d in (("pin", 0), ("bolt", .12)): X, ft, h = LINE[n]; lv.who(im, n, X, ft - 5 * ha * (1 if n == "bolt" else .4), h, {"_look": (.95, -.1 + .1 * (1 - lift)), "_lid": blink(t, 1.1 + d, 3.6 + d, 6.9 + d), "_low": .42 * fun, "up": -.25 * wow - .1 * ha}, [], ft, lean=.03 * math.sin(t * 8) * fun, sy=lv.breath(t, .5) - .03 * ha)
    girl(im, 610, 676, 500, t, pose={"_look": (.9, .25 + .1 * lift), "_turn": .75, "_oh": .9 * wow, "_open": fun * (.55 + .45 * abs(math.sin(t * 7))), "_lid": max(blink(t, 1.7, 3.15, 4.9), .0 + 1 * key(t, (5.6, 0), (5.75, 1), (6.6, 1), (6.8, 0))), "head": .05 + .04 * math.sin(t * 7) * fun, "_hair": 2 * math.sin(t * 7) * fun, "_tail": 3 * math.sin(t * 7 - .6) * fun})
    s = 246; hop = 14 * math.sin(math.pi * min(1, max(0, (t - 2.6) / .4))); FT = 672 - hop - (4 * abs(math.sin(math.pi * st)) if st else 0); hy = FT - 74 - 150 * lift; hx = 34; quiet = key(t, (3.9, 0), (4.2, 1)); sw = .05 * math.sin(t * 3)
    def hold(o, a, b): k = Paper(o); door_key(k, (a[0] + b[0]) / 2 + 4, (a[1] + b[1]) / 2 - 4 - 8 * lift, 1.62, sw - .06); k.done()
    glow(im, x, hy, 150, (255, 226, 150), .40 * lift); tuk(im, x, FT, s, t, look=(-.8, -.35 - .2 * quiet), lid=blink(t, 1.4, 4.25, 6.2), lamp=.35 + .65 * lift, joy=1 if 2.75 < t < 3.9 or t > 6.4 else 0, step=st, lean=-.07 * (1 - arr) + .04 * math.sin(t * 8) * (t > 6.4), side=-1, left=(x - hx - 14 * lift, hy), right=(x + hx + 14 * lift, hy), hold=hold)
    dust(im, t + 12); return push(im, t, .2, 8, 1.03, 1.10, .55, .85)

# ---------- 5: exactly
def s_exact(t):
    """Bolt shows a wrench. Tuk looks at the wrench, at his key, at the wrench again, and his bulb lights up: now he knows"""
    im = hall(t + 25); show = key(t, (.7, 0), (1.5, 1)); a = key(t, (1.6, 0), (1.85, 1), (2.6, 1), (2.85, 0), (3.5, 0), (3.75, 1)); got = key(t, (4.2, 0), (4.35, 1)); joy = t > 4.45; nod = key(t, (5.4, 0), (5.7, 1)); X, ft, h = 330, 670, 300; bx, by = X + 150, 470 + 5 * math.sin(t * 2)
    hand_ = (X + 104 + (bx - X - 104) * show, ft - 90 + (by - ft + 90) * show)
    rg = rig.bolt(); f0 = ft - 6 * abs(math.sin(t * 6)) * joy * (t < 6.4); sy = lv.breath(t, .5); pose = {"_look": (.9, .0), "_lid": blink(t, .4, 2.2, 4.9, 7.1), "_low": .42 * got}; lv.who(im, "bolt", X, f0, h, pose, [("near", hand_, 1)], ft, flip=True, sy=sy); M = rg.root(X, f0, h, flip=True, sy=sy); q = rg.reach(M, pose, "near", hand_, 1); u, v = rig.hand(rg, M, q, "near")
    k = Paper(im); an = -1.05 + .10 * math.sin(t * 5) * show; wrench(k, u + 26 * math.cos(an), v + 26 * math.sin(an), .95, an); k.done(); rg.draw(im, M, q, only=("fo",))
    x, s = 730, 270; FT = 672 - 18 * math.sin(math.pi * min(1, max(0, (t - 4.4) / .4))) - 12 * math.sin(math.pi * min(1, max(0, (t - 4.85) / .34))); hy = FT - 72
    def hold(o, p, q): k = Paper(o); door_key(k, (p[0] + q[0]) / 2 + 4, (p[1] + q[1]) / 2 + 2, 1.5, .10 + .04 * math.sin(t * 2)); k.done()
    look = (-.9 * a + .1 * (1 - a), -.35 * a + .85 * (1 - a)) if t > 1.0 else (.05, .8); tuk(im, x, FT, s, t, look=look, lid=blink(t, 1.55, 2.7, 3.45, 6.8), lamp=got, joy=1 if joy and t < 7.6 else 0, left=(x - 44, hy), right=(x + 44, hy), hold=hold, tilt=.25 * math.exp(-max(0, t - 4.3) * 2.5) * math.sin(13 * (t - 4.3)) * (t > 4.3), lean=.03 * math.sin(t * 6) * joy)
    girl(im, 1010, 676, 520, t, left=(1010 - 100 - 26 * nod, 676 - 230 - 40 * nod) if nod > 0 else None, pose={"_look": (-.85, .35), "_turn": -.75, "_nod": .3, "_open": .35 + .4 * key(t, (4.5, 0), (5.0, 1)), "_lid": blink(t, 1.0, 3.2, 4.5, 6.4), "head": -.05, "_hair": 2 * math.sin(t), "_tail": 2 * math.sin(t * .8)}); dust(im, t + 21); return push(im, t, .2, 8, 1.10, 1.04, .45, .9)

SHOTS = op.veiled("story-4-open", dict(sun=s_sun, room=s_room, ask=s_ask, key=s_key, exact=s_exact), HAZE)
POSTER = {"story-4-open": "key"}
AI = {}
