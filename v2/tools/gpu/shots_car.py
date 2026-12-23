"""How a car moves. A car with the engine in front and the drive on the back wheels; it goes to the right, so the wheels turn clockwise."""
import math
from kit import *
BLUE, PANE, STEEL, BRASS, COPPER, RED, FUEL = (150, 190, 208), (222, 236, 238), (170, 180, 186), (214, 172, 88), (198, 128, 86), (190, 70, 52), (232, 168, 52)
R, WX, CR = 78, 270, 172                    # wheel radius, wheels at -WX and WX, height of the crankshaft; the ground is height 0
def T(x, y, s): return lambda a, b: (x + a * s, y - b * s)
def wheel(k, P, s, x, turn, a=1.):
    c = P(x, R); k.circle(*c, R * s, (72, 70, 74)).circle(*c, R * .64 * s, (226, 220, 206), w=2)
    for i in range(5): q = turn + i * 2 * math.pi / 5; k.line([c, (c[0] + R * .6 * s * math.cos(q), c[1] + R * .6 * s * math.sin(q))], (120, 116, 116), 7 * s)
    k.circle(*c, R * .17 * s, (150, 146, 146), w=2)
OUT = [(-452, 92), (-462, 190), (-440, 268), (-330, 292), (-262, 300), (-196, 392), (-120, 424), (20, 424), (96, 392), (160, 304), (300, 288), (410, 262), (448, 200), (452, 92)]
def body(k, P, s, glass=True):
    k.poly([P(*p) for p in curve(OUT, 8)], BLUE, w=3.2)
    if glass:
        k.poly([P(*p) for p in ((-232, 304), (-176, 386), (-112, 402), (-58, 402), (-58, 304))], PANE).poly([P(*p) for p in ((-36, 304), (-36, 402), (16, 402), (78, 376), (128, 304))], PANE)
        k.line([P(-47, 296), P(-47, 120)], w=2).line([P(-240, 296), P(-196, 140)], w=2).line([P(134, 296), P(134, 120)], w=2).line([P(-30, 262), P(2, 262)], w=5).line([P(-226, 262), P(-196, 262)], w=5)
        k.circle(*P(430, 226), 19 * s, (252, 236, 170)).box(*P(424, 134), *P(476, 108), STEEL, 6).box(*P(-476, 134), *P(-424, 108), STEEL, 6)
        for x in (-WX, WX): k.circle(*P(x, R + 4), (R + 13) * s, (96, 104, 112), w=2)
FIRE = (0, 3, 1, 2)                         # the cylinders burn in the order 1-3-4-2, half a turn apart
def engine(k, P, s, x0, th, step=36, w=28, throw=13, rod=46):
    """seen from the side, so the cranks only go up and down"""
    top = CR + throw + rod + 30; ph = (0, math.pi, math.pi, 0); k.box(*P(x0 - step * .65, top + 8), *P(x0 + step * 3.65, CR - throw - 12), (206, 204, 194), 8 * s)
    ax = [P(x0 - step * .9, CR)]
    for i in range(4):
        x = x0 + i * step; c = throw * math.cos(th + ph[i]); py = CR + c + rod; k.box(*P(x - w / 2, top), *P(x + w / 2, CR + throw + 4), (246, 240, 224), 2)
        q = (th - FIRE[i] * math.pi) % (4 * math.pi)
        if th > .02 and q < math.pi: v = min(1, q / .4) * (1 - q / math.pi); col = (round(250 * v + 246 * (1 - v)), round(160 * v + 240 * (1 - v)), round(60 * v + 224 * (1 - v))); k.box(*P(x - w / 2, top), *P(x + w / 2, py + 8), col, 2)
        k.box(*P(x - w / 2 + 1, py + 10), *P(x + w / 2 - 1, py - 8), STEEL, 2 * s); ax += [P(x - 10, CR), P(x - 10, CR + c), P(x + 10, CR + c), P(x + 10, CR)]
    ax.append(P(x0 + step * 3.8, CR)); k.line(ax, INK, 9 * s).line(ax, (150, 120, 92), 5.5 * s)
    for i in range(4): x = x0 + i * step; c = throw * math.cos(th + ph[i]); k.line([P(x, CR + c), P(x, CR + c + rod)], INK, 8 * s).line([P(x, CR + c), P(x, CR + c + rod)], (196, 190, 180), 5 * s)
def shaft(k, a, b, r, turn, c=STEEL):
    """a round bar from a to b; the bands on it show that it turns"""
    L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); k.poly([(a[0] + n[0] * r, a[1] + n[1] * r), (b[0] + n[0] * r, b[1] + n[1] * r), (b[0] - n[0] * r, b[1] - n[1] * r), (a[0] - n[0] * r, a[1] - n[1] * r)], c)
    for i in range(3):
        q = (turn + i * 2 * math.pi / 3) % (2 * math.pi)
        if q < math.pi: h = r * .92 * math.cos(q); k.line([(a[0] + n[0] * h + u[0] * 4, a[1] + n[1] * h + u[1] * 4), (b[0] + n[0] * h - u[0] * 4, b[1] + n[1] * h - u[1] * 4)], (96, 104, 110), max(1.5, r * .34 * math.sin(q)))
