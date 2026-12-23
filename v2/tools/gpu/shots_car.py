"""How a car moves. A car with the engine in front and the drive on the back wheels; it goes to the right, so the wheels turn clockwise."""
import math
from kit import *
from kit import np, ImageChops, ImageFilter, ImageDraw, Image
import alive
from rig import key, settle, blink, shape as mask_
from puppets import missy, hands, go, cubby, resting
from shots_ship import zoom, smoke
from shots_lever import who, breath
BLUE, PANE, STEEL, BRASS, COPPER, RED, FUEL = (150, 190, 208), (222, 236, 238), (170, 180, 186), (214, 172, 88), (198, 128, 86), (190, 70, 52), (232, 168, 52)
R, WX, CR = 78, 270, 172                    # wheel radius, wheels at -WX and WX, height of the crankshaft; the ground is height 0
def T(x, y, s): return lambda a, b: (x + a * s, y - b * s)
def wheel(k, P, s, x, turn, a=1.):
    c = P(x, R); k.circle(*c, R * s, (72, 70, 74)).circle(*c, R * .64 * s, (226, 220, 206), w=2)
    for i in range(5): q = turn + i * 2 * math.pi / 5; k.line([c, (c[0] + R * .6 * s * math.cos(q), c[1] + R * .6 * s * math.sin(q))], (120, 116, 116), 7 * s)
    k.circle(*c, R * .17 * s, (150, 146, 146), w=2)
OUT = [(-452, 92), (-462, 190), (-440, 268), (-330, 292), (-262, 300), (-196, 392), (-120, 424), (20, 424), (96, 392), (160, 304), (300, 288), (410, 262), (448, 200), (452, 92)]
BAY = OUT[:9] + [(160, 304), (166, 246), (300, 236), (430, 222), (448, 200), (452, 92)]                       # the same body without the hood
def body(k, P, s, glass=True, out=None):
    k.poly([P(*p) for p in curve(out or OUT, 8)], BLUE, w=3.2)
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
def tank(k, P, s, level=1., t=0.):
    k.box(*P(-436, 238), *P(-352, 168), (206, 120, 92), 10 * s); top = 178 + 50 * level; q = lambda x: top + 2.6 * math.sin(t * 5 + x / 13) * min(1, level * 3); xs = range(-428, -359, 4)
    if level > .02: k.poly([P(x, q(x)) for x in xs] + [P(-360, 176), P(-428, 176)], FUEL, None)
PIPE = [(-352, 182), (-330, 200), (176, 232), (196, 232)]
def inside(im, x, y, s, th, turn, show=("tank", "engine", "box", "shaft"), flow=None, a=.42, level=.75, t=0., drive=None):
    P = T(x, y, s); k = Ink(im, a); body(k, P, s, False); k.done(); drive and driver(im, P, s, drive[0], drive[1], a=min(1, a + .25)); k = Ink(im)
    for w in (-WX, WX): wheel(k, P, s, w, turn)
    pale = Ink(im, .30); K = lambda n: k if n in show else pale
    for q in (pale, k):
        if K("shaft") is q: shaft(q, P(66, CR - 4), P(-WX + 30, R + 12), 9 * s, turn * 2); q.circle(*P(-WX, R), 34 * s, STEEL).circle(*P(-WX, R), 14 * s, (120, 116, 116))
        if K("engine") is q: engine(q, P, s, 236, th)
        if K("box") is q: q.poly([P(*p) for p in ((66, CR + 26), (140, CR + 26), (206, CR + 42), (206, CR - 34), (140, CR - 30), (66, CR - 30))], BRASS)
        if K("tank") is q: tank(q, P, s, level, t); q.tube([P(*p) for p in PIPE], (236, 222, 186), 11 * s)
    k.done(); pale.done()
    if flow is not None:
        k = Ink(im)
        for i in range(9): k.circle(*along([P(*p) for p in PIPE], (flow + i / 9) % 1), 8 * s, FUEL, w=1.8)
        k.done()
    return im
