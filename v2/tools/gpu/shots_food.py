"""Where food goes. A drawn child in front of us: its left side is on our right, so the stomach is on the right. The big intestine goes up on our left and down on our right."""
import math
from kit import *
import alive
from rig import key, settle, blink
from puppets import missy, hands, go, cubby, resting, miss, sleeve
from shots_number import small, bitten, thing, A
from shots_ship import tabletop, zoom as rig_zoom
SKIN, COAT, PINK, DEEP, LIP, RED, GOLD = (248, 220, 194), (222, 172, 84), (232, 160, 146), (196, 104, 98), (206, 110, 100), (190, 60, 52), (246, 190, 70)
FLESH, PEEL, MUSH = (250, 240, 200), (206, 66, 54), (222, 186, 120)
def bg(): return paper((238, 240, 228)).copy()
GUL = curve([(640, 178), (640, 210), (641, 300), (648, 356), (668, 392)], 10)
STO = [(652, 380), (676, 360), (716, 366), (738, 404), (728, 452), (690, 482), (640, 486), (612, 474), (612, 456), (640, 456), (672, 440), (678, 410)]
def coil():
    """the small intestine: one long line laid in bends"""
    p = [(612, 466), (584, 478), (580, 506)]
    for i in range(4): y = 524 + 27 * i; r = i % 2 == 0; a, b = (588, 692) if r else (692, 588); p += [(a, y), ((a + b) / 2, y + 3), (b, y)] + [(b + (14 if r else -14), y + 13)]
    return curve(p[:-1] + [(560, 612)], 8)
SMALL = coil()
BIG = curve([(556, 622), (546, 570), (548, 512), (572, 496), (640, 502), (712, 496), (734, 520), (736, 580), (724, 626), (672, 640), (640, 652), (640, 684)], 10)
WIN = curve([(616, 246), (584, 300), (546, 352), (530, 460), (528, 600), (560, 690), (640, 706), (720, 690), (752, 600), (750, 460), (734, 352), (696, 300), (664, 246)], 8)
def child(im, t, organs=("gullet", "stomach", "gut"), show=1., pose=None, left=None):
    """Aya herself, close; a window opens in her jacket and shows what is inside"""
    missy(im, 640, 1367, 1450, t, left=left, shade=False, pose=pose, legs=False); o = im.copy(); k = Ink(o); k.poly(WIN, (252, 232, 212), w=3)
    if "gut" in organs: k.tube(BIG, (214, 146, 122), 24); k.tube(SMALL, PINK, 17, lw=2)
    if "stomach" in organs: q = 1 + .012 * math.sin(t * 2.2); k.poly(closed([(676 + (x - 676) * q, 424 + (y - 424) * q) for x, y in STO], 6), PINK)
    if "gullet" in organs: k.tube(GUL, PINK, 15, lw=2)
    k.done(); return o if show >= 1 else Image.blend(im, o, show)
def bite(k, x, y, r, a=0., peel=True):
    p = [(x + r * q * math.cos(a + i * math.pi / 4), y + r * q * math.sin(a + i * math.pi / 4)) for i, q in enumerate((1, .84, 1.02, .8, .96, .9, 1.04, .82))]; k.poly(p, FLESH, w=max(1.4, r * .07))
    if peel: k.line([p[0], p[1], p[2]], PEEL, r * .28)
