"""What a number is. Three apples, three birds, three stones: different things, equally many; then the sign 3. A red panda cub puts, points, bites and writes."""
import math
from kit import *
from kit import np, ImageFilter, ImageChops, ImageDraw
import alive, rig, puppets
from rig import key, settle, fall, blink, lay, T, R, S, pre
from puppets import cubby, bird, trio, resting, go
A, B, C = "number/parts/apple", "number/parts/bird", "number/parts/stone"
COL = (330, 640, 950)
def thing(im, s, x, foot, turn=0., sx=1., sy=1.):
    """a picture that stands on its foot, may rock and be squeezed; sub-pixel"""
    p = s if isinstance(s, np.ndarray) else pre(s); h, w = p.shape[:2]; return lay(im, p, T(x, foot) @ R(turn) @ S(sx, sy) @ T(-w / 2, -h))
@once
def small(n, h): return pre(fit(sprite(n, ((639, 572),)) if n == B else sprite(n), h))
def zoom(im, t, *k):
    """camera keys: (time, zoom, x, y)"""
    return camera(im, *key(t, *((a, (z, x, y)) for a, z, x, y in k)))

def s_apples(t):
    """the cub comes up from behind the table with an apple, puts it down, dives for the next one"""
    bg = part("number/parts/table"); im = bg.copy(); s = small(A, 196); P = 1.75; n = min(2, int(max(0, t - .05) / P)); u = t - .05 - n * P; X = [COL[i] for i in range(3)]; last = n == 2
    up = key(u, (0, 0), (.42, 1)) if last else key(u, (0, 0), (.42, 1), (1.32, 1), (1.62, 0)); low = key(u, (.5, 0), (.92, 1)); free = key(u, (1.02, 0), (1.25, 1)); x = X[n] + 14 * math.sin(t * 1.2) * 0; foot = 712 + 380 * (1 - up) + 9 * settle(u, .4, 1, 2.4, 5); ax, af = X[n], (486 + 380 * (1 - up)) * (1 - low) + 582 * low
    joy = key(t, (5.0, 0), (5.2, 1)); lean = .05 * math.sin((t - 5.1) * 7) * math.exp(-1.2 * (t - 5.1)) if t > 5.1 else 0; done = [i for i in range(3) if i < n or (i == n and u > .92)]
    def table(o):
        o.paste(bg.crop((0, 483, W, H)), (0, 483))
        for i in done:
            v = t - .05 - i * P - .92; shadow(o, X[i], 580, 74, 9, .26); thing(o, s, X[i], 583, settle(v, 0, .07, 2.2, 2.6), 1 + .05 * math.exp(-9 * v) * math.cos(16 * v), 1 - .05 * math.exp(-9 * v) * math.cos(16 * v))
        if n not in done and ahead: low > .3 and shadow(o, ax, 580, 74 * low, 9, .26 * low); thing(o, s, ax, af + 1)
    out = key(t, (4.85, 0), (5.2, 1)) if last else 0; ahead = low > 0 and (last or up >= 1)
    grip = lambda d: go((ax + d * (90 + 26 * free), af - 108 - 60 * free), (x + d * 175, 560 - 40 * math.sin((t - 5) * 7) * math.exp(-1.0 * max(0, t - 5)) * (t > 5)), out)
    if up > 0: cubby(im, x, foot, 600, t, left=grip(-1), right=grip(1), front="lr", hold=table if ahead else (lambda o: low <= 0 and thing(o, s, ax, af + 1)), shade=False, lean=lean, pose={"_look": (0, .9 * (1 - joy) * (1 - free)), "_turn": -1.0 * key(t, (4.6, 0), (4.8, 1), (5.1, 1), (5.3, 0)), "_joy": joy > .5, "_open": .75 * joy, "head": .05 * math.sin(n * 2 + 1) + lean})
    if up <= 0 or not ahead: table(im)
    return zoom(im, t, (0, 1.03, .5, .5), (3.7, 1.03, .5, .5), (6.2, 1.13, .56, .46))

