"""One ground for the whole finale: the front edge is our forest turf, from it the glade goes back into the distance, and the house, the fence and the path stand on it.
python glade.py jobs <work> <forest> : in/glade.png, glade.json     python glade.py join <work> <forest> : home/home-1.webp, home-1-open.webp, glade-more.webp, points
Coordinates: x, y of ground-top.webp (its turf begins at y 50); the glade goes up above it."""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import door
W, F = sys.argv[2:4]; W = os.path.abspath(W); WD = 2048; TOP, BOT = -400, 176; HX, HY = 350, -880; FAR = -215   # painted band; where the house picture lies; the far edge
LIL = (200, 168, 240); INK = (74, 60, 50); G = np.array(Image.open(f"{F}/ground-top.webp").convert("RGBA"))
step = lambda a, b, x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def far(x):   # the side of the glade goes straight back to the far edge, like the side of a table top
    x = np.asarray(x, float); d = 52 + (FAR - 52) * (x - 70) / 390.; k = 14.; f = FAR + 3 * np.sin(x / 83.); return np.minimum(52, k * np.logaddexp(d / k, f / k))
# bushes along the side, smaller and smaller, and a low row far away: x, y of the foot, half width, height
SIDE = [(118, 44, 62, 74), (196, -8, 50, 62), (262, -52, 41, 52), (318, -90, 34, 44), (366, -122, 28, 37), (408, -150, 24, 31), (446, -174, 20, 27)]
# the house without its old lawn: roof, walls, bushes, step (coordinates of the house picture)
HOUSE = [(262, 30), (1014, 30), (1014, 415), (930, 415), (930, 700), (972, 740), (970, 790), (900, 800), (850, 792), (760, 786), (744, 801), (530, 801), (528, 776), (440, 788), (380, 800), (312, 792), (302, 750), (346, 712), (346, 516), (300, 404), (262, 404)]
def mask(poly, w, h, grow=0):
    im = Image.new("L", (w, h)); ImageDraw.Draw(im).polygon(poly, fill=255); m = np.array(im); return cv2.dilate(m, np.ones((grow, grow), np.uint8)) if grow > 0 else cv2.erode(m, np.ones((-grow, -grow), np.uint8)) if grow else m
def house(pic):
    """picture of the house -> RGBA without lawn and old fence"""
    from forestcut import matte
    p = np.array(pic); a = matte(p); m = mask(HOUSE, p.shape[1], p.shape[0]); a[..., 3] = np.minimum(a[..., 3], m)
    f = p.astype(int); fence = (f.min(2) > 205); side = np.zeros(m.shape, bool); side[680:800, 262:353] = 1; side[680:800, 928:1014] = 1
    lawn = (f[..., 1] > 205) & (f[..., 2] < 170); low = np.zeros(m.shape, bool); low[735:] = 1; a[..., 3][(side & fence) | (low & lawn)] = 0
    return a
