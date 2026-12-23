"""The lever: a stiff board on a log. Both ends turn by the same angle, so the long end goes far and the stone a little. Bolt and Pin do the work themselves."""
import math
import numpy as np
from kit import *
import alive, rig
from rig import key, fall, settle, blink, walk
WOOD, LOG, GROUND = (196, 148, 96), (150, 104, 70), 610
@once
def yard0(): return part("lever/parts/yard").copy()
def yard(t, k=0.):
    """the clearing in a light wind; k shifts the time so that the wind goes on from shot to shot"""
    t += k; im = alive.sway(yard0(), lambda x, y: (-13 * max(0, min(1, (500 - y) / 420)) ** 1.2 * (alive.gust(t, x, .25) - .35) + .4 * alive.trees(t, x, y) if y < 520 else alive.blow(t, x, y, 640, 720, 11), 0)); im = alive.shade(im, t, .09); q = Ink(im, .9); alive.leaves(q, t); return q.done()
def flurry(im, x, y, u, seed=1):
    """the blow throws up a few leaves that lay in the grass; they hang in the air and sail away with the wind"""
    if not 0 < u < 2.2: return im
    r = np.random.default_rng(seed); k = Ink(im, min(1, (2.2 - u) / .5))
    for i in range(6):
        a, v = math.pi * (.15 + .7 * r.random()), 230 + 150 * r.random(); d = (1 - math.exp(-3 * u)) / 3; px, py = x + v * math.cos(a) * d * 1.5 + 34 * u * u, min(y, y - v * math.sin(a) * d * 1.3 + 34 * u * u); w = u * (4 + 3 * r.random()) + i; c, s, z = math.cos(w), math.sin(w) * .55, 8
        k.poly([(px - z * c, py - z * s), (px - z * .3 * s, py + z * .55 * c), (px + z * c, py + z * s), (px + z * .3 * s, py - z * .55 * c)], ((206, 176, 92), (172, 184, 96), (214, 150, 84))[i % 3], w=1)
    k.done(); return im
@once
def rock(h=210): return fit(sprite("lever/parts/rock"), h)
def low(right, r=44): return math.asin(min(1, (2 * r) / right)) * .97                                       # the angle at which an end lies on the ground
def log(im, x, turn=0, r=44):
    shadow(im, x, GROUND + 4, r * 1.2); k = Ink(im); y = GROUND - r; k.circle(x, y, r, LOG).circle(x, y, r * .74, (190, 146, 104), w=1.5).circle(x, y, r * .42, (176, 130, 90), w=1.3).circle(x, y, r * .14, LOG, w=1.2)
    for a in (.4, 2.3, 4.1): a += turn; k.line([(x + r * .5 * math.cos(a), y + r * .5 * math.sin(a)), (x + r * .9 * math.cos(a + .1), y + r * .9 * math.sin(a + .1))], (112, 76, 52), 2)
    return k.done()
def ends(px, a, r=44): y = GROUND - 2 * r - 9; c, s = math.cos(a), math.sin(a); return lambda d, up=0: (px + d * c + up * s, y + d * s - up * c)
def plank(im, px, left, right, a, r=44):
    P = ends(px, a, r); k = Ink(im); k.poly([P(-left, 9), P(right, 9), P(right, -9), P(-left, -9)], WOOD); k.line([P(-left + 20, 1), P(right - 30, 2)], (160, 116, 74), 1.5).line([P(-left + 90, -4), P(right - 160, -3)], (172, 128, 84), 1.2); return k.done()
def stone(im, px, left, a, hop=0, rock_=0, r=44):
    """the stone lies on the left end; hop lifts it over the board, rock_ rocks it"""
    q = rock().rotate(-math.degrees(a + rock_), Image.BICUBIC, expand=True); x, y = ends(px, a, r)(-left + 92, 9 + rock().height * .47); return put(im, q, x, y - hop)
