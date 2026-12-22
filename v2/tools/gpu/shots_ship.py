"""Why a ship does not sink. The water that is pushed aside is counted: the level in the tank rises by the area under water, the load line goes down by the weight."""
import math
from kit import *
IRON, WATER, X0, X1, FLOOR, LEVEL = (128, 134, 142), (118, 176, 200), 250, 1030, 610, 330
def room(): return paper((244, 236, 214)).copy()
def wave(t, x, a=3.): return a * math.sin(x / 46 + t * 1.5) + a * .5 * math.sin(x / 23 - t * 1.1)
def tank(im, t, level, draw=None, front=True, a=2.):
    """a glass tank: things first, then see-through water, then the glass"""
    k = Ink(im); k.box(X0 - 60, FLOOR + 14, X1 + 60, FLOOR + 44, (176, 130, 88), 6).done()
    if draw: draw(im)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); top = [(x, level + wave(t, x, a)) for x in range(X0, X1 + 1, 6)]; d.polygon(top + [(X1, FLOOR), (X0, FLOOR)], fill=(*WATER, 120)); im.alpha_composite(o)
    k = Ink(im); k.line(top, (74, 128, 156), 2.5).line([(X0, 210), (X0, FLOOR + 8), (X1, FLOOR + 8), (X1, 210)], (96, 116, 124), 6).done(); return im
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
def s_lump(t):
    f = max(0, t - .9); y0 = 150; y = min(FLOOR - 40, y0 + 190 * f * f if f < .95 else 321 + 170 * (f - .95)); lv = LEVEL - 9 * min(1, max(0, (y - LEVEL + 40) / 80)); a = 2 + 7 * max(0, 1 - abs(f - 1.3) / 1.4) * (f > .9)
    return camera(tank(room(), t, lv, lambda im: shape(im, LUMP, 640, y), a=a), 1.03)
def s_bowl(t):
    im = room(); k = Ink(im); k.box(300, 560, 980, 600, (176, 130, 88), 6).done(); u = ease(t, 1.0, 3.8); n = 96; A = same(n, LUMP); B = same(n, hull(BW, BH, TH)); m = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for a, b in zip(order(A), B)]; low = max(y for _, y in m); shadow(im, 640, 562, 80 + 60 * u); shape(im, m, 640, 558 - low); return camera(im, 1.04)
def order(A):
    """the lump is walked the same way round as the boat: left end, along the bottom to the right, back over the top"""
    l = min(range(len(A)), key=lambda i: A[i][0]); p = A[l:] + A[:l]; return p if p[len(p) // 4][1] > p[-len(p) // 4][1] else [p[0]] + p[:0:-1]
SINK = 74                                                                                                  # how deep the empty boat sits
def boat(im, x, wl, deep, w=BW, h=BH, th=TH): shape(im, hull(w, h, th), x, wl + deep - h / 2); return im
def dry(im, x, wl, deep, w, h, th, t):
    """no water inside the boat"""
    inner = hull(w, h, th)[25:]; m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(x + a, wl + deep - h / 2 + b) for a, b in inner], fill=255); im.paste(room(), (0, 0), m); return im
def s_push(t):
    d = SINK * ease(t, .5, 2.3); lv = LEVEL + 20 - 26 * d / SINK; bob = 2 * math.sin(t * 1.5) * (t > 2.3); im = room(); tank(im, t, lv, None); dry(im, 640, lv + bob, d, BW, BH, TH, t); boat(im, 640, lv + bob, d)
    k = Ink(im, ease(t, 2.7, 3.5)); s = 4 * math.sin(t * 2)
    for x in (540, 640, 740): k.arrow([(x, lv + d + 104), (x, lv + d + (32 if x == 640 else 22) + s)], (59, 107, 136), 8, 18)
    k.done(); return camera(im, 1.03)
def sky(): return part("ship/parts/sky").copy()
def sea(im, t, y, ship, x, deep):
    """the ship stands in the water up to its line"""
    put(im, ship, x, y + deep - ship.height / 2); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); top = [(q, y + wave(t, q, 3.5)) for q in range(0, W + 8, 8)]; d.polygon(top + [(W, H), (0, H)], fill=(96, 160, 190, 214)); im.alpha_composite(o); Ink(im).line(top, (74, 128, 156), 2.5).done(); return im
