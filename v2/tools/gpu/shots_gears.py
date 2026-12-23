"""Gears. Neighbours turn opposite ways, and n1 * turn1 = n2 * turn2: computed, not drawn by eye."""
import math
from kit import *
import alive, rig, puppets
from rig import bolt, pin, key, settle, blink, walk
from puppets import cubby, resting, go
from shots_ship import zoom
from shots_lever import who, breath, jump
BRASS, COPPER, STEEL, RED = (214, 172, 88), (198, 128, 86), (164, 176, 182), (190, 70, 52)
def mesh(t1, n1, n2, ang):
    """turn of gear 2 that touches gear 1 in direction ang, so that a tooth meets a gap"""
    return ang + math.pi - (t1 - ang) * n1 / n2 + math.pi / n2
def back(): return sc.Image.blend(world("spark"), paper((236, 222, 196)), .58)
def two(im, x, y, r1, n1, n2, t, c1=BRASS, c2=COPPER, ang=0., m2=RED):
    r2 = r1 * n2 / n1; d = r1 + r2; Ink(im).gear(x, y, r1, n1, t, c1, RED).gear(x + d * math.cos(ang), y + d * math.sin(ang), r2, n2, mesh(t, n1, n2, ang), c2, m2).done(); return im
def rider(k, x, y, r, a, way, t, s=1.):
    """a ladybird sits on the rim and rides round with the wheel: so the way of turning is seen. a: its place, way: where it looks"""
    px, py = x + r * math.cos(a), y + r * math.sin(a); f = a + way * math.pi / 2; c, q = math.cos(f), math.sin(f); P = lambda u, v: (px + (u * c - v * q) * s, py + (u * q + v * c) * s); w = 2 * math.sin(t * 9 + a)
    for u in (-9, 0, 9): k.line([P(u + w * .4, -13), P(u, 0), P(u - w * .4, 13)], (52, 40, 40), 2)
    k.circle(*P(15, 0), 7 * s, (58, 46, 46), w=1.5).line([P(20, -3), P(27, -7 + w * .5)], (52, 40, 40), 1.6).line([P(20, 3), P(27, 7 + w * .5)], (52, 40, 40), 1.6).circle(*P(0, 0), 14 * s, (214, 74, 56), w=2).line([P(-14, 0), P(9, 0)], (64, 40, 40), 1.8)
    for u, v in ((-5, -7), (4, -7), (-5, 7), (4, 7)): k.circle(*P(u, v), 2.7 * s, (58, 42, 42), None)
F = 690                                                                                                     # the floor under the robots
def shop(): return world("spark").copy()
def dust(im, t, n=14):
    """bits of dust float in the light of the window"""
    k = Ink(im)
    for i in range(n): x = 420 + (i * 137 % 460) + 26 * math.sin(t * .5 + i); y = 90 + (i * 89 % 470) + 16 * math.sin(t * .7 + i * 2) - 5 * t; k.circle(x, y, 1.6 + .5 * (i % 3), (255, 240, 200), None)
    k.done(); return im
STEP = .52                                                                                                   # one push turns the gear by one third of a sixth: hand and tooth go together
def pushes(t, t0, every, n, amount=STEP, d=.62):
    """how far the gear has come after pushes at t0, t0 + every, ...; it rolls on a little after each"""
    return sum(amount * ease(t, t0 + i * every, t0 + i * every + d) for i in range(n))
def stroke(t, t0, every, n, d=.62):
    """(where the hand is on its way 0..1, how hard it pushes 0..1)"""
    if t < t0: return ease(t, t0 - .5, t0 - .05) * 0, ease(t, t0 - .55, t0 - .05)
    i = min(n - 1, int((t - t0) / every)); u = t - t0 - i * every
    if u <= d: return ease(u, 0, d), 1
    last = i == n - 1; return 1 - ease(u, d + .04, every), (1 - ease(u, d, every)) if last else 1 - .9 * math.sin(math.pi * min(1, (u - d) / (every - d)))