def flat(im, x, h, tilt=0, foot=GROUND + 8):
    """the stone on the grass, rocking over its right edge"""
    s = rock(h); shadow(im, x, foot - 4, s.width * .44, 13); a = tilt; px, py = x + s.width * .28, foot; cx, cy = x - px, -h * .5 + 6; u, v = px + cx * math.cos(a) - cy * math.sin(a), py + cx * math.sin(a) + cy * math.cos(a); return put(im, s.rotate(-math.degrees(a), Image.BICUBIC, expand=True), u, v)
def who(im, name, x, foot, h, pose, hands=(), ground=None, only_pose=False, **k):
    """a robot with its feet in (x, foot); hands = (arm, point, bend); ground: where its shadow lies when it is in the air"""
    r = rig.bolt() if name == "bolt" else rig.pin()
    if ground is not None: d = max(0, ground - foot); shadow(im, x, ground - 2, h * (.36 if name == "bolt" else .20) * (1 - min(.5, d / 700)), 9, .25 * (1 - min(.7, d / 420)))
    M = r.root(x, foot, h, **k)
    for a, p, b in hands: pose = r.reach(M, pose, a, p, b)
    return r.draw(im, M, pose)
def breath(t, f=.45, a=.012): return 1 + a * math.sin(2 * math.pi * f * t)
B, G = 178, 262                                                                                              # the height of Bolt and of Pin

def s_heavy(t):
    """Bolt runs up, leans on the stone with all his strength, his feet slip; the stone only rocks, and he slides back"""
    im = yard(t); X = 770; push = key(t, (1.5, 0), (2.2, 1), (3.7, 1), (4.05, 0)); tilt = key(t, (1.9, 0), (2.9, .035), (3.7, .045), (4.0, -.012), (4.25, .006), (4.5, 0)); flat(im, X, 250, tilt)
    lx = (X - 1080) / 300; look = key(t, (0, -1), (4.6, -1), (5.1, -.7)); hand_ = key(t, (4.5, 0), (5.2, 1)); p = {"_look": (look, .35), "_lid": max(blink(t, 1.2, 3.4), .12 * push)}; hd = [("near", (1080 + 60 + 30 * hand_, GROUND - 60 - 230 * hand_), -1)] if hand_ > 0 else []
    who(im, "pin", 1080, GROUND + 6, 300, p | ({"up": 0} if not hd else {}), hd, GROUND + 8, sy=breath(t), lean=.02 * math.sin(t * .8))
    run = key(t, (.1, 0), (1.3, 1)); x = 90 + (545 - 90) * run; x += -58 * key(t, (3.75, 0), (4.4, 1)); going = t < 1.3; slip = 1.6 < t < 3.8
    legs, up = walk(t, .19 if going else .23, .5 if going else .42) if (going or slip) else ({}, 0); k = key(t, (0, 1), (1.05, 1), (1.3, 0)) if going else key(t, (1.6, 0), (1.9, 1), (3.5, 1), (3.8, 0)) if slip else 0; legs = {n: v * k for n, v in legs.items()}
    tired = key(t, (3.9, 0), (4.5, 1)); lean = .10 * (1 if going else 0) * k + .26 * push - .13 * tired + settle(t, 4.4, .05); pose = {**legs, "_look": (key(t, (3.9, -.9), (4.8, -.2)), key(t, (3.9, 0), (4.8, .5))), "_lid": max(blink(t, 4.7), .30 * push + .42 * tired), "_low": .30 * push}
    g = key(t, (1.15, 0), (1.5, 1), (3.75, 1), (4.1, 0)); hd = []
    if g > 0: hd = [("near", (x + 60 + (X - 128 - x - 60) * g, GROUND - 60 - 45 * g), 1), ("far", (x + 40 + (X - 118 - x - 40) * g, GROUND - 60 - 75 * g), 1)]
    if slip:
        for i in range(8): alive.puff(im, x - 50, GROUND + 6, t - 1.7 - i * .27, .42, n=4, seed=i, a=.5)
    who(im, "bolt", x, GROUND + 8 - 9 * up * k, 228, pose, hd, GROUND + 8, lean=lean, flip=True, sx=1 / breath(t, .9 if tired else .5, .012 + .035 * tired), sy=breath(t, .9 if tired else .5, .012 + .035 * tired) - .05 * push)
    z = key(t, (.8, 1.04), (2.2, 1.32), (3.9, 1.32), (5.2, 1.08)); return camera(im, z, key(t, (.8, .5), (2.2, .46), (3.9, .46), (5.2, .52)), key(t, (.8, .55), (2.2, .72), (3.9, .72), (5.2, .58)))
