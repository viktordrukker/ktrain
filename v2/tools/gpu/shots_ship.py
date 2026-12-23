"""Why a ship does not sink. Aya drops iron into the tank, bends it into a boat, presses the boat down and feels how the water pushes back. The water that is pushed aside is counted: the level rises by the area under water, the load line goes down by the weight."""
import math
from kit import *
from kit import np, Image, ImageChops, ImageDraw, ImageFilter
import alive, rig, puppets
from rig import key, settle, fall, blink
from puppets import missy, hands, go, cubby, resting
IRON, WATER, X0, X1, RIM, FLOOR, LEVEL = (128, 134, 142), (118, 176, 200), 110, 830, 296, 604, 396
def room(): return part("number/parts/table").copy()
@once
def tabletop(): return part("number/parts/table").crop((0, 483, W, H))
def wave(t, x, a=3.): return a * math.sin(x / 46 + t * 1.5) + a * .5 * math.sin(x / 23 - t * 1.1)
def ring(x, x0, u, a):
    """waves that run away from the place x0 where something touched the water u seconds ago"""
    if u <= 0: return 0
    d = abs(x - x0); f = 260 * u; return a * math.exp(-1.5 * u) * math.sin((d - f) / 17) * math.exp(-((d - f * .6) / (70 + 150 * u)) ** 2)
def drops(im, x, y, u, s=1., seed=1, n=9):
    """drops thrown up by a heavy thing"""
    if not 0 < u < 1.1: return im
    r = np.random.default_rng(seed); k = Ink(im)
    for i in range(n):
        vx, vy = (r.random() - .5) * 300 * s, -(210 + 190 * r.random()) * s; px, py = x + vx * u, y + vy * u + 640 * u * u
        if py < y + 4: v = vy + 1280 * u; q = math.atan2(v, vx); l = 5 + 5 * r.random(); k.poly(closed([(px + math.cos(q) * l, py + math.sin(q) * l), (px - math.sin(q) * l * .5, py + math.cos(q) * l * .5), (px - math.cos(q) * l * 1.3, py - math.sin(q) * l * 1.3), (px + math.sin(q) * l * .5, py - math.cos(q) * l * .5)], 4), (170, 212, 228), (74, 128, 156), 1.6)
    k.done(); return im
def bubbles(k, x, t0, t, y0, top, n=7):
    for i in range(n):
        u = t - t0 - i * .13
        if u > 0: y = y0 - 150 * u; y > top + 6 and k.circle(x + (i % 3 - 1) * 26 + 7 * math.sin(u * 7 + i), y, 3 + i % 3 * 1.6, None, (226, 242, 246), 2)
def tank(im, level, t, top=None, inside=None, glass=True):
    """see-through water over the things that already stand there, then the glass"""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); top = top or (lambda x: 0); ln = [(x, level + wave(t, x, 1.8) + top(x)) for x in range(X0, X1 + 1, 5)]; d.polygon(ln + [(X1, FLOOR), (X0, FLOOR)], fill=(*WATER, 118)); inside and inside(o); im.alpha_composite(o)
    k = Ink(im); k.line(ln, (74, 128, 156), 2.5).line([(X0, RIM), (X0, FLOOR + 6), (X1, FLOOR + 6), (X1, RIM)], (96, 116, 124), 6).line([(X0 + 22, RIM + 26), (X0 + 22, FLOOR - 60)], (255, 255, 255), 5, 130).line([(X0 + 36, RIM + 26), (X0 + 36, RIM + 90)], (255, 255, 255), 4, 110).done(); return im
def scene(t, thing, left=None, right=None, x=1010, **k):
    """the room with Aya behind the table; thing(im) is drawn on the table, before her sleeves"""
    im = room()
    def hold(o): o.paste(tabletop(), (0, 483)); shadow(o, (X0 + X1) / 2, FLOOR + 10, 372, 12, .24); thing(o)
    return missy(im, x, 716, 640, t, left=left, right=right or hands(x, 716, 640, 1), hold=hold, shade=False, **k)
