"""Painted forest things -> files for the game. python forestfinal.py <raw dir> <forest dir> <step> ; steps: ground jump back front cave life"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from forestcut import *
RAW, OUT, STEP = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); PJ = os.path.join(OUT, "points.json"); pts = json.load(open(PJ)) if os.path.exists(PJ) else {}
load = lambda n: np.array(Image.open(f"{RAW}/{n}.png").convert("RGB"))
def save(n, p, q=90): Image.fromarray(p).save(f"{OUT}/{n}.webp", quality=q, method=6, alpha_quality=100, exact=True); print(n, p.shape[1], p.shape[0], os.path.getsize(f"{OUT}/{n}.webp") // 1024, "KB")
def ring_matte(f, pad=96, **k): return matte(np.hstack([f[:, -pad:], f, f[:, :pad]]), **k)[:, pad:-pad]
def low(a, s=30): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
EARTH = np.array((56, 42, 37), np.float32)   # the earth gets this one colour at the lower edge, the game can go on with it

FIRE, LIFE = "fire-1", (("flower", "flower-closed-1", "flower-open-1", "-open"), ("lantern", "lantern-dark-1", "lantern-lit-1", "-lit"), ("owl", "owl-closed-1", "owl-open-1", "-open"))

if STEP == "ground":
    GUIDES = "forest-guides"; SRC, TOP, H, N, M = "ground-5", 48, 420, 768, 96; FOOT = 84     # N: width of a cliff painting; M: what is surely the old strip
    def sink(p):  # down to one even dark tone
        t = np.clip((np.arange(H) - (H - 130)) / 126., 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; o = p.astype(np.float32); o[..., :3] = o[..., :3] * (1 - t) + EARTH * t; return o.round().astype(np.uint8)
    f = load(SRC); strip = ring_matte(f, green=True); strip[200:, :, 3] = 255; save("ground-top", sink(strip[TOP:TOP + H]))
    size = {}
    for side, raw in (("right", sys.argv[4]), ("left", sys.argv[5])):
        c = load(raw); o = f[:, :N] if side == "right" else f[:, -N:]
        if side == "left": c, o = c[:, ::-1], o[:, ::-1]      # the join is now always at the left
        g = lambda a: cv2.cvtColor(a[:, :420].copy(), cv2.COLOR_RGB2GRAY); W2 = np.eye(2, 3, dtype=np.float32)
        r, W2 = cv2.findTransformECC(g(o), g(c), W2, cv2.MOTION_AFFINE, (3, 200, 1e-6), None, 5); c = cv2.warpAffine(c, W2, (N, 512), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        k = np.clip((np.arange(N) - M) / 190., 0, 1)[None, :, None]; k = k * k * (3 - 2 * k)
        cb, ob = np.array(Image.open(f"{GUIDES}/cliff-{side}.png").convert("RGB")), c; cb = cb[:, ::-1] if side == "left" else cb   # colours as in the sketch, which is cut from the strip
        m = ((cb[..., 1] > cb[..., 2] - 4) & (c[..., 1].astype(int) > c[..., 2].astype(int) - 4) & (np.arange(N)[None] < 540)).astype(np.float32); d = low((cb.astype(np.float32) - c) * m[..., None], 26) / (low(m, 26)[..., None] + .02)
        p = matte(c, green=True); pl = matte(c, reach=21); v = np.clip((np.arange(512) - 175) / 16., 0, 1)[:, None, None]; p = (p * (1 - v) + pl * v).astype(np.uint8); p[..., :3] = (p[..., :3] + d).clip(0, 255);  old = (strip[:, :N] if side == "right" else strip[:, -N:][:, ::-1]).astype(np.float32)
        q = p.astype(np.float32); A = old[..., 3:] * (1 - k) + q[..., 3:] * k; rgb = (old[..., :3] * old[..., 3:] * (1 - k) + q[..., :3] * q[..., 3:] * k) / np.maximum(A, 1e-3); p = np.dstack([rgb, A]).clip(0, 255).round().astype(np.uint8)
        p = sink(p[TOP:TOP + H]); x1 = np.where(p[..., 3].max(0) > 8)[0].max() + 6; p = p[:, :x1]
        edge = int(np.where(p[FOOT + 10, :, 3] > 200)[0].max()); p = p if side == "right" else p[:, ::-1]; size[side] = (p.shape[1], edge if side == "right" else p.shape[1] - 1 - edge, round(float(r), 3)); save("ground-" + side, p)
    print(size); a = strip[TOP:TOP + H, :, 3] > 200; line = int(np.median(a.argmax(0)))
    pts["ground-top"] = dict(size=[2048, H], edge=line, foot=FOOT, loops=True, earth="#%02x%02x%02x" % tuple(int(v) for v in EARTH), note="edge: where the grass begins; foot: the line on which soles stand, the same in all three pieces; below the picture the earth goes on in colour earth")
    for s in size: pts["ground-" + s] = dict(size=[size[s][0], H], foot=FOOT, lastStep=size[s][1], note=("its left edge continues the right edge of ground-top" if s == "right" else "its right edge continues the left edge of ground-top") + "; lastStep: x where the turf ends")

def align(a, b, warp=True):
    """b moved onto a: first as a whole, then by small local shifts"""
    def g(x): x = cv2.cvtColor(x, cv2.COLOR_RGB2GRAY).astype(np.float32); return np.clip(cv2.GaussianBlur(x, (0, 0), 6) - x, 0, 40)   # the pencil lines only: light may change
    M = np.eye(2, 3, dtype=np.float32); h, w = a.shape[:2]
    r, M = cv2.findTransformECC(g(a), g(b), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), None, 5); b = cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); return b, float(r)

def pair(a, b, names, pad=10, redraw=None, **k):
    """two states of one thing, cut to the same frame, so the game can fade from one to the other. redraw: box where the second state has its own outline"""
    A, (B, r) = load(a), align(load(a), load(b)); pa, pb = matte(A, **k), matte(B, **k); pb = np.dstack([B, pa[..., 3]]) if names[1].endswith("-lit") else pb   # a lit thing keeps its outline, the painted halo is left to the game
    diff = np.abs(pa[..., 3].astype(int) - pb[..., 3]) > 120
    print(names, "fit", round(r, 3), "outline differs %.2f%%" % (100 * diff.sum() / (pa[..., 3] > 128).sum())); u = np.maximum(pa[..., 3], pb[..., 3]) > 8; ys, xs = np.where(u)
    y0, y1, x0, x1 = max(0, ys.min() - pad), ys.max() + pad, max(0, xs.min() - pad), xs.max() + pad; pa, pb = pa[y0:y1, x0:x1], pb[y0:y1, x0:x1]; save(names[0], pa); save(names[1], pb); return pa, pb, (x0, y0)

if STEP == "jump":   # foot and letter are read off the paintings (coordinates of the raw picture)
    for name, a, b, foot, letter, r in (("mushroom-1", "mushroom-1-3", "mushroom-1-lit-1", (510, 172), (450, 247), 64), ("mushroom-2", "mushroom-2-3", "mushroom-2-lit-1", (520, 138), (510, 268), 100), ("mushroom-3", "mushroom-3-3", "mushroom-3-lit-1", (516, 148), (500, 244), 74),
        ("turtle", "turtle-3", "turtle-awake-1", (560, 148), (520, 300), 104)):
        two = name + ("-awake" if name == "turtle" else "-lit"); pa, pb, (x, y) = pair(a, b, (name, two)); al = pa[..., 3] > 128
        pts[name] = dict(size=[pa.shape[1], pa.shape[0]], foot=[foot[0] - x, foot[1] - y], letter=[letter[0] - x, letter[1] - y], letterRadius=r, base=int(np.where(al.sum(1) > 20)[0].max()), other=two, note="foot: where soles stand; letter: middle of the clean pale place; base: the line that stands on the ground; other: second state, same frame")
    # the stump: the first painting, with the bare place taken from the second one and toned like old wood
    o, c = load("stump-3"), align(load("stump-3"), load("stump-bare-2"))[0]; w = (c.min(2) > 205).astype(np.uint8); w[:352] = 0; n, l, st, _ = cv2.connectedComponentsWithStats(w); w = (l == l[450, 490]).astype(np.uint8); w = cv2.morphologyEx(w, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    rs = np.random.RandomState(5); yy, xx = np.mgrid[0:768, 0:1024]; grain = cv2.GaussianBlur(rs.randn(768, 1024).astype(np.float32), (0, 0), sigmaX=2.2, sigmaY=60); grain = grain / grain.std() * 2.2; soft = cv2.GaussianBlur(rs.randn(768, 1024).astype(np.float32), (0, 0), 26); soft = soft / soft.std() * 3
    inside = cv2.distanceTransform(w, cv2.DIST_L2, 5); rim = np.exp(-inside / 9) * 34 + np.exp(-inside / 30) * 12 + np.clip(1 - (yy - 355) / 26., 0, 1) * 26; wood = np.array((244, 230, 202), np.float32) + (grain + soft - rim)[..., None] * np.array((.8, 1, 1.25)); m = low(w, 1)[..., None]; c = c * (1 - m) + wood * m
    M2 = low(cv2.dilate(w, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))) * (yy > 349), 2)[..., None]; f = (o * (1 - M2) + c * M2).clip(0, 255).astype(np.uint8)
    q = matte(f); ys, xs = np.where(q[..., 3] > 8); x, y = max(0, xs.min() - 10), max(0, ys.min() - 10); p = trim(q, 10); save("stump", p); ys, xs = np.where(w > 0); print("bare place", xs.min() - x, ys.min() - y, xs.max() - x, ys.max() - y)
    pts["stump"] = dict(size=[p.shape[1], p.shape[0]], foot=[512 - x, 262 - y], letter=[int(xs.mean()) - x, int(ys.mean()) - y], letterRadius=int((xs.max() - xs.min()) / 2) - 6, base=int(np.where((p[..., 3] > 128).sum(1) > 20)[0].max()))
MIST = np.array((236, 241, 238), np.float32)
def unline(f, pad=64, size=15, t=9, grow=5):
    """far things have no pencil line: thin dark strokes are painted over with the colours beside them"""
    x = np.hstack([f[:, -pad:], f, f[:, :pad]]); hat = cv2.GaussianBlur(cv2.morphologyEx(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))), (0, 0), .8)
    m = cv2.dilate((hat > t).astype(np.uint8), np.ones((grow, grow), np.uint8)); return cv2.inpaint(x, m, 4, cv2.INPAINT_TELEA)[:, pad:-pad]

if STEP == "sky":
    f = load("sky-1"); g = np.vstack([unline(f)[:425], unline(f, size=9, t=26, grow=3)[425:]]).astype(np.float32); g[425:520, 1390:1570] = unline(f)[425:520, 1390:1570]; g = np.array(Image.fromarray(np.hstack([g[:, -64:], g, g[:, :64]]).astype(np.uint8)).resize((round(1760 * 2400 / 1632), 1600), 3)).astype(np.float32); e = (g.shape[1] - 2400) // 2; g = g[:, e:e + 2400]
    y = np.arange(1600)[:, None, None]; k = .16 + .55 * np.clip((y - 760) / 500., 0, 1) + .2 * np.clip((y - 1250) / 300., 0, 1); w = 1 / (1 + np.exp(-(y - 620) / 50.)); g = g * (1 - k * w) + MIST * k * w   # distance: paler towards the mist
    save("sky", g.round().clip(0, 255).astype(np.uint8)); pts["sky"] = dict(size=[2400, 1600], loops=True, mist="#%02x%02x%02x" % tuple(int(v) for v in MIST), note="not transparent; mist: the colour into which all layers sink")
W3, H3 = 3200, 1600
def grow_ring(p, w=W3, h=H3, pad=64):
    """bigger, still seamless"""
    q = np.hstack([p[:, -pad:], p, p[:, :pad]]); z = w / p.shape[1]; e = round(pad * z); q = resize(q, w + 2 * e, round(h)); return q[:, e:e + w]

def misty(p, air, tint, y0, y1, veil):
    """air: how much of the layer is air (0..1) in colour tint; from y0 to y1 it sinks into the mist; veil: how dense the mist between the trees gets below"""
    h = p.shape[0]; y = np.arange(h)[:, None, None].astype(np.float32); f = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((y - a) / (b - a), 0, 1)); c, a = p[..., :3].astype(np.float32), p[..., 3:].astype(np.float32) / 255
    c = c * (1 - air) + np.array(tint) * air; k = f(y0, y1); c = c * (1 - k) + MIST * k; v = f(y0, y1) * veil; A = a + (1 - a) * v; c = (c * a + MIST * (1 - a) * v) / np.maximum(A, 1e-4)
    return np.dstack([c, A * 255]).round().clip(0, 255).astype(np.uint8)
def layer(name, p, **k): save(name, p, 86); pts[name] = dict(size=[p.shape[1], p.shape[0]], loops=True, mist=pts["sky"]["mist"], **k)

if STEP == "mid":
    f = load("mid-1"); p = ring_matte(f, hole=90, loose=True); hat = cv2.morphologyEx(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.MORPH_BLACKHAT, np.ones((9, 9), np.uint8)).astype(np.float32); p[..., :3] = (p[..., :3] + .55 * hat[..., None]).clip(0, 255); p = grow_ring(p)
    layer("mid", misty(p, .42, (176, 198, 196), 820, 1480, .9))

if STEP == "far":   # painted in mist on white: what is darker than white is the layer
    f = load("farmist-1").astype(np.float32); hat = cv2.morphologyEx(cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.MORPH_BLACKHAT, np.ones((9, 9), np.uint8)).astype(np.float32); f = (f + .7 * hat[..., None]).clip(0, 255)
    g = np.hstack([f[:, -64:], f, f[:, :64]]); D = 254 - cv2.GaussianBlur(g, (0, 0), .8).min(2); a = np.clip((D - 5) / 42, 0, 1); full = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); crown = np.clip((700 - np.arange(1088)) / 60., 0, 1)[:, None]
    full = cv2.erode(full, np.ones((3, 3), np.uint8)); w = (cv2.erode(a, np.ones((7, 7), np.uint8)) > .85).astype(np.float32); near = low(g * w[..., None], 7) / (low(w, 7)[..., None] + .01); hole = low(cv2.dilate((a < .8).astype(np.float32), np.ones((7, 7), np.uint8)) * (full > .5) * (low(w, 7) > .15), .8)[..., None] * crown[..., None]; f = (g * (1 - hole) + near * hole)[:, 64:-64]   # white specks inside the crowns take the colour around them
    a = np.maximum(a, full * crown * (full > .5)); a = a[:, 64:-64, None]; c = np.where(a > .02, (f - 255 * (1 - a)) / np.maximum(a, .25), f).clip(0, 255)
    p = grow_ring(np.dstack([c, a * 255]).round().astype(np.uint8)); down = 400; q = np.zeros_like(p); q[down:] = p[:-down]; q[:down, :, :3] = p[:1, :, :3]
    layer("far", misty(q, .26, (190, 212, 214), 1020, 1420, .85))

if STEP == "near":   # three painted trunks and a branch put together on a ring; where a painting was cut by its frame the edge becomes leafy
    def torn(p, l, r, seed):
        rs = np.random.RandomState(seed); h, w = p.shape[:2]; o = p.astype(np.float32); n = low(rs.randn(h, w), 9); n = n / n.std(); x = np.arange(w)[None]
        if l: o[..., 3] *= np.clip((x - 42 - 16 * n) / 3, 0, 1)
        if r: o[..., 3] *= np.clip((w - x - 42 - 16 * n) / 3, 0, 1)
        return o.astype(np.uint8)
    C = np.zeros((H3, W3, 4), np.float32)
    def lay(p, X, Y=0):
        global C; q = np.zeros_like(C); h = min(p.shape[0], H3 - Y); q[Y:Y + h, :p.shape[1]] = p[:h]; q = np.roll(q, X, 1); a, b = C[..., 3:] / 255, q[..., 3:] / 255; A = b + a * (1 - b); C = np.dstack([(q[..., :3] * b + C[..., :3] * a * (1 - b)) / np.maximum(A, 1e-4), A * 255])
    m = lambda n: matte(load(n), hole=90, loose=True, keep=.0008)
    lay(m("crown-1")[:, :1262], 715 - 1262); lay(torn(m("trunk-3-1"), 1, 1, 3), 2330); lay(torn(m("trunk-2-1"), 1, 1, 2), 1230); t1 = m("trunk-1-1"); t1[:278, :267, 3] = 0; lay(torn(t1, 1, 1, 1), 350)   # the left branch was lost in a painted sunbeam
    layer("near", misty(C.round().astype(np.uint8), .07, (176, 198, 196), 900, 1440, .96))

if STEP == "front":   # dark soft shapes close to the camera
    for i, grows in enumerate(("bottom", "bottom", "top-left", "top", "bottom", "bottom"), 1):
        p = matte(load(f"front-{i}-1"), hole=90, loose=True, keep=.004, green=i in (1, 5)).astype(np.float32); a = p[..., 3:] / 255; g = p[..., :3].mean(2, keepdims=True); c = np.array((20, 44, 42)) + (g - 90) * .16 * np.array((.75, 1, .9))
        h, w = a.shape[:2]; y = np.arange(h)[:, None, None] / h; c = c * (1 - .35 * (y if grows == "bottom" else 1 - y))      # darker where it grows from
        q = resize(np.dstack([c, a * 255]).clip(0, 255).astype(np.uint8), round(w * 1.5), round(h * 1.5)).astype(np.float32); q[..., :3] *= q[..., 3:] / 255
        m = 24; side = [0 if "bottom" not in grows and "top" in grows else m, 0 if grows == "bottom" else m, 0 if "left" in grows else m, m]   # no margin at the side it grows from
        q = cv2.copyMakeBorder(cv2.copyMakeBorder(q, side[0], side[1], side[2], side[3], cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), m, m, m, m, cv2.BORDER_REPLICATE); q = cv2.GaussianBlur(q, (0, 0), 4.5)[m:-m, m:-m]; q[..., :3] = q[..., :3] / np.maximum(q[..., 3:] / 255, .004)
        q = q.round().clip(0, 255).astype(np.uint8); al = q[..., 3] > 3; xs = np.where(al.any(0))[0]; ys = np.where(al.any(1))[0]; q = q[0 if "top" in grows else ys[0]:q.shape[0] if grows == "bottom" else ys[-1] + 1, 0 if "left" in grows else xs[0]:xs[-1] + 1]
        save(f"front-{i}", q, 84); pts[f"front-{i}"] = dict(size=[q.shape[1], q.shape[0]], grows=grows, note="put the side it grows from a little outside the screen")

def bare(f, seed, tone=(240, 222, 190), along="y"):
    """the painter leaves the place for the sign white like paper: here it becomes old bare wood with a soft grain, darker towards the bark"""
    h, w = f.shape[:2]; m = (f.min(2) > 200).astype(np.uint8); n, l = cv2.connectedComponents(m, connectivity=4); m = (l == l[seed[1], seed[0]]).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8)); rs = np.random.RandomState(7)
    norm = lambda a, k: a / a.std() * k; sx, sy = (2.4, 70) if along == "y" else (70, 2.4); g = norm(cv2.GaussianBlur(rs.randn(h, w).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy), 3.2) + norm(cv2.GaussianBlur(rs.randn(h, w).astype(np.float32), (0, 0), sigmaX=sx * 5, sigmaY=sy * 1.6), 3.4) + norm(low(rs.randn(h, w), 24), 3)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5); yy, xx = np.mgrid[:h, :w]; ys, xs = np.where(m > 0); side = np.clip((xs.max() - xx) / max(1, np.ptp(xs)), 0, 1); dark = np.exp(-d / 7) * 46 + np.exp(-d / 26) * 20 + (side - .5) * 16
    wood = np.array(tone, np.float32) + (g - dark)[..., None] * np.array((.75, 1, 1.25)); M = low(cv2.dilate(m, np.ones((5, 5), np.uint8)), 1.2)[..., None]; return (f * (1 - M) + wood * M).clip(0, 255).astype(np.uint8), (xs.min(), ys.min(), xs.max(), ys.max())
def soft_edges(p, sides, seed=3, deep=14):
    """what ran out of the picture ends in leafy lobes instead of a straight cut"""
    h, w = p.shape[:2]; rs = np.random.RandomState(seed); n = low(rs.randn(h, w), 11); n = n / n.std() * 6; yy, xx = np.mgrid[:h, :w]; d = np.full((h, w), 1e3, np.float32)
    for s in sides: d = np.minimum(d, {"l": xx, "r": w - 1 - xx, "t": yy, "b": h - 1 - yy}[s])
    q = p.copy(); q[..., 3] = (p[..., 3] * np.clip((d - deep - n) / 2.5, 0, 1)).astype(np.uint8); return q

if STEP == "tree":
    f, (x0, y0, x1, y1) = bare(load("climb-tree-1"), (428, 700)); q = soft_edges(matte(f), "lr"); ys, xs = np.where(q[..., 3] > 8); x, y = max(0, xs.min() - 8), max(0, ys.min() - 8); p = trim(q); save("climb-tree", p); al = p[..., 3] > 128
    P = lambda *v: [[a - x, b - y] for a, b in v]
    pts["climb-tree"] = dict(size=[p.shape[1], p.shape[0]], letter=P(((x0 + x1) // 2, (y0 + y1) // 2))[0], letterRadius=int((x1 - x0) / 2) - 8, letterTilt=0, place=[int(x0 - x), int(y0 - y), int(x1 - x), int(y1 - y)], steps=P((590, 716), (238, 572), (576, 524), (238, 398)), top=P((430, 110))[0], base=int(np.where(al.sum(1) > 60)[0].max()), note="steps: tops of the knobs, for hands and feet, from below; place: the whole bare place (x0, y0, x1, y1), room for two or three signs; top: where the crown begins")

if STEP == "branch":
    for i, disc, r, foot, grip, root in ((1, (600, 295), 60, (354, 268), (408, 386), 347), (2, (593, 316), 62, (449, 290), (313, 422), 398), (3, (619, 316), 49, (408, 299), (408, 407), 396)):
        f = load(f"branch-{i}-1").astype(np.float32); hue = np.clip((f[..., 0] - f[..., 1]) / 14, 0, 1) * np.clip((f[..., 0] - f[..., 2]) / 14, 0, 1); k = low(hue, 1.5)[..., None]; f = f * (1 - k) + 255 * (f / 255) ** .8 * np.array((1.0, .985, .95)) * k       # bark as light as on the tree
        yy, xx = np.mgrid[:f.shape[0], :f.shape[1]]; d = np.hypot(xx - disc[0], yy - disc[1]); w = (np.clip((r - d) / 8, 0, 1) * .6)[..., None]; f = f * (1 - w) + (low(f, 9) * .6 + np.array((247, 232, 201)) * .4) * w      # year rings so pale that a letter reads well
        q = matte(f.clip(0, 255).round().astype(np.uint8)); ys, xs = np.where(q[..., 3] > 8); y = max(0, ys.min() - 8); q = q[y:ys.max() + 9, :xs.max() + 9]; n = f"branch-{i}"; save(n, q)
        pts[n] = dict(size=[q.shape[1], q.shape[0]], letter=[disc[0], disc[1] - y], letterRadius=r, letterTilt=0, foot=[foot[0], foot[1] - y], grip=[grip[0], grip[1] - y], root=[0, root - y], note="root: middle of the thick end at the left edge, lay it behind the trunk, mirror the picture for the other side; foot: where soles stand; grip: the lower side, where hands hold")

if STEP == "crystal":   # the sign lies on the broad facet; tilt in degrees, clockwise
    for i, letter, r, tilt in ((1, (438, 398), 38, 0), (2, (440, 404), 36, 0), (3, (424, 372), 40, 1), (4, (230, 372), 42, 0), (5, (412, 400), 62, 0)):
        if i == 4: letter, tilt = (507, 380), 23
        n = f"crystal-{i}"; pa, pb, (x, y) = pair(f"{n}-1", f"{n}-lit-1", (n, n + "-lit")); al = pa[..., 3] > 128
        # asleep: quieter and a little cooler; awake: its own colour, strongest at the root. Moss and stone keep the warm light of the second painting
        a, b = pa[..., :3].astype(np.float32), pb[..., :3].astype(np.float32); hi, yy = pa.shape[0], np.arange(pa.shape[0])[:, None]; m = (a.mean(2) > 178) & al; cnt, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), connectivity=4); root = {1: 560, 2: 596, 3: 540, 4: 590, 5: 596}[i] - y; ok = [c for c in range(1, cnt) if st[c, 1] < root - 50 and st[c, 4] > 250]; m = cv2.morphologyEx(np.isin(lab, ok).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); m = low(m * (yy < root + 30), 1)[..., None]
        glow = np.array({1: (112, 240, 178), 2: (104, 208, 250), 3: (255, 168, 92), 4: (255, 200, 62), 5: (255, 124, 164)}[i], np.float32); up = np.clip((root + 10 - yy) / (root * .95), 0, 1)[..., None]; k = .52 * (1 - up) ** 1.25 + .09; lum = a / 255.
        lit = a * (1 - k) + lum * glow * k * 1.06 + 14 * m; A = a * np.array((.86, .885, .90)) + np.array((4, 6, 10)); pa[..., :3] = (a * (1 - m) + A * m).clip(0, 255); pb[..., :3] = (b * (1 - m) + lit * m).clip(0, 255); save(n, pa); save(n + "-lit", pb)
        pts[n] = dict(size=[pa.shape[1], pa.shape[0]], letter=[letter[0] - x, letter[1] - y], letterRadius=r, letterTilt=tilt, base=int(np.where(al.sum(1) > 20)[0].max()), other=n + "-lit", note="letter: middle of the clean facet; letterTilt: lean of the facet in degrees, clockwise; other: lit from inside, same frame")

if STEP == "cave":
    f = load("cave-1"); p = matte(f, hole=90, green=False).astype(np.float32); h, w = p.shape[:2]; rs = np.random.RandomState(4); n = low(rs.randn(h, w), 8); n = n / n.std(); x = np.arange(w)[None]; y = np.arange(h)[:, None]
    bend = 10 + np.abs(y - 800) ** 2 / 900. * (y > 700); p[..., 3] *= np.clip((np.minimum(x, w - 1 - x) - bend - 7 * n) / 3, 0, 1)      # the roots ran out of the picture: round, mossy ends instead of a straight cut
    p = p.round().astype(np.uint8); ys = np.where(p[..., 3].max(1) > 8)[0]; t = max(0, ys[0] - 10); p = p[t:ys[-1] + 11]
    gate = np.array([(455, 590), (470, 520), (520, 430), (590, 362), (690, 312), (735, 294), (800, 312), (905, 345), (980, 405), (1014, 480), (1044, 556), (1072, 640), (1082, 720), (1040, 800), (985, 850), (940, 884), (680, 892), (600, 830), (535, 775), (490, 700), (460, 630)], np.float32) - (0, t)
    m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(gate)], 255); m = low(m / 255., 1.6); front = p.copy(); front[..., 3] = (p[..., 3] * (1 - m)).astype(np.uint8); save("cave", p); save("cave-front", front)
    pts["cave"] = dict(size=[w, p.shape[0]], foot=[790, 896 - t], gate=[570, 394 - t, 995, 824 - t], base=925 - t, front="cave-front", note="foot: where she stands on the sill; gate: the dark inside (x0, y0, x1, y1); cave-front lies exactly on cave and has the opening cut out: put her between the two and she walks in behind the roots. Stand a bush at the outer ends of the roots")

if STEP == "caveback":
    # night inside: everything darker and bluer, only the crystals keep their light and give a little of it to the stones around
    f = load("cave-back-1").astype(np.float32); w3 = lambda x: np.hstack([x[:, -200:], x, x[:, :200]]); lo = lambda x, s: low(w3(x), s)[:, 200:-200]; r, g, b = f[..., 0], f[..., 1], f[..., 2]; y = np.arange(1088)[:, None]
    c = np.clip((np.minimum(g, b) - r - 14) / 22, 0, 1) * np.clip((f.mean(2) - 128) / 30, 0, 1) * (y > 560) * (y < 1040); c = cv2.morphologyEx(c.astype(np.float32), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); c = cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); c = lo(c, 1.2)
    grey = f.mean(2, keepdims=True); d = (grey + (f - grey) * .62); d = 255 * (d / 255) ** 1.35 * np.array((.44, .60, .66)) + np.array((6, 14, 20)); k = np.clip((y - 800) / 230., 0, 1)[..., None]; k = k * k * (3 - 2 * k); fog = np.array((52, 78, 88), np.float32) + (lo(grey[..., 0], 22)[..., None] - 150) * .10; d = d * (1 - k) + fog * k
    glow = (lo(c, 60) * 1.5 + lo(c, 18) * .55)[..., None]; d = d + glow * np.array((52, 120, 118)); o = d * (1 - c[..., None]) + np.minimum(f * np.array((.86, 1.0, 1.0)) + 8, 255) * c[..., None]
    p = grow_ring(np.dstack([o.clip(0, 255).round().astype(np.uint8), np.full((1088, 1632), 255, np.uint8)]), 2400, 1600)[..., :3]; save("cave-back", p, 88); pts["cave-back"] = dict(size=[2400, 1600], loops=True, note="not transparent")

def base(p): return int(np.where((p[..., 3] > 128).sum(1) > 20)[0].max())
if STEP == "life":
    for i in range(1, 6): p = trim(matte(load(f"bush-{i}-1"), hole=60, green=i != 5), 10); save(f"bush-{i}", p); al = np.where(p[-60:, :, 3].max(0) > 128)[0]; pts[f"bush-{i}"] = dict(size=[p.shape[1], p.shape[0]], root=[int(al.mean()), base(p)])
    for n, a, b, two in LIFE: pa, pb, o = pair(a, b, (n, n + two)); al = np.where(pa[-60:, :, 3].max(0) > 128)[0]; pts[n] = dict(size=[pa.shape[1], pa.shape[0]], root=[int(al.mean()), base(pa)], other=n + two)
    p = trim(matte(load(FIRE), hole=60), 10); save("fire", p); pts["fire"] = dict(size=[p.shape[1], p.shape[0]], root=[p.shape[1] // 2, base(p)])
t = json.dumps(pts, indent=1, ensure_ascii=False, default=int); open(PJ, "w").write(t + "\n")