@once
def bough():
    """the row where the top edge of the branch lies in each of the three places"""
    a = np.asarray(part("number/parts/branch").convert("L"), "float32"); o = []
    for x in COL: c = a[250:470, x - 20:x + 20].mean(1); c = np.convolve(c, np.ones(5) / 5, "same"); g = c[2:-8] - c[8:-2]; o.append(250 + 5 + int(g.argmax()))
    return o
def s_birds(t):
    """the birds arrive one after another, the branch gives way under each of them"""
    LANDS = (1.0, 2.15, 3.3)
    def dip(x): return sum((3.2 * alive.ease(t, l, l + .3) + 11 * math.exp(-2.6 * (t - l)) * math.sin(2 * math.pi * 1.9 * (t - l))) * math.exp(-((x - c) / 420) ** 2) for l, c in zip(LANDS, COL) if t > l)
    def f(x, y):
        k = max(0, 1 - abs(y - 350) / 190) ** .7; leaf = 1 if (y < 335 and (x < 200 or x > 1130)) or (y > 385 and x < 260) else 0; return -4 * leaf * (alive.gust(t, x) - .3) - 2 * leaf * math.sin(t * 5 + x / 40), -dip(x) * k * min(1, x / 160, (W - x) / 160)
    im = alive.sway(part("number/parts/branch"), f); ys = bough()
    for i, (x, l) in enumerate(zip(COL, LANDS)):
        q = min(1, (t - l) / 1.35 + 1)
        if q <= 0: continue
        if q < 1: e = 1 - (1 - q) ** 1.9; bx = x - 560 * (1 - e) - 40; px = bx + 40 * e; py = ys[i] + 8 - 230 * (1 - e) ** .9 - 34 * math.sin(math.pi * e); slow = max(0, 1 - q); bird(im, px, py + dip(x), 178, t, fly=True, squash=alive.ease(q, .8, 1), tilt=.12 - .66 * alive.ease(q, .55, .97), flap=11, seed=i)
        else:
            v = t - l; nxt = [m for m in LANDS if m > l]; hop = sum(max(0, 1 - ((t - m - .12) / .13) ** 2) for m in nxt) * 12; look = sum(.07 * key(t, (m - .9, 0), (m - .7, 1), (m + .2, 1), (m + .5, 0)) for m in nxt) * -1 + .06 * settle(t, l, 1, 1.5, 2) + .05 * key(t, (4.4 + i * .15, 0), (4.6 + i * .15, 1), (5.0, 1), (5.2, 0))
            bird(im, x, ys[i] + 8 + dip(x) - hop, 178, t, look=look, tilt=.10 * math.exp(-4 * v) * math.cos(9 * v) - .10 * math.exp(-9 * v), seed=i, squash=math.exp(-11 * v))
    return zoom(im, t, (0, 1.03, .5, .5), (3.6, 1.05, .5, .5), (5.4, 1.12, .53, .47))