def tank(k, P, s): k.box(*P(-436, 238), *P(-352, 168), (206, 120, 92), 10 * s); k.box(*P(-428, 212), *P(-360, 176), FUEL, 4 * s, None)
PIPE = [(-352, 182), (-330, 200), (176, 232), (196, 232)]
def inside(im, x, y, s, th, turn, show=("tank", "engine", "box", "shaft"), flow=None, a=.42):
    P = T(x, y, s); k = Ink(im, a); body(k, P, s, False); k.done(); k = Ink(im)
    for w in (-WX, WX): wheel(k, P, s, w, turn)
    pale = Ink(im, .30); K = lambda n: k if n in show else pale
    for q in (pale, k):
        if K("shaft") is q: shaft(q, P(66, CR - 4), P(-WX + 30, R + 12), 9 * s, turn * 2); q.circle(*P(-WX, R), 34 * s, STEEL).circle(*P(-WX, R), 14 * s, (120, 116, 116))
        if K("engine") is q: engine(q, P, s, 236, th)
        if K("box") is q: q.poly([P(*p) for p in ((66, CR + 26), (140, CR + 26), (206, CR + 42), (206, CR - 34), (140, CR - 30), (66, CR - 30))], BRASS)
        if K("tank") is q: tank(q, P, s); q.tube([P(*p) for p in PIPE], (236, 222, 186), 11 * s)
    k.done(); pale.done()
    if flow is not None:
        k = Ink(im)
        for i in range(9): k.circle(*along([P(*p) for p in PIPE], (flow + i / 9) % 1), 8 * s, FUEL, w=1.8)
        k.done()
    return im
def solid(im, x, y, s, turn):
    P = T(x, y, s); shadow(im, x, y + 2, 450 * s, 9, .30); k = Ink(im); body(k, P, s)
    for w in (-WX, WX): wheel(k, P, s, w, turn)
    return k.done()
def road(): return part("car/parts/road").copy()
def bg(): return paper((240, 238, 226)).copy()
G = 630                                     # the road under the wheels
def c_look(t): x = 330 + 120 * t; s = .62; return camera(solid(road(), x, G, s, (x - 330) / (R * s)), 1.02)
def ground(im): Ink(im).box(-20, 600, W + 20, 760, (196, 190, 176), 0).done(); return im
def c_tank(t): return camera(inside(ground(bg()), 640, 600, 1.22, 0, 0, ("tank", "engine"), max(0, t - .6) * .16 if t > .6 else None), 1.02)
def c_engine(t):
    im = bg(); s = 4.6; P = T(640 - (236 + 54) * s, 590 + (CR - 13 - 12) * s, s); k = Ink(im); engine(k, P, s, 236, 2.3 * max(0, t - .5) + .01); k.done(); return camera(im, 1.02)
def pair(im, t, n1, n2, w):
    m = 7.2; r1, r2 = n1 * m, n2 * m; x = 640 - (r1 + r2) / 2; a = w * t; g = math.pi - a * n1 / n2 + math.pi / n2; Ink(im).gear(x, 226, r1, n1, a, COPPER, RED).gear(x + r1 + r2, 226, r2, n2, g, BRASS, (59, 107, 136)).done(); return im
def hill(im, t, lift, v):
    f = lambda x: 640 - lift * (0 if x < 420 else 1 if x > 1000 else (1 - math.cos(math.pi * (x - 420) / 580)) / 2); k = Ink(im); k.poly([(-20, 760)] + [(x, f(x)) for x in range(-20, W + 21, 20)] + [(W + 20, 760)], (172, 190, 128)).done(); s = .22; x = 430 + v * t if lift else 120 + v * t
    o = Image.new("RGBA", (W, H)); P = T(640, 360, s); k = Ink(o); body(k, P, s); [wheel(k, P, s, w, v * t / (R * s)) for w in (-WX, WX)]; k.done(); y = (f(x - WX * s) + f(x + WX * s)) / 2; a = math.degrees(math.atan2(f(x - WX * s) - f(x + WX * s), 2 * WX * s)); c = o.crop((520, 240, 760, 480)).rotate(a, Image.BICUBIC); return put(im, c, x, y)
def c_gearbox(t):
    """small turns big: slow and strong, uphill. Big turns small: fast, on the flat"""
    one = hill(pair(bg(), min(t, 3.1), 12, 26, 1.5), min(t, 3.1), 130, 95); q = ease(t, 2.6, 3.1)
    return camera(one if q <= 0 else Image.blend(one, hill(pair(bg(), max(0, t - 2.6), 26, 12, 1.5), max(0, t - 2.6), 0, 330), q), 1.02)
def c_shaft(t): a = 1.5 * max(0, t - .4); return camera(inside(ground(bg()), 900, 600, 1.75, a * 2, a, ("shaft", "box")), 1.02)
def c_drive(t):
    s = .74; x = 380 + 95 * max(0, t - .4); a = (x - 380) / (R * s); im = inside(road(), x, G, s, a * 2 + .01, a, flow=t * .16, a=.7); q = ease(t, 3.6, 4.6)
    return camera(im if q <= 0 else Image.blend(im, solid(road(), x, G, s, a), q), 1.02)
SHOTS = {f"car/{k}": v for k, v in dict(look=c_look, tank=c_tank, engine=c_engine, gearbox=c_gearbox, shaft=c_shaft, drive=c_drive).items()}
POSTER = {"car": "tank"}
AI = {}