# painted things we already have: bushes by the wall of the house, tufts of the forest turf (x0, y0, x1, y1)
BUSH = [(300, 716, 432, 801, 366, 764), (840, 716, 976, 800, 907, 764)]; TUFT = [(560, 78, 622, 113), (1090, 66, 1188, 106), (948, 80, 1012, 112), (1204, 76, 1290, 110), (836, 78, 905, 116), (505, 88, 540, 113), (1610, 76, 1668, 108), (240, 84, 272, 104), (690, 64, 716, 84), (1738, 62, 1766, 80)]
def bushes():
    """each bush as a cut-out with an irregular grassy foot"""
    R = []; p = np.array(Image.open(f"{W}/raw/f-home-1-5.png").convert("RGB"))
    for x0, y0, x1, y1, mx, my in BUSH:
        c = p[y0:y1, x0:x1]; f = c.astype(int); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); an = np.arctan2(yy - my, xx - mx); r = np.sqrt(((xx - mx) / 62) ** 2 + ((yy - my) / 38) ** 2); m = (r < 1 + .035 * np.sin(an * 11) + .03 * np.sin(an * 17 + 1)).astype(np.uint8)
        pale = (f.min(2) > 176) & (r > .8); m[cv2.dilate(pale.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0; n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8) * 255; R.append(np.dstack([c, cv2.GaussianBlur(m, (0, 0), .7)]))
    return R
def lay(b, c, x, y, w, flip=False, tone=None, pale=0.):
    """puts a cut-out c with its foot in the middle at x, y (sketch coordinates), width w"""
    if flip: c = c[:, ::-1]
    z = w / c.shape[1]; c = cv2.resize(c, (max(2, round(w)), max(2, round(c.shape[0] * z))), interpolation=cv2.INTER_AREA).astype(np.float32); c[..., :3] = c[..., :3] * (1 - pale) + np.array((196, 208, 178)) * pale; x0, y0 = round(x - c.shape[1] / 2), round(y - TOP - c.shape[0]); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + c.shape[1], b.shape[1]), min(y0 + c.shape[0], b.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    c = c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = c[..., 3:] / 255; z = b[Y0:Y1, X0:X1].astype(np.float32); b[Y0:Y1, X0:X1] = z * (1 - a) + c[..., :3] * a
def shade(b, x, y, w, t, k):
    """soft shadow on the grass: multiplied ellipse"""
    yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]].astype(np.float32); e = np.clip(1.25 - np.sqrt(((xx - x) / w) ** 2 + ((yy + TOP - y) / t) ** 2), 0, 1)[..., None]; b[:] = (b * (1 - k * np.minimum(e * 1.6, 1) * (1 - np.array((.62, .74, .60))))).astype(np.uint8)
OFF = 1848
def tufts(b, rng, plain=False):
    """the tufts of our own turf, multiplied onto the meadow, small far away"""
    R = []
    for x0, y0, x1, y1 in TUFT:
        c = G[y0:y1, x0:x1, :3].astype(np.float32); bg = np.percentile(c, 82, axis=(0, 1)); q = np.clip(c / bg, 0, 1); g = q.min(2); m = cv2.GaussianBlur((g < .86).astype(np.float32), (0, 0), 1.); h = c.shape[0]; fade = np.clip((h - 1 - np.arange(h)) / 7., 0, 1)[:, None] * np.clip(np.minimum(np.arange(c.shape[1]), c.shape[1] - 1 - np.arange(c.shape[1])) / 5., 0, 1)[None]; R.append(1 - (1 - q) * (np.clip(m * 1.3, 0, 1) * fade)[..., None])
    P = sorted([(rng.uniform(0, 1) ** .8, rng.uniform(90, WD - 10)) for _ in range(170)])
    for u, x in P:
        e = float(far(x + OFF * plain)); y = e + 14 + (84 - e) * u
        if y > 84 or not plain and (HX + 300 < x < HX + 980 and y < -60): continue
        t = (y + 84) / 176.; 
        if not plain and -.05 < t and HX + 637 - 118 - 160 * t < x < HX + 637 + 118 + 200 * t: continue
        q = R[rng.integers(len(R))]; z = .30 + .62 * np.clip((y - FAR) / (90 - FAR), 0, 1); q = cv2.resize(q if rng.random() < .5 else q[:, ::-1], None, fx=z, fy=z, interpolation=cv2.INTER_AREA); h, w = q.shape[:2]; X0, Y0 = int(x - w / 2), int(y - TOP - h)
        if X0 < 0 or X0 + w > WD or Y0 < 0: continue
        v = .55 + .45 * np.clip((y - FAR) / (90 - FAR), 0, 1); b[Y0:Y0 + h, X0:X0 + w] = b[Y0:Y0 + h, X0:X0 + w] * (1 - (1 - q) * v)