def s_stones(t):
    """heavy stones roll out of the right side, rock and lie still; the cub counts them"""
    im = alive.sway(part("number/parts/shore"), lambda x, y: ((2.2 * math.sin(t * 1.6 + y / 14) if 60 < y < 310 and x > 150 else 0) + (-7 * max(0, 1 - y / 330) * alive.gust(t, x) if x < 190 else 0), 0)); s = small(C, 158); h, w = s.shape[:2]; a, b = w / 2, h / 2; hits = (1.35, 2.75, 4.15); k = Ink(im); X = (440, 730, 1020); order = []
    for i, (x, e) in enumerate(zip(X, hits)):
        q = min(1, max(0, (t - e + 1.45) / 1.45)); d = (W + 260 - x) * (1 - q) ** 1.9
        if q <= 0: continue
        an = -d / (math.pi * (a + b) / 2) * math.pi * .98; an += settle(t, e - .02, .11, 1.5, 2.6); r = math.hypot(a * math.sin(an), b * math.cos(an)); order.append((x + d, an, r, e)); tr = x + d + 70
        if q > .1: k.line([(tr, 634), (min(W + 20, tr + 60 + 260 * q), 634)], (214, 186, 146), 7 * min(1, (W + 20 - tr) / 200) if tr < W else 1, a=120)
    k.done()
    for x, an, r, e in order: shadow(im, x, 634, 84, 9, .28); lay(im, s, T(x, 638 - r) @ R(an) @ T(-w / 2, -h / 2))
    for x, an, r, e in order: alive.puff(im, x + 50, 634, t - e + .12, .62, (206, 178, 138), seed=int(x), a=.6)
    j = sum(t > e for e in hits); tgt = X[min(2, max(0, j - 1))] if j else 900; pnt = max([key(t, (e - .1, 0), (e + .12, 1), (e + .75, 1), (e + 1.0, .25)) for e in hits]) ; joy = key(t, (4.7, 0), (4.9, 1)); nod = sum(.09 * max(0, 1 - ((t - e - .16) / .16) ** 2) for e in hits)
    cubby(im, 160, 655, 380, t, right=(160 + 74 + 105 * pnt, 505 - 90 * pnt - 12 * math.sin(t * 2) * pnt), front="r", pose={"_look": (1, .5), "_turn": 1, "_joy": joy > .5, "_open": max(.6 * joy, *[.55 * max(0, 1 - ((t - e - .2) / .2) ** 2) for e in hits]), "head": nod + .03, "body": (.03, 0, 0, 1, 1 - .4 * nod)})
    return zoom(im, t, (0, 1.03, .5, .5), (3.4, 1.03, .5, .5), (5.3, 1.07, .47, .62))

@once
def bitten(h):
    """the apple after one bite: a cream hollow with a wavy edge"""
    im = sprite(A).copy(); w, hh = im.size; k = 2; m = Image.new("L", (w * k, hh * k)); d = ImageDraw.Draw(m); n = Image.new("L", m.size); e = ImageDraw.Draw(n)
    for u, v, r in ((.00, .47, .15), (.05, .60, .15), (.00, .73, .13)):
        c = (u * w * k, v * hh * k); q = r * w * k; p = q + .085 * w * k; d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), fill=255); e.ellipse((c[0] - p, c[1] - p * .96, c[0] + p, c[1] + p * .96), fill=255)
    m, n = m.resize(im.size, Image.LANCZOS), n.resize(im.size, Image.LANCZOS); al = im.getchannel("A"); rim = ImageChops.subtract(n.filter(ImageFilter.MaxFilter(9)), n); im.paste((62, 40, 38), (0, 0), rim); im.paste((250, 234, 196), (0, 0), n); edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(9)), m); im.paste((70, 48, 42), (0, 0), edge); im.putalpha(ImageChops.multiply(al, ImageChops.invert(m))); return pre(fit(im, h))
