"""Where food goes. A drawn child in front of us: its left side is on our right, so the stomach is on the right. The big intestine goes up on our left and down on our right."""
import math
from kit import *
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
def child(im, organs=("gullet", "stomach", "gut")):
    k = Ink(im); k.poly(curve([(596, 206), (590, 250), (520, 268), (478, 310), (462, 420), (452, 540), (446, 760), (834, 760), (828, 540), (818, 420), (802, 310), (760, 268), (690, 250), (684, 206)], 8), COAT)
    k.poly(curve([(540, 330), (530, 460), (528, 600), (560, 690), (640, 706), (720, 690), (752, 600), (750, 460), (740, 330), (690, 288), (640, 280), (590, 288), (540, 330)], 8), (252, 232, 212), w=2)
    HAIR = (50, 44, 48); k.poly(closed([(640, 14), (736, 48), (764, 130), (756, 226), (700, 240), (580, 240), (524, 226), (516, 130), (544, 48)], 8), HAIR); k.box(604, 180, 676, 290, SKIN, 20, None); k.circle(640, 132, 92, SKIN, ry=88, w=2)
    k.poly([(548, 112), (560, 60), (640, 30), (720, 60), (732, 112), (706, 98), (690, 104), (664, 98), (640, 104), (616, 98), (590, 104), (572, 98)], HAIR, None).poly([(528, 110), (560, 100), (566, 196), (548, 224), (526, 220)], HAIR, None).poly([(752, 110), (720, 100), (714, 196), (732, 224), (754, 220)], HAIR, None).box(700, 66, 728, 76, (206, 160, 70), 4, w=1.5)
    for x in (604, 676): k.circle(x, 134, 9, (60, 48, 46), None, ry=12).circle(x + 3, 129, 3.4, (255, 255, 255), None)
    for x in (582, 698): k.circle(x, 160, 13, (240, 180, 156), None, ry=8)
    k.circle(640, 178, 17, DEEP, (120, 60, 56), 2, ry=11)
    if "gut" in organs: k.tube(BIG, (214, 146, 122), 24); k.tube(SMALL, PINK, 17, lw=2)
    if "stomach" in organs: k.poly(closed(STO, 6), PINK)
    if "gullet" in organs: k.tube(GUL, PINK, 15, lw=2)
    return k.done()
def bite(k, x, y, r, a=0., peel=True):
    p = [(x + r * q * math.cos(a + i * math.pi / 4), y + r * q * math.sin(a + i * math.pi / 4)) for i, q in enumerate((1, .84, 1.02, .8, .96, .9, 1.04, .82))]; k.poly(p, FLESH, w=max(1.4, r * .07))
    if peel: k.line([p[0], p[1], p[2]], PEEL, r * .28)
def f_eat(t): return drift(part("food/parts/eat").copy(), t, z=(1.10, 1.20), a=(.5, .35), b=(.5, .35))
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
    im = child(bg()); u = ((max(0, t - .4) / 2.2) % 1) if t < 4.8 else 1; q = u * .94 + .03; x, y = along(GUL, q); k = Ink(im); L = len(GUL)
    k.circle(x, y, 14, PINK, w=2.5, ry=19); bite(k, x, y, 9, 1, False); k.done(); return zoom(im, 640, 262, 1.42)
def f_stomach(t):
    """a wave runs down the wall; the pieces become smaller and turn into mush"""
    im = bg(); z = 2.9; X, Y = 676, 424; base = closed(STO, 10); n = len(base); p = []
    for i, (x, y) in enumerate(base):
        d = math.dist((x, y), (X, Y)); win = math.sin(math.pi * min(1, max(0, (i / n - .14) / .60))); v = 1 - .03 * (.5 + .5 * math.sin(t * 2)) - .13 * win * (.5 + .5 * math.sin(2 * math.pi * (i / n * 3 - t * .55))); p.append((640 + (x - X) * v * z, 380 + (y - Y) * v * z))
    k = Ink(im); k.tube([(640 + (x - X) * z, 380 + (y - Y) * z) for x, y in ((641, 270), (648, 330), (664, 384))], PINK, 40).tube([(640 + (x - X) * z, 380 + (y - Y) * z) for x, y in ((620, 466), (584, 474), (566, 520), (566, 580))], PINK, 40); k.poly(p, PINK, w=5)
    inn = [(640 + (x - 640) * .86 + 4, 380 + (y - 380) * .86) for x, y in p]; k.poly(inn, (246, 204, 188), w=2); q = ease(t, .8, 5.2); c = tuple(round(FLESH[i] * (1 - q) + MUSH[i] * q) for i in range(3)); m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(inn, fill=255); k.done()
    o = im.copy(); k = Ink(o); lev = 330 - 26 * q; k.poly([(300, 760), (1000, 760)] + [(x, lev + 7 * math.sin(x / 46 + t * 2.4)) for x in range(1000, 299, -14)], tuple(round(246 * (1 - q) + MUSH[0] * q) if i == 0 else round((226, 190)[i - 1] * (1 - q) + MUSH[i] * q) for i in range(3)), w=2)
    for i in range(16):
        a = i * 2.4 + t * .8; rr = 20 + 20 * (i % 4); r = (21 - 4 * (i % 3)) * (1 - .86 * q)
        if r > 3.4: bite(k, 712 + rr * 1.15 * math.cos(a), 420 + rr * .95 * math.sin(a), r, a, i % 3 == 0)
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
    c = child(bg()); k = Ink(c); l = cut(SMALL, min(1, .05 + t / 1.9)); k.line(l, GOLD, 6).done(); a = zoom(c, 640, 560, 1.7); return camera(a if q <= 0 else Image.blend(a, im, q), 1.02)
def f_power(t): return drift(stand(world("steppe").copy(), hero("steppe-cheer", 430), 640, 690), t, z=(1.03, 1.08), b=(.5, .56))
SHOTS = {f"food/{k}": v for k, v in dict(eat=f_eat, mouth=f_mouth, gullet=f_gullet, stomach=f_stomach, gut=f_gut, power=f_power).items()}
POSTER = {"food": "eat"}
AI = {"food/eat": "The girl at the table slowly chews with her mouth closed, blinks and smiles a little. She keeps holding the apple, her hands stay still. Leaves move softly behind her."}
