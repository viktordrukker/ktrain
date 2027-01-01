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
HOUSE = [(262, 30), (1014, 30), (1014, 415), (930, 415), (930, 700), (972, 740), (970, 790), (900, 800), (850, 792), (760, 786), (744, 801), (530, 801), (528, 776), (440, 788), (380, 800), (312, 792), (302, 750), (346, 712), (346, 415), (262, 415)]
def mask(poly, w, h, grow=0):
    im = Image.new("L", (w, h)); ImageDraw.Draw(im).polygon(poly, fill=255); m = np.array(im); return cv2.dilate(m, np.ones((grow, grow), np.uint8)) if grow > 0 else cv2.erode(m, np.ones((-grow, -grow), np.uint8)) if grow else m
def house(pic):
    """picture of the house -> RGBA without lawn and old fence"""
    from forestcut import matte
    p = np.array(pic); a = matte(p); m = mask(HOUSE, p.shape[1], p.shape[0]); a[..., 3] = np.minimum(a[..., 3], m)
    f = p.astype(int); fence = (f.min(2) > 205); side = np.zeros(m.shape, bool); side[680:800, 262:353] = 1; side[680:800, 928:1014] = 1
    lawn = (f[..., 1] > 205) & (f[..., 2] < 170); low = np.zeros(m.shape, bool); low[735:] = 1; a[..., 3][(side & fence) | (low & lawn)] = 0
    return a
def closed(): return door.put(Image.open(f"{W}/raw/f-home-1-5.png").convert("RGB"), Image.open(f"{W}/raw/d-shut.png"))
def sketch():
    S = 2; h = BOT - TOP; im = Image.new("RGB", (WD * S, h * S), LIL); d = ImageDraw.Draw(im); q = lambda P: [(x * S, (y - TOP) * S) for x, y in P]; X = np.arange(0, WD + 8, 8); Y = far(X)
    a = np.array(im).astype(np.float32); yy, xx = np.mgrid[0:h * S, 0:WD * S].astype(np.float32); y, x = yy / S + TOP, xx / S; e = far(x[0])[None]; t = np.clip((y - e) / (95 - e), 0, 1)[..., None]
    col = np.array((176, 192, 142)) * (1 - t) + np.array((226, 223, 156)) * t; col = np.where(t < .5, np.array((176, 192, 142)) * (1 - 2 * t) + np.array((203, 212, 146)) * 2 * t, np.array((203, 212, 146)) * (2 - 2 * t) + np.array((228, 224, 158)) * (2 * t - 1)); a = np.where((y > e)[..., None], col, a); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4); cx = HX + 637
    for i in range(70):   # flat darker strokes: long and low far away, wider near
        x = rng.uniform(60, WD - 20); e = float(far(x)); u = rng.uniform(.12, .8); y = e + (95 - e) * u; w = 24 + 75 * u; d.ellipse([v * S for v in (x - w, y - TOP - 3 - 5 * u, x + w, y - TOP + 3 + 5 * u)], fill=(196, 207, 140) if u > .4 else (168, 188, 136))
    rows = SIDE + [(x, FAR + 9 + 3 * np.sin(x), 21 + 7 * np.sin(x * 1.7), 24 + 8 * np.sin(x * 2.3)) for x in list(range(482, 760, 34)) + list(range(1260, WD + 40, 34))]
    for i, (x, y, w, t) in enumerate(rows[::-1]):
        c = (122, 148, 116) if y < -150 else (108, 138, 98); P = []
        for a in np.linspace(np.pi, 2 * np.pi, 40): r = 1 + .09 * np.sin(a * 9 + i); P.append((x + w * r * np.cos(a), y + t * r * np.sin(a)))
        d.polygon(q(P), fill=c, outline=INK)
    L = [(cx - 104 - 150 * u - 60 * u ** 3, -84 + 176 * u) for u in np.linspace(0, 1, 24)]; R = [(cx + 104 + 190 * u + 90 * u ** 3, -84 + 176 * u) for u in np.linspace(0, 1, 24)]
    d.polygon(q(L + R[::-1]), fill=(236, 218, 172)); d.line(q(L), fill=INK, width=2); d.line(q(R), fill=INK, width=2)
    for x0, x1 in ((520, HX + 356), (HX + 924, 1800)):   # the fence stands on the same ground, in front of its far part
        by = -112; d.rectangle(q([(x0, by - 60), (x1, by - 47)])[0] + q([(x0, by - 60), (x1, by - 47)])[1], fill=(240, 228, 206), outline=INK, width=3)
        for x in np.arange(x0 + 14, x1 - 10, 46): d.rounded_rectangle(q([(x, by - 88)])[0] + q([(x + 20, by)])[0], 12, fill=(240, 228, 206), outline=INK, width=3)
    b = np.array(im.resize((WD, h), 3)); g = G[:BOT]; al = g[..., 3:] / 255.; k = np.zeros((BOT, WD), np.float32); yy, xx = np.mgrid[0:BOT, 0:WD].astype(np.float32); k = np.maximum(step(78, 104, yy), 1 - step(8, 56, xx))[..., None]; z = b[-TOP:].astype(np.float32); own = g[..., :3] * al + np.array(LIL) * (1 - al); b[-TOP:] = z * (1 - k) + own * k
    H = house(Image.fromarray(closed())); y0 = TOP - HY; c = H[y0:y0 + h]; z = b[:c.shape[0], HX:HX + H.shape[1]].astype(np.float32); al = c[..., 3:] / 255.; b[:c.shape[0], HX:HX + H.shape[1]] = z * (1 - al) + c[..., :3] * al
    return Image.fromarray(b)
T = ("This is an unfinished wide drawing for a children's picture book: a little old house at the edge of a forest stands on a broad open glade. The glade is one single continuous ground seen in perspective: it begins at the turf edge at the bottom with grass blades hanging over the dark earth, and goes back evenly into the distance behind the house and behind the fence. "
 "The flat coloured bushes, which get smaller and smaller along the left side and far away, the flat coloured meadow, the flat sandy path and the flat cream picket fence are still a rough sketch: finish them exactly in place, in the same manner as the finished parts: thin delicate dark-brown ink lines, soft transparent watercolour washes, muted yellow-green grass, a few small tufts and tiny white and pink flowers, smaller towards the distance. Grass tufts grow at the foot of the house, of the bushes, of the step and of every fence picket, with a soft shade on the grass, so that all stands firmly on the same ground. The path runs from the stone step towards us, gets wider and melts softly into the grass. "
 "No second lawn, no island, no border line across the meadow. The house, the bushes and the earth stay as they are. The plain lilac background above the meadow stays completely flat and empty. No people, no text.")
if __name__ == "__main__" and sys.argv[1] == "jobs":
    s = sketch(); s.save(f"{W}/in/glade.png"); json.dump([dict(id=f"glade-{n}", w=s.width, h=s.height, seed=n, ref=[f"{W}/in/glade.png"], prompt=T) for n in (5, 6)], open(f"{W}/glade.json", "w"), indent=1)
