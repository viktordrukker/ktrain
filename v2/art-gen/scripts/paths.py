"""Second version of the worlds with a path of seven stops painted into the place.
python paths.py guide <raw worlds> <guides> [ids] > jobs.json   rough sketch of the path over the finished picture, lower part only
python gen.py jobs.json <painted>                                the model paints the sketch properly
python paths.py join <raw worlds> <painted> <out> [ids]          only the path goes into the picture, the rest stays as it was"""
import json, math, os, random, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from finish import world, save
PTS = {"land": [(10, 86), (24, 90), (38, 83), (51, 90), (64, 83), (77, 89), (90, 80)], "port": [(17, 91), (44, 94), (72, 91), (83, 82), (57, 79), (31, 80), (50, 70)]}
TOP = {"land": 632, "port": 1216}  # the part below this line is repainted
MOVED = {
 "steppe-port": {4: (81.8, 81.6)},
 "sky-land": {1: (10.4, 87), 2: (24.4, 90.6), 3: (38.1, 83.3), 4: (51.2, 90.8), 5: (64, 83.6), 6: (77.1, 89.5), 7: (89.8, 80.3)},
 "sky-port": {1: (17.2, 91.7), 2: (44.6, 94.6), 3: (71.9, 91.8), 4: (82.9, 82.8), 5: (57, 79.7), 6: (30.7, 80.9), 7: (49.4, 70.6)},
 "steppe-land": {2: (24, 88.6), 3: (38.6, 82.4), 5: (64.1, 83)},
 "cubs-land": {2: (24, 88.6), 3: (38.6, 82.6), 5: (65, 82.4)},
}  # real centres where the painter moved a stop: {"id": {number: (x, y)}}
CLOSE = {"swift-port"}  # only the path itself is taken over, no surroundings
QUIET = {"spark-land": 0.62}  # less contrast and shine
SEED = {"steppe-port": 52, "snow-port": 54, "spark-land": 52}
KEEP = {"cubs-port": [(890, 1200, 1100, 1335)], "snow-land": [(600, 760, 830, 846), (600, 760, 690, 868)]}  # places where the painter added something of its own: the first picture stays
ALL = [f"{k}-{o}" for k in ("sky", "snow", "sound", "spark", "cubs", "swift", "steppe") for o in ("land", "port")]
# path colour, darker line, stop colour, stop edge, stream (None: no water), seams across the path
LOOK = {
 "sky": dict(puffs=True, soft=(2, 3), path=(190, 150, 112), line=(140, 102, 74), stop=(255, 252, 246), edge=(196, 190, 208), water=None, seams=15),
 "snow": dict(soft=(2.5, 1.5), path=(116, 138, 192), line=(112, 134, 188), stop=(182, 200, 234), edge=(82, 92, 128), water=(136, 196, 216), seams=0),
 "sound": dict(cobble=True, flat=True, soft=(1.2, 1), path=(98, 90, 112), line=(60, 56, 82), stop=(116, 106, 124), edge=(72, 64, 88), water=None, seams=20),
 "spark": dict(soft=(0, 0), path=(134, 92, 56), line=(84, 54, 32), stop=(206, 166, 92), edge=(120, 84, 40), post=True, water=None, seams=18),
 "cubs": dict(flat=True, soft=(3.5, 4), path=(190, 174, 122), line=(166, 160, 100), stop=(208, 192, 144), edge=(142, 130, 84), water=(140, 186, 196), seams=0),
 "swift": dict(deck=True, flat=True, soft=(1.2, .8), path=(86, 86, 110), line=(48, 54, 84), stop=(98, 100, 126), edge=(48, 58, 92), water=None, seams=17),
 "steppe": dict(flat=True, soft=(3.5, 4), path=(206, 188, 130), line=(190, 182, 110), stop=(220, 204, 152), edge=(170, 150, 100), water=(140, 192, 212), seams=0),
}
P = {
 "sky": "a winding pier of wooden planks that crosses the sea of clouds, made of short low plank bridges which join seven small islands of real fluffy cumulus cloud. Every island has billowing puffy uneven edges that melt softly into the sea of clouds around it, warm cream light above, very pale lilac shade below and a flat quiet top, painted in the same soft watercolour way as the clouds around; no plates, no discs, no dark outlines, no hard shadows",
 "snow": "a well-trodden winding footpath pressed down into the deep snow of an evening valley, a little darker than the fresh snow, with soft uneven drifts and banks of fresh snow along both sides, and along it seven big flat grey stones of the same kind, each with a low dark stone rim and a flat smooth cap of snow on top, all seven alike; no footprints, no pits, no humps. A narrow frozen river, a clearly turquoise ribbon of smooth empty ice with a few fine white cracks between snowy banks, winds away into the distance and fades there, and the path crosses the ice on a row of small flat grey stepping stones with a little snow on them",
 "sound": "a winding strip of small old grey-violet cobblestones laid flush into the dark street, wet, with soft warm glints of the lanterns, and along it seven round places paved with rings of the same small worn cobblestones, level with the street, a little lighter than the big slabs around, in the same dim evening light; no plates, no discs, nothing white, nothing raised",
 "spark": "a winding walkway on the wooden floor, made of narrow boards that join seven flat round plates of clean softly shining old brass with small rivets on the rim and a smooth plain golden middle, no rust, no stains",
 "cubs": "a winding forest trail of bare pale earth through the moss with uneven edges of grass, moss, small roots and pebbles, and along it seven roundish trampled clearings of smooth bare earth; no plates, no discs, and a small clear shallow stream that the trail crosses on a few flat grey stones",
 "swift": "a narrow winding roofers' walkway of old weathered grey boards lying on the slate-blue roof tiles at the blue hour, and along it seven low roundish landings nailed together from the same weathered boards, lying close on the tiles, in the same dim blue evening light; no plates, no discs, nothing white",
 "steppe": "a winding field road of pale trodden earth through the young grass with two faint wheel ruts and uneven grassy edges, and along it seven roundish trampled clearings of smooth bare earth; no plates, no discs, and a small shallow river of clear light-blue water, blue along its whole length from edge to edge, that the road crosses by a ford with a few flat stones",
}
def prompt(k, o="land"): return ("Finish this rough sketch as a hand-painted background from a 2D anime feature film, gouache and poster paint, soft natural colours, low contrast, gentle light: " + P[k] + (". The last part climbs as low wooden steps to a small round landing on two wooden posts in front of the wall" if k + o == "sparkport" else "") +
    ". Keep exactly the place, size and course of the path and of all seven round places from the sketch, keep the surroundings, colours and light as they are. The path lies flat on the ground and belongs to the place, with natural soft edges. The round places are empty and plain. No people, no animals, no writing.")