REST = hands(1010, 716, 640, -1)
def zoom(im, t, *k): return camera(im, *key(t, *((a, (z, x, y)) for a, z, x, y in k)))
LUMP = [(-62, -30), (-20, -44), (34, -40), (64, -12), (58, 28), (12, 44), (-40, 38), (-66, 8)]
def hull(w, h, th, e=.55):
    """a boat cut through the middle: outer and inner line"""
    out = [(-w / 2, -h / 2)] + [(-w / 2 + w * i / 24, -h / 2 + h * math.sin(math.pi * i / 24) ** e) for i in range(1, 24)] + [(w / 2, -h / 2)]
    return out + [((w / 2 - th) * (1 - 2 * i / 24), -h / 2 + (h - th) * (math.sin(math.pi * i / 24) ** e if 0 < i < 24 else 0)) for i in range(25)]
BW, BH, TH = 330, 120, 11
def same(n, pts):
    """n points spread evenly over an outline, so that one shape can flow into another"""
    p = pts + [pts[0]]; return [along(p, i / n) for i in range(n)]
def shape(im, pts, x, y, c=IRON): Ink(im).poly([(x + a, y + b) for a, b in pts], c).done()
LX = 716
def s_lump(t):
    """she holds the piece of iron over the water, lets go, it falls like a stone"""
    t0 = 1.35; f = max(0, t - t0); hy = 268 + 7 * math.sin(t * 2.2) * (t < t0); hit = .30; y = hy + 44 if f <= 0 else (hy + 44 + 560 * f * f if f < hit else min(FLOOR - 42, 362 + 150 * (f - hit) + 190 * (f - hit) ** 2)); th = 1.15; bottom = y >= FLOOR - 42; q = t - t0 - hit; lv = LEVEL - 9 * min(1, max(0, (y - LEVEL + 40) / 80)); a = -.20 + .20 * min(1, f / .9) + settle(t, t0 + 1.08, .05, 2.4, 4)
    def thing(o): c, s_ = math.cos(a), math.sin(a); shape(o, [(u * c - v * s_, u * s_ + v * c) for u, v in LUMP], LX, y)
    back = key(t, (t0, 0), (t0 + .12, 0), (t0 + .5, 1)); up = key(t, (t0, 0), (t0 + .16, 1), (t0 + .45, 0)); hand = go((LX + 16, hy + 4 - 18 * up), (868, 436), back); look = (-1, key(t, (0, .1), (t0, .2), (t0 + .7, .9))); o_ = key(t, (t0 + .15, 0), (t0 + .4, 1), (t0 + 1.7, 1), (t0 + 2.0, 0))
    im = scene(t, thing, left=hand, pose={"_look": look, "_turn": -1, "_oh": o_, "head": -.05 - .05 * key(t, (t0, 0), (t0 + .5, 1)) + .03 * settle(t, t0 + hit, 1, 1.5, 3)}, lean=-.03 - .035 * key(t, (t0 + .3, 0), (t0 + .8, 1)))
    tank(im, lv, t, lambda x: ring(x, LX, q, 24) - 20 * math.exp(-((x - LX) / 46) ** 2) * math.exp(-5 * max(0, q)) * math.sin(9 * max(0, q)), lambda o: None); k = Ink(im); bubbles(k, LX, t0 + hit + .1, t, FLOOR - 70, lv); k.done(); drops(im, LX, lv, q, 1.0, 3, 12)
    if t > t0 + 1.0: alive.puff(im, LX, FLOOR - 4, t - t0 - 1.0, .5, (190, 214, 222), a=.6)
    return zoom(im, t, (0, 1.04, .5, .5), (1.3, 1.04, .5, .5), (3.0, 1.12, .55, .53), (5.2, 1.13, .55, .53))
