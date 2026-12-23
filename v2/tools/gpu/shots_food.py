"""Where food goes. A drawn child in front of us: its left side is on our right, so the stomach is on the right. The big intestine goes up on our left and down on our right."""
import math
from kit import *
import alive
from rig import key, settle, blink
from puppets import missy, hands, go, cubby, resting, miss, sleeve
from shots_number import small, bitten, thing, A
from shots_ship import tabletop, zoom as rig_zoom
SKIN, COAT, PINK, DEEP, LIP, RED, GOLD = (248, 220, 194), (222, 172, 84), (232, 160, 146), (196, 104, 98), (206, 110, 100), (190, 60, 52), (246, 190, 70)
FLESH, PEEL, MUSH = (255, 241, 190), (206, 66, 54), (222, 186, 120)
@once
def room(): return part("number/parts/table").crop((0, 0, 858, 483)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5))
@once
def belly():
    """the warm soft inside: no empty paper"""
    im = paper((244, 206, 186)).copy()
    for i in range(26): glow(im, (i * 389) % W, (i * 233) % H, 120 + 30 * (i % 4), ((255, 232, 212), (232, 166, 150), (250, 216, 190))[i % 3], .42)
    return im
def bg(): return belly().copy()
GUL = curve([(640, 178), (640, 210), (641, 300), (648, 356), (668, 392)], 10)
STO = [(652, 380), (676, 360), (716, 366), (738, 404), (728, 452), (690, 482), (640, 486), (612, 474), (612, 456), (640, 456), (672, 440), (678, 410)]
def coil():
    """the small intestine: one long line laid in bends"""
    p = [(612, 466), (584, 478), (580, 506)]
    for i in range(4): y = 524 + 27 * i; r = i % 2 == 0; a, b = (588, 692) if r else (692, 588); p += [(a, y), ((a + b) / 2, y + 3), (b, y)] + [(b + (14 if r else -14), y + 13)]
    return curve(p[:-1] + [(560, 612)], 8)
SMALL = coil()
BIG = curve([(556, 622), (546, 570), (548, 512), (572, 496), (640, 502), (712, 496), (734, 520), (736, 580), (724, 626), (672, 640), (640, 652), (640, 684)], 10)
WIN = curve([(610, 292), (580, 318), (546, 352), (530, 460), (528, 600), (560, 690), (640, 706), (720, 690), (752, 600), (750, 460), (734, 352), (700, 318), (670, 292)], 8)
def child(im, t, organs=("gullet", "stomach", "gut"), show=1., pose=None, k=1., foot=1367):
    """Aya herself; a soft light in the middle of her jacket lets us see the way of the food. Returns the picture and the map from the drawing of the organs to the frame"""
    M = lambda p: [(640 + (x - 640) * k, foot - (1367 - y) * k) for x, y in p]; missy(im, 640, foot, 1450 * k, t, shade=False, pose=pose); o = im.copy(); m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(M(WIN), fill=246); m = m.filter(ImageFilter.GaussianBlur(15 * k)); o.paste((255, 240, 220), (0, 0), m); q = Ink(o)
    if "gut" in organs: q.tube(M(BIG), (226, 172, 146), 24 * k); q.tube(M(SMALL), PINK, 17 * k, lw=2)
    if "stomach" in organs: v = 1 + .012 * math.sin(t * 2.2); q.poly(closed(M([(676 + (x - 676) * v, 424 + (y - 424) * v) for x, y in STO]), 6), PINK)
    if "gullet" in organs: q.tube(M(GUL), PINK, 15 * k, lw=2)
    q.done(); return im, o, m.point(lambda v: min(255, round(v * 1.9 * show))), M
def bite(k, x, y, r, a=0., peel=True):
    p = [(x + r * q * math.cos(a + i * math.pi / 4), y + r * q * math.sin(a + i * math.pi / 4)) for i, q in enumerate((1, .84, 1.02, .8, .96, .9, 1.04, .82))]; k.poly(p, FLESH, w=max(1.4, r * .07))
    if peel: k.line([p[0], p[1], p[2]], PEEL, r * .28)