def geo(o):
    w, h = (1920, 1080) if o == "land" else (1080, 1920); p = [(x * w / 100, y * h / 100) for x, y in PTS[o]]
    lo, hi = min(y for _, y in p), max(y for _, y in p); far = lambda y: 0.78 + 0.34 * (y - lo) / (hi - lo)  # nearer is broader
    q = [(2 * p[0][0] - p[1][0], 2 * p[0][1] - p[1][1])] + p + [(2 * p[-1][0] - p[-2][0], 2 * p[-1][1] - p[-2][1])]; c = []
    for i in range(1, 7):
        a, b, d, e = map(np.array, q[i - 1:i + 3])
        for t in np.linspace(0, 1, 60, endpoint=False): c.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t ** 2 + (3 * b - a - 3 * d + e) * t ** 3))
    return w, h, p, np.array(c + [np.array(p[-1])]), far

def draw(im, o, look):
    """The sketch; returns the picture and the mask of everything drawn."""
    w, h, p, c, far = geo(o); rnd = random.Random(5); Z = 2; big = im.resize((w * Z, h * Z), Image.LANCZOS); mask = Image.new("L", big.size)
    d, m = ImageDraw.Draw(big), ImageDraw.Draw(mask); W = 62
    def ell(x, y, rx, ry, col, wob=0.0):
        s = [(rnd.random() - .5) * wob for _ in range(9)]; pts = []
        for i in range(72): a = i * math.pi / 36; k = 1 + sum(v * math.cos((j + 2) * a) for j, v in enumerate(s)) / 3; pts.append(((x + rx * k * math.cos(a)) * Z, (y + ry * k * math.sin(a)) * Z))
        d.polygon(pts, fill=col); m.polygon(pts, fill=255)
    def ribbon(pts, half, col):
        n = np.gradient(pts, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        k = np.array([half(y) for _, y in pts])[:, None] * np.stack([np.ones(len(pts)), np.full(len(pts), 1)], 1); a, b = pts + n * k, pts - n * k
        poly = [tuple(v * Z) for v in a] + [tuple(v * Z) for v in b[::-1]]; d.polygon(poly, fill=col); m.polygon(poly, fill=255); return a, b
    gap = None
    if look["water"]:  # a stream across the path, between stops 4 and 5 (wide) or 5 and 6 (tall)
        i = 3 if o == "land" else 4; mid = c[i * 60 + 30]; gap = (i * 60 + 17, i * 60 + 43)
        q = [(62, 67), (56, 73), (55, 80), (57.3, 86.6), (62, 93), (64, 101), (66, 108)] if o == "land" else [(100, 67.5), (76, 69.5), (57, 74), (44, 79.6), (33, 85), (12, 85.6), (-6, 87), (-14, 88)]
        q = np.array(q) * [w / 100, h / 100]; e = [q[0]] + list(q) + [q[-1]]; s = []
        for j in range(1, len(e) - 2):
            for t in np.linspace(0, 1, 30, endpoint=False): s.append(.5 * (2 * e[j] + (e[j + 1] - e[j - 1]) * t + (2 * e[j - 1] - 5 * e[j] + 4 * e[j + 1] - e[j + 2]) * t ** 2 + (3 * e[j] - e[j - 1] - 3 * e[j + 1] + e[j + 2]) * t ** 3))
        s = np.array(s); top = s[:, 1].min(); f = lambda y: 9 + 27 * np.clip((y - top) / (mid[1] - top), 0, 1.35)
        ribbon(s, lambda y: f(y) + 7, tuple(int(v * .82) for v in look["water"])); ribbon(s, f, look["water"])
    parts = [c] if gap is None else [c[:gap[0]], c[gap[1]:]]
    for s in parts:
        ribbon(s, lambda y: W / 2 * far(y) + 4, look["line"]); a, b = ribbon(s, lambda y: W / 2 * far(y), look["path"])
        if look["seams"]:
            run = 0
            for i in range(1, len(s)):
                run += np.linalg.norm(s[i] - s[i - 1])
                if run > look["seams"]: run = 0; d.line([tuple(a[i] * Z), tuple(b[i] * Z)], fill=look["line"], width=4)
    if gap:
        for i in np.linspace(gap[0] + 4, gap[1] - 4, 3).astype(int): x, y = c[i]; ell(x, y + 4, 21, 13, (104, 116, 132), .2); ell(x, y, 20, 11, (186, 192, 200) if look["stop"][0] > 190 else (206, 220, 244), .2)
    R = 0.13 * min(w, h) / 2 * 1.16
    if look.get("post") and o == "port":  # the last stop is above the floor there: a landing on wooden posts
        x, y = p[6]
        for u in (-46, 40): d.rectangle([(x + u) * Z, y * Z, (x + u + 14) * Z, (y + 205) * Z], fill=(98, 66, 42)); m.rectangle([(x + u) * Z, y * Z, (x + u + 14) * Z, (y + 205) * Z], fill=255)
    for x, y in p:
        k = .92 + .16 * (far(y) - .78) / .34; rx, ry = R * k, R * k * .62; low = 13 if o else 0
        if look.get("puffs"):  # a small cloud: billows round the rim, lilac below, white above
            b = [(a + rnd.uniform(-.12, .12), rnd.uniform(.32, .56)) for a in np.linspace(0, 2 * math.pi, 13, endpoint=False)]; b.sort(key=lambda v: math.sin(v[0]))
            for a, r in b:
                u, v = x + rx * 1.02 * math.cos(a), y + ry * 1.0 * math.sin(a) + 4; r *= ry * (1.25 if math.sin(a) > -.2 else .8)
                for g, c in ((0, look["edge"]), (.12, (222, 214, 228)), (.26, (244, 238, 242)), (.42, look["stop"])): ell(u - r * g * .3, v + 7 - r * g * 1.05, r * 1.35 * (1 - g * .55), r * (1 - g * .55), c, .08)
            ell(x, y - 2, rx * .98, ry * .95, look["stop"], .05); continue
        if look.get("flat"): ell(x, y, rx + 9, ry + 7, look["path"], .1); ell(x, y, rx - 4, ry - 4, look["stop"], .1)
        if look.get("cobble"):  # rings of small stones
            for f in (.94, .74, .54, .34, .15):
                n = int(26 * f) + 3
                for j in range(n):
                    a = 2 * math.pi * (j + rnd.random() * .3) / n; k = rnd.uniform(.9, 1.1); c = tuple(int(b * k) for b in look["stop"]); u, v = x + rx * f * math.cos(a), y + ry * f * math.sin(a); d.ellipse([(u - 9.5) * Z, (v - 5) * Z, (u + 9.5) * Z, (v + 5) * Z], fill=c, outline=look["line"], width=2)
        if look.get("deck"):
            for v in range(-3, 4): q = v * ry / 3.6; k = math.sqrt(max(0, 1 - (q / ry) ** 2)) * (rx - 4); d.line([(x - k) * Z, (y + q) * Z, (x + k) * Z, (y + q) * Z], fill=look["line"], width=3)
        if look.get("flat"): continue  # trodden ground: no raised rim
        ell(x, y + 9, rx + 5, ry + 5, look["edge"], .05); ell(x, y, rx, ry, look["stop"], .05)
    n, m = (np.array(v.resize((w, h), Image.LANCZOS)) for v in (big, mask)); wob, blur = look["soft"]  # uneven, softer edges: a ruler-straight sketch gives plastic plates
    if wob:
        g = np.random.default_rng(3); z = lambda s, a: (lambda v: v / v.std() * a)(cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), s))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx + z(9, wob) + z(26, wob), yy + z(9, wob * .7) + z(26, wob * .5)
        n, m = cv2.remap(n, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), cv2.remap(m, u, v, cv2.INTER_LINEAR); n = np.clip(cv2.GaussianBlur(n, (0, 0), blur) + (z(3, 4) + z(14, 5))[..., None], 0, 255)
        q = cv2.GaussianBlur(m, (0, 0), blur).astype(np.float32)[..., None] / 255; n = np.array(im) * (1 - q) + n * q
    return Image.fromarray(n.astype(np.uint8)), Image.fromarray(m)