def s_bowl(t):
    """the same iron: three presses and it is a boat"""
    P = (1.0, 2.0, 3.0); im = part("number/parts/table").copy(); w = sum(ease(t, p, p + .45) for p in P) / 3; press = max(max(0, 1 - abs(t - p - .28) / .34) for p in P); n = 96; A = same(n, LUMP); B = same(n, hull(BW, BH, TH)); m = [(a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w) for a, b in zip(order(A), B)]; low = max(v for _, v in m); sq = 1 - .05 * press; half = max(u for u, _ in m); top = min(v for _, v in m); base = 590; wob = sum(settle(t, p + .45, .02, 3, 5) for p in P); fin = key(t, (3.9, 0), (4.3, 1))
    def thing(o): o.paste(tabletop(), (0, 483)); shadow(o, 640, base + 2, 80 + 40 * w, 9, .28); c, s_ = math.cos(wob), math.sin(wob); shape(o, [(u * c - (v - low) * s_, (u * s_ + (v - low) * c) * sq) for u, v in m], 640, base)
    hy = base + (top - low) * sq + 6; px = half * (.42 + .52 * w); jump = 26 * (1 - press) * (1 - fin); L, R_ = (640 - px, hy - 22 - jump), (640 + px, hy - 22 - jump); wv = lambda s: (640 + s * 225, 440 - 16 * math.sin((t - 4) * 5))
    im = missy(im, 640, 806 + 7 * press, 770, t, left=go(L, wv(-1), fin), right=go(R_, wv(1), fin), hold=thing, shade=False, pose={"_look": (0, 1 - .9 * fin), "_lid": max(blink(t, .4, 4.9), .35 * press), "_joy": 4.2 < t < 5.0, "_open": .7 * fin, "head": .025 * math.sin(t * 1.5) , "body": (0, 0, 5 * press, 1 + .01 * press, 1 - .015 * press)})
    return zoom(im, t, (0, 1.06, .5, .5), (3.6, 1.12, .5, .46), (5.5, 1.13, .5, .46))
def order(A):
    """the lump is walked the same way round as the boat: left end, along the bottom to the right, back over the top"""
    l = min(range(len(A)), key=lambda i: A[i][0]); p = A[l:] + A[:l]; return p if p[len(p) // 4][1] > p[-len(p) // 4][1] else [p[0]] + p[:0:-1]
def cushion(im, poly, t, press, lv, seed=1, c=(222, 244, 250)):
    """the water under the bottom: it is pressed together (lighter soft layers that follow the bottom and spring), bubbles run out from below. poly: the bottom from the left to the right"""
    m = Image.new("L", im.size); d = ImageDraw.Draw(m); n = len(poly)
    for j in (3, 2, 1):
        gap = (15 + 19 * j) * (1.12 - .42 * press) + 3 * math.sin(t * 2.4 - j * 1.1); thick = 7 + 5 * press; up = []; low = []
        for i, (x, y) in enumerate(poly): v = 2 * i / (n - 1) - 1; k = (1 - v * v) ** .8; up.append((x + v * gap * .9, y + gap * (.25 + .75 * k))); low.append((x + v * (gap * .9 + 2), y + gap * (.25 + .75 * k) + thick * k))
        d.polygon(up + low[::-1], fill=round((150 - 38 * j) * (.45 + .55 * press)))
    top = np.clip((np.arange(im.height) - lv - 4) / 10, 0, 1)[:, None]; m = Image.fromarray((np.asarray(m.filter(ImageFilter.GaussianBlur(3)), "float32") * top).astype("uint8")); im.paste(c, (0, 0), m); k = Ink(im, .85); r = np.random.default_rng(seed)
    for i in range(15):
        q = r.random(); u = (t * (.45 + .3 * r.random()) + r.random()) % 1; x, y = poly[int((.08 + .84 * q) * (n - 1))]; side = 1 if q > .5 else -1; px, py = x + side * 80 * u + 4 * math.sin(t * 5 + i), y + 26 + 20 * r.random() - (y + 40 - lv) * u ** 1.5; z = (2 + 3.2 * r.random()) * (.6 + .4 * press) * min(1, 6 * u)
        if poly[0][0] < px < poly[-1][0]: py = max(py, float(np.interp(px, *zip(*poly))) + 9 + z)                  # it slides along the bottom, never through it
        if py > lv + 6: k.circle(px, py, z, (236, 249, 252), (126, 172, 194), 1.2)
    k.done(); return im
def under(p):
    """the outer bottom of the hull from the left to the right"""
    x0, x1 = min(q[0] for q in p), max(q[0] for q in p); o = []
    for i in range(33):
        x = x0 + 6 + (x1 - x0 - 12) * i / 32; ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(p, p[1:] + p[:1]) if a[0] != b[0] and min(a[0], b[0]) <= x <= max(a[0], b[0])]; o.append((x, max(ys)))
    return o
