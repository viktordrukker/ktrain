"""Painted pieces of the finale -> forest: sister put/hug/sit, tea table, stools, friends at the table, the glade to the right, and one picture of the whole scene.
python finalefinal.py <work dir> <forest dir> <sheet.webp>"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
W, F, OUT = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
from forestcut import matte, resize, trim
J = f"{F}/beasts.json"; P = json.load(open(J)); R = lambda n: np.array(Image.open(f"{W}/raw/{n}.png").convert("RGB"))
def cut(n, drop=()):
    p = matte(R(n)); f = p[..., :3].astype(int); v = (f[..., 2] > f[..., 1] + 22) & (f[..., 2] > f[..., 0] + 4); p[cv2.dilate(cv2.morphologyEx(v.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)) > 0, 3] = 0   # wall and its shadow
    if "duck" in n:   # the blue feather of the wing is not the wall
        q = matte(R(n)); inside = np.zeros(p.shape[:2], bool); inside[370:500, 90:330] = 1; f = q[..., :3].astype(int); blue = inside & ((f[..., 0] < 165) | (q[..., 3] > 0)); m = cv2.morphologyEx(((p[..., 3] > 128) | blue).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); m = (m > 0) & inside & (cv2.boxFilter((p[..., 3] > 128).astype(np.float32), -1, (61, 61)) > .5); p[m] = np.dstack([R(n), np.full(p.shape[:2], 255, np.uint8)])[m]
    for poly in drop: m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 1); p[m > 0, 3] = 0
    n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 40).astype(np.uint8)); p[cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0, 3] = 0; return p
def save(p, path, cap=60):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for q in (90, 84, 78, 70, 62):
        Image.fromarray(p).save(path, quality=q, method=6, alpha_quality=95)
        if os.path.getsize(path) < cap * 1000: break
    print(path.split("forest/")[-1], p.shape[1], p.shape[0], os.path.getsize(path) // 1024, "KB"); return Image.fromarray(p)
def rows(p): y = np.where((p[..., 3] > 128).sum(1) > 3)[0]; return int(y.min()), int(y.max())
def canvas(p, w, h, x, y):
    """p with its own point (0, 0) at x, y on a new empty canvas"""
    c = np.zeros((h, w, 4), np.uint8); X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + p.shape[1], w), min(y + p.shape[0], h); c[Y0:Y1, X0:X1] = p[Y0 - y:Y1 - y, X0 - x:X1 - x]; return c
# ---- the sister: the height of stand gives the scale, the feet stay on her ground line
S = P["sister"]; H, GR, tall = S["size"][1], S["ground"], S["tall"]; I = {}; HUG = {"hug-1": "f-hug-open", "hug-2": "f-hug-shut"}; raw = {n: cut(HUG.get(n, f"f-sister-{n}")) for n in ("put-1", "put-2", "hug-1", "hug-2", "sit") if n not in HUG or os.path.exists(f"{W}/raw/{HUG[n]}.png")}; t, b = rows(raw["put-1"]); z0 = tall / (b - t)
for n, z, w in (("put-1", z0, 640), ("put-2", z0, 640), ("hug-1", z0, 620), ("hug-2", z0, 620), ("sit", z0 * 1.19, 680)):
    if n not in raw: continue
    p = raw[n]; q = resize(p, round(p.shape[1] * z), round(p.shape[0] * z)); a = q[..., 3] > 128; yb = rows(q)[1]; feet = np.where(a[yb - 30:yb].any(0))[0]
    if n == "put-1": fx = int(feet.mean()); shift = 250 - fx
    x = shift if n.startswith("put") else (w - q.shape[1]) // 2; q = canvas(q, w, H, x, GR - yb); I[n] = save(q, f"{F}/sister/{n}.webp"); S.setdefault("more", {})[n] = dict(size=[w, H], foot=[250 if n.startswith("put") else w // 2, GR], ground=GR)
S["more"]["note"] = "the same scale and ground line as stand and walk, only wider pictures; hug: the sister and Aya together, one after another 1 (they look at each other), 2 (eyes closed); sit has its own stool"
# ---- table and seats
def band(p, y0, y1): a = p[y0:y1, :, 3] > 128; x = np.where(a.any(0))[0]; return int(x.min()), int(x.max())
T = {n: cut(f"f-{n}") for n in ("tea-table", "tea-table-pie")}; a = T["tea-table"]; ys, xs = np.where(a[..., 3] > 8); a2 = np.maximum(T["tea-table"][..., 3], T["tea-table-pie"][..., 3]); ys, xs = np.where(a2 > 8); x0, y0, x1, y1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7
for n in T: I[n] = save(T[n][y0:y1, x0:x1], f"{F}/home/{n}.webp", 90); yb = rows(T[n])[1]; P["home"][n] = dict(size=[int(x1 - x0), int(y1 - y0)], base=int(yb - y0), top=[int(56 - x0), int(320 - y0), int(1098 - x0), int(320 - y0)], back=int(130 - y0), pie=[int(600 - x0), int(262 - y0)], note="top: front edge of the board; back: its far edge; base: feet of the table")
SEAT = {1: (192, 105), 2: (192, 105), 3: (192, 116), 4: (192, 84), 5: (192, 110)}
for k, (sx, sy) in SEAT.items():
    nm = f"f-stool-{k}b" if os.path.exists(f"{W}/raw/f-stool-{k}b.png") else f"f-stool-{k}"; p = cut(nm); ys, xs = np.where(p[..., 3] > 8); x0, y0, x1, y1 = xs.min() - 5, ys.min() - 5, xs.max() + 6, ys.max() + 6; I[f"stool-{k}"] = save(p[max(y0, 0):y1, max(x0, 0):x1], f"{F}/home/stool-{k}.webp"); P["home"][f"stool-{k}"] = dict(size=list(I[f"stool-{k}"].size), seat=[int(sx - max(x0, 0)), int(sy - max(y0, 0))], base=int(rows(p)[1] - max(y0, 0)))
# ---- friends: tea-1 as painted; in tea-2 the body leans a little to the cup: one smooth bend from the seat up, so the frames between are smooth too
def lean(p, neck, top, deg):
    """only what is above the neck point turns, paws and seat stay"""
    h, w = p.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx.copy(), yy.copy()
    for _ in range(14):   # inverse of the bend by iteration
        t = np.clip((neck[1] - v) / (neck[1] - top), 0, 1); t = t * t * (3 - 2 * t); a = np.deg2rad(deg) * t; dx, dy = u - neck[0], v - neck[1]; u += (xx - neck[0] - dx * np.cos(a) + dy * np.sin(a)) * .8; v += (yy - neck[1] - dx * np.sin(a) - dy * np.cos(a)) * .8
    q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.remap(q, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)
TEA = dict(bunny=dict(hip=(360, 600), neck=(460, 412), top=325, paw=(650, 440)), duck=dict(hip=(300, 520), neck=(345, 405), top=310, paw=(405, 440), drop=[[(409, 398), (592, 398), (592, 480), (409, 480)]]), chick=dict(hip=(250, 520), neck=(285, 395), top=290, paw=(470, 400)), cat=dict(hip=(330, 620), neck=(425, 412), top=325, paw=(640, 420)))
for n, c in TEA.items():
    p = cut(f"tea-{n}", c.get("drop", ())); q = lean(p, c["neck"], c["top"], 11); W0, H0 = p.shape[1], p.shape[0]; z = 560 / 704 if n == "bunny" else 1
    for k, f in ((1, p), (2, q)): f = resize(f, round(W0 * z), round(H0 * z)) if z != 1 else f; I[f"{n}-{k}"] = save(f, f"{F}/{n}/tea-{k}.webp")
    P.setdefault(n, {})["tea"] = dict(size=list(I[f"{n}-1"].size), foot=[round(c["hip"][0] * z), rows(np.array(I[f"{n}-1"]))[1]], paw=[round(v * z) for v in c["paw"]], note="canvas and scale of its calm frames; foot goes to `seat` of a stool, paw to the edge of the table")
json.dump(P, open(J, "w"), indent=1)

# ---- the whole scene, as the game may put it together: friends behind and beside the table, the sisters on the path
def scene(out):
    L = lambda n: Image.open(f"{F}/{n}.webp").convert("RGBA"); B = Image.new("RGBA", (3896, 1300)); B.paste(L("home/home-1-open"), (0, 0)); B.paste(L("home/glade-more"), (2048, 0)); G0 = P["home"]["home-1"]["ground"]
    def put(n, x, y, k, pt, flip=False):
        im = L(n); px = pt[0]
        if flip: im = im.transpose(0); px = im.width - px
        im = im.resize((round(im.width * k), round(im.height * k)), 3); B.alpha_composite(im, (round(x - px * k), round(y - pt[1] * k)))
    def seat(k, x, y, z): s = P["home"][f"stool-{k}"]; put(f"home/stool-{k}", x, y, z, (s["seat"][0], s["base"])); return x, y - (s["base"] - s["seat"][1]) * z
    t = P["home"]["tea-table-pie"]; TX, TY, TK = 1960, G0 - 4, .60; left = TX - t["size"][0] * TK / 2; back = TY - (t["base"] - t["back"]) * TK
    for n, k, x, z, flip in (("bunny", 1, TX - 150, .42, False), ("chick", 2, TX + 48, .27, True), ("duck", 4, TX + 215, .34, True)):   # behind the table: the seat is a little lower than its far edge
        st = P["home"][f"stool-{k}"]; sx, sy = seat(k, x, back + 16 + (st["base"] - st["seat"][1]) * .6, .6); put(f"{n}/tea-1", sx, sy + 6, z, P[n]["tea"]["foot"], flip)
    put("home/tea-table-pie", TX, TY, TK, (t["size"][0] / 2, t["base"])); sx, sy = seat(5, left - 70, TY + 2, .5); put("cat/tea-1", sx, sy + 6, .34, P["cat"]["tea"]["foot"]); s = P["sister"]; K = 400 / s["tall"]
    if os.path.exists(f"{F}/sister/hug-1.webp"): h = s["more"]["hug-1"]; put("sister/hug-1", 1190, G0, K, h["foot"])
    sky = Image.new("RGBA", B.size, (206, 224, 220, 255)); sky.alpha_composite(B); sky.convert("RGB").crop((150, 0, 2550, 1300)).resize((1800, 975), 3).save(out, quality=86)
scene(OUT)