def closed(): return door.put(Image.open(f"{W}/raw/f-home-1-5.png").convert("RGB"), Image.open(f"{W}/raw/d-shut.png"))
def sketch():
    S = 2; h = BOT - TOP; im = Image.new("RGB", (WD * S, h * S), LIL); d = ImageDraw.Draw(im); q = lambda P: [(x * S, (y - TOP) * S) for x, y in P]; X = np.arange(0, WD + 8, 8); Y = far(X)
    a = np.array(im).astype(np.float32); yy, xx = np.mgrid[0:h * S, 0:WD * S].astype(np.float32); y, x = yy / S + TOP, xx / S; e = far(x[0])[None]; t = np.clip((y - e) / (95 - e), 0, 1)[..., None]
    col = np.array((176, 192, 142)) * (1 - t) + np.array((226, 223, 156)) * t; col = np.where(t < .5, np.array((176, 192, 142)) * (1 - 2 * t) + np.array((203, 212, 146)) * 2 * t, np.array((203, 212, 146)) * (2 - 2 * t) + np.array((228, 224, 158)) * (2 * t - 1)); a = np.where((y > e)[..., None], col, a); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4); cx = HX + 637
    for i in range(70):   # flat darker strokes: long and low far away, wider near
        x = rng.uniform(60, WD - 20); e = float(far(x)); u = rng.uniform(.12, .8); y = e + (95 - e) * u; w = 24 + 75 * u; d.ellipse([v * S for v in (x - w, y - TOP - 3 - 5 * u, x + w, y - TOP + 3 + 5 * u)], fill=(196, 207, 140) if u > .4 else (168, 188, 136))
    L = [(cx - 104 - 150 * u - 60 * u ** 3, -84 + 176 * u) for u in np.linspace(0, 1, 24)]; R = [(cx + 104 + 190 * u + 90 * u ** 3, -84 + 176 * u) for u in np.linspace(0, 1, 24)]
    d.polygon(q(L + R[::-1]), fill=(236, 218, 172)); d.line(q(L), fill=INK, width=2); d.line(q(R), fill=INK, width=2)
    for x0, x1 in ((520, HX + 356), (HX + 924, 1800)):   # the fence stands on the same ground, in front of its far part
        by = -112; d.rectangle(q([(x0, by - 60), (x1, by - 47)])[0] + q([(x0, by - 60), (x1, by - 47)])[1], fill=(240, 228, 206), outline=INK, width=3)
        for x in np.arange(x0 + 14, x1 - 10, 46): d.rounded_rectangle(q([(x, by - 88)])[0] + q([(x + 20, by)])[0], 12, fill=(240, 228, 206), outline=INK, width=3)
    b = np.array(im.resize((WD, h), 3)); BU = bushes(); wash = cv2.GaussianBlur(rng.standard_normal((h // 6 + 1, WD // 26 + 1)).astype(np.float32), (0, 0), 1.1); wash = cv2.resize(wash / wash.std(), (WD, h), interpolation=cv2.INTER_CUBIC)[..., None]; land = (np.mgrid[0:h, 0:WD][0] + TOP > far(np.arange(WD))[None])[..., None]; sand = ((b[..., 0] > 228) & (b[..., 2] > 165) & (b[..., 1] < 222))[..., None]; b = np.clip(b * (1 + land * (1 - .75 * sand) * wash * np.array((.045, .026, .05))), 0, 255).astype(np.uint8)
    for i, x in enumerate(list(range(452, 740, 27)) + list(range(1262, WD + 30, 27))): lay(b, BU[i * 7 % 3 % 2], x, FAR + 12 + 2 * np.sin(x), 48 + 14 * np.sin(x * 1.7), i % 2, pale=.5)
    for x in np.arange(534, HX + 340, 46): shade(b, x + 20, -111, 26, 6, .8)
    for x in np.arange(HX + 938, 1790, 46): shade(b, x + 20, -111, 26, 6, .8)
    shade(b, HX + 650, -92, 372, 22, .9); tufts(b, rng)
    for i, (x, y, w, t) in enumerate(SIDE[::-1]): shade(b, x + w * .5, y - 2, w * 1.25, 4 + w * .1, .9); lay(b, BU[i % 2], x, y + 3, 2.25 * w, i % 3 == 1, pale=.30 * (1 - i / 6))
    for x in np.arange(534, 1800, 46):   # grass at the foot of the fence
        if not HX + 300 < x < HX + 930: c = G[78:113, 560:622]; m = np.clip((.80 - (c[..., :3].astype(np.float32) / np.percentile(c[..., :3], 82, axis=(0, 1))).min(2)) * 9, 0, 1) * 255; lay(b, np.dstack([c[..., :3], m.astype(np.uint8)]), x + 10 + 5 * np.sin(x), -106, 42, x % 4 < 2)
    g = G[:BOT]; al = g[..., 3:] / 255.; k = np.zeros((BOT, WD), np.float32); yy, xx = np.mgrid[0:BOT, 0:WD].astype(np.float32); k = np.maximum(step(78, 104, yy), 1 - step(8, 56, xx))[..., None]; z = b[-TOP:].astype(np.float32); own = g[..., :3] * al + np.array(LIL) * (1 - al); b[-TOP:] = z * (1 - k) + own * k
    H = house(Image.fromarray(closed())); y0 = TOP - HY; c = H[y0:y0 + h]; z = b[:c.shape[0], HX:HX + H.shape[1]].astype(np.float32); al = c[..., 3:] / 255.; b[:c.shape[0], HX:HX + H.shape[1]] = z * (1 - al) + c[..., :3] * al
    return Image.fromarray(b)
def more_sketch(pic):
    """second sheet of the same glade: its first 200 px are the painted end of the first one"""
    h = BOT - TOP; rng = np.random.default_rng(9); X = np.arange(WD) + OFF; yy = np.mgrid[0:h, 0:WD][0] + TOP; e = far(X)[None]; t = np.clip((yy - e) / (95 - e), 0, 1)[..., None]; c = lambda *v: np.array(v, float)
    col = np.where(t < .5, c(176, 192, 142) * (1 - 2 * t) + c(203, 212, 146) * 2 * t, c(203, 212, 146) * (2 - 2 * t) + c(228, 224, 158) * (2 * t - 1)); land = (yy > e)[..., None]; wash = cv2.GaussianBlur(rng.standard_normal((h // 6 + 1, WD // 26 + 1)).astype(np.float32), (0, 0), 1.1); wash = cv2.resize(wash / wash.std(), (WD, h), interpolation=cv2.INTER_CUBIC)[..., None]
    b = np.where(land, col * (1 + wash * np.array((.045, .026, .05))), np.array(LIL)).clip(0, 255).astype(np.uint8); BU = bushes()
    for i, x in enumerate(range(0, WD + 30, 27)): lay(b, BU[i * 7 % 3 % 2], x, FAR + 12 + 2 * np.sin(x), 48 + 14 * np.sin(x * 1.7), i % 2, pale=.5)
    for x, y, w, k in ((620, -120, 84, .2), (700, -112, 66, .2), (1330, -126, 78, .22), (1790, -96, 104, .12), (1880, -84, 82, .12)): shade(b, x + w * .2, y - 2, w * .62, 6, .9); lay(b, BU[int(x) % 3 % 2], x, y + 3, w, x % 4 == 0, pale=k)
    tufts(b, rng, True); gg = np.roll(G, -OFF, 1)[:BOT]; al = gg[..., 3:] / 255.; k = step(78, 104, np.mgrid[0:BOT, 0:WD][0])[..., None]; b[-TOP:] = b[-TOP:] * (1 - k) + (gg[..., :3] * al + np.array(LIL) * (1 - al)) * k
    old = pic[TOP - HY:BOT - HY, OFF:].astype(np.float32); old = old[..., :3] * old[..., 3:] / 255 + np.array(LIL) * (1 - old[..., 3:] / 255); n = old.shape[1]; k = (1 - step(150, n, np.arange(n)))[None, :, None]; b[:, :n] = old * k + b[:, :n] * (1 - k); return Image.fromarray(b)
T = ("This is an unfinished wide drawing for a children's picture book: a little old house at the edge of a forest stands on a broad open glade. The glade is one single continuous ground seen in perspective: it begins at the turf edge at the bottom with grass blades hanging over the dark earth, and goes back evenly into the distance behind the house and behind the fence. "
 "The bushes get smaller and smaller along the left side and far away. The still unfinished meadow, the flat sandy path and the flat cream picket fence are still a rough sketch: finish them exactly in place, in the same manner as the finished parts: thin delicate dark-brown ink lines, soft transparent watercolour washes, muted yellow-green grass, a few small tufts and tiny white and pink flowers, smaller towards the distance. Grass tufts grow at the foot of the house, of the bushes, of the step and of every fence picket, with a soft shade on the grass, so that all stands firmly on the same ground. The path runs from the stone step towards us, gets wider and melts softly into the grass. "
 "No second lawn, no island, no border line across the meadow. The house, the bushes and the earth stay as they are. The plain lilac background above the meadow stays completely flat and empty. No people, no text.")
EASY = ("Edit image 1, a wide watercolour and ink drawing of a little old house on a broad open glade. Keep the whole drawing, every thing at its place, the same size and the same colours. Only unite it: paint the meadow with lively transparent watercolour washes and fine paper grain in the same muted yellow-green, give the sandy path soft uneven grassy edges, a few small pebbles and light brush marks, give the white picket fence thin ink lines and wood grain, join every bush to the ground with grass blades at its foot, add a few tiny white and pink meadow flowers. "
 "One single continuous ground. The plain lilac background stays flat and empty. No people, no text.")
if __name__ == "__main__" and sys.argv[1] == "jobs":
    s = sketch(); s.save(f"{W}/in/glade.png"); json.dump([dict(id=f"glade-{n}", w=s.width, h=s.height, seed=n, ref=[f"{W}/in/glade.png"], prompt=T) for n in (5, 6)] + [dict(id='glade-7', w=s.width, h=s.height, seed=5, ref=[f'{W}/in/glade.png'], prompt=EASY)], open(f"{W}/glade.json", "w"), indent=1)
def tone(p, sk, gy):
    """one colour for one ground: broad tones come from our own turf, strokes and grain from the painting"""
    lil = ((sk - np.array(LIL)) ** 2).sum(2) < 900; lilp = (p[..., 2] > p[..., 1] + 14) & (gy < 60); ok = (~(lil | cv2.dilate(lilp.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool))).astype(np.float32); bl = lambda i, r: cv2.GaussianBlur(i * ok[..., None], (0, 0), r) / np.maximum(cv2.GaussianBlur(ok, (0, 0), r), 1e-3)[..., None]
    q = .35 * bl(sk, 9) / np.maximum(bl(p, 9), 1) + .65 * bl(sk, 34) / np.maximum(bl(p, 34), 1); near = np.clip((gy + 215) / 300, 0, 1)[..., None]; t = p * np.clip(q, .6, 1.25); m = t.mean(2, keepdims=True); t = m + (t - m) * (1.06 + .16 * near); return np.where(ok[..., None] > 0, t, p)
def join(name):
    from forestcut import matte
    h = BOT - TOP; sk = np.array(sketch()).astype(np.float32); p = np.array(Image.open(f"{W}/raw/{name}.png").convert("RGB").resize((WD, h), 3)).astype(np.float32); H = TOP - HY   # H: rows of the house picture above the painted band
    shut = closed(); hs = house(Image.fromarray(shut)); hw = hs.shape[1]; op = door.lit(door.put(Image.open(f"{W}/raw/f-home-1-5.png").convert("RGB"), door.opened(Image.open(f"{W}/raw/d-shut.png"), Image.open(f"{W}/raw/d-open.png"))))
    gray = lambda i: cv2.cvtColor(i.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32); s0 = (slice(0, 260), slice(HX + 340, HX + 930)); (dx, dy), r = cv2.phaseCorrelate(gray(sk[s0]), gray(p[s0]), cv2.createHanningWindow((590, 260), cv2.CV_32F)); print("shift", round(dx, 2), round(dy, 2), round(r, 2))
    if abs(dx) < 12 and abs(dy) < 12: p = cv2.warpAffine(p, np.float32([[1, 0, -dx], [0, 1, -dy]]), (WD, h), borderMode=cv2.BORDER_REPLICATE)
    yy, xx = np.mgrid[0:h, 0:WD].astype(np.float32); gy = yy + TOP; out = []
    p = tone(p, sk, gy)
    wall = np.array([(300, 0), (985, 0), (985, 415), (926, 415), (926, 690), (900, 742), (716, 742), (716, 771), (554, 771), (554, 742), (380, 742), (352, 690), (352, 415), (300, 415)]); wm = mask([tuple(v) for v in wall], hw, hs.shape[0]).astype(np.float32) / 255
    step_m = mask([(534, 760), (742, 760), (744, 786), (530, 786)], hw, hs.shape[0]).astype(np.float32) / 255; wm = cv2.GaussianBlur(np.maximum(wm, step_m), (0, 0), 2)   # wall and step stay ours, the bushes' feet are the new ones
    own = np.maximum(step(84, 108, gy), 1 - step(4, 40, xx)); cut = matte(p.clip(0, 255).astype(np.uint8)).astype(np.float32); cut[gy > 70, 3] = 255
    for pic in (shut, op):
        full = np.zeros((G.shape[0] - HY, WD, 4), np.float32); Y = TOP - HY; A = cut.copy(); g = np.zeros_like(A); g[-TOP:] = G[:BOT]
        pre = A[..., :3] * A[..., 3:] / 255 * (1 - own[..., None]) + g[..., :3].astype(np.float32) * g[..., 3:] / 255 * own[..., None]; al = A[..., 3] * (1 - own) + g[..., 3] * own; full[Y:Y + h] = np.dstack([pre / np.maximum(al / 255, 1e-3)[..., None], al]); full[Y + h:] = G[BOT:]
        q = hs.astype(np.float32); q[..., :3] = np.where((hs[..., 3:] > 250), pic, hs[..., :3]); w = np.ones(hs.shape[:2], np.float32); w[H:] = 0; w = np.maximum(w, wm * (np.arange(hs.shape[0])[:, None] >= H)); a = q[..., 3] * w; z = full[:hs.shape[0], HX:HX + hw]; b = a / 255; o = b + z[..., 3] / 255 * (1 - b)
        z[..., :3] = (q[..., :3] * b[..., None] + z[..., :3] * (z[..., 3] / 255 * (1 - b))[..., None]) / np.maximum(o, 1e-3)[..., None]; z[..., 3] = o * 255
        if pic is op:   # the light of the room on the step and the path
            Yy, Xx = np.mgrid[0:full.shape[0], 0:WD].astype(np.float32); gl = np.exp(-((Xx - HX - 636) / (95 + .5 * np.clip(Yy - 772, 0, 200))) ** 2 - (np.clip(Yy - 772, 0, None) / 110.) ** 2) * (Yy >= 772); full[..., :3] = 255 - (255 - full[..., :3]) * (1 - .32 * gl[..., None] * np.array((1., .78, .3)))
        out.append(full.clip(0, 255).astype(np.uint8))
    return out
if __name__ == "__main__" and sys.argv[1] == "join":
    pics = join(sys.argv[4]); J = f"{F}/beasts.json"; P = json.load(open(J)); P["home"] = {}
    for n, f in zip(("home-1", "home-1-open"), pics):
        for Q in (88,): Image.fromarray(f).save(f"{F}/home/{n}.webp", quality=Q, method=6, alpha_quality=92); print(n, Q, os.path.getsize(f"{F}/home/{n}.webp") // 1024, "KB")
        P["home"][n] = dict(size=[WD, f.shape[0]], top=-HY, door=[door.DOOR[0] + HX, door.DOOR[1], door.DOOR[2] + HX, door.DOOR[3]], step=[HX + 636, 786], path=[[HX + 636, 800], [HX + 650, 880], [HX + 665, 950]], ground=-HY + 78, base=-HY + 50)
    P["home"]["note"] = "the whole finale place: house, glade and forest turf in one picture. Put it instead of one ground-top piece: its left edge continues the right edge of ground-top, its row `top` is the top row of ground-top. ground: line where Aya walks; path: middle of the path from the step to this line"
    s2 = more_sketch(pics[0]); s2.save(f"{W}/in/glade-more.png"); json.dump([dict(id="glade-more", w=WD, h=BOT - TOP, seed=5, ref=[f"{W}/in/glade-more.png"], prompt=EASY.replace("of a little old house on a broad open glade", "of a broad open glade").replace("give the sandy path soft uneven grassy edges, a few small pebbles and light brush marks, give the white picket fence thin ink lines and wood grain, ", ""))], open(f"{W}/glade.json", "w"), indent=1)
    json.dump(P, open(J, "w"), indent=1)
if __name__ == "__main__" and sys.argv[1] == "more":   # the painted second sheet: home-1 flows into it, then it goes on to the right
    from forestcut import matte
    h = BOT - TOP; sk = np.array(Image.open(f"{W}/in/glade-more.png").convert("RGB")).astype(np.float32); p = np.array(Image.open(f"{W}/raw/glade-more.png").convert("RGB").resize((WD, h), 3)).astype(np.float32); g = lambda i: cv2.cvtColor(i.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[150:460]; (dx, dy), r = cv2.phaseCorrelate(g(sk), g(p), cv2.createHanningWindow((WD, 310), cv2.CV_32F)); print("shift", round(dx, 1), round(dy, 1), round(r, 2))
    if abs(dx) < 12 and abs(dy) < 12: p = cv2.warpAffine(p, np.float32([[1, 0, -dx], [0, 1, -dy]]), (WD, h), borderMode=cv2.BORDER_REPLICATE)
    gy = np.mgrid[0:h, 0:WD][0].astype(np.float32) + TOP; p = tone(p, sk, gy); A = matte(p.clip(0, 255).astype(np.uint8)).astype(np.float32); A[gy > 70, 3] = 255; G2 = np.roll(G, -OFF, 1).astype(np.float32); g2 = np.zeros_like(A); g2[-TOP:] = G2[:BOT]; own = step(84, 108, gy)[..., None]; al = A[..., 3:] * (1 - own) + g2[..., 3:] * own; rgb = (A[..., :3] * A[..., 3:] * (1 - own) + g2[..., :3] * g2[..., 3:] * own) / np.maximum(al, 1)
    full = np.zeros((G.shape[0] - HY, WD, 4), np.float32); full[TOP - HY:TOP - HY + h] = np.dstack([rgb, al]); full[BOT - HY:] = G2[BOT:]; J = f"{F}/beasts.json"; P = json.load(open(J)); n = WD - OFF; k = step(30, 185, np.arange(n))[None, :, None]
    for f in ("home-1", "home-1-open"):
        b = np.array(Image.open(f"{F}/home/{f}.webp").convert("RGBA")).astype(np.float32); o, q = b[:, OFF:], full[:, :n]; a = o[..., 3:] * (1 - k) + q[..., 3:] * k; b[:, OFF:] = np.dstack([(o[..., :3] * o[..., 3:] * (1 - k) + q[..., :3] * q[..., 3:] * k) / np.maximum(a, 1), a]); Image.fromarray(b.clip(0, 255).astype(np.uint8)).save(f"{F}/home/{f}.webp", quality=84, method=6, alpha_quality=92)
    m = full[:, n:].clip(0, 255).astype(np.uint8); Image.fromarray(m).save(f"{F}/home/glade-more.webp", quality=76, method=6, alpha_quality=92); P["home"]["glade-more"] = dict(size=[m.shape[1], m.shape[0]], top=-HY, ground=-HY + 78, note="stands right after home-1: the place for the table and the friends"); json.dump(P, open(J, "w"), indent=1); print(os.path.getsize(f"{F}/home/glade-more.webp") // 1024, "KB")