SINK = 74                                                                                                  # how deep the empty boat sits
def boat(im, x, wl, deep, w=BW, h=BH, th=TH): shape(im, hull(w, h, th), x, wl + deep - h / 2); return im
def bx_at(t): return 632
def deep_at(t):
    """how deep the boat sits: put down softly, pressed by the hand, thrown back by the water"""
    if t < .5: return -64
    a = key(t, (.5, -64), (1.15, SINK * .7)); f = key(t, (1.15, 0), (1.6, 1)) * SINK * .3 + 7 * settle(t, 1.4, 1, 1.3, 1.6); p = 34 * key(t, (2.9, 0), (3.6, 1), (4.05, 1), (4.13, 0)); return a + f + p - (46 * math.exp(-1.9 * (t - 4.1)) * math.sin(2 * math.pi * 1.25 * (t - 4.1)) if t > 4.1 else 0)
def s_push(t):
    """the boat stays on the water; she presses it down and the water pushes it up again"""
    d = deep_at(t); x = bx_at(t); lv = LEVEL + 20 - 26 * max(0, min(1.5, d / SINK)); a = .05 * settle(t, 1.2, 1, 1.1, 1.3) + .06 * settle(t, 4.1, 1, 1.4, 1.4); top = lv + d - BH
    # hand: carries, leaves, comes back, presses, jumps away
    hold_ = (x + 158, top - 12); away = (868, 436); on = (x + 158, top - 12); k1 = key(t, (1.25, 0), (1.7, 1)); k2 = key(t, (2.35, 0), (2.85, 1)); k3 = key(t, (4.06, 0), (4.4, 1)); hand = go(go(go(hold_, away, k1), on, k2), (862, 250), k3); joy = key(t, (4.25, 0), (4.45, 1))
    def thing(o): c, s_ = math.cos(a), math.sin(a); shape(o, [(u * c - v * s_, u * s_ + v * c) for u, v in hull(BW, BH, TH)], x, lv + d - BH / 2)
    im = scene(t, thing, left=hand, x=1000 - 60 * k2 * (1 - k3), pose={"_look": (-1, .8), "_turn": -1, "_joy": joy > .5, "_open": .8 * joy, "_lid": max(blink(t, 1.9), .12 * key(t, (3.0, 0), (3.4, 1), (4.0, 1), (4.1, 0))), "head": -.06}, lean=-.05 - .05 * k2 * (1 - k3)); base = im.copy()
    tank(im, lv, t, lambda u: ring(u, x - 170, t - .95, 7) + ring(u, x + 170, t - .95, 7) + ring(u, x - 170, t - 4.12, 13) + ring(u, x + 170, t - 4.12, 13)); c, s_ = math.cos(a), math.sin(a); m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(x + u * c - v * s_, lv + d - BH / 2 + u * s_ + v * c) for u, v in hull(BW, BH, TH)[25:]], fill=255); im.paste(base, (0, 0), m.filter(ImageFilter.GaussianBlur(.7)))
    pw = key(t, (1.5, 0), (2.0, .55), (2.9, .55), (3.6, 1), (4.1, 1), (4.5, .55)); pw > .02 and d > 10 and cushion(im, under([(x + u * c - v * s_, lv + d - BH / 2 + u * s_ + v * c) for u, v in hull(BW, BH, TH)]), t, pw, lv, c=(84, 146, 178))
    drops(im, x - 160, lv, t - 4.12, .6, 5, 6); drops(im, x + 160, lv, t - 4.12, .6, 6, 6); return zoom(im, t, (0, 1.04, .5, .5), (2.2, 1.04, .5, .5), (3.4, 1.13, .54, .53), (4.1, 1.13, .54, .53), (6, 1.08, .53, .52))