def f_eat(t):
    """she brings the apple to the mouth, bites, chews and swallows"""
    im = part("number/parts/table").copy(); up = key(t, (.5, 0), (.75, -.06), (1.35, 1), (1.75, 1), (2.35, 0)); eaten = t > 1.55; bit = max(0, 1 - abs(t - 1.5) / .22); mouth = (686, 192); rest = (770, 452); ap = go(rest, mouth, up); ap = (ap[0] + 62 * math.sin(math.pi * max(0, min(1, up))), ap[1]); hand = (ap[0] + 26 + 26 * up, ap[1] + 36 - 4 * up); ch = (t - 1.75) * 8.5 if 1.75 < t < 4.0 else None; gulp = max(0, 1 - abs(t - 4.2) / .22)
    def hold(o): o.paste(tabletop(), (0, 483))
    im = missy(im, 640, 806, 770, t, left=(560, 470 + 5 * math.sin(t * 1.3)), right=hand, hold=hold, shade=False, pose={"_open": key(t, (1.0, 0), (1.35, 1), (1.5, 1), (1.6, .1), (1.75, 0)), "_look": (.5 * (1 - up), .7) if t < 1.7 else (0, .15), "_chew": ch, "_joy": 2.5 < t < 3.6 or t > 4.55, "head": .06 * up - .05 * bit + .012 * math.sin((t - 1.75) * 8.5) * (ch is not None) + .03 * gulp, "_lid": max(blink(t, .3), gulp), "body": (0, 0, 3 * gulp - 4 * bit, 1, 1)})
    thing(im, bitten(104) if eaten else small(A, 104), ap[0], ap[1] + 50, .04 + .10 * up); k = Ink(im)
    for i in range(5):                                                                                            # crumbs of juice fly off at the bite
        u = t - 1.52
        if 0 < u < .55: k.circle(652 + (i - 2) * 58 * u, 200 - (60 + 18 * (i % 3)) * u + 420 * u * u, 3.4, (252, 238, 196), None)
    k.done(); return rig_zoom(im, t, (0, 1.05, .5, .5), (1.2, 1.34, .5, .30), (4.0, 1.38, .5, .30), (5.2, 1.38, .5, .32))
