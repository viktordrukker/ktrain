"""What a number is. Three apples, three birds, three stones: different things, equally many; then the sign 3."""
import math
from kit import *
A, B, C = "number/parts/apple", "number/parts/bird", "number/parts/stone"
def pic(n): return sprite(n, ((639, 572),)) if n == B else sprite(n)          # the white between the legs of the bird goes away too
COL = (330, 640, 950)
def come(im, s, x, foot, t, at):
    """a thing settles on its place softly"""
    q = ease(t, at, at + .7)
    if q <= 0: return im
    if q >= 1: shadow(im, x, foot - 4, s.width * .40, 9, .24)
    return put(im, s, x, foot - s.height / 2 - 26 * (1 - q), q)
def s_apples(t):
    im = part("number/parts/table").copy(); s = fit(sprite(A), 230)
    for i, x in enumerate(COL): come(im, s, x, 610, t, .3 + 1.2 * i)
    return camera(im, 1.03)
@once
def bough():
    """the row where the top edge of the branch lies in each of the three places"""
    a = np.asarray(part("number/parts/branch").convert("L"), "float32"); o = []
    for x in COL:
        c = a[250:470, x - 20:x + 20].mean(1); c = np.convolve(c, np.ones(5) / 5, "same"); g = c[2:-8] - c[8:-2]; o.append(250 + 5 + int(g.argmax()))
    return o
def s_birds(t):
    im = part("number/parts/branch").copy(); s = fit(pic(B), 190); ys = bough()
    for i, x in enumerate(COL):
        q = ease(t, .3 + 1.2 * i, 1.2 + 1.2 * i)
        if q > 0: put(im, s, x - 60 * (1 - q), ys[i] + 8 - s.height / 2 - 70 * (1 - q) + (2 * math.sin(2.2 * t + i * 2) if q >= 1 else 0), min(1, q * 1.6))
    return camera(im, 1.03)
def s_stones(t):
    im = part("number/parts/shore").copy(); s = fit(sprite(C), 165)
    for i, x in enumerate(COL): come(im, s, x, 610, t, .3 + 1.1 * i)
    return camera(im, 1.03)
def s_differ(t):
    im = paper().copy()
    for i, (n, h) in enumerate(((A, 270), (B, 270), (C, 210))): come(im, fit(pic(n), h), (270, 640, 1010)[i], 510, t, .2 + 1.3 * i)
    return camera(im, 1.03)
ROWS = ((A, 140, 130), (B, 360, 140), (C, 580, 112))
def rows(im, a=1.):
    for n, y, h in ROWS:
        for x in COL: put(im, fit(pic(n), h), x, y, a)
    return im
def s_pairs(t):
    im = paper().copy(); k = Ink(im)
    for i, x in enumerate(COL):
        for j, (y0, y1) in enumerate(((218, 280), (440, 514))):
            q = ease(t, .8 + 1.4 * i + .5 * j, 1.4 + 1.4 * i + .5 * j)
            if q > 0: k.line([(x, y0), (x, y0 + (y1 - y0) * q)], (198, 128, 60), 7)
    k.done(); return camera(rows(im), 1.02)
def three(cx, cy, r):
    """the sign 3 the way it is written: from the top left, two arcs to the right"""
    p = [(cx + r * .92 * math.cos(a), cy - r + r * .92 * math.sin(a)) for a in [math.radians(-150 + 6 * i) for i in range(41)]]; q = [(cx + r * 1.12 * math.cos(a), cy + r * 1.03 + r * 1.12 * math.sin(a)) for a in [math.radians(-96 + 6 * i) for i in range(43)]]
    return p + q
def s_digit(t):
    im = paper().copy(); a = 1 - .62 * ease(t, .4, 1.4)
    for (n, _, h), y in zip(ROWS, (150, 360, 570)):
        for i in range(3): put(im, fit(pic(n), round(h * .8)), 130 + 135 * i, y, a)
    q = ease(t, 1.4, 4.2)
    if q > 0: k = Ink(im); p = cut(three(850, 350, 130), q); k.line(p, INK, 53).line(p, (222, 106, 66), 46).done()
    return camera(im, 1.02)
def s_cubs(t): return drift(stand(world("cubs").copy(), hero("cubs-calm", 430), 640, 684), t, z=(1.03, 1.08), b=(.5, .56))
SHOTS = {f"number/{k}": v for k, v in dict(apples=s_apples, birds=s_birds, stones=s_stones, differ=s_differ, pairs=s_pairs, digit=s_digit, cubs=s_cubs).items()}
POSTER = {"number": "digit"}
AI = {"number/cubs": "Three red panda cubs in vests stand together on a forest meadow, they blink and look around quietly. The grass moves a little in the wind."}