FRONT = ((-36, 304), (-36, 402), (16, 402), (78, 376), (128, 304)); BACK = ((-232, 304), (-176, 386), (-112, 402), (-58, 402), (-58, 304))
def driver(im, P, s, t, pose=None, a=1., wave=False):
    """the cub at the wheel; only what the window lets us see"""
    o = im.copy(); x, y = P(22, 190); h = 330 * s; cubby(o, x, y + 88 * s, h, t, shade=False, front="lr", right=(x + 58 * s, y - 96 * s + 5 * s * math.sin(t * 2.3)), left=(x - 74 * s, y - 206 * s + 12 * s * math.sin(t * 8)) if wave else (x + 34 * s, y - 88 * s - 5 * s * math.sin(t * 2.3)), pose={"_turn": .8, "_look": (1, 0), "_joy": False, "head": .03 * math.sin(t * 2.6), **(pose or {})}); k = Ink(o); q = .5 + .12 * math.sin(t * 2.3); k.line([P(64, 296), P(84, 336)], INK, 9 * s).line([P(64, 296), P(84, 336)], (96, 92, 94), 5 * s); k.done()
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([P(*p) for p in FRONT], fill=round(255 * a)); im.paste(o, (0, 0), m); k = Ink(im); k.line([P(*p) for p in FRONT + FRONT[:1]], w=2).done(); return im
def bounce(x): return 2.6 * math.sin(x / 37) + 1.8 * math.sin(x / 17 + 1)
def solid(im, x, y, s, turn, t=0., drive=None, **k_):
    """the wheels follow the road, the body sways on its springs"""
    P = T(x, y, s); B = T(x, y - bounce(x) * s, s); shadow(im, x, y + 2, 450 * s, 9, .30); k = Ink(im); body(k, B, s); k.done(); drive is not None and driver(im, B, s, t, drive, **k_); k = Ink(im)
    for w in (-WX, WX): wheel(k, P, s, w, turn)
    return k.done()
def exhaust(im, x, y, s, t):
    """small clouds stay behind the car"""
    o = Image.new("RGBA", im.size, (214, 212, 206, 0)); m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for i in range(6): u = (t * 1.1 + i / 6) % 1; r = (5 + 20 * u) * s * 1.5; px, py = x - 480 * s - 95 * u * s, y - 104 * s - 26 * u * s; d.ellipse((px - r, py - r * .8, px + r, py + r * .8), fill=round(140 * (1 - u) * min(1, u * 8)))
    o.putalpha(m.filter(ImageFilter.GaussianBlur(4))); im.alpha_composite(o); return im
def field(t): return alive.sway(road(), lambda x, y: (alive.blow(t, x, y, 650, 720, 8), 0))
def road(): return part("car/parts/road").copy()
G = 630                                     # the road under the wheels
def c_look(t):
    """the car starts: it leans back, rolls, the cub waves from the window"""
    go_ = lambda u: 310 + 98 * max(0, u - .5) ** 1.35; s = .72; x = go_(t); im = exhaust(field(t), x, G, s, t); return zoom(solid(im, x, G, s, (x - 310) / (R * s), t, {"_joy": 2.2 < t < 3.8, "_open": .8 * key(t, (1.8, 0), (2.1, 1), (3.8, 1), (4.1, 0))}, wave=1.7 < t < 4.2), t, (0, 1.03, .4, .5), (5, 1.08, .6, .56))
@once
def shop_(): return Image.blend(world("spark"), paper((236, 222, 196)), .30)
def shop(z=1., cx=640, cy=360):
    """the workshop seen through a camera with zoom z at (cx, cy)"""
    im = shop_().copy(); return im if z <= 1.001 else im.resize((W, H), Image.LANCZOS, box=(cx - W / 2 / z, cy - H / 2 / z, cx + W / 2 / z, cy + H / 2 / z))