def sky(): return part("ship/parts/sky").copy()
@once
def ship(): return fit(sprite("ship/parts/ship"), 236)
def swell(t, x, a=3.5): return a * (math.sin(x / 74 - t * 1.25) + .45 * math.sin(x / 31 - t * 1.9))
def gulls(im, t, n=2):
    k = Ink(im)
    for i in range(n): alive.bird(k, 560 + i * 130 + t * (40 - 8 * i), 150 + 46 * i + 14 * math.sin(t * .9 + i), 1.7 - .3 * i, t * .8 + i, (246, 244, 236))
    k.done(); return im
def smoke(im, x, y, t, s=1.):
    """soft smoke that the wind takes away to the right"""
    o = Image.new("RGBA", im.size, (232, 228, 220, 0)); m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for i in range(8):
        u = (t * .34 + i / 8) % 1; r = (7 + 26 * u) * s; px, py = x + (150 * u ** 1.4 * (.7 + .5 * alive.gust(t, x))) * s, y - 74 * u ** .8 * s + 5 * math.sin(i * 2 + t); d.ellipse((px - r, py - r * .8, px + r, py + r * .8), fill=round(150 * (1 - u) * min(1, u * 8)))
    o.putalpha(m.filter(ImageFilter.GaussianBlur(5 * s))); im.alpha_composite(o); return im
def s_sail(t):
    """the heavy ship passes, Aya watches it from the shore"""
    im = gulls(sky(), t); x = 400 + 24 * t; y = 452; roll = .013 * math.sin(t * 1.15); dy = 4 * math.sin(t * 1.15 + 1); s = ship(); deep = 56 + dy; smoke(im, x - s.width / 2 + 128, y + deep - s.height + 2, t)
    put(im, s, x, y + deep - s.height / 2, turn=roll); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); top = [(q, y + swell(t, q)) for q in range(0, W + 8, 8)]; d.polygon(top + [(W, H), (0, H)], fill=(96, 160, 190, 214)); im.alpha_composite(o); k = Ink(im); k.line(top, (74, 128, 156), 2.5)
    bow = x + s.width / 2 - 26
    for i in range(5): u = (t * .8 + i / 5) % 1; k.line(curve([(bow - 60 * u + 14 * (1 - u), y + 4 + 9 * u), (bow - 60 * u - 16, y + 9 + 10 * u), (bow - 60 * u - 44, y + 7 + 13 * u)]), (238, 246, 248), 3.4 * (1 - u) + .6)
    for i, (gx, gy) in enumerate(((120, 540), (420, 600), (700, 560), (250, 660), (610, 680), (860, 640))): q = 10 * math.sin(t * .9 + i); k.line(curve([(gx - 46 + q, gy + 3), (gx - 14 + q, gy - 4 + swell(t, gx, 2)), (gx + 18 + q, gy + 3), (gx + 48 + q, gy - 2)]), (168, 208, 224), 3)
    k.done(); up = key(t, (1.2, 0), (1.45, -.10), (2.0, 1), (3.9, 1), (4.5, 0)); a = hands(1080, 678, 520, -1); hand = go(a, (928, 276 + 5 * math.sin(t * 2.2)), up); k = Ink(im)
    for px in (900, 1180): k.box(px, 660, px + 34, 760, (140, 104, 72), 3)
    k.poly([(842, 662), (1290, 662), (1290, 700), (800, 700)], (190, 146, 100)).box(798, 700, 1300, 716, (158, 116, 78), 2); [k.line([(q + 14, 664), (q - 12, 698)], (120, 88, 62), 2.2) for q in range(900, 1290, 74)]; k.done()
    missy(im, 1080, 682, 520, t, left=hand, pose={"_turn": -1, "_look": (-1, -.1), "_open": .5 * key(t, (1.8, 0), (2.1, 1), (3.3, 1), (3.6, 0)), "head": -.05 - .03 * up}, lean=-.02 * up)
    return zoom(im, t, (0, 1.03, .5, .5), (5.2, 1.08, .52, .5))