def f_eat(t):
    """the apple stands on the table; she takes it, brings it to the mouth and bites: the mark of the bite stays"""
    im = part("number/parts/table").copy(); go1 = key(t, (.3, 0), (.9, 1)); up = key(t, (1.0, 0), (1.15, -.03), (1.8, 1), (2.2, 1), (2.85, 0)); B_ = 2.05; eaten = t > B_; bit = max(0, 1 - abs(t - B_) / .22); mouth = (694, 196); start = (812, 520); rest = (776, 420) if t > 2 else start; s = 124
    ap = go(rest, mouth, up); ap = (ap[0] + 60 * math.sin(math.pi * max(0, min(1, up))), ap[1]); grip = (ap[0] + 34 + 14 * max(0, up), ap[1] + 22); hand = go(hands(640, 806, 770, 1), grip, go1); ch = (t - 2.3) * 8.5 if 2.3 < t < 4.1 else None; gulp = max(0, 1 - abs(t - 4.3) / .22); see = key(t, (.05, 0), (.3, 1), (1.0, 1), (1.5, 0))
    def hold(o): o.paste(tabletop(), (0, 483)); a = max(0, 1 - max(0, 520 - ap[1]) / 60) * (t < 1.9); a > 0 and shadow(o, ap[0], 581, 50, 7, .28 * a)
    missy(im, 640, 806, 770, t, left=(556, 520 + 3 * math.sin(t * 1.3)), right=hand, hold=hold, shade=False, pose={"_open": max(.35 * see, key(t, (1.4, 0), (1.8, 1), (B_ - .05, 1), (B_ + .06, .1), (B_ + .2, 0))), "_look": (.9 * see + .3 * key(t, (2.8, 0), (3.0, 1), (3.5, 1), (3.8, 0)), .9 * see + .5 * key(t, (2.8, 0), (3.0, 1), (3.5, 1), (3.8, 0))), "_turn": .7 * see, "_chew": ch, "_cheek": 5, "_joy": 3.55 < t < 4.1 or t > 4.6, "head": .07 * see + .06 * up - .05 * bit + .012 * math.sin((t - 2.3) * 8.5) * (ch is not None) + .03 * gulp, "_lid": max(blink(t, .15), gulp), "body": (0, 0, 3 * gulp - 4 * bit, 1, 1)}, lean=.03 * see)
    thing(im, bitten(s) if eaten else small(A, s), ap[0], ap[1] + s / 2, .10 * max(0, up)); k = Ink(im); fx, fy = ap[0] + 30, ap[1] + 8
    if go1 > .9:                                                                                                    # the fingers lie on the apple
        for i in range(4): k.line([(fx + 16 - 2 * i, fy - 12 + 13 * i), (fx - 6 + 3 * abs(i - 1), fy - 16 + 13 * i)], INK, 14).line([(fx + 16 - 2 * i, fy - 12 + 13 * i), (fx - 6 + 3 * abs(i - 1), fy - 16 + 13 * i)], SKIN, 10)
    for i in range(5):                                                                                            # crumbs of juice fly off at the bite
        u = t - B_
        if 0 < u < .55: k.circle(656 + (i - 2) * 58 * u, 204 - (60 + 18 * (i % 3)) * u + 420 * u * u, 3.4, (252, 238, 196), None)
    k.done(); return rig_zoom(im, t, (0, 1.04, .5, .5), (.9, 1.06, .52, .52), (1.9, 1.26, .52, .30), (3.6, 1.26, .53, .34), (5.2, 1.24, .53, .34))
