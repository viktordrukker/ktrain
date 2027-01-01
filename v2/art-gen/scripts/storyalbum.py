"""The sister's open album at the very end: six small pictures of the way Aya went, made of the game's own paintings, in pencil and in colour.
python storyalbum.py <game assets dir> <forest dir of this branch> <book.png painted on lilac> <out dir> <sheet.webp>"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
G, F, BOOK, OUT, SHEET = sys.argv[1:6]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); K = 1.6; R = np.random.RandomState(4); INK = np.array((92, 74, 66.))
def load(n):
    p = f"{F}/{n}.webp" if os.path.exists(f"{F}/{n}.webp") else f"{G}/{n}.webp"
    if not os.path.exists(p): p = f"{G}/forest/{n}.webp"
    return Image.open(p).convert("RGBA")
class Pic:
    def __init__(s, w, h): s.w, s.h = w, h; s.W, s.H = round(w * K), round(h * K); s.im = Image.new("RGBA", (s.W, s.H)); s.wash_ = np.zeros((s.H, s.W, 4), np.float32)
    def put(s, n, x, y, tall, flip=False, turn=0, crop=None, fade=0):
        """x: middle, y: soles, tall: height of what is really painted"""
        im = load(n); im = im.crop(crop or im.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()); im = im.transpose(0) if flip else im; k = tall * K / im.height; im = im.resize((max(1, round(im.width * k)), round(tall * K)), 3)
        if fade: a = np.array(im); u = np.arange(im.height, 0, -1)[:, None] / (fade * K); v = np.minimum(np.arange(im.width), np.arange(im.width)[::-1])[None] / (fade * K * .5); a[..., 3] = a[..., 3] * np.clip(u, 0, 1) * np.where(np.arange(im.height)[:, None] > im.height * .6, np.clip(v, 0, 1), 1); im = Image.fromarray(a)
        if turn: im = im.rotate(turn, 3, True)
        x, y = round(x * K - im.width / 2), round(y * K - im.height); im = im.crop((max(0, -x), max(0, -y), im.width, im.height)); s.im.alpha_composite(im, (max(0, x), max(0, y))); return s
    def wash(s, col, x, y, rx, ry, a=.5):
        """a wet patch of colour with a ragged, slightly darker rim"""
        h, w = s.H, s.W; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n = sum(cv2.resize(R.randn(c, c).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * v for c, v in ((4, .10), (9, .07), (26, .03), (70, .012))); d = 1 - np.sqrt(((xx / K - x) / rx) ** 2 + ((yy / K - y) / ry) ** 2) + n; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / K; d = np.minimum(d, (e - 6 - 5 * n * 10) / 60); m = np.clip(d / .05, 0, 1); rim = np.exp(-((d - .05) / .035) ** 2) * m; al = m * (a + .16 * rim + .10 * n * 3); al = np.clip(al, 0, 1); o = s.wash_; c = np.float32(col); na = al + o[..., 3] * (1 - al); o[..., :3] = (c * al[..., None] + o[..., :3] * (o[..., 3] * (1 - al))[..., None]) / np.maximum(na, 1e-4)[..., None]; o[..., 3] = na; return s
    def done(s):
        t = np.array(s.im).astype(np.float32); a = t[..., 3:] / 255; grain = cv2.GaussianBlur(R.randn(s.H, s.W).astype(np.float32), (0, 0), 1.1); grain /= grain.std(); w = s.wash_.copy(); w[..., 3] *= 1 + .10 * grain; rgb = t[..., :3] * (1 + .018 * grain[..., None]); rgb = rgb + (np.array((252, 244, 226)) - rgb) * .12; al = a + w[..., 3:] * (1 - a); col = (rgb * a + w[..., :3] * w[..., 3:] * (1 - a)) / np.maximum(al, 1e-4); colour = np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8)
        # pencil: only the lines and a little shade of the painted things
        g = (t[..., :3] * a + 250 * (1 - a)).mean(2); g = cv2.GaussianBlur(g, (0, 0), .8); hi = cv2.GaussianBlur(g, (0, 0), 7) - g; line = np.clip(hi / 42, 0, 1) ** .8 * .92 + .20 * np.clip((150 - g) / 150, 0, 1) * (a[..., 0] > .3); line *= np.clip(.90 + .16 * grain, 0, 1.1); pencil = np.dstack([np.broadcast_to(INK, (*g.shape, 3)), np.clip(line, 0, 1) * 255]).astype(np.uint8)
        f = lambda q: Image.fromarray(q).resize((s.w, s.h), 3); return f(colour), f(pencil)
GREEN, SKY, SEA, NIGHT, HONEY, LEAF = (196, 210, 142), (198, 222, 226), (150, 198, 204), (128, 140, 176), (246, 218, 150), (168, 192, 128)
def pictures(only):
    P = {}
    if only == "pic-1": p = Pic(860, 540).wash(SKY, 430, 215, 395, 180, .5).wash(GREEN, 430, 470, 415, 62, .75); p.put("air/cloud-1", 655, 130, 62).put("mushroom-3", 150, 492, 118).put("mushroom-1", 405, 492, 175).put("mushroom-2", 700, 494, 245); p.put("kitten/leap", 232, 372, 112).put("hop/sky/05", 455, 322, 236).put("chick/stand-1" if os.path.exists(f"{G}/forest/chick/stand-1.webp") else "chick/tea-1", 800, 490, 62, True); P["pic-1"] = p
    if only == "pic-2": p = Pic(420, 540).wash(NIGHT, 210, 270, 196, 240, .55).wash((250, 228, 170), 215, 372, 150, 135, .85).wash(LEAF, 210, 486, 196, 46, .8); [p.wash((255, 236, 160), x, y, 15, 15, .95) for x, y in ((120, 180), (300, 128), (338, 236), (212, 100), (76, 268))]; p.put("crystal-2-lit", 88, 494, 178).put("crystal-4-lit", 335, 500, 138).put("hop/sky/01", 212, 500, 238); P["pic-2"] = p
    if only == "pic-3": p = Pic(420, 540).wash(SKY, 210, 220, 196, 205, .5).wash(SEA, 210, 486, 200, 44, .8); p.put("crane/crane-big-1", 196, 214, 176).put("climb/sky/hang-1", 212, 428, 228).put("turtle-awake", 116, 506, 72); P["pic-3"] = p
    if only == "pic-4": p = Pic(420, 540).wash(SKY, 210, 225, 190, 205, .45).wash(GREEN, 210, 492, 198, 42, .8); p.put("climb-tree", 214, 512, 470).put("climb/sky/climb-2", 214, 424, 205).put("squirrel/sit", 352, 506, 92, True).put("kitten/sit", 214, 78, 78); P["pic-4"] = p
    if only == "pic-5": p = Pic(420, 540).wash(HONEY, 210, 262, 190, 190, .42).wash(GREEN, 210, 488, 198, 46, .8); p.put("hop/sky/10", 128, 502, 196).put("hedgehog/happy", 302, 504, 118, True); [p.put(f"../img/{n}", x, y, h) for n, x, y, h in (("1f34e", 292, 412, 42), ("1f350", 326, 408, 50), ("1f353", 356, 424, 38))]; P["pic-5"] = p
    if only == "pic-6": p = Pic(860, 540).wash(SKY, 430, 230, 400, 200, .5).wash(GREEN, 430, 476, 418, 60, .8); h = load("home/home-1-open"); p.put("home/home-1-open", 300, 516, 462, crop=(640, 20, 1460, 900), fade=46); p.put("bunny/tea-1", 640, 430, 96).put("chick/tea-1", 702, 424, 56, True).put("duck/tea-1", 772, 428, 72, True).put("home/tea-table-pie", 706, 502, 104).put("kitten/sit", 568, 500, 70).put("sister/hug-1", 455, 512, 214); P["pic-6"] = p
    return P
def butterfly(size, turn, cols, pose="open"):
    """her own butterfly, the way the game colours it: the white wings times the four colours she has chosen (None: still white)"""
    b = np.array(Image.open(f"{G}/forest/butterfly-big/blank-{pose}.webp").convert("RGBA")).astype(np.float32); m = np.array(Image.open(f"{G}/forest/butterfly-big/mask-{pose}.webp").convert("RGB")) > 127
    for c, k in zip(cols or [], (m[..., 0] & ~m[..., 1], m[..., 1] & ~m[..., 0], m[..., 2], m[..., 0] & m[..., 1])): b[k, :3] = b[k, :1] / 240 * (np.array(c) * .68 + np.array((252, 244, 226)) * .32)
    return Image.fromarray(b.clip(0, 255).astype(np.uint8)).resize((size, size), 3).rotate(turn, 3, True)
# middle, size and turn of the butterflies on the open album
BUTTER = [dict(at=[1718, 182], size=230, turn=-12, pose="open"), dict(at=[1618, 696], size=150, turn=16, pose="half"), dict(at=[288, 182], size=136, turn=14, pose="half")]
POTS = [(240, 80, 63), (255, 210, 60), (169, 139, 230), (98, 180, 240)]
def one(n):
    global R; R = np.random.RandomState(int(n[-1]) + 3); return n, pictures(n)[n].done()
W, H = 2048, 1220
PL = {"pic-1": (112, 40), "pic-2": (112, 592), "pic-3": (552, 592), "pic-4": (1064, 40), "pic-5": (1504, 40), "pic-6": (1064, 592)}
def book(f):
    """the painted open album without the lilac table and its shadow, with an ink line round it and warmer paper"""
    p = np.array(Image.open(f).convert("RGB")).astype(np.float32); lil = (p[..., 2] > p[..., 1] + 12).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(1 - cv2.dilate(lil, np.ones((3, 3), np.uint8))); m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); x, y, w, h = cv2.boundingRect(c); z = min((W - 12) / w, (H - 12) / h); print("book", x, y, w, h, round(z, 3)); ox, oy = (W - w * z) / 2 - x * z, (H - h * z) / 2 - y * z; q = cv2.warpAffine(p, np.float32([[z, 0, ox], [0, z, oy]]), (W, H), flags=cv2.INTER_CUBIC)
    k = c[:, 0].astype(np.float32) * z + (ox, oy); u = np.ones(15) / 15; k = np.stack([np.convolve(np.r_[k[-7:, i], k[:, i], k[:7, i]], u, "valid") for i in (0, 1)], 1); big = np.zeros((H * 2, W * 2), np.uint8); cv2.fillPoly(big, [np.int32(k * 2)], 255); al = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); big[:] = 0; wob = 2.2 + 1.1 * np.sin(np.arange(len(k)) / 37) * np.sin(np.arange(len(k)) / 91); [cv2.line(big, tuple(int(v) for v in k[i] * 2), tuple(int(v) for v in k[(i + 1) % len(k)] * 2), 255, max(2, int(wob[i] * 2))) for i in range(len(k))]; ink = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    paper = (q.min(2) > 205)[..., None] * 1.; q = q * (1 - .0 * paper) * (1 + paper * (np.array((.998, .985, .955)) - 1)); q = q * (1 - ink) + np.array((70, 58, 46)) * ink; al = np.maximum(al, ink[..., 0] * 255); return Image.fromarray(np.dstack([q, al]).clip(0, 255).astype(np.uint8))
if __name__ == "__main__":
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    with Pool(3) as pool: Q = dict(pool.map(one, list(PL)))
    b = book(BOOK); sheet = Image.new("RGB", (W + 80, 2 * (H + 40)), (206, 224, 220)); page = None
    for j in (0, 1):
        o = Image.new("RGBA", (W, H)); o.alpha_composite(b)
        for n, at in PL.items(): o.alpha_composite(Q[n][1 - j], at)
        for i, z in enumerate(BUTTER): q = butterfly(z["size"], z["turn"], [POTS[(v + i) % 4] for v in range(4)] if j else None, z["pose"]); o.alpha_composite(q, (z["at"][0] - q.width // 2, z["at"][1] - q.height // 2))
        sheet.paste(o, (40, 20 + j * (H + 40)), o)
    sv = lambda im, n, q: (im.save(f"{OUT}/{n}.webp", quality=q, method=5, alpha_quality=92), print(n, im.size, os.path.getsize(f"{OUT}/{n}.webp") // 1024, "KB"))
    sv(b, "open", 84); [(sv(c, n, 84), sv(l, n + "-pencil", 70)) for n, (c, l) in Q.items()]; sheet.resize((1400, round(1400 * sheet.height / sheet.width)), 3).save(SHEET, quality=86)
    J = f"{F}/beasts.json"; D = json.load(open(J)); D["album"] = dict(size=[W, H], pages={n: dict(at=list(at), size=list(Q[n][0].size)) for n, at in PL.items()}, butterflies=BUTTER, soften=.32, note="open.webp is the empty album; every picture appears first as pic-N-pencil, then pic-N is faded in over it; butterflies: middle, size, turn in degrees; her own colours mixed with paper (252,244,226) by soften, pose is the one of butterfly-big"); json.dump(D, open(J, "w"), indent=1)