def s_differ(t):
    """the apple is eaten, the bird flies off and comes back, the stone does not care"""
    im = paper().copy(); k = Ink(im); k.line([(60, 604), (1220, 604)], (196, 178, 146), 3); k.done(); bite = 1.05; o = key(t, (.35, 0), (.9, 1), (1.25, 1), (1.75, 0)); x = 250; ap = small(A, 116) if t < bite + .08 else bitten(116); chew = 0 if not 1.3 < t < 3.1 else .28 * (.5 - .5 * math.cos((t - 1.3) * 11)); tx, ty = x + 74 - 40 * o, 440 - 84 * o
    def hold(q): lay(q, ap, T(tx, ty) @ R(.10 - .25 * o) @ T(-ap.shape[1] / 2, -ap.shape[0] * .55))
    cubby(im, x, 610, 430, t, right=(tx + 22, ty + 46), front="r", hold=hold, pose={"_look": (.5, 1) if t < 2 else ((.9, -.6) if t < 4.9 else (1, .3)), "_open": max(.9 * key(t, (.6, 0), (.85, 1), (1.0, 1), (1.12, 0)), chew), "_joy": 1.15 < t < 2.0, "_turn": .25 + .6 * key(t, (2.2, 0), (2.5, 1)), "head": .05 * o + .02 * math.sin(t * 11) * (chew > .02)})
    # the bird: a small bend, up, a round and back to its place
    t0, t1 = 2.45, 5.0; X, F = 640, 606
    if t <= t0 or t >= t1:
        c = key(t, (t0 - .3, 0), (t0, 1)) if t <= t0 else 0; v = t - t1; tl = .10 * c if t <= t0 else -.10 * math.exp(-8 * v); shadow(im, X, F, 52, 8, .22); bird(im, X, F + 3, 190, t, look=.04 * math.sin(t * 1.3) - (.10 * key(t, (.9, 0), (1.1, 1), (1.8, 1), (2.0, 0))), tilt=tl + .06 * c, seed=1, squash=.9 * c if t <= t0 else math.exp(-11 * v))
    else:
        q = (t - t0) / (t1 - t0); e = alive.ease(q, 0, 1); an = 2 * math.pi * e; bx = X + 165 * math.sin(an) + 95 * (1 - math.cos(an)); by = F - 215 * (1 - math.cos(an)) * .98; vx = math.cos(an); tl = -.45 * math.sin(an) if vx > 0 else .25 * math.sin(an); air = min(1, 1 - (t - t0) / .3 if t < t0 + .3 else 0) + max(0, 1 - (t1 - t) / .3); sh = max(0, 1 - (F - by) / 330); shadow(im, bx, F, 52 * (.5 + .5 * sh), 8, .22 * sh)
        flip = .30 <= q <= .74
        if flip: m = im.transpose(Image.FLIP_LEFT_RIGHT); bird(m, W - bx, by + 3, 190, t, fly=True, tilt=.10, seed=1); im = m.transpose(Image.FLIP_LEFT_RIGHT)
        else: bird(im, bx, by + 3, 190, t, fly=True, squash=min(1, air), tilt=tl * .7 - .55 * (1 - min(1, (t - t0) / .22)) - .55 * (1 - min(1, (t1 - t) / .3)), seed=1)
    s = small(C, 170); shadow(im, 1010, 606, 96, 9, .28); thing(im, s, 1010, 610); k = Ink(im); q = alive.ease(t, 4.4, 6.0); lx, ly = 1010 + 30 * math.sin(4.2 * (1 - q) * 2) * (1 - q) + 60 * (1 - q), 150 + (442 - 150) * q; an = 1.5 * (1 - q) * math.sin(q * 11) + .1
    if t > 4.3: c_, s_ = math.cos(an), math.sin(an); P_ = lambda u, v: (lx + u * c_ - v * s_, ly + u * s_ + v * c_); k.poly(closed([P_(-24, 0), P_(-8, -9), P_(12, -8), P_(26, 0), P_(12, 7), P_(-8, 8)], 5), (168, 186, 96), w=2).line([P_(-32, 1), P_(20, 0)], (92, 104, 58), 1.6)
    k.done(); return zoom(im, t, (0, 1.22, .28, .62), (1.9, 1.22, .28, .62), (2.7, 1.03, .5, .5), (4.6, 1.03, .5, .5), (6.4, 1.07, .53, .62))