def cut_ship(im, t, y, deep, n, crew=None, roll=0.):
    """the hull cut open: air inside, boxes on a flat floor; n = how far every box has come down"""
    w, h, th = 700, 230, 13; x = 640; bot = y + deep; top = [(q, y + swell(t, q, 3)) for q in range(0, W + 8, 8)]; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(o).polygon(top + [(W, H), (0, H)], fill=(104, 166, 194, 255)); im.paste(ImageChops.multiply(o.convert("RGB"), Image.merge("RGB", [grain()] * 3)), (0, 0), o.getchannel("A")); Ink(im).line(top, (74, 128, 156), 2.5).done()
    c, s = math.cos(roll), math.sin(roll); q = lambda px, py: (x + (px - x) * c - (py - y) * s, y + (px - x) * s + (py - y) * c); rect = lambda k, a, b, e, f, col, wd=3.: k.poly([q(a, b), q(e, b), q(e, f), q(a, f)], col, w=wd); hl = hull(w, h, th, .3)
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([q(x + a, bot - h / 2 + b) for a, b in hl[25:]], fill=255); im.paste(paper((250, 240, 212)), (0, 0), m); deck = bot - h; k = Ink(im); fl = bot - 40
    rect(k, x - 316, deck - 96, x - 196, deck + 4, (240, 236, 224)); rect(k, x - 306, deck - 146, x - 266, deck - 96, (190, 84, 62)); [rect(k, x - 304 + i * 36, deck - 74, x - 280 + i * 36, deck - 48, (120, 160, 182), 2) for i in range(3)]; rect(k, x - 184, fl, x + 184, fl + 9, (176, 130, 88), 2.4)
    for i, (f, dy) in enumerate(n):
        if f <= 0: continue
        bx, row = [(-120, 0), (0, 0), (120, 0), (-60, 1), (60, 1)][i]; by = fl - row * 66 - dy; X = x + bx; col = [(196, 148, 96), (180, 128, 84), (206, 162, 104)][i % 3]
        if f < 1.99: a = min(1, 2 - f) if f > 1 else 1; r = Ink(im, a); lift = 0 if f <= 1 else (f - 1) * 260; r.line([(X, -20), (X, by - 104 - lift)], (92, 84, 82), 4).line([(X - 50, by - 64 - lift), (X, by - 104 - lift), (X + 50, by - 64 - lift)], (92, 84, 82), 3.4); r.done()
        rect(k, X - 56, by - 64, X + 56, by, col); k.line([q(X - 54, by - 62), q(X + 54, by - 2)], INK, 2).line([q(X + 54, by - 62), q(X - 54, by - 2)], INK, 2)
    k.done(); crew and crew(im, x, fl, deck, q); k = Ink(im); k.poly([q(x + a, bot - h / 2 + b) for a, b in hl], (168, 82, 62)).done(); return im
def floats(im, t, y, deep, roll, press):
    """the water makes room for the hull and holds it from below"""
    c, s = math.cos(roll), math.sin(roll); v0 = deep - 115; return cushion(im, under([(640 + u * c - (v + v0) * s, y + u * s + (v + v0) * c) for u, v in hull(700, 230, 13, .3)]), t, press, y + 4, 5)