def tooth(x, y, r, a0, sweep, u, off=1.): a = a0 + sweep * u; return x + r * off * math.cos(a), y + r * off * math.sin(a)
def worker(im, name, x, h, t, st, pt, flip=False, bend=1, arm="near", look=(1, -.3), foot=F, **k):
    """a robot that pushes a tooth: the body goes with the hand, the eyes too"""
    u, f = st; q = pt(u); away = (q[0] - (34 if q[0] > x else -34) * (1 - f), q[1] + 26 * (1 - f)); side = 1 if q[0] > x else -1
    return who(im, name, x, foot, h, {"_look": look, "_lid": max(blink(t, 1.0, 3.9), .22 * f), "_low": .16 * f, **k.pop("pose", {})}, [(arm, away, bend)], foot, lean=side * (.05 * f - .03 * (1 - f)) + k.pop("lean", 0), flip=flip, sx=1 / breath(t), sy=breath(t) - .03 * f * (1 - u), **k)
def s_hosts(t):
    """Bolt rolls a gear in, Pin looks at the clock that stands still and scratches his head"""
    im = dust(shop(), t); gx = key(t, (.1, 60), (2.6, 560)); r = 84; turn = (gx - 560) / r + settle(t, 2.6, .10, 1.1, 1.6); gx += r * settle(t, 2.6, .10, 1.1, 1.6); bx = min(gx - 142, 418); going = t < 2.6; legs, up = walk(t, .24, .42) if going else ({}, 0); k = key(t, (0, 1), (2.2, 1), (2.6, 0)); up_ = key(t, (0, 1), (2.0, 1), (2.6, 0), (3.6, 0), (4.0, 1))
    think = key(t, (.4, 0), (.9, 1), (2.2, 1), (2.7, 0)); px = 860; hd = [("near", (px + 62 + 34 * (1 - think), F - 120 - 262 * think + 5 * math.sin(t * 8) * think), -1)]
    who(im, "pin", px, F, 440, {"_look": (-.55 * up_ - .8 * (1 - up_), -.9 * up_ + .7 * (1 - up_)), "_lid": blink(t, 1.6, 3.3)}, hd, F, lean=-.02 - .02 * math.sin(t * .9), sy=breath(t))
    shadow(im, gx, F - 2, 76, 9, .30); Ink(im).gear(gx, F - r - 6, r, 14, turn, BRASS, RED).done()
    q = (gx - r * .72, F - r - 34 + 5 * math.sin(t * 9) * k); rest = key(t, (2.9, 0), (3.4, 1)); who(im, "bolt", bx, F - 7 * up * k, 260, {**{n: v * k for n, v in legs.items()}, "_look": (.8, -.1 - .8 * rest), "_lid": blink(t, 2.8)}, [("near", (q[0] - 46 * rest, q[1] + 40 * rest), 1)], F, flip=True, lean=.13 * k + settle(t, 2.6, .05), sy=breath(t))
    return zoom(im, t, (0, 1.03, .5, .5), (2.6, 1.05, .5, .55), (4.5, 1.12, .5, .5))
N2 = (.9, 1.0, 5)
def s_two(t):
    """Bolt pushes tooth after tooth, the neighbour turns the other way; Pin shows it with his finger"""
    a = pushes(t, *N2); im = two(back(), 500, 372, 162, 16, 16, a, m2=(59, 107, 136)); k = Ink(im); rider(k, 500, 372, 139, a - 2.2, 1, t); rider(k, 824, 372, 139, mesh(a, 16, 16, 0) - 2.2, -1, t); k.done()
    worker(im, "bolt", 186, 292, t, stroke(t, *N2), lambda u: tooth(500, 372, 170, math.radians(152), STEP, u), flip=True)
    g = -a * 1.0 - 1.4; who(im, "pin", 1130, F, 440, {"_look": (-.8, .1 + .3 * math.sin(a * 2)), "_lid": blink(t, 2.2, 4.8)}, [("far", (1130 - 118 + 30 * math.cos(g), F - 262 + 30 * math.sin(g)), 1)], F, lean=-.02, sy=breath(t)); return zoom(im, t, (0, 1.02, .5, .5), (6, 1.05, .5, .5))