def can(im, x, y, a, drop, t):
    """a petrol can that tips; the stream runs from its spout into the tank"""
    c, s = math.cos(a), math.sin(a); q = lambda u, v: (x + u * c - v * s, y + u * s + v * c); k = Ink(im); tip = q(74, -44)
    if drop > 0: k.line([(tip[0] + 2, tip[1]), (tip[0] + 9, tip[1] + 14), (tip[0] + 11, tip[1] + 14 + 44 * drop)], (166, 112, 30), 9).line([(tip[0] + 2, tip[1]), (tip[0] + 9, tip[1] + 14), (tip[0] + 11, tip[1] + 14 + 44 * drop)], FUEL, 6)
    k.poly([q(34, -24), q(68, -54), q(80, -42), q(42, -4)], (170, 62, 48), w=2.4).poly(curve([q(-42, -30), q(-40, 42), q(42, 42), q(42, -30), q(20, -44), q(-22, -44)], 1), RED, w=3).line([q(-26, -44), q(-20, -62), q(12, -62), q(18, -44)], INK, 9).line([q(-26, -44), q(-20, -62), q(12, -62), q(18, -44)], (170, 62, 48), 5).line([q(-26, -14), q(26, 24)], (226, 130, 104), 5).line([q(26, -14), q(-26, 24)], (226, 130, 104), 5); return k.done()
def c_tank(t):
    """the cub fills the tank, then the fuel runs through the pipe to the engine"""
    tip = key(t, (.5, 0), (.75, -.07), (1.2, 1), (2.4, 1), (2.95, 0)); pour = key(t, (1.15, 0), (1.35, 1), (2.35, 1), (2.5, 0)); lev = .12 + .68 * ease(t, 1.3, 2.6) - .06 * max(0, t - 3.4) / 2; s = 1.0; cx, foot, h = 118, 596, 320
    im = inside(field(t), 742, 612, s, 0, 0, ("tank", "engine"), max(0, t - 2.7) * .17 if t > 2.7 else None, level=lev, t=t); k = Ink(im); k.box(300, 374, 326, 396, STEEL, 4, w=2.4); shadow(im, 122, 694, 104, 8, .24); k.box(38, 598, 206, 692, (196, 148, 96), 4).line([(42, 645), (202, 645)], INK, 2).box(38, 598, 60, 692, (180, 128, 84), 3, w=2).box(184, 598, 206, 692, (180, 128, 84), 3, w=2).done()
    joy = key(t, (3.1, 0), (3.4, 1)); ca = go((226, 486), (218, 360), tip); w = 12 * math.sin(t * 7)
    cubby(im, cx, foot + 1, h, t, front="lr", hold=lambda o: can(o, *ca, .60 * tip, pour, t), left=go(resting(cx, foot, h, -1), (cx - 84 + w, foot - 246), joy), right=(ca[0] + 2 - 20 * tip, ca[1] + 44 - 2 * tip), lean=.05 * tip, pose={"_look": (.9, .3 - .5 * tip), "_turn": .7, "_joy": 3.5 < t < 4.7, "_open": .8 * joy, "body": (0, 0, 3 * tip, 1, 1)})
    return zoom(im, t, (0, 1.04, .5, .5), (1.0, 1.16, .2, .55), (2.6, 1.16, .2, .55), (3.7, 1.02, .5, .5), (6, 1.02, .5, .5))