def s_inside(t):
    """the ship opens like a doll house: so much room; the cub walks through it and spreads the arms"""
    roll = .010 * math.sin(t * 1.15); go_ = lambda s: key(s, (.3, -120), (2.5, 24), (9, 24)); cx = go_(t); v = (go_(t + .05) - go_(t - .05)) / .1; wide = key(t, (2.6, 0), (2.8, -.12), (3.2, 1), (4.7, 1), (5.2, .4))
    def crew(im, x, fl, deck, q):
        px, py = q(x + cx, fl); k = Ink(im, ease(t, .8, 1.8)); c = (128, 160, 164)
        for i, (ax, ay) in enumerate(((-210, -120), (-90, -170), (150, -160), (250, -110), (-10, -190), (-160, -60), (200, -50))): u = 16 * math.sin(t * .8 + i); w = 5 * math.sin(t * 1.3 + i); X, Y = x + ax + u, fl + ay + 14; [k.line([(X, Y + w), (X + 9 * math.cos(a + u * .1), Y + w + 9 * math.sin(a + u * .1))], (176, 168, 146), 1.3).circle(X + 9 * math.cos(a + u * .1), Y + w + 9 * math.sin(a + u * .1), 2, (255, 255, 250), (176, 168, 146), .8) for a in np.arange(0, 6.2, .9)]; k.circle(X, Y + w, 2.6, (196, 172, 124), None)      # dandelion fluff floats in the air of the hull
        k.done(); h = 156; hop = 9 * abs(math.sin((t - 3) * 5)) * key(t, (3.1, 0), (3.3, 1), (4.3, 1), (4.6, 0)); a, b = resting(px, py - hop, h, -1), resting(px, py - hop, h, 1)
        cubby(im, px, py - hop, h, t, left=go(a, (px - 74, py - 98 - hop), wide), right=go(b, (px + 74, py - 98 - hop), wide), step=cx / 17, stride=min(1, abs(v) / 50), pose={"_joy": 3.2 < t < 4.5, "_open": .8 * max(0, wide), "_look": (.8 * min(1, abs(v) / 40), -.3 - .4 * (t > 2.4))})
    im = cut_ship(sky(), t, 400, 96 + 3 * math.sin(t * 1.15 + 1), [], crew, roll); a = .35 + .65 * ease(t, 3.0, 3.8); floats(im, t, 400, 96 + 3 * math.sin(t * 1.15 + 1), roll, a * (.8 + .2 * math.sin(t * 2.3)))
    return zoom(im, t, (0, 1.04, .5, .5), (2.4, 1.16, .5, .55), (3.4, 1.16, .5, .55), (4.6, 1.05, .5, .56), (6, 1.05, .5, .56))
LAND = [1.15, 2.0, 2.85, 3.7, 4.55]
def s_cargo(t):
    """every box comes down on a rope, stands on the floor, and the ship goes a little deeper and sways"""
    n = []
    for i, l in enumerate(LAND): u = (t - l + 1.05) / 1.05; n.append((0 if u <= 0 else (1 if t < l + .12 else 1 + min(1, (t - l - .12) / .5)), 470 * (1 - ease(u, 0, 1)) if u < 1 else 0))
    sink = lambda s: 14 * sum(ease(s, l, l + .18) for l in LAND); deep = 96 + alive.follow(sink, t, 6.5, .30) + 2 * math.sin(t * 1.15); roll = .006 * math.sin(t * 1.15) + sum(settle(t, l, -.012 * (-1, 0, 1, -.5, .5)[i], .75, 1.3) for i, l in enumerate(LAND))
    def crew(im, x, fl, deck, q):
        px, py = q(x - 224, deck - 96); h = 128; w = math.sin(t * 5) * .5 + .5; done = key(t, (4.7, 0), (5.0, 1)); nx = min((l for l in LAND if l > t - .1), default=99); yb = 1 - min(1, max(0, nx - t)); cubby(im, px, py, h, t, shade=False, right=go((px + 48, py - 54 - 20 * w), (px + 50, py - 92 - 8 * w), done), left=go(resting(px, py, h, -1), (px - 50, py - 92 - 8 * w), done), pose={"_joy": t > 4.8 and t < 5.8, "_open": .8 * done, "_turn": 1 - done, "_look": (1, -.9 + 1.8 * yb)})
    im = cut_ship(sky(), t, 400, deep, n, crew, roll); k = Ink(im)
    for l in LAND:                                                                                               # rings on the water after each box
        u = t - l
        if 0 < u < 1.4:
            for d in (-1, 1): x = 640 + d * (352 + 130 * u); k.line(curve([(x - 26, 409 + swell(t, x, 3)), (x, 404 + swell(t, x, 3)), (x + 26, 409 + swell(t, x, 3))]), (232, 242, 246), 4 * (1 - u / 1.4) + .5)
    k.done(); return zoom(im, t, (0, 1.03, .5, .5), (6, 1.07, .5, .5))