def f_mouth(t):
    """she chews with the mouth closed, the cheek moves; in the soft bubble beside her the piece of apple gets smaller with every bite"""
    im = room().copy(); P = 1.0; ch = 2 * math.pi * t / P; press = max(0, -math.cos(ch)); missy(im, 420, 2150, 2030, t, shade=False, legs=False, pose={"_turn": 1, "_look": (.9, .25), "_chew": ch, "_cheek": 15, "_lid": blink(t, 1.2, 3.7), "_joy": 4.3 < t < 5.2, "head": .02 + .012 * math.sin(ch), "body": (0, 0, 3 * press, 1, 1)})
    X, Y, R_ = 940, 330, 226; a = ease(t, .2, .9); m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for i, (x, y, r) in enumerate(((706, 412, 15),)): d.ellipse((x - r, y - r + 3 * math.sin(t * 2 + i), x + r, y + r + 3 * math.sin(t * 2 + i)), fill=235)
    for i in range(11): q = i * 2 * math.pi / 11; r = 70 + 5 * math.sin(t * 1.7 + i * 2); x, y = X + (R_ - 52) * math.cos(q), Y + (R_ - 66) * math.sin(q); d.ellipse((x - r, y - r, x + r, y + r), fill=235)
    d.ellipse((X - R_ + 30, Y - R_ + 44, X + R_ - 30, Y + R_ - 44), fill=235); m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: round(v * a)); im.paste((255, 253, 248), (0, 0), m.filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.MaxFilter(15))); im.paste((250, 214, 198), (0, 0), m)
    st = max(0, t - .55) / P; n = min(4, int(st)); mv = ease(st - n, 0, .35) if n else 1; k = Ink(im, a); sq = 1 + .10 * press; cnt = 2 ** n; r = (84, 54, 36, 25, 17)[n]; r0 = (84, 84, 54, 36, 25)[n]; rr = r0 + (r - r0) * mv; g = lambda i, c: (0, 0) if c == 1 else (lambda q, l: (l * math.cos(q), l * .74 * math.sin(q)))(i * 2.39996 + .4, (54, 78, 100, 116)[int(math.log2(c)) - 1] * ((i + .6) / c) ** .5 * 1.15)
    for i in range(cnt): p0, p1 = g(i // 2, max(1, cnt // 2)), g(i, cnt); x, y = X + (p0[0] + (p1[0] - p0[0]) * mv) * sq, Y + (p0[1] + (p1[1] - p0[1]) * mv) / sq; bite(k, x, y, rr, i * 1.3 + .3 * math.sin(ch * .5 + i), i % 2 == 0)
    k.done(); return rig_zoom(im, t, (0, 1.02, .5, .5), (5.5, 1.06, .5, .46))
def zoom(im, x, y, z):
    w, h = W / z, H / z; x = min(max(x, w / 2), W - w / 2); y = min(max(y, h / 2), H - h / 2); return im.resize((W, H), Image.LANCZOS, box=(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
def f_gullet(t):
    """Aya stands calm and smiles; the piece slides down, the tube grows wide around it and closes behind it"""
    K, Ft = .72, 1078; g = max(0, 1 - abs(t - 1.25) / .25); im, o, m, M = child(room().copy(), t, show=ease(t, .3, 1.0), k=K, foot=Ft, pose={"_look": (0, .25 * key(t, (1.3, 0), (2.0, 1), (4.0, 1), (4.3, 0))), "head": .02 * g, "_lid": blink(t, 1.2, 3.4), "_open": .25 * key(t, (4.2, 0), (4.5, 1)), "_joy": t > 4.3, "body": (0, 0, 2 * g, 1, 1)}); u = ease(t, 1.3, 4.2) * .96 + .02
    if t > 1.2:
        k = Ink(o); L = M([along(GUL, max(0, min(1, u + (i - 7) * .012))) for i in range(15)]); w = [(7.5 + 10 * math.exp(-((i - 7) / 3.6) ** 2)) * K for i in range(15)]
        for lw, c in ((2.2, INK), (0, PINK)): [k.circle(p[0], p[1], r + lw, c, None) for p, r in zip(L, w)]
        x, y = L[7]; bite(k, x, y, 10 * K, 1 + t, False); k.done()
    im.paste(o, (0, 0), m); return rig_zoom(im, t, (0, 1.0, .5, .5), (1.4, 1.02, .5, .45), (4.4, 1.12, .5, .44), (5, 1.12, .5, .44))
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
    c, o, m, _ = child(room().copy(), t, pose={"_look": (0, .8)}); k = Ink(o); l = cut(SMALL, min(1, .05 + t / 1.9)); k.line(l, GOLD, 6).done(); c.paste(o, (0, 0), m); a = zoom(c, 640, 540, 1.3 + .4 * ease(t, .2, 2.2)); return camera(a if q <= 0 else Image.blend(a, im, q), 1.02)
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