N3 = (.8, 1.0, 5)
def s_three(t):
    a = pushes(t, *N3); im = back(); r = 118; k = Ink(im); y = 356; X = [430 + 2 * r * i for i in range(3)]; t2 = mesh(a, 14, 14, 0); k.gear(X[0], y, r, 14, a, BRASS, RED).gear(X[1], y, r, 14, t2, STEEL, (59, 107, 136)).gear(X[2], y, r, 14, mesh(t2, 14, 14, 0), BRASS, RED).done()
    for i, x in enumerate(X): k = Ink(im); rider(k, x, y, r * .86, (a, t2, mesh(t2, 14, 14, 0))[i] - 2.2, 1 if i % 2 == 0 else -1, t, .9); k.done()
    worker(im, "bolt", 172, 280, t, stroke(t, *N3), lambda u: tooth(X[0], y, r + 7, math.radians(150), STEP, u), flip=True); nod = math.sin(a * 6); s = key(t, (2.2, 0), (2.7, 1)); g3 = a * 1.0 - 1.4                                    # his finger goes round the same way as the third gear
    who(im, "pin", 1140, F, 420, {"_look": (-.85, .1), "_lid": blink(t, 1.5, 4.4), "_low": .25 * s}, [("far", go((1140 - 100, F - 130), (1140 - 116 + 30 * math.cos(g3), F - 250 + 30 * math.sin(g3)), s), 1)], F, lean=-.025 * s, sy=breath(t) - .012 * nod * s); return zoom(im, t, (0, 1.02, .5, .5), (5.5, 1.05, .5, .5))
NF = (.7, .95, 5)
def s_fast(t):
    """Pin turns the big gear slowly, the small one whirls; Bolt tries to follow it with his eyes and gets dizzy"""
    a = pushes(t, *NF); im = two(back(), 580, 356, 206, 24, 10, a, ang=0, m2=(59, 107, 136)); worker(im, "pin", 216, 500, t, stroke(t, *NF), lambda u: tooth(580, 356, 216, math.radians(163), STEP, u), bend=1, look=(.85, -.1)); b = mesh(a, 24, 10, 0); d = key(t, (3.6, 0), (4.6, 1)); v = math.cos(b), math.sin(b)
    who(im, "bolt", 1080, F, 300, {"_look": (-.45 + .5 * v[0], -.35 + .5 * v[1]), "_lid": .3 * d}, [("near", (1080 - 92, F - 78), 1)], F, lean=.035 * v[0] * (1 + d), sy=breath(t) + .012 * v[1], sx=1 / breath(t)); return zoom(im, t, (0, 1.02, .5, .5), (3, 1.03, .5, .5), (5.5, 1.10, .6, .55))
NS = (.7, .78, 6)
def s_strong(t):
    """Pin turns the small gear; the big one winds the rope and lifts the weight together with Bolt"""
    am = .95; a = pushes(t, *NS, amount=am, d=.55); im = back(); x, y, r1 = 470, 226, 66; r2 = r1 * 24 / 10; X = x + r1 + r2; t2 = mesh(a, 10, 24, 0); up = -(t2 - mesh(0, 10, 24, 0)); drum = 34; lift = up * drum; wx = X + drum; wy = F - 38 - lift; sw = .010 * math.sin(t * 2.1) * min(1, lift / 20); wx += 60 * sw; shadow(im, wx, F, 96 - .15 * lift, 9, .30 - .001 * lift)
    k = Ink(im); k.line([(X + drum, y), (wx, wy - 52)], INK, 8).line([(X + drum, y), (wx, wy - 52)], (150, 116, 84), 5).done(); wob = sum(settle(t, NS[0] + i * NS[1] + .55, .03, 2.2, 5) for i in range(NS[2]))
    who(im, "bolt", wx - 4, wy - 44, 126, {"_look": (.1, key(t, (.7, -.7), (2.6, -.2), (3.6, .5))), "_lid": blink(t, 1.9, 4.2), "_low": .22 * key(t, (1.4, 0), (1.9, 1)), "leg1": .25 * wob, "leg2": -.25 * wob}, [], None, lean=sw + wob, sy=1 - .05 * stroke(t, *NS[:2], NS[2], .55)[1] * (t < 1))
    k = Ink(im); k.box(wx - 74, wy - 46, wx + 74, wy + 36, (122, 126, 134), 10).line([(wx - 58, wy - 30), (wx + 58, wy - 30)], (150, 154, 162), 4).done(); k = Ink(im); k.gear(x, y, r1, 10, a, COPPER, RED).gear(X, y, r2, 24, t2, BRASS, RED).circle(X, y, drum, (150, 104, 70)).circle(X, y, 12, (70, 60, 56)).done()
    worker(im, "pin", 262, 520, t, stroke(t, *NS, .55), lambda u: tooth(x, y, r1 + 8, math.radians(140), am, u), bend=1, look=(.8, -.35)); return zoom(im, t, (0, 1.02, .5, .5), (5.5, 1.06, .52, .5))
