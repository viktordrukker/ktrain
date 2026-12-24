"""The finale of the third season (v2/STORY.md): the letters are at home, the city sings, Aya reads her name, her mother sings at the window, the big clock has stopped.
Pictures: the street and the mother of the second season, the band of the third; parts/roofs is the world of the roofs from the game."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import crowd, puppets, rig
import shots_story_1_open as op, shots_story_1_end as en, shots_story_2_open as o2, shots_story_2_end as e2, shots_story_3_open as o3
from alive import gust
from kit import INK, once, part, shadow, glow, ease, W, H
from rig import key, blink
F = "story-3-end/parts/"; O = "story-3-open/parts/"
Paper, fog, crane, Cam, wooden, DUSK = op.Paper, op.fog, op.crane, op.Cam, op.wooden, o3.DUSK

# ---------- 1: the letters fly home
def s_home(t):
    """the letters jump from the stones up to their signs, one by one; every sign that is whole begins to shine"""
    tau = 7.7 - max(0, t - .8) if t < 7.7 else .9; tau = max(1.6, tau); im = e2.s_city(tau, 60 + t)
    z = 1 + .05 * ease(tau, 1.5, 8); d = ease(tau, 0, 2.4)
    for word, x, y, q, foot, side, t0 in e2.SIGNS:
        done = key(t, (8.45 - t0 - .1, 0), (8.45 - t0 + .7, 1))
        if done > 0: cx = x + q * 1.06 * len(word) / 2; X, Y = (cx - 640) * z + 640, (y - 360) * z + 360 + (1 - d) * 170; glow(im, X, Y, q * 5.2, (255, 212, 136), .50 * done); glow(im, X, Y, q * 2.6, (255, 232, 176), .30 * done)
    for i in sorted(range(4), key=lambda i: o3.WALK[i][0][1]):
        (x0, y0), (x1, y1), s, side, coat, hat = o3.WALK[i]; s = s * (y1 - 440) / (y0 - 440) if i in (0, 3) else s; up = key(t, (5.2 + .25 * i, 0), (5.9 + .25 * i, 1)); im = o3.person(im, x1, y1 - 3 * abs(math.sin(5 * t + i)) * up, s * 1.05, t, coat, hat, side, 0, .25 + .85 * up)
    im = fog(im, t * .7 + 20, .10, c=DUSK, v=40, low=.6); u = 1.06 - .04 * ease(t, .5, 8); w, h = W / u, H / u; return im.resize((W, H), Image.BICUBIC, box=((W - w) * .5, (H - h) * .5, (W - w) * .5 + w, (H - h) * .5 + h)).convert("RGBA")

# ---------- 2: the band plays
BEAT = .5
def notes(im, x, y):
    """now the pages are full of notes"""
    k = Paper(im)
    for d in (-1, 1):
        for r in range(3): yy = y - 256 + 20 * r; [k.line([(x + d * 8, yy + v), (x + d * 45, yy + v - 1)], (150, 136, 130), 1) for v in (0, 4, 8)]; [(k.circle(x + d * (13 + 9 * j), yy + (j * 3 + r * 5) % 9, 2.5, (60, 48, 60), None), k.line([(x + d * (13 + 9 * j) + 2.2, yy + (j * 3 + r * 5) % 9), (x + d * (13 + 9 * j) + 2.2, yy + (j * 3 + r * 5) % 9 - 8)], (60, 48, 60), 1.3)) for j in range(4)]
    k.done(); return im
def s_sing(t):
    """Mio, Dana and Sol play; Aya dances in time, the lanterns swing"""
    u = ease(t, 0, 7.5); im = o3.street((400 + 40 * u, 340 + 14 * u, 1500 - 10 * u, 959 - 14 * u)); im = fog(im, t * .6 + 8, .10, c=DUSK, v=36); glow(im, 520, 380, 520, (255, 206, 134), .26); lift = -90; plate = Image.new("RGBA", (W, H)); plate.alpha_composite(o3.cart(), (0, 0)); shadow(im, 566 + lift, 634, 330, 16, .34); im.alpha_composite(plate.transform((W, H), Image.AFFINE, (1, 0, -lift, 0, 1, 0)))
    sw = lambda i: (330 + 90 * i + lift + 5 * math.sin(t * math.pi / BEAT / 2 + i * .7), 228 + 9 * math.sin(i * 1.1) + 2 * math.cos(t * math.pi / BEAT + i)); [glow(im, *sw(i), 36, (255, 218, 142), .62) for i in range(6)]; k = Paper(im); [k.circle(*sw(i), 8, (255, 238, 186), (110, 76, 56), 1.4) for i in range(6)]; k.done()
    s0 = .5; b = (t - s0) / BEAT; on = key(t, (.3, 0), (.6, 1)); hit = lambda v: math.exp(-((v % 1) / .16) ** 2) + math.exp(-(((v % 1) - 1) / .16) ** 2); lh, rh = hit(b / 2), hit(b / 2 + .5); st = math.sin(b * math.pi)
    def mv(X, Y):
        a = crowd.spot(X, Y, 112, 398, 30); c = crowd.spot(X, Y, 178, 404, 28); f = crowd.spot(X, Y, 424, 262, 34); g = crowd.spot(X, Y, 330, 352, 26); r = crowd.spot(X, Y, 578, 392, 40); return on * r * 7 * st, on * (a * (-12 + 24 * lh) + c * (-12 + 24 * rh) + f * 3 * math.sin(b * math.pi * 2) + g * 3 * math.sin(b * math.pi * 2 + 2) + r * 13 * st)
    shadow(im, 566 + lift, 668, 200, 11, .34); hop = -4 * abs(math.sin(b * math.pi / 2)) * on; crowd.group(im, O + "sound", (248, 470), 566 + lift, 676 + hop * .3, 520, t, [[(0, "happy"), (2.6, "cheer"), (5.2, "happy")], [(0, "calm"), (3.6, "happy")], [(0, "happy"), (3.1, "cheer"), (6.0, "happy")]], [(1.4, 6.6), (.9, 2.7, 5.0), (1.8,)], move=mv, wind=.6, sway=1.7)
    im = notes(o3.stand(im, 812, 690, t, 0), 812, 690); X, FT, HB = 1020, 690, 500; st2 = math.sin(b * math.pi / 2); bounce = 7 * abs(math.cos(b * math.pi / 2)) * on; X += 9 * st2 * on; hl, hr = [np.array(puppets.hands(X, FT - bounce, HB, d)) + np.array([d * (10 + 16 * max(0, d * st2)) + 6 * st2, -10 - 20 * max(0, d * st2)]) * on for d in (-1, 1)]; shadow(im, X, FT - 2, 76, 9, .32)
    puppets.missy(im, X, FT - bounce, HB, t, shade=False, left=tuple(hl), right=tuple(hr), pose={"_look": (-.85, .05) if t < 5.4 else (-.2, .1), "_turn": -.7 + .5 * key(t, (5.3, 0), (5.7, 1)), "_open": .75, "_lid": blink(t, .7, 2.9, 5.35, 6.7), "head": .06 * math.sin(b * math.pi / 2), "_hair": 5 * math.sin(b * math.pi / 2 - .6), "_tail": 6 * math.sin(b * math.pi / 2 - .9)}); a = t * .8; crane(im, 1080 + 90 * math.cos(a), 132 + 30 * math.sin(a), 84, t, .10 * math.sin(a), 2.6, left=math.sin(a) > 0); return fog(im, t * .8 + 40, .08, c=(150, 138, 190), v=46, low=.8)

# ---------- 3: the name on the book
def volume(im, x, y, h, a, lit, t):
    """an old blue book with a round plate; in the plate is the letter A"""
    w = h * .76; cs, sn = math.cos(a), math.sin(a); g = lambda u, v: (x + u * w * cs - v * h * sn, y + u * w * sn + v * h * cs); k = Paper(im)
    if lit > 0: glow(im, x, y, h * 1.15, (255, 208, 130), .42 * lit)
    k.poly([g(-.47, -.47), g(.53, -.47), g(.53, .53), g(-.47, .53)], (238, 226, 200), w=2.2); [k.line([g(-.4, .505 + .007 * i), g(.52, .505 + .007 * i)], (190, 172, 146), 1) for i in range(3)]; k.poly([g(-.5, -.5), g(.5, -.5), g(.5, .49), g(-.5, .49)], (62, 82, 122), w=2.6); k.poly([g(-.5, -.5), g(-.38, -.5), g(-.38, .49), g(-.5, .49)], (48, 62, 98), w=1.8); gold = tuple(int(p + (q - p) * lit) for p, q in zip((176, 136, 84), (250, 206, 124)))
    k.line([g(-.31, -.43), g(.43, -.43), g(.43, .42), g(-.31, .42), g(-.31, -.43)], gold, 2.2); [(k.circle(*g(u, v), h * .022, gold, None), k.line([g(u, v), g(u + (.06 - u) * .28, v)], gold, 2), k.line([g(u, v), g(u, v * .74)], gold, 2)) for u in (-.31, .43) for v in (-.43, .42)]; [k.line([g(.06 - .16, s_ * .34), g(.06, s_ * .37), g(.06 + .16, s_ * .34)], gold, 2) for s_ in (-1, 1)]
    c = g(.06, 0); k.circle(*c, h * .245, gold, w=2); k.circle(*c, h * .215, (44, 50, 84), w=1.6); e2.letter(k, "A", *c, h * .27, a, 1, tuple(int(p + (q - p) * lit) for p, q in zip((150, 138, 128), (255, 238, 178)))); k.done(); glow(im, *c, h * .34, (255, 226, 156), .32 * lit) if lit > 0 else None; return im
def s_name(t):
    """Aya wipes the dust from the old book: the letter A shines. It is her name"""
    u = ease(t, 0, 7.5); cam = Cam(640, 352 - 8 * u, 1.05 + .08 * u); im = o3.street((360 + 30 * u, 300 + 10 * u, 1400 + 30 * u, 885 + 10 * u), 2.6); im = fog(im, t * .6 + 28, .16, c=DUSK, v=36); X = 560; lit = key(t, (2.0, 0), (3.6, 1)); joy = key(t, (4.0, 0), (4.7, 1)); hug = key(t, (5.4, 0), (6.2, 1)); by = 498 - 6 * hug; wipe = key(t, (.9, 0), (1.3, 1), (2.7, 1), (3.2, 0)); sw = math.sin((t - 1.3) * 5.2) * wipe; H0 = 250 + 0 * hug; ta = .03 * math.sin(t * 1.1); hx, hy = X + 8, by
    rest = (X + 100, by + 58); R_ = (rest[0] + (hx + 12 + 44 * sw - rest[0]) * wipe, rest[1] + (by + 14 - 20 * sw - rest[1]) * wipe); L_ = (X - 92, by + 62)
    fx, fy = cam(992, 1010); rh = 820 * cam.z; lt = .8; lx, ly = o2.lamp_at(fx, fy, rh, .03 * math.sin(t * 1.6)); glow(im, lx, ly, 400, (255, 214, 146), .30 * lt); see = key(t, (4.9, 0), (5.2, 1))
    o2.runa(im, fx, fy, rh, t, light=lt, look=(-.95, .6 - .5 * see), lid=blink(t, .5, 3.1, 4.95, 6.6), smile=key(t, (3.4, 0), (4.0, 1)), turn=-.7, nod=.5 - .4 * see, swing=.03 * math.sin(t * 1.6), wind=.4); glow(im, lx, ly, 110, (255, 214, 140), .28 * lt)
    def show(o):
        volume(o, *cam(hx, hy), H0 * cam.z, ta, lit, t); k = Paper(o)
        for i in range(12): b = 1.35 + .11 * i; a = (t - b) / 1.6; r = np.random.default_rng(i); 0 < a < 1 and k.circle(*cam(hx + 70 * r.uniform(-.6, 1) + 60 * a * r.uniform(-.2, 1), hy - 40 + 90 * a * a - 50 * a + 40 * r.uniform(-1, 1)), 3.2 * (1 - a) + 1, (214, 208, 214), None)
        k.done()
    op.aya(im, cam, t, x=X, foot=1010, left=L_, right=R_, hold=show, pose={"_look": (.75 * see * (1 - key(t, (6.3, 0), (6.6, 1))), .95 - .85 * see), "_nod": 1.05 - .8 * see, "_turn": .55 * see * (1 - key(t, (6.3, 0), (6.6, 1))), "_flat": 1 - key(t, (2.0, 0), (2.4, 1)), "_oh": .8 * key(t, (2.2, 0), (2.6, 1), (3.8, 1), (4.1, 0)), "_open": .7 * joy, "_lid": blink(t, .5, 2.05, 4.92, 6.3), "_hair": 3 * gust(t, 430, .1), "head": .03 * hug}); return fog(im, t * .8 + 60, .06, c=(150, 138, 190), v=46, low=.8)

# ---------- 4: the third note
@once
def window():
    """a big window at home in the evening: a lilac sky, a hill, one star, warm walls"""
    im = Image.new("RGBA", (W, H), (222, 178, 138, 255)); k = Paper(im); [k.line([(x, 0), (x, H)], (212, 166, 126), 3) for x in range(20, W, 64)]; sky = np.linspace(0, 1, 420)[:, None, None]; a = np.array([118, 122, 178.]) * (1 - sky) + np.array([248, 200, 164.]) * sky; im2 = Image.fromarray(np.repeat(a, 520, 1).astype("uint8")).convert("RGBA"); k.done(); im.paste(im2, (610, 70)); k = Paper(im); hill = [(610, 430), (700, 404), (800, 420), (900, 390), (1010, 410), (1130, 384)]; k.poly([*hill, (1130, 490), (610, 490)], (112, 118, 150), w=2); k.poly([(610, 462), (760, 440), (930, 456), (1130, 436), (1130, 490), (610, 490)], (92, 104, 124), w=2); k.circle(700, 150, 5, (255, 246, 214), None)
    c = (244, 230, 206); [k.poly(p, c, w=2.4) for p in ([(590, 50), (1150, 50), (1150, 74), (590, 74)], [(590, 50), (614, 50), (614, 500), (590, 500)], [(1126, 50), (1150, 50), (1150, 500), (1126, 500)], [(862, 74), (878, 74), (878, 490), (862, 490)], [(614, 250), (1126, 250), (1126, 264), (614, 264)], [(566, 488), (1174, 488), (1174, 514), (566, 514)])]
    for x, s in ((1096, 1),): k.poly([(x - 26, 442), (x + 26, 442), (x + 19, 488), (x - 19, 488)], (178, 98, 74), w=2.2); [k.line([(x, 442), (x + d * 22, 442 - 46 + 8 * abs(d))], (92, 128, 88), 4) for d in (-1, -.4, .3, 1)]; [k.circle(x + d * 22, 442 - 48 + 8 * abs(d), 9, (222, 120, 108), w=1.8) for d in (-1, -.4, .3, 1)]
    k.done(); return im
def curtain(im, t, side):
    """a light curtain that breathes in the wind"""
    x0 = 596 if side < 0 else 1144; d = 1 if side < 0 else -1; k = Paper(im); n = 14; e = [(x0 + d * (70 + 34 * (1 - i / n) * 0 + (16 + 26 * i / n) * (.5 + .5 * math.sin(t * 1.1 - i * .30 + side))), 48 + 470 * i / n) for i in range(n + 1)]; k.poly([(x0 - d * 26, 48), *e, (x0 - d * 26, 518)], (250, 238, 220), w=2.2)
    for m in (.25, .5, .75): k.line([(x0 - d * 26 + (p[0] - x0 + d * 26) * m, p[1]) for p in e], (226, 206, 182), 2)
    k.done(); return im
@once
def oval(): y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x - 890) / 440, (y - 330) / 400); n = op.tile(3); n = np.asarray(Image.fromarray(n[:360, :640]).resize((W, H), Image.BICUBIC)); a = np.clip((1.05 - r + .16 * (n - .5)) * 2.3, 0, 1); return a * a * (3 - 2 * a)
def s_lullaby(t):
    """she holds the book and remembers: her mother sings at the window. One note stays in the air"""
    u = ease(t, 0, 8); cam = Cam(640 + 8 * u, 334 - 6 * u, 1.10 + .04 * u); im = o3.street((420 + 20 * u, 250, 1460 + 20 * u, 835), 3); im = fog(im, t * .6 + 12, .34, c=DUSK, v=40); a = key(t, (.5, 0), (2.0, 1)); x = 330; N = 2.0
    if a > 0:
        w = window().copy(); curtain(w, t, -1); curtain(w, t, 1); on = key(t, (N, 0), (N + .8, 1), (6.4, 1), (7.4, .4)); glow(w, 890, 270, 330, (255, 226, 170), .24 * on); sm = max(0, key(t, (N, 0), (N + .16, 1), (4.0, 1), (4.16, 0), (4.6, 0), (4.76, 1))); e2.mother(w, 900 + 7 * math.sin(t * .9), 724, .60, t * .8, 1., 1., sm, max(blink(t, 1.6), key(t, (2.9, 0), (3.05, 1), (3.9, 1), (4.05, 0)), blink(t, 6.4)))
        z = 1.02 + .03 * u; ww, hh = W / z, H / z; w = w.resize((W, H), Image.BICUBIC, box=((W - ww) * .7, (H - hh) * .4, (W - ww) * .7 + ww, (H - hh) * .4 + hh)); m = np.clip(oval() * 1.25 - 1.25 * (1 - a), 0, 1)[..., None] * a; q = np.asarray(im.convert("RGB"), "float32"); im = Image.fromarray((q + (np.asarray(w.convert("RGB"), "float32") - q) * m).clip(0, 255).astype("uint8")).convert("RGBA")
    see = key(t, (1.1, 0), (1.6, 1)); hear = key(t, (N + .1, 0), (N + .5, 1)); joy = key(t, (4.6, 0), (5.4, 1)); by = 500
    op.aya(im, cam, t, x=x, left=(x - 88, by + 58), right=(x + 94, by + 56), hold=lambda o: volume(o, *cam(x + 6, by), 240 * cam.z, .02 * math.sin(t * 1.1), 1, t), pose={"_look": (.9 * see, .9 * (1 - see) + .02), "_turn": .75 * see, "_flat": 1 - key(t, (1.8, 0), (2.6, 1)), "_oh": .6 * key(t, (N + .2, 0), (N + .6, 1), (4.2, 1), (4.6, 0)), "_open": .5 * joy, "_nod": .9 * (1 - see), "_lid": max(blink(t, 1.05, 2.9, 4.7), key(t, (5.6, 0), (5.8, 1), (6.8, 1), (7.0, 0))), "head": .05 * see + .03 * math.sin(t * .9) * joy, "_hair": 3 * gust(t, 330, .1)}); return im

# ---------- 5: the clock that has stopped
TX, TB = 590, 470
@once
def evening():
    """the roofs in the light of a sun that stays on the edge"""
    a = np.asarray(part(F + "roofs").convert("RGB").resize((W, H), Image.LANCZOS), "float32"); y, x = np.mgrid[0:H, 0:W]; sky = np.clip((300 - y) / 24, 0, 1); b = a.copy(); v = np.clip(y / 292, 0, 1)[..., None]; warm = np.array([126, 112, 168.]) * (1 - v) + np.array([255, 190, 128.]) * v; r = np.clip(1 - np.hypot((x - 742) / 760, (y - 286) / 420), 0, 1)[..., None]; blue = np.clip((a[..., 2] - a[..., 0] - 8) / 36, 0, 1) * np.clip((a[..., 2] - 84) / 40, 0, 1); m = (blue * sky)[..., None]; g = a * np.array([1.62, 1.10, .82]) + np.array([20, 10, 6]); g = g * (.80 + .42 * r) + np.array([40, 16, 0]) * r; o = g * (1 - m) + (warm + 30 * r) * m; return Image.fromarray(o.clip(0, 255).astype("uint8")).convert("RGBA")
@once
def front_mask():
    q = Image.new("L", (W, H)); ImageDraw.Draw(q).polygon([(300, 540), (330, 516), (400, 502), (480, 486), (560, 457), (600, 448), (652, 434), (720, 416), (780, 388), (820, 420), (900, 720), (300, 720)], fill=255); return q.filter(ImageFilter.GaussianBlur(.8))
@once
def shade_():
    """stains and grain of an old wall"""
    n = op.tile(5); n = np.asarray(Image.fromarray(n[:240, :427]).resize((W, H), Image.BICUBIC)); y = np.mgrid[0:H, 0:W][0]; return (1 + .26 * (n - .5) + .07 * o3.speck() + .10 * (.5 - y / 470))[..., None]
def tower(im, t, hour=(6.0, 0.), lit=0., x=TX, foot=TB, h=430):
    """the tower with the big clock; hour = the two hands in turns of hours and minutes"""
    was = im.copy(); s = h / 430; f = lambda u, v: (x + u * s, foot + v * s); k = Paper(im); st, dk, rf = (214, 166, 134), (176, 126, 112), (124, 78, 92)
    k.poly([f(-74, 0), f(-70, -262), f(70, -262), f(74, 0)], st, w=2.6); k.poly([f(-74, 0), f(-70, -262), f(-22, -262), f(-24, 0)], dk, None)
    r = np.random.default_rng(4)
    for i in range(15): y = -16 * i - 8; [k.line([f(u, y), f(u + r.uniform(12, 24), y)], (186, 138, 114), 1.5) for u in r.uniform(-66, 44, 3)]
    k.poly([f(-84, -262), f(84, -262), f(80, -276), f(-80, -276)], (232, 190, 150), w=2.4); k.poly([f(-72, -276), f(-72, -388), f(72, -388), f(72, -276)], st, w=2.6); k.poly([f(-72, -276), f(-72, -388), f(-24, -388), f(-24, -276)], dk, None); k.poly([f(-86, -388), f(86, -388), f(82, -402), f(-82, -402)], (232, 190, 150), w=2.4); k.poly([f(-80, -402), f(0, -520), f(80, -402)], rf, w=2.6); k.poly([f(-80, -402), f(0, -520), f(-20, -402)], (98, 62, 82), None); [k.line([f(-66 + 12 * i, -402 - 13 * i), f(66 - 12 * i, -402 - 13 * i)], (98, 60, 78), 1.6) for i in range(1, 6)]; k.line([f(0, -520), f(0, -548)], (84, 58, 62), 3); k.poly([f(0, -546), f(24, -540), f(0, -533)], (196, 92, 76), w=1.6)
    for y in (-210, -110): k.poly([f(-13, y + 40), f(-13, y + 8), f(-8, y), f(0, y - 4), f(8, y), f(13, y + 8), f(13, y + 40)], (92, 64, 82), w=2.2)
    k.done(); g_ = shade_(); q = np.asarray(im.convert('RGB'), 'float32'); m = np.clip(np.abs(q - np.asarray(was.convert('RGB'), 'float32')).max(-1) / 18, 0, 1)[..., None]; im.paste(Image.fromarray((q * (1 + (g_ - 1) * m)).clip(0, 255).astype('uint8')).convert('RGBA'), (0, 0)); c = f(0, -332); R = 50 * s
    if lit > 0: glow(im, *c, R * 2.6, (255, 226, 160), .6 * lit)
    k = Paper(im); k.circle(*c, R + 6 * s, (150, 102, 70), w=2.6); k.circle(*c, R, tuple(int(p + (q - p) * lit) for p, q in zip((244, 226, 196), (255, 246, 214))), w=2)
    for i in range(12): a = i * math.pi / 6; k.line([(c[0] + math.sin(a) * R * .80, c[1] - math.cos(a) * R * .80), (c[0] + math.sin(a) * R * .93, c[1] - math.cos(a) * R * .93)], (92, 66, 70), 3.4 * s if i % 3 == 0 else 1.8 * s)
    for a, l, wd in ((hour[0] * math.pi / 6, .50, 5.5), (hour[1] * 2 * math.pi, .76, 3.6)): k.line([(c[0] - math.sin(a) * R * .12, c[1] + math.cos(a) * R * .12), (c[0] + math.sin(a) * R * l, c[1] - math.cos(a) * R * l)], (66, 46, 58), wd * s)
    k.circle(*c, 4.5 * s, (66, 46, 58), None); k.done(); return im
def sunset(t, hour=(6 + 47 / 60, 47 / 60.), lit=0., cam=(0, 0, 1.)):
    base = evening(); im = base.copy(); pul = 1 + .02 * math.sin(t * .8); glow(im, 742, 284, 330 * pul, (255, 196, 116), .62); lay = Image.new("RGBA", (W, H)); k = Paper(lay); k.circle(742, 284, 36, (255, 240, 196), None); k.done(); q = np.asarray(lay).copy(); q[291:] = 0; im.alpha_composite(Image.fromarray(q)); glow(im, 742, 284, 90, (255, 232, 176), .55); under = im.copy(); tower(im, t, hour, lit); im.paste(under, (0, 0), front_mask()); return im
def s_tower(t):
    """over the roofs stands a tower. The hands do not move and the sun does not go down"""
    im = sunset(t); tick = .02 * math.exp(-((t - 4.0) % 9) * 5) if t > 4 else 0; u = ease(t, .3, 7.5); im = fog(im, t * .5 + 7, .10, c=(236, 190, 166), v=30, low=.5); a = min(1, t / 4.4); a = 1 - (1 - a) ** 2; x, y = -60 + 1.0 * (470 - -60) * a, 420 - 220 * a + 24 * math.sin(a * 5); z = 1.0 + .34 * u; w, h = W / z, H / z; bx, by = (W - w) * .46, (H - h) * .0; im = im.resize((W, H), Image.BICUBIC, box=(bx, by, bx + w, by + h)).convert("RGBA"); crane(im, (x - bx) * z, (y - by) * z + 6 * math.sin(t * 1.5), 92 + 10 * u, t, -.10 * (1 - a), 2.4 if t < 4.4 else 2., left=False)
    return im

SHOTS = op.veiled("story-3-end", dict(home=s_home, sing=s_sing, name=s_name, lullaby=s_lullaby, tower=s_tower), (170, 150, 188))
POSTER = {"story-3-end": "sing"}
AI = {}