def c_engine(t):
    """Bolt and Pin open the hood; Bolt turns the engine over with the crank, it catches and runs by itself, Pin shows the pistons"""
    z = key(t, (0, 1), (1.3, 1), (2.6, 1.62)); q = key(t, (0, 0), (1.3, 0), (2.6, 1)); cx, cy = 640 + 128 * q, 360 + 118 * q; cx, cy = min(max(cx, 640 / z), W - 640 / z), min(max(cy, 360 / z), H - 360 / z); C = lambda x, y: ((x - cx) * z + 640, (y - cy) * z + 360); s = 1.15 * z; ox, oy = C(420, 690)
    v = 1.9 * max(0, t - 2.5) - 1.5 * (1 - math.exp(-1.1 * max(0, t - 2.5))); th = v * 1.55 + .01; beat = math.exp(-5 * ((th % math.pi) / 2.3)) * (th > .05); P = T(ox, oy + 1.6 * beat * (t > 3.4), s); see = ease(t, 1.2, 1.9); op = key(t, (.55, 0), (1.35, 1)) + settle(t, 1.35, .04, 2, 3); ha = .80 * op
    im = shop(z, cx, cy); gx, gy = C(420, 692); shadow(im, gx, gy, 450 * s, 9, .30); full = im.copy(); k = Ink(full); body(k, P, s, True, BAY if op > .01 else None); wheel(k, P, s, -WX, 0); wheel(k, P, s, WX, 0); k.done()
    if see > 0:
        o = im; k = Ink(o, .45); body(k, P, s, False, BAY); k.done(); k = Ink(o); wheel(k, P, s, -WX, 0); wheel(k, P, s, WX, 0); engine(k, P, s, 236, th); k.done(); im = o if see >= 1 else Image.blend(full, o, see)
    else: im = full
    hx, hy = 160, 304; c, n = math.cos(ha), math.sin(ha); H_ = lambda a, b: P(hx + (a - hx) * c - (b - hy) * n, hy + (a - hx) * n + (b - hy) * c)
    if op > .01: k = Ink(im); k.poly([H_(*p) for p in ((160, 304), (230, 297), (300, 288), (360, 277), (410, 262), (430, 224), (300, 238), (166, 248))], BLUE, w=3).done()
    # the crank goes into the end of the shaft: seen from the side the handle only goes up and down
    inn = key(t, (1.75, 0), (2.25, 1), (4.0, 1), (4.4, 0)); y0 = 34 * math.cos(min(th, 7.2)); far = 26 * (1 - inn) * (t < 3); hand = P(505 + far, CR + y0); tip = H_(414, 250); cr = t > 1.6
    if cr and (t < 3 or inn > .02): k = Ink(im, ease(t, 1.6, 1.9) if t < 3 else inn); L = [P(374 + far, CR), P(478 + far, CR), P(478 + far, CR + y0), P(528 + far, CR + y0)]; k.line(L, INK, 13 * s).line(L, (150, 120, 92), 8 * s); k.done()
    bx, by = C(1098, 696); free = key(t, (.75, 0), (1.15, 1)); hb = go(tip, C(1040, 560), free) if not cr else go(C(1040, 560), hand, key(t, (1.6, 0), (1.9, 1))); joy = key(t, (4.0, 0), (4.35, 1)); hb = go(hb, C(1004, 392 + 10 * math.sin(t * 9)), joy) if joy else hb
    who(im, "bolt", bx, by, 300 * z, {"_look": (-.8, -.5 + .3 * math.cos(th) * (t > 2)), "_lid": blink(t, 1.5, 4.0), "_low": .2 * key(t, (2.4, 0), (2.7, 1), (3.7, 1), (4.0, 0))}, [("near", hb, 1)], by, lean=-.03 - .03 * math.sin(th) * inn, sy=breath(t) - .02 * beat)
    px, py = C(560, 712); mid = H_(250, 262); fx = P(236 + 36 * (int(th / math.pi) and FIRE.index(int(th / math.pi) % 4)), CR + 104); point = go(C(640, 470), (fx[0] - 6 * z, fx[1] - 6 * z), key(t, (2.4, 0), (3.0, 1))); hp = go(mid, point, key(t, (1.4, 0), (1.9, 1)))
    who(im, "pin", px, py, 430 * z, {"_look": (.9, -.4 if t < 1.6 else .25), "_lid": blink(t, .3, 3.1)}, [("near", hp, -1)], py, lean=.03 + .02 * q, sy=breath(t) - .01 * beat); return camera(im, 1.02)
def pair(im, t, n1, n2, w):
    m = 7.2; r1, r2 = n1 * m, n2 * m; x = 600 - (r1 + r2) / 2; a = w * t; g = math.pi - a * n1 / n2 + math.pi / n2; Ink(im).gear(x, 226, r1, n1, a, COPPER, RED).gear(x + r1 + r2, 226, r2, n2, g, BRASS, (59, 107, 136)).done(); return im
@once
def soft_():
    """the green goes over into the grass near us without an edge"""
    return Image.fromarray((np.clip((672 - np.arange(H)) / 40, 0, 1)[:, None] * np.ones((1, W)) * 255).astype("uint8"))