def s_board(t):
    """Bolt rolls the log up, Pin slides the board over it and under the stone"""
    im = yard(t, 6); L, RR = 240, 580; x = key(t, (.2, 1010), (1.9, 540)); turn = (x - 540) / 44; d = 1040 * (1 - key(t, (1.5, 0), (3.75, 1))); a = -math.asin(math.sin(low(L)) * RR / (RR + d)); lift = key(t, (3.45, 0), (3.72, 1))                          # Pin's hands stay at one height, the board lies on the log and slides; turn = (x - 540) / 44
    duck = key(t, (2.0, 0), (2.4, 1), (3.0, 1), (3.4, 0)); bx = x + 112 + 200 * key(t, (2.0, 0), (2.7, 1)); going = t < 2.7; legs, up = walk(t, .24, .42) if going else ({}, 0); k = key(t, (0, 1), (1.75, 1), (1.95, .0), (2.1, 1), (2.5, 1), (2.7, 0)) if going else 0
    hd = [("near", (x + 40, GROUND - 62 + 5 * math.sin(t * 9) * k), -1), ("far", (x + 34, GROUND - 40), -1)] if t < 1.95 else []; who(im, "bolt", bx, GROUND + 6 - 7 * up * k, B, {**{n: v * k for n, v in legs.items()}, "_look": (key(t, (1.9, -.8), (2.6, .8), (3.6, .8), (4.0, -.7)), key(t, (1.9, .2), (2.6, -.8), (3.6, -.8), (4.0, .1))), "_lid": blink(t, 2.0, 4.6), "_low": .28 * key(t, (4.0, 0), (4.4, 1))}, hd, GROUND + 8, lean=-.14 * (t < 1.95) * k + settle(t, 1.95, -.05), sy=breath(t) - .17 * duck, sx=1 + .09 * duck)
    P = ends(540, a); ex, ey = P(RR + d); going = 1.4 < t < 3.8; legs, up = walk(t, .27, .38) if going else ({}, 0); k = key(t, (2.0, 1), (3.45, 1), (3.75, 0)); free = key(t, (3.8, 0), (4.5, 1)); px = ex + 78; hp = lambda o: (ex - 12 + (px + 74 * o - ex + 12) * free, ey + (GROUND - 95 - ey) * free)
    if ex < 1400: who(im, "pin", px, GROUND + 7 - 6 * up * k, 300, {**{n: v * k for n, v in legs.items()}, "_look": (-.9, key(t, (3.6, -.3), (4.2, .5))), "_lid": blink(t, 3.0, 4.9), "_low": .25 * key(t, (4.2, 0), (4.6, 1))}, [("far", hp(-1), 1), ("near", hp(1), -1)], GROUND + 8, lean=-.07 * k + .05 * math.sin(max(0, t - 4.3) * 5) * (4.3 < t < 5.6))
    log(im, x, turn)
    if P(d - L)[0] < 1300: plank(im, 540, L - d, RR + d, a)
    hop = 10 * math.sin(math.pi * min(1, max(0, (t - 3.5) / .42)))
    if lift <= 0: flat(im, 392, 210, 0, GROUND + 5)
    else: z = Image.new("RGBA", im.size); fx, fy = 392, GROUND - 98; px_, py_ = ends(540, a)(-L + 92, 9 + rock().height * .47); shadow(im, 392, GROUND + 2, 95 * (1 - .5 * lift), 11, .28 * (1 - .4 * lift)); put(im, rock().rotate(-math.degrees(a * lift + settle(t, 3.72, .05)), Image.BICUBIC, expand=True), fx + (px_ - fx) * lift, fy + (py_ - fy) * lift - hop)
    alive.puff(im, 330, GROUND, t - 3.72, .6, seed=4); return camera(im, key(t, (0, 1.10), (2.0, 1.12), (3.0, 1.04)), key(t, (0, .58), (2.0, .5), (3.0, .5)), key(t, (0, .7), (2.0, .7), (3.0, .5)))