def s_away(t):
    """at home: the spoon goes down, the cup stays on top"""
    t1, t2 = 1.0, 2.75; lv = LEVEL; f = max(0, t - t1); y = 330 if f <= 0 else min(FLOOR - 18, 330 + 250 * f + 120 * f * f); a = -.55 + .45 * min(1, f / .9) + settle(t, t1 + .95, .05, 2, 4); cx = 660; k1 = key(t, (1.7, 0), (2.7, 1)); start = (1000, 372); bob = 11 * settle(t, t2 + .02, 1, 1.15, 1.2) + 2.5 * math.sin(t * 1.5) * min(1, max(0, t - t2)); cp = go(start, (cx, lv), k1); cy = cp[1] - 70 * math.sin(math.pi * k1) + (bob if t > t2 else 0); tl = .10 * settle(t, t2, 1, 1.1, 1.3)
    c, s = math.cos(a), math.sin(a); sx = 560; P = lambda u, v: (sx + u * c - v * s, y + u * s + v * c)
    def spoon(o): k = Ink(o); k.line([P(-66, 0), P(76, 0)], INK, 13).line([P(-66, 0), P(76, 0)], (176, 182, 188), 8); k.poly(closed([P(-116, 0), P(-94, -17), P(-66, -11), P(-56, 0), P(-66, 11), P(-94, 17)], 6), (176, 182, 188)); k.done()
    def mug(o): c, s = math.cos(tl), math.sin(tl); q = lambda u, v: (cp[0] + .85 * (u * c - v * s), cy + .85 * (u * s + v * c)); k = Ink(o); k.line(curve([q(58, -40), q(94, -34), q(86, 4), q(50, 8)]), INK, 12).line(curve([q(58, -40), q(94, -34), q(86, 4), q(50, 8)]), (224, 212, 188), 7).poly([q(-62, -58), q(62, -58), q(44, 40), q(-44, 40)], (236, 226, 204)).line([q(-57, -34), q(57, -34)], (198, 92, 70), 6); k.done()
    free = key(t, (t1, 0), (t1 + .5, 1)); L = go(P(76, 0), (716, 262), free); out = key(t, (t2 + .05, 0), (t2 + .5, 1)); R_ = go((cp[0] + 78, cy - 15), (1056, 262), out); joy = key(t, (3.1, 0), (3.3, 1))
    im = scene(t, lambda o: (spoon(o), mug(o)), left=L, right=R_, x=880, pose={"_look": (-.8 + .5 * k1, .9), "_turn": -1 + .4 * k1, "_joy": 3.2 < t < 4.2, "_open": .8 * joy, "head": -.05 + .06 * joy}, lean=-.02 - .05 * k1 * (1 - out))
    tank(im, lv, t, lambda x: ring(x, sx, t - t1 - .25, 13) + ring(x, cx - 60, t - t2, 8) + ring(x, cx + 60, t - t2, 8)); drops(im, sx, lv, t - t1 - .24, .6, 7, 7); k = Ink(im); bubbles(k, sx - 60, t1 + .4, t, FLOOR - 60, lv, 5); k.done(); return zoom(im, t, (0, 1.05, .5, .5), (5.5, 1.10, .5, .52))
SHOTS = {f"ship/{k}": v for k, v in dict(sail=s_sail, lump=s_lump, bowl=s_bowl, push=s_push, inside=s_inside, cargo=s_cargo, away=s_away).items()}
POSTER = {"ship": "sail"}
AI = {}