@once
def ship(): return fit(sprite("ship/parts/ship"), 330)
def s_sail(t): return drift(sea(sky(), t, 470, ship(), 560 + 16 * t, 78 + 2 * math.sin(t * 1.3)), t, z=(1.03, 1.06))
def cut_ship(im, t, y, deep, n):
    """the hull cut open: air inside, boxes on the floor"""
    w, h, th = 700, 230, 13; x = 640; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); top = [(q, y + wave(t, q, 3)) for q in range(0, W + 8, 8)]; d.polygon(top + [(W, H), (0, H)], fill=(104, 166, 194, 255)); im.paste(ImageChops.multiply(o.convert("RGB"), Image.merge("RGB", [grain()] * 3)), (0, 0), o.getchannel("A")); Ink(im).line(top, (74, 128, 156), 2.5).done()
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(x + a, y + deep - h / 2 + b) for a, b in hull(w, h, th, .3)[25:]], fill=255); im.paste(paper((250, 240, 212)), (0, 0), m); top = y + deep - h; k = Ink(im); fl = y + deep - th
    k.box(x - 316, top - 96, x - 196, top + 4, (240, 236, 224), 6).box(x - 290, top - 150, x - 246, top - 96, (190, 84, 62), 4)
    for i in range(3): k.box(x - 304 + i * 36, top - 74, x - 280 + i * 36, top - 48, (120, 160, 182), 3, w=2)
    for i, f in enumerate(n):                                                                                # every box comes from above
        if f <= 0: continue
        bx, row = [(-120, 0), (0, 0), (120, 0), (-60, 1), (60, 1)][i]; by = fl - 6 - row * 66 - (1 - f) * 420; k.box(x + bx - 56, by - 64, x + bx + 56, by, [(196, 148, 96), (180, 128, 84), (206, 162, 104)][i % 3], 4).line([(x + bx - 54, by - 62), (x + bx + 54, by - 2)], INK, 2).line([(x + bx + 54, by - 62), (x + bx - 54, by - 2)], INK, 2)
    k.poly([(x + a, y + deep - h / 2 + b) for a, b in hull(w, h, th, .3)], (168, 82, 62)).done(); return im
def s_inside(t):
    im = cut_ship(sky(), t, 400, 96 + 2 * math.sin(t * 1.3), []); k = Ink(im, ease(t, 1.4, 2.4)); c = (128, 150, 150)
    for i, (x, y) in enumerate(((520, 356), (660, 384), (800, 350), (600, 424), (740, 440))): q = 5 * math.sin(t * 1.2 + i); k.line(curve([(x - 32, y + q), (x - 12, y - 8 + q), (x + 10, y + 6 + q), (x + 32, y - 4 + q)]), c, 4)
    k.done(); return drift(im, t, z=(1.03, 1.07))
def s_cargo(t): n = [ease(t, .4 + i * .75, 1.1 + i * .75) for i in range(5)]; return camera(cut_ship(sky(), t, 400, 96 + 14 * sum(ease(t, 1.0 + i * .75, 1.7 + i * .75) for i in range(5)) + 2 * math.sin(t * 1.3), n), 1.03)
def cup(im, x, wl):
    k = Ink(im); k.poly([(x - 62, wl - 58), (x + 62, wl - 58), (x + 44, wl + 40), (x - 44, wl + 40)], (236, 226, 204)).line(curve([(x + 58, wl - 40), (x + 92, wl - 34), (x + 84, wl + 4), (x + 50, wl + 8)]), INK, 5); k.done()
def s_away(t):
    def things(im):
        cup(im, 800, LEVEL + 2 * math.sin(t * 1.5)); y = min(FLOOR - 16, 240 + 150 * max(0, t - .5)); a = .10 if y >= FLOOR - 16 else .5; k = Ink(im); c, s = math.cos(a), math.sin(a); k.line([(470 - 70 * c, y - 70 * s), (470 + 60 * c, y + 60 * s)], INK, 13).line([(470 - 70 * c, y - 70 * s), (470 + 60 * c, y + 60 * s)], (176, 182, 188), 8); k.circle(470 + 84 * c, y + 84 * s, 34, (176, 182, 188), ry=17).done()
    return camera(tank(room(), t, LEVEL, things), 1.03)
SHOTS = {f"ship/{k}": v for k, v in dict(sail=s_sail, lump=s_lump, bowl=s_bowl, push=s_push, inside=s_inside, cargo=s_cargo, away=s_away).items()}
POSTER = {"ship": "sail"}
AI = {}