def jump(t, t0, t1, a, b, top):
    """from point a to point b through the air; the time goes evenly, the height is a parabola with its top `top` above the higher point"""
    q = min(1, max(0, (t - t0) / (t1 - t0))); y0, y1 = a[1], b[1]; hi = min(y0, y1) - top; A, C = y0 - hi, y1 - hi; u = math.sqrt(A) / (math.sqrt(A) + math.sqrt(C)); y = hi + A * ((u - q) / u) ** 2 if q < u else hi + C * ((q - u) / (1 - u)) ** 2; return a[0] + (b[0] - a[0]) * q, y
def tip(t, t0, t1, a0, a1):
    """the board starts slowly, lands and trembles"""
    q = min(1, max(0, (t - t0) / (t1 - t0))); return a0 + (a1 - a0) * q ** 2.2 - abs(settle(t, t1, .035 * (a1 - a0), 2.4, 4))
def onboard(im, name, t, d, px, a, h, pose, hands=(), squash=0, r=44, **k):
    x, y = ends(px, a, r)(d, 7); return who(im, name, x, y, h, pose, [(n, (x + p[0], y + p[1]), b) for n, p, b in hands], None, lean=a * .75 + k.pop("lean", 0), sx=1 + squash * .6, sy=1 - squash, **k)
def s_lift(t):
    """Bolt runs to the long end and jumps on it: the end goes far down, the stone a little up"""
    im = yard(t, 12); px, L, RR = 540, 240, 580; a0, a1 = -low(L), low(RR); D = RR - 62; t0, t1, t2 = 1.75, 2.45, 3.35; a = tip(t, t1, t2, a0, a1) if t >= t1 else a0
    joy = key(t, (3.7, 0), (4.1, 1)); wave = math.sin(t * 5.5) * joy; who(im, "pin", 150, GROUND + 2, 290, {"_look": (.95, key(t, (1.6, .2), (2.3, -.6), (3.3, .3))), "_lid": blink(t, .9, 4.6), "_low": .32 * joy}, [("near", (150 + 50 + 20 * joy + 14 * wave, GROUND - 95 - 170 * joy), -1)], GROUND + 6, sy=breath(t), lean=.02 * wave, flip=False)
    log(im, px, -(a - a0) * .2); shadow(im, px + 170, GROUND + 5, 400, 9, .18); hop = 16 * math.sin(math.pi * min(1, max(0, (t - t2) / .34))); stone(im, px, L, a, hop, settle(t, t2 + .3, .045)); plank(im, px, L, RR, a)
    if t < t1:
        x = key(t, (.1, 800), (1.3, 1150)); run = t < 1.3; legs, up = walk(t, .17, .5) if run else ({}, 0); k = key(t, (0, 1), (1.1, 1), (1.3, 0)) if run else 0; crouch = key(t, (1.35, 0), (1.62, 1), (t0, .0)); e = ends(px, a0)(D, 7); y = GROUND + 8 - 8 * up * k
        if t > t0: x, y = jump(t, t0, t1, (1150, GROUND + 8), e, 70)
        air, legs_ = key(t, (t0, 0), (t0 + .15, 1)), key(t, (t0, 0), (t0 + .15, 1), (t1 - .2, 1), (t1, 0)); pose = {n: v * k for n, v in legs.items()} | {"_look": (key(t, (1.2, -.9), (1.45, .6)), key(t, (1.2, 0), (1.45, -.9), (2.2, .6))), "_lid": .35 * crouch}
        if air: pose |= {"leg1": -.35 * legs_, "leg2": .35 * legs_}
        who(im, "bolt", x, y, B, pose, [("near", (x - 62 - 34 * air, y - 60 - 100 * air), -1), ("far", (x + 62 + 34 * air, y - 60 - 100 * air), 1)], GROUND + 8, lean=.12 * k + a0 * .75 * air, sy=1 - .22 * crouch + .05 * legs_, sx=1 + .14 * crouch)
        alive.puff(im, 1150, GROUND + 8, t - t0, .6, seed=2)
    else:
        sq = .20 * math.exp(-7 * (t - t1)) * min(1, (t - t1) / .1) + (.16 * math.exp(-6 * (t - t2)) * min(1, (t - t2) / .1) if t > t2 else 0); up = key(t, (t1, 1), (2.9, .75), (t2, .35), (3.8, .3), (4.2, 1)); w = 10 * math.sin(t * 6) * joy
        onboard(im, "bolt", t, D, px, a, B, {"_look": (-.75, key(t, (2.6, .8), (3.6, .1))), "_lid": max(blink(t, 4.4, 5.8), .15 * (1 - joy)), "_low": .36 * joy}, [("near", (-96 + w, -62 - 100 * up), -1), ("far", (96 + w, -62 - 100 * up), 1)], sq)
        alive.puff(im, *ends(px, a1)(RR - 20, -8), t - t2, .9, seed=7); flurry(im, *ends(px, a1)(RR - 20, -8), t - t2, 7)
    if t > t2 + .5:
        k = Ink(im, ease(t, t2 + .5, t2 + 1.2)); e = lambda d, q: ends(px, q)(d); xr = e(RR, a1)[0] + 34; k.arrow([(xr, e(RR, a0)[1]), (xr, e(RR, a1)[1] - 22)], (95, 143, 78), 7, 18); xl = e(-L, a1)[0] - 34; k.arrow([(xl, e(-L, a0)[1]), (xl, e(-L, a1)[1] + 18)], (190, 90, 60), 7, 18); k.done()
    return camera(im, 1.03)