NC = (.6, .8, 6)
def s_clock(t):
    im = back(); cx, cy = 720, 366; a = pushes(t, *NC, amount=.62, d=.5); m = a * 18 / 40; ang = 2.75; d = 262 + 118; k = Ink(im); gx, gy = cx + d * math.cos(ang), cy + d * math.sin(ang)
    k.gear(gx, gy, 118, 18, mesh(m, 40, 18, ang), COPPER, RED).gear(cx, cy, 262, 40, m, BRASS).circle(cx, cy, 214, (196, 152, 78), w=3).circle(cx, cy, 196, (250, 244, 226), w=3)
    for i in range(12): q = i * math.pi / 6; k.line([(cx + 176 * math.sin(q), cy - 176 * math.cos(q)), (cx + (156 if i % 3 else 142) * math.sin(q), cy - (156 if i % 3 else 142) * math.cos(q))], INK, 5 if i % 3 else 9)
    h = math.pi / 2 + m / 12; shake = sum(settle(t, NC[0] + i * NC[1] + .5, .010, 4, 7) for i in range(NC[2])); mm = m + shake; k.done(); k = Ink(im); k.line([(cx, cy), (cx + 92 * math.sin(h), cy - 92 * math.cos(h))], (120, 66, 48), 13).line([(cx, cy), (cx + 148 * math.sin(mm), cy - 148 * math.cos(mm))], (59, 80, 100), 8).circle(cx, cy, 14, (196, 152, 78)).done()
    worker(im, "bolt", 128, 250, t, stroke(t, *NC, .5), lambda u: tooth(gx, gy, 126, math.radians(200), -.62, u), flip=True, look=(.8, -.2))
    who(im, "pin", 1130, F, 440, {"_look": (-.8, -.2 + .2 * math.sin(m * 3)), "_lid": blink(t, 1.4, 3.8), "_low": .22 * key(t, (2.0, 0), (2.6, 1))}, [], F, lean=-.02 + .012 * math.sin(m * 9), sy=breath(t)); return zoom(im, t, (0, 1.02, .5, .5), (5.5, 1.03, .5, .5))
def s_end(t):
    """the clock goes again: both hop for joy, one after the other"""
    im = dust(shop(), t); P = 1.1
    def hop(s, h): q = (s % P) / P; f = min(1, max(0, (q - .18) / .60)); return h * 4 * f * (1 - f), max(0, 1 - q / .18) + max(0, (q - .82) / .18)
    for name, x, h, s, top, arms in (("bolt", 470, 280, t, 64, 1), ("pin", 800, 440, t + .55, 46, 1)):
        y, sq = hop(s, top); f = y / top; r = h * (.38 if name == "bolt" else .24); wide = .5 if name == "bolt" else .30
        hd = [("near", (x + (-1 if name == "bolt" else 1) * h * wide, F - y - h * (.42 + .32 * f) if name == "bolt" else F - y - h * (.34 + .40 * f)), 1 if name == "bolt" else -1), ("far", (x + (1 if name == "bolt" else -1) * h * wide, F - y - h * (.42 + .32 * f) if name == "bolt" else F - y - h * (.34 + .40 * f)), -1 if name == "bolt" else 1)]
        who(im, name, x, F - y, h, {"_look": (.35 if name == "bolt" else -.35, -.2), "_low": .42, "_lid": blink(t, 2.0 if name == "bolt" else 2.9), "leg1": .16 * f, "leg2": -.16 * f, "leg0": -.10 * f}, hd, F, sy=1 - .06 * sq + .02 * f, sx=1 + .04 * sq); y < 3 and s > P and alive.puff(im, x, F, (s % P), .45, (210, 180, 130), a=.3)
    return zoom(im, t, (0, 1.10, .5, .55), (4, 1.03, .5, .5))
SHOTS = {f"gears/{k}": v for k, v in dict(hosts=s_hosts, two=s_two, three=s_three, fast=s_fast, strong=s_strong, clock=s_clock, end=s_end).items()}
POSTER = {"gears": "two"}
AI = {}