def hill(im, t, lift, v):
    """a small car far away on the road; the road goes over a green hill or lies flat"""
    f = lambda x: 604 - lift * (0 if x < 420 else 1 if x > 1000 else (1 - math.cos(math.pi * (x - 420) / 580)) / 2); s = .22; x = 430 + v * t if lift else 120 + v * t
    if lift:
        xs = range(-20, W + 21, 20); m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(-20, 760)] + [(q, f(q) - 40) for q in xs] + [(W + 20, 760)], fill=255); g = alive.sway(road(), lambda x, y: (0, 0)).crop((0, 470, W, 520)).resize((W, H)).filter(ImageFilter.GaussianBlur(26)); m.paste(0, (0, 668, W, H)); m = ImageChops.multiply(m, soft_()); im.paste(ImageChops.multiply(g.convert("RGB"), Image.merge("RGB", [grain()] * 3)), (0, 0), m); k = Ink(im); k.poly([(q, f(q) - 40) for q in xs] + [(q, f(q) + 44) for q in reversed(xs)], (206, 204, 200), w=2.4).done()
    shadow(im, x, f(x) + 2, 100, 5, .25 * (not lift)); o = Image.new("RGBA", (W, H)); P = T(640, 360, s); k = Ink(o); body(k, T(640, 360 - bounce(x * 2) * s, s), s); k.done(); driver(o, T(640, 360 - bounce(x * 2) * s, s), s, t); k = Ink(o); [wheel(k, P, s, w, v * t / (R * s)) for w in (-WX, WX)]; k.done(); y = (f(x - WX * s) + f(x + WX * s)) / 2; a = math.degrees(math.atan2(f(x - WX * s) - f(x + WX * s), 2 * WX * s)); c = o.crop((520, 240, 760, 480)).rotate(a, Image.BICUBIC); return put(im, c, x, y)
def helper(im, t, w, tired):
    """the cub stands near us and turns its paw at the speed of the second wheel"""
    a = w * t; cx, foot, h = 1130, 716, 400; hop = 0 if tired else 6 * abs(math.sin(a)); return cubby(im, cx, foot - hop, h, t, left=(cx - 138 + 42 * math.cos(a), foot - 236 + 42 * math.sin(a)), pose={"_turn": -.8, "_look": (-1, -.1), "_joy": not tired and t > .8, "_open": .15 if tired else .8, "_lid": .22 if tired else blink(t, .4), "head": .05 * math.sin(a)}, lean=.03 * math.sin(a))
def cloud(im, t):
    """the gears are shown in a white cloud over the hills"""
    m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for i in range(16): q = i * 2 * math.pi / 16; r = 74 + 5 * math.sin(t * 1.3 + i * 2); x, y = 600 + 330 * math.cos(q), 226 + 172 * math.sin(q); d.ellipse((x - r, y - r, x + r, y + r), fill=238)
    d.ellipse((270, 46, 930, 420), fill=238); im.paste((255, 253, 247), (0, 0), m.filter(ImageFilter.GaussianBlur(5))); return im
def c_gearbox(t):
    """small turns big: slow and strong, uphill. Big turns small: fast, on the flat"""
    f = lambda u, n1, n2, l, v: helper(pair(cloud(hill(field(t), u, l, v), t), u, n1, n2, 1.5), u, 1.5 * n1 / n2, l > 0); a = min(t, 3.1); q = ease(t, 2.6, 3.1); one = f(a, 12, 26, 130, 95) if q < 1 else None
    return camera(one if q <= 0 else (lambda two: two if q >= 1 else Image.blend(one, two, q))(f(max(0, t - 2.6), 26, 12, 0, 330)), 1.02)