def s_far(t):
    """the log is far from the stone: Pin jumps on the short end, but the board only trembles"""
    im = yard(t, 18); px, L, RR = 850, 550, 270; a0 = -low(L); D = RR - 52; hits = (1.45, 2.75); a = a0 + sum(max(0, .020 * math.exp(-4.5 * (t - h)) * math.sin(15 * (t - h))) if t > h else 0 for h in hits); e = ends(px, a0)(D, 7)
    bl = key(t, (3.3, 0), (4.0, 1)); who(im, "bolt", 600, GROUND - 8, 150, {"_look": (key(t, (3.0, .9), (3.8, -.9), (4.6, -.9), (5.2, .8)), -.3), "_lid": blink(t, 1.9, 4.2)}, [("near", (600 - 52 - 30 * bl, GROUND - 60 - 30 * bl), -1)], GROUND - 4, sy=breath(t)); log(im, px, 0); shadow(im, 700, GROUND + 5, 330, 9, .18); stone(im, px, L, a, 3 * abs(sum(settle(t, h, 1, 3, 5) for h in hits))); plank(im, px, L, RR, a)
    sad = key(t, (3.5, 0), (4.2, 1)); look = (key(t, (.5, -.8), (3.2, -.8), (4.4, -.95)), key(t, (.4, .5), (1.4, .7), (3.6, .2), (4.4, .5)))
    if t < hits[0]:
        crouch = key(t, (.35, 0), (.62, 1), (.78, 0)); x, y = (1190, GROUND + 8) if t < .78 else jump(t, .78, hits[0], (1190, GROUND + 8), e, 60); air, lg = key(t, (.78, 0), (.93, 1)), key(t, (.78, 0), (.93, 1), (hits[0] - .2, 1), (hits[0], 0))
        who(im, "pin", x, y, G, {"_look": look, "leg0": .25 * lg, "leg1": -.25 * lg}, [("near", (x + 55 + 20 * air, y - 80 - 70 * air), -1), ("far", (x - 55 - 20 * air, y - 80 - 70 * air), 1)], GROUND + 8, sy=1 - .14 * crouch, sx=1 + .08 * crouch, lean=a0 * .5 * air)
    else:
        y0 = 0
        if 2.05 < t < hits[1]: y0 = 95 * 4 * (t - 2.05) / .7 * (1 - (t - 2.05) / .7)
        sq = sum(.13 * math.exp(-6 * (t - h)) * min(1, (t - h) / .1) if t > h else 0 for h in hits) + .12 * key(t, (1.75, 0), (2.0, 1), (2.06, 0)); x, y = ends(px, a)(D, 7); y -= y0; r = max(key(t, (2.05, 0), (2.2, 1), (hits[1], 1), (hits[1] + .4, 0)), 1 - ease(t, hits[0], hits[0] + .4)); lg = key(t, (2.05, 0), (2.2, 1), (hits[1] - .2, 1), (hits[1], 0)); sh = key(t, (3.5, 0), (3.9, 1), (5.0, 1), (5.4, .25))
        who(im, "pin", x, y, G, {"_look": look, "_lid": max(blink(t, 1.7, 4.8), .34 * sad), "leg0": .2 * lg, "leg1": -.2 * lg}, [("near", (x + 52 + 26 * sh + 18 * r, y - 85 - 40 * sh - 60 * r), -1), ("far", (x - 52 - 26 * sh - 18 * r, y - 85 - 40 * sh - 60 * r), 1)], None, lean=a * .5 + .05 * sad, sy=(1 - sq) * breath(t), sx=1 + sq * .5)
    return camera(im, key(t, (2.9, 1.03), (4.4, 1.34)), key(t, (2.9, .5), (4.4, .66)), key(t, (2.9, .5), (4.4, .52)))