PC = (190, 440, 690); ROWS = ((A, 140, 130), (B, 360, 140), (C, 580, 112))
def s_pairs(t):
    """every apple gets its bird and its stone; the cub leads the lines"""
    im = paper().copy(); k = Ink(im); t0 = [.7 + 1.75 * i for i in range(3)]; tip = None
    for i, x in enumerate(PC):
        for j, (y0, y1) in enumerate(((212, 282), (438, 516))):
            a, b = t0[i] + .62 * j, t0[i] + .48 + .62 * j; q = ease(t, a, b)
            if q > 0: k.line([(x, y0), (x, y0 + (y1 - y0) * q)], (198, 128, 60), 7)
    k.done(); bump = lambda e: 13 * max(0, 1 - ((t - e - .13) / .13) ** 2) + (4 * max(0, 1 - ((t - e - .34) / .08) ** 2))
    for i, x in enumerate(PC):
        e1, e2 = t0[i] + .45, t0[i] + 1.08; h1 = bump(e1); thing(im, small(A, 130), x, 205 - bump(e1) - bump(e2) * .5, settle(t, e1 + .26, .06, 2.4, 3)); fl = 0; h2 = bump(e1) * .6 + bump(e2); bird(im, x + 6, 430 - h2, 140, t, look=-.07 * key(t, (e1 - .3, 0), (e1, 1), (e1 + .3, 0)) + .08 * key(t, (e1 + .3, 0), (e2, 1), (e2 + .4, 0)), seed=i, wind=False); thing(im, small(C, 112), x, 636, settle(t, e2, .035, 3, 5))
    i = min(2, max(0, int((t - t0[0] + .35) / 1.75))); u = t - t0[i]; ty = key(u, (-.35, 520 if i else 215), (0, 215), (.48, 300), (.62, 430), (1.1, 520)); joy = key(t, (5.75, 0), (5.95, 1)); act = 1 - joy; sx, sy = 985, 470; dx, dy = PC[i] - sx, ty - sy; d = math.hypot(dx, dy * 1.5); px, py = sx - 30 + dx / d * 118, sy + dy * 1.5 / d * 118; cx = 1050
    left = (px * act + (cx - 150) * joy, py * act + (430 - 26 * math.sin((t - 5.8) * 9) * joy) * joy); hop = joy * 22 * abs(math.sin((t - 5.75) * 5.2)) * math.exp(-.7 * max(0, t - 5.75))
    cubby(im, cx, 676 - hop, 420, t, left=left, right=go(resting(cx, 676 - hop, 420, 1), (cx + 150, 430 + 26 * math.sin((t - 5.8) * 9)), joy), front="" if joy > .5 else "", pose={"_look": (-1, max(-1, min(1, (ty - 360) / 200))), "_turn": -1 * act, "_joy": joy > .5, "_open": .8 * joy + .4 * act * max(0, 1 - (u / .25) ** 2), "head": -.04 * act + .02 * (ty - 360) / 200 * -1}, lean=-.03 * act)
    return zoom(im, t, (0, 1.02, .5, .5), (5.6, 1.02, .5, .5), (7, 1.05, .52, .5))

def three(cx, cy, r):
    """the sign 3 the way it is written: from the top left, two arcs to the right"""
    p = [(cx + r * .92 * math.cos(a), cy - r + r * .92 * math.sin(a)) for a in [math.radians(-150 + 6 * i) for i in range(41)]]; q = [(cx + r * 1.12 * math.cos(a), cy + r * 1.03 + r * 1.12 * math.sin(a)) for a in [math.radians(-96 + 6 * i) for i in range(43)]]
    return p + q
RED, D3 = (222, 106, 66), three(560, 352, 128)
def brush_at(t):
    """where the tip of the brush is and how far the sign is written"""
    q = key(t, (1.5, 0), (3.0, .49), (3.15, .49), (4.9, 1)); tip = along(D3, q); on = key(t, (1.1, 0), (1.5, 1), (4.95, 1), (5.3, 0)); rest = (735, 150); return q, (tip[0] * on + rest[0] * (1 - on), tip[1] * on + rest[1] * (1 - on) - 26 * math.sin(math.pi * on) * (on < 1)), on