def crop(im, o):
    im = im.crop((0, TOP[o], *im.size))
    return im if o == "land" else Image.fromarray(cv2.copyMakeBorder(np.array(im), 0, 0, 4, 4, cv2.BORDER_REFLECT))

if __name__ == "__main__":
    cmd, raw = sys.argv[1:3]
    if cmd == "guide":
        ids = sys.argv[4].split(",") if len(sys.argv) > 4 else ALL; jobs = []; os.makedirs(sys.argv[3], exist_ok=True)
        for i in ids:
            k, o = i.split("-"); g, _ = draw(world(Image.open(f"{raw}/{i}.png"), i), o, LOOK[k]); g = crop(g, o); f = os.path.abspath(f"{sys.argv[3]}/{i}.png"); g.save(f)
            jobs.append(dict(id=i, prompt=prompt(k, o), w=g.width, h=g.height, seed=SEED.get(i, 51), ref=[f]))
        print(json.dumps(jobs, indent=1))
    if cmd == "join":
        src, out = sys.argv[3:5]; ids = sys.argv[5].split(",") if len(sys.argv) > 5 else ALL
        for i in ids:
            if not os.path.exists(f"{src}/{i}.png"): continue
            k, o = i.split("-"); im = world(Image.open(f"{raw}/{i}.png"), i); _, m = draw(im, o, LOOK[k]); a = np.array(im).astype(np.float32); t = TOP[o]
            n = np.array(Image.open(f"{src}/{i}.png").convert("RGB")).astype(np.float32); n = n if o == "land" else n[:, 4:-4]; b = a[t:]; m = (np.array(m)[t:] > 100).astype(np.uint8)
            near = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13) if i in CLOSE else (61, 61))).astype(np.float32); free = 1 - cv2.dilate(m, np.ones((25, 25), np.uint8)).astype(np.float32)
            g = lambda v: cv2.GaussianBlur(v, (0, 0), 45); n += g((b - n) * free[..., None]) / np.maximum(g(free), 1e-3)[..., None]  # the painter's small shift of colour goes away
            if i in QUIET: c = n[m > 0]; mid = c.mean(0); grey = n.mean(2, keepdims=True); n = np.where(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None] > .3, mid + (n * .85 + grey * .15 - mid) * QUIET[i], n)
            for x0, y0, x1, y1 in KEEP.get(i, []): near[max(0, y0 - t):y1 - t, x0:x1] = 0
            q = cv2.GaussianBlur(near, (0, 0), 4 if i in CLOSE else 13)[..., None] * np.clip(np.arange(len(b)) / 50, 0, 1)[:, None, None]; a[t:] = b * (1 - q) + np.clip(n, 0, 255) * q
            save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), f"{out}/{i}.webp", 249, 88)
        f = f"{out}/points.json"; d = json.load(open(f)) if os.path.exists(f) else {}
        for i in ids:
            if os.path.exists(f"{out}/{i}.webp"): d[i] = [list(MOVED.get(i, {}).get(n + 1, v)) for n, v in enumerate(PTS[i.split("-")[1]])]
        json.dump({i: d[i] for i in ALL if i in d}, open(f, "w"))