def s_near(t):
    """Bolt rolls the log to the stone; now the same jump lifts it easily"""
    im = yard(t, 24); q = key(t, (.4, 0), (2.3, 1)); px = 850 - 310 * q; L, RR = 550 - 310 * q, 270 + 310 * q; a0, a1 = -low(L), low(RR); t0, t1, t2 = 3.05, 3.8, 4.75; a = tip(t, t1, t2, a0, a1) if t > t1 else a0 + settle(t, 2.3, .008); D = RR - 56; joy = key(t, (5.0, 0), (5.5, 1))
    roll = .3 < t < 2.35; legs, up = walk(t, .23, .42) if roll else ({}, 0); k = key(t, (.3, 0), (.5, 1), (2.1, 1), (2.35, 0)); bx = px + 118 + 30 * key(t, (2.4, 0), (3.0, 1)); w = math.sin(t * 6) * joy; hd = [("near", (px + 40, GROUND - 60 + 4 * math.sin(t * 9) * k), -1), ("far", (px + 34, GROUND - 38), -1)] if t < 2.4 else [("near", (bx - 60 - 6 * joy, GROUND - 55 - 78 * joy + 8 * w), -1), ("far", (bx + 58 + 6 * joy, GROUND - 55 - 78 * joy - 8 * w), 1)]
    log(im, px, (px - 850) / 44); shadow(im, 700, GROUND + 5, 330, 9, .18); hop = 14 * math.sin(math.pi * min(1, max(0, (t - t2) / .32))); stone(im, px, L, a, hop, settle(t, t2 + .28, .04)); plank(im, px, L, RR, a)
    if t < t1:
        e = ends(px, a0)(D, 7); crouch = key(t, (2.6, 0), (2.9, 1), (t0, 0)); x, y = (1190, GROUND + 8) if t < t0 else jump(t, t0, t1, (1190, GROUND + 8), e, 55); air, lg = key(t, (t0, 0), (t0 + .15, 1)), key(t, (t0, 0), (t0 + .15, 1), (t1 - .2, 1), (t1, 0))
        who(im, "pin", x, y, G, {"_look": (-.85, key(t, (2.2, .6), (2.7, -.8), (3.7, .5))), "_lid": blink(t, 1.2), "leg0": .25 * lg, "leg1": -.25 * lg}, [("near", (x + 55 + 20 * air, y - 80 - 75 * air), -1), ("far", (x - 55 - 20 * air, y - 80 - 75 * air), 1)], GROUND + 8, sy=(1 - .16 * crouch) * breath(t), sx=1 + .09 * crouch, lean=a0 * .75 * air); alive.puff(im, 1190, GROUND + 8, t - t0, .5, seed=9)
    else:
        sq = .15 * math.exp(-7 * (t - t1)) * min(1, (t - t1) / .1) + (.12 * math.exp(-6 * (t - t2)) * min(1, (t - t2) / .1) if t > t2 else 0); u = key(t, (t1, .8), (4.4, .3), (5.0, .2), (5.5, 1)); onboard(im, "pin", t, D, px, a, G, {"_look": (-.85, key(t, (4.0, .6), (5.0, .3))), "_lid": blink(t, 4.2, 6.0), "_low": .34 * joy}, [("near", (62 + 10 * u, -85 - 105 * u + 8 * w), -1), ("far", (-62 - 10 * u, -85 - 105 * u - 8 * w), 1)], sq); alive.puff(im, *ends(px, a1)(RR - 20, -8), t - t2, .9, seed=8); flurry(im, *ends(px, a1)(RR - 20, -8), t - t2, 8)
    who(im, "bolt", bx, GROUND - 6 - 6 * up * k, 158, {**{n: v * k for n, v in legs.items()}, "_look": (key(t, (2.3, -.8), (2.8, .8), (3.9, .8), (4.6, -.8)), key(t, (2.3, .2), (3.2, -.7), (4.6, 0))), "_lid": blink(t, 2.5, 5.6), "_low": .34 * joy}, hd, GROUND - 2, lean=-.13 * k, sy=breath(t))
    return camera(im, key(t, (0, 1.12), (2.3, 1.12), (3.0, 1.03)), key(t, (0, .56), (2.3, .52), (3.0, .5)), key(t, (0, .75), (2.3, .75), (3.0, .5)))