def paw_at(t): _, (x, y), on = brush_at(t); py = 452 + (y - 400) * .42; dy = py - y; return x + math.sqrt(max(900, 290 ** 2 - dy * dy)), py
def s_digit(t):
    """the cub writes the sign with a big brush"""
    im = paper().copy(); a = 1 - .55 * ease(t, .4, 1.4)
    for (n, _, h), y in zip(ROWS, (170, 370, 560)):
        for i in range(3): put(im, fit(sprite(n, ((639, 572),)) if n == B else sprite(n), round(h * .68)), 88 + 104 * i, y, a)
    q, tip, on = brush_at(t); pts = cut(D3, q) if q > 0 else []
    if q > .004: k = Ink(im); k.line(pts, INK, 53).line(pts, RED, 46).done()
    if q > .02 and t < 6: k = Ink(im); d = tip; wet = 1 - ease(t, 4.9, 5.9); k.line(cut(D3[::-1], 0) if False else pts[-min(6, len(pts)):], (238, 140, 98), 16 * wet + .5); k.done()
    px, py = paw_at(t); cx = alive.follow(lambda s: paw_at(s)[0] + 122, t, 12, .85, 1.2); sp = (paw_at(t + .1)[0] - paw_at(t - .1)[0]) / .2; step = cx / 46; joy = key(t, (5.3, 0), (5.5, 1)); ux, uy = (px - tip[0]) / 290, (py - tip[1]) / 290; nx, ny = -uy, ux
    def hold(o):
        k = Ink(o); L = lambda a, b: (tip[0] + ux * a + nx * b, tip[1] + uy * a + ny * b); k.poly([L(52, -8), L(345, -6), L(351, 0), L(345, 6), L(52, 8)], (196, 148, 92), w=2.5); k.poly([L(44, -17), L(74, -11), L(74, 11), L(44, 17)], (176, 180, 184), w=2.5); k.poly(closed([L(-2, 0), L(14, -15), L(44, -17), L(44, 17), L(14, 15)], 6), RED, w=2.5); k.done()
    cubby(im, cx, 676 - 20 * joy * abs(math.sin((t - 5.3) * 5.5)) * math.exp(-.8 * max(0, t - 5.3)), 420, t, left=(px, py), right=go(resting(cx, 676, 420, 1), (cx + 125, 430 + 24 * math.sin((t - 5.3) * 9)), joy), front="l", hold=hold, step=step, stride=min(1, abs(sp) / 160), pose={"_look": (-1, max(-1, min(1, (tip[1] - 380) / 180))) if joy < .5 else (0, 0), "_turn": -1 + joy, "_joy": joy > .5, "_open": .8 * joy + .12 * (on > .5) * (1 - joy), "head": -.05 * (1 - joy)})
    return zoom(im, t, (0, 1.02, .5, .5), (1.2, 1.02, .5, .5), (3, 1.05, .48, .52), (4.9, 1.05, .48, .52), (6.2, 1.03, .5, .5))

def s_cubs(t):
    """one, two, three: every tracker nods and laughs in turn"""
    im = alive.sway(world("cubs"), lambda x, y: (-3.0 * alive.gust(t, x) * max(0, min(1, (y - 520) / 160)) if y > 500 else -3 * max(0, 1 - y / 300) * (alive.gust(t, x) - .4), 0)); im = alive.shade(im, t, .07); shadow(im, 640, 684, 215, 10, .26); r = trio(); pose = {"tail0": .07 * math.sin(t * 1.6), "tail1": -.07 * math.sin(t * 1.4 + 1), "body": (0, 0, 0, 1 - .004 * math.sin(t * 2), 1 + .006 * math.sin(t * 2))}
    for i in range(3): e = .7 + .85 * i; u = t - e; pose[f"head{i}"] = (.02 * math.sin(t * 1.1 + i * 2) + settle(t, e, .07 * (-1) ** i, 1.6, 2.4), 0, -14 * max(0, 1 - ((u - .2) / .2) ** 2)); pose[f"_joy{i}"] = key(t, (e, 0), (e + .18, 1), (3.7 + .1 * i, 1), (3.95 + .1 * i, 0)); pose[f"_turn{i}"] = 1.0 * (1, 0, -1)[i] * key(t, (.1, 0), (.4, 1), (3.6, 1), (4.0, 0)); pose[f"_lid{i}"] = blink(t, .15 + i * .1, 4.4 + .12 * i)
    r.draw(im, r.root(640, 688, 430), pose); k = Ink(im); alive.leaves(k, t, 5, 8, area=(0, 40, W, 660)); k.done(); return zoom(im, t, (0, 1.12, .5, .6), (3.4, 1.34, .5, .66), (5, 1.36, .5, .66))
SHOTS = {f"number/{k}": v for k, v in dict(apples=s_apples, birds=s_birds, stones=s_stones, differ=s_differ, pairs=s_pairs, digit=s_digit, cubs=s_cubs).items()}
POSTER = {"number": "digit"}
AI = {}                                                                                                     # everything is drawn here