def c_shaft(t):
    """the car stands on a jack, its wheel is in the air. Bolt turns the end of the shaft by hand, Pin shows how the back wheel goes round"""
    a = 2.6 * max(0, t - .6) - 1.3 * (1 - math.exp(-2 * max(0, t - .6))); s = 1.38; x, g = 720, 694; P = T(x, g - 34, s); im = shop(); shadow(im, x, g, 450 * s, 9, .26); k = Ink(im, .42); body(k, P, s, False); k.done(); pale = Ink(im, .45); wheel(pale, P, s, WX, 0); tank(pale, P, s, .7, t); pale.done(); k = Ink(im)
    jx = P(-90, 0)[0]; k.poly([(jx - 46, g), (jx + 46, g), (jx + 16, g - 52), (jx - 16, g - 52)], (190, 84, 62), w=3).box(jx - 8, P(0, 92)[1], jx + 8, g - 50, STEEL, 2).box(jx - 26, P(0, 92)[1] - 2, jx + 26, P(0, 92)[1] + 10, (150, 62, 48), 3)
    wheel(k, P, s, -WX, a); shaft(k, P(66, CR - 4), P(-WX + 30, R + 12), 10 * s, a * 2); k.circle(*P(-WX, R), 34 * s, STEEL)
    for i in range(5): q = a + i * 2 * math.pi / 5; c = P(-WX, R); k.circle(c[0] + 25 * s * math.cos(q), c[1] + 25 * s * math.sin(q), 4 * s, (110, 108, 110), w=1.5)
    k.circle(*P(-WX, R), 14 * s, (120, 116, 116)).poly([P(*p) for p in ((66, CR + 26), (140, CR + 26), (206, CR + 42), (206, CR - 34), (140, CR - 30), (66, CR - 30))], BRASS); y0 = 40 * math.cos(a * 2); L = [P(206, CR), P(240, CR), P(240, CR + y0), P(286, CR + y0)]; k.line(L, INK, 13 * s).line(L, (150, 120, 92), 8 * s).done()
    hd = P(268, CR + y0); who(im, "bolt", 1176, g + 4, 330, {"_look": (-.8, -.3 + .3 * math.cos(a * 2)), "_lid": blink(t, 1.2, 3.9), "_low": .15}, [("near", hd, 1)], g + 4, lean=-.04 - .03 * math.sin(a * 2), sy=breath(t) + .012 * math.cos(a * 2))
    w = P(-WX, R); r_ = R * s + 34; q = key(t, (1.0, 0), (1.5, 1)); g_ = a - .6; hp = go((190, 520), (w[0] - 150 + 34 * math.cos(g_), w[1] - 70 + 34 * math.sin(g_)), q); who(im, "pin", 96, g + 6, 470, {"_look": (.8, .5 + .2 * math.sin(g_)), "_lid": blink(t, 2.0, 4.3), "_low": .2 * key(t, (3.4, 0), (3.8, 1))}, [("near", hp, -1)], g + 6, lean=.03 * q, sy=breath(t))
    return zoom(im, t, (0, 1.02, .5, .5), (6, 1.06, .46, .58))
def c_drive(t):
    """all parts work together; then the car is whole again and drives away, Aya waves"""
    s = .74; x = 590 + 78 * max(0, t - .4) ** 1.12; a = (x - 590) / (R * s); q = ease(t, 3.4, 4.4); im = field(t); up = key(t, (.6, 0), (1.0, 1)); ax, af = 146, 588; w = 16 * math.sin(t * 7); missy(im, ax, af, 400, t, right=go(hands(ax, af, 400, 1), (ax + 96 + w, af - 330), up), pose={"_turn": .8, "_look": (1, .1), "_open": .7 * up, "_joy": 2.6 < t < 3.8}); exhaust(im, x, G, s, t); base = im.copy()
    if q < 1: inside(im, x, G, s, a * 2 + .01, a, flow=t * .16, a=.7, t=t, drive=(t, None))
    if q <= 0: return zoom(im, t, (0, 1.03, .5, .5), (6, 1.05, .5, .52))
    two = solid(base, x, G, s, a, t, {"_joy": 4.4 < t < 5.6, "_open": .8}, wave=t > 4.2); return zoom(two if q >= 1 else Image.blend(im, two, q), t, (0, 1.03, .5, .5), (6, 1.05, .5, .52))
SHOTS = {f"car/{k}": v for k, v in dict(look=c_look, tank=c_tank, engine=c_engine, gearbox=c_gearbox, shaft=c_shaft, drive=c_drive).items()}
POSTER = {"car": "tank"}
AI = {}