def s_seesaw(t):
    """each one pushes off with the feet when the end is down"""
    im = yard(t, 31); k = Ink(im, .9); alive.bird(k, -60 + 150 * t, 150 - 16 * t + 10 * math.sin(t * 1.4), 1.1, t); k.done(); r, px, L = 60, 640, 330; T_ = 1.7; q = t / T_ + .25; a = .30 * math.sin(math.pi * q); a = .24 * math.tanh(a / .19); D = L - 74; log(im, px, 0, r); plank(im, px, L, L, a, r); shadow(im, px, GROUND + 5, 320, 9, .2)
    for n, d, s, h in (("bolt", -D, -1, 196), ("pin", D, 1, 250)):
        v = a * s / .22; dn = max(0, v) ** 4; up = max(0, -v); b = key(t % 3.4, (0, 0), (.1, 0)); w = 9 * math.sin(t * 6 + s) * up; hi = 40 + 85 * up
        onboard(im, n, t, d, px, a, h, {"_look": (-s * .8 if n == "bolt" else -.8, .4 * -v), "_lid": blink(t, 1.6 + s * .4, 4.3 - s * .3), "_low": .38 * up}, [("near", (-(104 if n == "bolt" else -66), -55 - hi * .9 + w), -1), ("far", ((104 if n == "bolt" else -66), -55 - hi * .9 - w), 1)], .11 * dn - .03 * up, r=r)
    return camera(im, key(t, (0, 1.10), (5, 1.03)), .5, key(t, (0, .62), (5, .5)))
SHOTS = {f"lever/{k}": v for k, v in dict(heavy=s_heavy, board=s_board, lift=s_lift, far=s_far, near=s_near, seesaw=s_seesaw).items()}
POSTER = {"lever": "lift"}
AI = {}