def f_mouth(t):
    """the upper teeth stay, the jaw goes up and down; with every bite the pieces are smaller"""
    im = paper(SKIN).copy(); [glow(im, x, 300, 150, (240, 176, 156), .45) for x in (110, 1170)]; u = max(0, t - .5); j = 74 * (.5 + .5 * math.cos(2 * math.pi * u / 1.25)); n = int((u + 1.25 / 2) / 1.25); k = Ink(im)
    k.line(curve([(560, 60), (590, 92), (640, 84), (690, 92), (720, 60)], 8), (196, 140, 116), 5)
    yb = 338 + 1.35 * j; k.poly(curve([(300, 330), (400, 214), (560, 176), (640, 188), (720, 176), (880, 214), (980, 330), (900, yb + 74), (760, yb + 122), (640, yb + 130), (520, yb + 122), (380, yb + 74), (300, 330)], 8), LIP, w=3)
    k.poly(curve([(346, 330), (440, 246), (640, 226), (840, 246), (934, 330), (860, yb + 40), (740, yb + 84), (640, yb + 90), (540, yb + 84), (420, yb + 40), (346, 330)], 8), (120, 46, 50), w=2)
    k.circle(640, yb + 46, 156, (222, 120, 116), w=2, ry=34); W8 = [(-3.5 + i) for i in range(8)]
    k.done(); k = Ink(im); num = (1, 3, 6, 12, 20)[min(n, 4)]; r = (54, 34, 25, 18, 14)[min(n, 4)]; yy = 316 + 1.35 * j / 2 - (num > 7) * r * .5; r = min(r, 16 + 1.35 * j / 2)
    for i in range(num): c = i % 7; bite(k, 640 + ((c - (min(num, 7) - 1) / 2) * r * 1.9), yy - (i // 7) * r * 1.1 + 6 * math.sin(i * 2.1), r, i * 1.3, i % 2 == 0)
    for q in W8: x = 640 + q * 58; h = 74 - abs(q) * 5; top = 240 + q * q * 2.4; k.box(x - 27, top, x + 27, top + h, (254, 252, 244), 13, w=2)
    for q in W8: x = 640 + q * 54; h = 66 - abs(q) * 4; bot = yb + 46 - q * q * 2.6; k.box(x - 25, bot - h, x + 25, bot, (254, 252, 244), 12, w=2)
    k.done(); return camera(im, 1.02)
def zoom(im, x, y, z):
    w, h = W / z, H / z; x = min(max(x, w / 2), W - w / 2); y = min(max(y, h / 2), H - h / 2); return im.resize((W, H), Image.LANCZOS, box=(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
def f_gullet(t):
    """she swallows: a round piece slides down, the tube grows wide around it and closes behind it"""
    show = ease(t, .5, 1.2); g = max(0, 1 - abs(t - 1.35) / .3); im = child(bg(), t, show=show, pose={"_chew": t * 8.5 if t < 1.1 else None, "_look": (0, .8 * key(t, (1.3, 0), (2.0, 1), (4.6, 1))), "head": .02 * g, "_lid": max(blink(t, 2.9), .9 * g), "_open": 0, "_joy": t > 4.4}); u = ease(t, 1.35, 4.3) * .96 + .02
    if t > 1.2:
        k = Ink(im); L = [along(GUL, max(0, min(1, u + (i - 7) * .012))) for i in range(15)]; w = [7.5 + 9 * math.exp(-((i - 7) / 3.6) ** 2) for i in range(15)]
        for lw, c in ((2.2, INK), (0, PINK)): [k.circle(p[0], p[1], r + lw, c, None) for p, r in zip(L, w)]
        x, y = along(GUL, u); bite(k, x, y, 9, 1 + t, False); k.done()
    return rig_zoom(im, t, (0, 1.02, .5, .3), (1.6, 1.12, .5, .3), (4.4, 1.22, .5, .62), (5, 1.22, .5, .62))
def f_stomach(t):
    """a wave runs down the wall; the pieces become smaller and turn into mush"""
    im = bg(); z = 2.9; X, Y = 676, 424; base = closed(STO, 10); n = len(base); p = []
    for i, (x, y) in enumerate(base):
        d = math.dist((x, y), (X, Y)); win = math.sin(math.pi * min(1, max(0, (i / n - .14) / .60))); v = 1 - .03 * (.5 + .5 * math.sin(t * 2)) - .13 * win * (.5 + .5 * math.sin(2 * math.pi * (i / n * 3 - t * .55))); p.append((640 + (x - X) * v * z, 380 + (y - Y) * v * z))
    k = Ink(im); k.tube([(640 + (x - X) * z, 380 + (y - Y) * z) for x, y in ((641, 270), (648, 330), (664, 384))], PINK, 40).tube([(640 + (x - X) * z, 380 + (y - Y) * z) for x, y in ((620, 466), (584, 474), (566, 520), (566, 580))], PINK, 40); k.poly(p, PINK, w=5)
    inn = [(640 + (x - 640) * .86 + 4, 380 + (y - 380) * .86) for x, y in p]; k.poly(inn, (246, 204, 188), w=2); q = ease(t, .8, 5.2); c = tuple(round(FLESH[i] * (1 - q) + MUSH[i] * q) for i in range(3)); m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(inn, fill=255); k.done()
    o = im.copy(); k = Ink(o); lev = 330 - 26 * q; k.poly([(300, 760), (1000, 760)] + [(x, lev + 7 * math.sin(x / 46 + t * 2.4)) for x in range(1000, 299, -14)], tuple(round(246 * (1 - q) + MUSH[0] * q) if i == 0 else round((226, 190)[i - 1] * (1 - q) + MUSH[i] * q) for i in range(3)), w=2)
    for i in range(16):
        a = i * 2.4 + t * .8; rr = 20 + 20 * (i % 4); r = (21 - 4 * (i % 3)) * (1 - .86 * q); x, y = 712 + rr * 1.15 * math.cos(a), 420 + rr * .95 * math.sin(a); f = min(1, max(0, (t + .5 - i * .13) / .55)); x, y = 636 + (x - 636) * f, 250 + (y - 250) * f * f
        if r > 3.4: bite(k, x, y, r, a, i % 3 == 0)
    k.done(); im.paste(o, (0, 0), m); k = Ink(im); k.line(inn + [inn[0]], (150, 80, 74), 2).done(); return camera(im, 1.02)
def f_gut(t):
    """golden good things leave the food, pass through the wall into the blood; the blood carries them up"""
    im = bg(); z = 1.0; k = Ink(im); y0, w = 470, 118; bend = curve([(-60, 520), (120, 470), (330, 500), (560, 462), (800, 500), (1040, 466), (1340, 510)], 12); k.tube(bend, PINK, w + 34, lw=4).tube(bend, (250, 214, 198), w, (190, 110, 100), 2)
    ves = curve([(-60, 250), (160, 226), (400, 256), (660, 220), (920, 250), (1340, 206)], 12); k.tube(ves, (206, 84, 74), 78, lw=3.5)
    for i in range(12):
        x, y = along(ves, (i / 12 + t * .05) % 1); k.circle(x, y + 14 * math.sin(i * 2.6), 13, (176, 50, 46), (130, 30, 30), 2, ry=10)
    k.done(); k = Ink(im)
    for i in range(26): x, y = along(bend, (i / 26 + t * .028) % 1); k.circle(x, y + 34 * math.sin(i * 1.9), 13 + 3 * (i % 3), MUSH, (150, 116, 66), 2)
    for i in range(16):
        s = (t * .19 + i * .618) % 1; u0 = .12 + .72 * ((i * .37) % 1); a = along(bend, u0 + .04 * min(s, .5)); b = along(ves, min(1, u0 + .02 + .5 * max(0, s - .5))); v = ease(s, .15, .5); x, y = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v
        if s < .96: k.circle(x, y + 12 * math.sin(i * 3.1), 10, GOLD, (170, 110, 30), 2)
    k.done(); q = ease(t, 2.0, 2.9)
    if q >= 1: return camera(im, 1.02)
    c = child(bg(), t, pose={"_look": (0, .8)}); k = Ink(c); l = cut(SMALL, min(1, .05 + t / 1.9)); k.line(l, GOLD, 6).done(); a = zoom(c, 640, 540, 1.3 + .4 * ease(t, .2, 2.2)); return camera(a if q <= 0 else Image.blend(a, im, q), 1.02)
def f_power(t):
    """so much power: Aya and the cub hop over the grass"""
    im = world("steppe").copy(); im = alive.sway(im, lambda x, y: (alive.blow(t, x, y), 0)); P = 1.05; run = lambda s: 470 + 46 * s
    def hop(s, h): q = (s % P) / P; f = min(1, max(0, (q - .16) / .68)); up = 4 * f * (1 - f); sq = max(0, 1 - q / .16) + max(0, (q - .84) / .16); return h * up, sq
    y, sq = hop(t, 84); x = run(t); v = 1 if y > 8 else 0; arms = min(1, y / 60); k = 1 - .05 * sq; shadow(im, x, 694, 92 - 40 * y / 96, 9, .26 - .12 * y / 96)
    a, b = hands(x, 694 - y, 500, -1), hands(x, 694 - y, 500, 1); lag = 10 * arms
    y2, sq2 = hop(t + .45, 56); x2 = 830 + 40 * t; shadow(im, x2, 698, 66 - 24 * y2 / 60, 8, .26 - .1 * y2 / 60); a2 = min(1, y2 / 36); r1, r2 = resting(x2, 698 - y2, 300, -1), resting(x2, 698 - y2, 300, 1)
    cubby(im, x2, 698 - y2 + 6 * sq2, 300, t, left=go(r1, (x2 - 108, 698 - y2 - 235), a2), right=go(r2, (x2 + 108, 698 - y2 - 235), a2), shade=False, pose={"_joy": True, "_open": .8, "tail": .25 * a2 - .1, "body": (0, 0, 5 * sq2, 1 + .03 * sq2, 1 - .05 * sq2)})
    missy(im, x, 694 - y + 8 * sq, 500, t, left=go(a, (x - 150, 694 - y - 430 + lag), arms), right=go(b, (x + 150, 694 - y - 430 + lag), arms), shade=False, pose={"_joy": True, "_open": .9, "_hair": -9 * math.cos(math.pi * (t % P) / P) * (y > 2), "leg0": (.10 * arms, 0, -20 * arms), "leg1": (-.10 * arms, 0, -20 * arms), "body": (0, 0, 7 * sq, 1 + .02 * sq, 1 - .035 * sq)})
    [alive.puff(im, cx, 700, (s % P) - .02, .45, (190, 178, 120), a=.35) for cx, s in ((x, t), (x2, t + .45)) if s > P]; k = Ink(im); alive.leaves(k, t, 4, 8, ((214, 120, 92), (240, 206, 130), (226, 150, 120))); k.done(); return drift(im, t, z=(1.02, 1.07), b=(.5, .56))
SHOTS = {f"food/{k}": v for k, v in dict(eat=f_eat, mouth=f_mouth, gullet=f_gullet, stomach=f_stomach, gut=f_gut, power=f_power).items()}
POSTER = {"food": "eat"}
AI = {}
