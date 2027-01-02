"""Painted things -> files for the game and things.json. python thingsfinal.py <raw dir> <forest dir> <step>
All numbers in the steps are read off the raw paintings; they are moved to the finished frame here."""
import io, json, os, sys
import cv2, numpy as np
from PIL import Image
from forestcut import matte, trim, resize, wall_of
RAW, OUT, STEP = sys.argv[1:4]; PJ = os.path.join(OUT, "things.json"); pts = json.load(open(PJ)) if os.path.exists(PJ) else {}; LIMIT = 118 * 1024
def keep(): t = json.dumps(pts, indent=1, ensure_ascii=False); open(PJ, "w").write(t)
load = lambda n: np.array(Image.open(f"{RAW}/{n}.png").convert("RGB"))
def low(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def pack(p, q):
    b = io.BytesIO(); Image.fromarray(p).save(b, "WEBP", quality=q, method=4, alpha_quality=100, exact=True); return b.getvalue()
def quiet(p):
    """transparent points are zero in all channels; only the 4 points beside the outline keep their colour, or the lossy file would darken the edge"""
    p = p.copy(); p[..., 3][p[..., 3] < 3] = 0; p[cv2.dilate(p[..., 3], np.ones((9, 9), np.uint8)) == 0] = 0; return p
def one(p, least=400):
    """only the thing itself: loose spots of light from the wall go away"""
    k, lab, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 20).astype(np.uint8)); keep_ = lab == 1 + st[1:, 4].argmax(); p = p.copy(); p[..., 3][cv2.dilate(keep_.astype(np.uint8), np.ones((5, 5), np.uint8)) == 0] = 0; return p
def save(n, p):
    for q in (90, 84, 78, 72):
        b = pack(p, q)
        if len(b) <= LIMIT: break
    open(f"{OUT}/{n}.webp", "wb").write(b); print(n, p.shape[1], p.shape[0], len(b) // 1024, "KB", "q", q, flush=True)
def frame(ps, pad=8):
    """one frame for all states of a thing"""
    u = np.maximum.reduce([p[..., 3] for p in ps]) > 8; ys, xs = np.where(u); h, w = u.shape; y0, y1, x0, x1 = max(0, ys.min() - pad), min(h, ys.max() + pad + 1), max(0, xs.min() - pad), min(w, xs.max() + pad + 1)
    return [p[y0:y1, x0:x1] for p in ps], (x0, y0)
def write(names, ps, high=900, note=None, **at):
    """at: foot, letter, top, ... as raw (x, y); letterRadius, base as raw lengths"""
    ps, (x0, y0) = frame(ps); ps = [quiet(p) for p in ps]; h, w = ps[0].shape[:2]; z = min(1, high / h)
    t = max(len(pack(resize(p, round(w * z), round(h * z)) if z < 1 else p, 78)) for p in ps); z *= min(1, (LIMIT * .95 / t) ** .6)      # a lacy thing gets smaller rather than blurred
    W, H = round(w * z), round(h * z); ps = [resize(p, W, H) if z < 1 else p for p in ps]; [save(n, p) for n, p in zip(names, ps)]
    d = dict(size=[W, H])
    for k, v in at.items():
        if k == "letterRadius": v = round(v * z)
        elif k == "base": v = round((v - y0) * z)
        elif isinstance(v, tuple): v = [round((v[0] - x0) * z), round((v[1] - y0) * z)]
        elif isinstance(v, list): v = [[round((a - x0) * z), round((b - y0) * z)] for a, b in v]
        d[k] = v
    if len(names) > 1: d["other"] = names[1] if len(names) == 2 else list(names[1:])
    if note: d["note"] = note
    pts[names[0]] = d; keep(); return ps
def berries(f):
    """places that are surely painted although they are blue, black, red or rose"""
    s = low(f, .8); R, G, B = (s[..., i] for i in range(3)); m = ((s.max(2) < 125) & (B > G + 4) | (R - G > 62) | (R > G + 9) & (B < G + 20) & (s.mean(2) > 185)).astype(np.uint8)
    return low(cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), .8)
def cut(n, band=31, fruit=False, **k):
    """matte() plus: lilac light of the wall on the outline, in narrow gaps and in painted shadows becomes neutral. Not for bluish things"""
    f = load(n); p = matte(f, **k); B, s = wall_of(f); near = cv2.dilate((p[..., 3] < 128).astype(np.uint8), np.ones((band, band), np.uint8)) > 0; near |= fruit; c = p[..., :3].astype(np.float32)
    gap = near & (np.abs(s - B).max(2) < 40) & (s[..., 2] > s[..., 1] + 24); p[..., 3][gap] = 0                        # a bit of wall between two roots
    c0 = f.astype(np.float32); m = berries(f) if fruit else None
    lil = np.clip((c[..., 2] - c[..., 1] - 6) / 14, 0, 1) * np.clip((c[..., 2] - c[..., 0] + 12) / 14, 0, 1) * near; c[..., 2] += lil * (np.minimum(c[..., 2], (c[..., 0] + c[..., 1]) / 2 + 2) - c[..., 2]); 
    if fruit: c = c * (1 - m[..., None]) + c0 * m[..., None]; p[..., 3] = np.maximum(p[..., 3], m * 255)
    p[..., :3] = c.clip(0, 255).round().astype(np.uint8); return p
def flood(n, near=9., pocket=5.5, least=120):
    """for petals that have almost the colour of the wall: the wall is poured away from the border, the pencil outline holds it back"""
    f = load(n); L = cv2.cvtColor((f / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); g = np.ones(f.shape[:2], np.uint8)
    for w in (41, 21):      # the wall, also where light falls on it: smoothed over what is surely wall
        B = L.reshape(-1, 3)[:0] if w == 41 else B; c = np.median(np.vstack([L[:12].reshape(-1, 3), L[-12:].reshape(-1, 3), L[:, :12].reshape(-1, 3), L[:, -12:].reshape(-1, 3)]), 0) if w == 41 else B; m = (np.linalg.norm(L - c, axis=2) < (16 if w == 41 else 9)).astype(np.float32); B = low(L * m[..., None], w) / (low(m, w)[..., None] + 1e-3)
    d = np.linalg.norm(cv2.GaussianBlur(L, (0, 0), .8) - B, axis=2); w_ = (d < near).astype(np.uint8); w_[:2] = w_[-2:] = 1; w_[:, :2] = w_[:, -2:] = 1; k, lab, st, _ = cv2.connectedComponentsWithStats(w_, connectivity=4); wall = lab == lab[0, 0]
    k, lab, st, _ = cv2.connectedComponentsWithStats(((d < pocket) & ~wall).astype(np.uint8), connectivity=4)
    for j in range(1, k):
        if st[j, 4] >= least and d[lab == j].mean() < pocket * .55: wall |= (cv2.dilate((lab == j).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (d < near)
    solid = cv2.morphologyEx((~wall).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))); a = np.clip((low(solid, .9) - .35) / .5, 0, 1); core = (cv2.erode(solid, np.ones((3, 3), np.uint8)) > 0); edge = (a > 0) & ~core
    c = cv2.inpaint(f, (~core & (cv2.dilate(solid, np.ones((7, 7), np.uint8)) > 0)).astype(np.uint8), 2, cv2.INPAINT_TELEA); q = f.copy(); dark = f.mean(2) < c.mean(2) - 4; mix = np.where(dark, .45, .85)[..., None]; q[edge] = (c * mix + f * (1 - mix))[edge].round().astype(np.uint8)
    return np.dstack([q, (a * 255).round().astype(np.uint8)])
NOTE = "foot: where soles stand; letter: middle of the clean pale place"

if STEP == "stones":
    for n, raw, foot, letter, r, base in (("stone-1", "stone-1-1", (367, 212), (375, 560), 120, 950), ("stone-2", "stone-2-3", (395, 280), (420, 555), 150, 925), ("stone-3", "stone-3-1", (420, 272), (420, 540), 140, 850)):
        write([n], [cut(raw)], foot=foot, letter=letter, letterRadius=r, letterTilt=0, base=base, note=NOTE + "; base: the line of the water")

if STEP == "stumps":
    for n, raw, foot, letter, r, base in (("stump-2", "stump-2-1", (388, 142), (393, 478), 55, 985), ("stump-3", "stump-3-2", (570, 206), (606, 375), 112, 655), ("stump-4", "stump-4-1", (490, 308), (474, 440), 76, 812)):
        write([n], [cut(raw)], foot=foot, letter=letter, letterRadius=r, letterTilt=0, base=base, note=NOTE + "; base: the line that stands on the ground")

def turn(p, deg):
    """turns a cut thing clockwise, for paintings that lean"""
    h, w = p.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), -deg, 1); q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M, (w, h), flags=cv2.INTER_CUBIC); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.clip(0, 255).round().astype(np.uint8)
if STEP == "logs":
    for n, raw, foot, letter, r, base, lean in (("log-2", "log-2-2", (590, 208), (590, 326), 76, 480, 0), ("log-3", "log-3-1", (560, 268), (559, 387), 78, 522, 2.5), ("log-4", "log-4-2", (600, 240), (637, 329), 56, 427, 0)):
        write([n], [turn(cut(raw), lean) if lean else cut(raw)], foot=foot, letter=letter, letterRadius=r, letterTilt=0, base=base, note=NOTE + "; base: the line that stands on the ground or in the water; the whole upper side can be walked on")

if STEP == "brambles":
    for n, raw, base in (("bramble-1", "bramble-1-1", 615), ("bramble-2", "bramble-2-1", 690), ("bramble-3", "bramble-3-2", 550), ("bramble-4", "bramble-4-1", 668)):
        p = cut(raw, green=True, hole=24, fruit=True); write([n], [p], base=base, grows="bottom", note="base: the line of the ground; soft and not solid, to jump over")

if STEP == "ladder":
    write(["ladder-1"], [cut("ladder-1-4", hole=24)], rungs=[(316, 948), (366, 704), (415, 460), (465, 217)], letterRadius=42, letterTilt=0, top=(465, 166), base=1142,
          note="rungs: middles of the clean places on the steps, from the lowest to the highest; feet stand 41 points above such a middle; top: upper edge of the highest step; base: the line of the ground")
    write(["ladder-2"], [cut("ladder-2-1", hole=24)], rungs=[(325, 768), (372, 494), (412, 220)], letterRadius=82, letterTilt=0, top=(412, 124), base=958,
          note="rungs: middles of the clean places on the steps, from the lowest to the highest; feet stand 91 points above such a middle; top: upper edge of the highest step; base: the line of the ground")

if STEP == "islet":
    write(["islet-1"], [cut("islet-1-1")], foot=(590, 182), letter=(600, 342), letterRadius=74, letterTilt=0, base=436, note=NOTE + "; base: the line of the water")
if STEP == "basket":   # she sits between the two: basket-1, then she, then basket-1-front
    p = cut("basket-1-2"); h, w = p.shape[:2]; rim = np.interp(np.arange(w), [0, 80, 90, 112, 145, 210, 328, 442, 573, 680, 742, 782, 806, 822, w], [372, 372, 402, 424, 447, 468, 483, 488, 483, 468, 448, 426, 404, 340, 300]); q = p.copy()
    q[..., 3] = (q[..., 3] * np.clip(np.arange(h)[:, None] - rim[None], 0, 1)).astype(np.uint8); write(["basket-1", "basket-1-front"], [p, q], sit=(450, 560), rim=(450, 488), letter=(447, 610), letterRadius=108, letterTilt=0, base=790,
        note="other: the front wall, lies exactly on basket-1; put the girl between the two; sit: where she sits, hidden by the front wall; rim: upper edge of the front wall")

if STEP == "log-bridge":
    write(["log-bridge"], [cut("log-bridge-knot-2")], foot=(610, 126), left=(96, 128), right=(1104, 128), base=314, note="foot, left, right: middle and ends of the line on which soles stand; base: lower edge of the bark, it hangs free over the water")
if STEP == "water":   # the strip of the surface goes over into the deep water, which has no seam in any direction
    deep = load("water-deep-4").astype(np.float32); f = load("water-top-1").astype(np.float32); N = 2048; H = 220; wrap = lambda a, s: low(np.hstack([a[:, -200:], a, a[:, :200]]), s)[:, 200:-200]
    b = np.hstack([deep[:, -64:], deep, deep[:, :64]]); hat = lambda a, k: cv2.morphologyEx(cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(np.float32)
    lil = (f[..., 2] - f[..., 1] > 30) & (f[..., 0] > f[..., 1]); line = np.array([np.where(~lil[:, x] & (np.arange(384) > 60))[0].min() for x in range(N)], np.float32); line = np.array([np.median(np.roll(line, 40 - x)[:81]) for x in range(N)]); line = wrap(np.repeat(line[None], 5, 0), 14)[2]
    y0 = int(line.min()) - 6; ring = np.hstack([f[:, -64:], f, f[:, :64]]); m = cv2.dilate((hat(ring, 13) > 14).astype(np.uint8), np.ones((3, 3), np.uint8)); soft = cv2.inpaint(ring.astype(np.uint8), m, 4, cv2.INPAINT_TELEA).astype(np.float32); f2 = (ring * .25 + soft * .75)[:, 64:-64]     # pencil lines on water only as a hint
    yy = np.arange(384)[:, None] - line[None]; grass = (yy > 0) & (yy < 16); src = np.clip(np.arange(384)[:, None] + np.where(yy < 12, 12 - yy, 0), 0, 383).astype(int); f2 = np.take_along_axis(f2, np.repeat(src[..., None], 3, 2), 0)      # the brown outline is replaced by the water under it
    f2 += (deep.mean((0, 1)) - f2[130:330].mean((0, 1))) * .65; top = np.exp(-((yy - 7) / 4.) ** 2)[..., None]; f2 = f2 * (1 - .5 * top) + np.array((240, 246, 236)) * .5 * top      # one light line of sky along the surface
    f2 += (deep.mean((0, 1)) - wrap(f2, 45)) * .6       # no big yellow or grey clouds
    rs = np.random.RandomState(11); g = np.zeros((384, N + 800), np.float32); X = np.arange(N + 800)[None]; Y = np.arange(384)[:, None]; wob = low(rs.randn(384, N + 800), 5); wob = wob / wob.std()
    for k in range(64):      # glints: thin pale strokes, long and dense at the surface, rare and short below
        cy = 12 + 120 * rs.rand() ** 1.7; w = rs.uniform(40, 150) * (1 - cy / 260); h_ = rs.uniform(1.8, 4.6); cx = rs.uniform(0, N); w0 = np.sin(X / rs.uniform(30, 60) + k) * 2.2; s_ = np.zeros_like(g)
        for o_ in (-N, 0, N): s_ = np.maximum(s_, np.clip(1.15 - ((X - 400 - cx - o_) / w) ** 2 - ((Y - 70 - cy - w0 - (line.mean() - 70)) / h_) ** 2 + .22 * wob, 0, .5) * 2)
        g = np.maximum(g, s_ * (.72 - cy / 300))
    g = low(g[:, 400:-400], .7)[..., None]; f2 = f2 * (1 - g) + np.array((242, 248, 238)) * g
    a = np.clip(yy / 9., 0, 1); a = a * a * (3 - 2 * a) * 255; p = np.dstack([f2, a])[y0:y0 + H]; k = np.clip((np.arange(H) - 110) / 104., 0, 1); k = (k * k * (3 - 2 * k))[:, None, None]; d2 = np.hstack([deep, deep])[-H:]; p[..., :3] = p[..., :3] * (1 - k) + d2 * k
    save("water-top", p.clip(0, 255).round().astype(np.uint8)); save("water-deep", np.dstack([deep, np.full(deep.shape[:2], 255.)]).round().astype(np.uint8))
    pts["water-top"] = dict(size=[N, H], loops=True, surface=int(line.mean()) - y0 + 7, below="water-deep", note="surface: the line of the water; its lower edge continues in water-deep: put water-deep directly below, x counted from the same place")
    pts["water-deep"] = dict(size=[1024, 1024], loops="both", note="no seam in any direction; not transparent, the game may draw both with some transparency"); keep()
if STEP == "banks":   # the land end is the old strip itself, so the bank stands directly beside ground-top; water covers what is below the line
    EARTH = np.array((56, 42, 37), np.float32); G = np.array(Image.open(f"{OUT}/ground-top.webp").convert("RGBA")); W, H, TOP = 1024, 640, 48
    strip = np.zeros((H, 2048, 4), np.float32); strip[TOP:TOP + 420] = G; strip[TOP + 420:] = (*EARTH, 255)
    for side, raw in (("left", "bank-left-3"), ("right", "bank-right-4")):
        f = load(raw); gd = np.array(Image.open(f"{RAW}/../things-guides/bank-{side}.png").convert("RGB")); old = strip[:, :W] if side == "left" else strip[:, -W:]
        if side == "right": f, gd, old = f[:, ::-1].copy(), gd[:, ::-1], old[:, ::-1]      # the land is now always at the left
        g = lambda a: cv2.cvtColor(a[:, :420].copy(), cv2.COLOR_RGB2GRAY); r, M = cv2.findTransformECC(g(gd), g(f), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 200, 1e-6), None, 5); f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        pg, pl = matte(f, green=True, hole=24), matte(f, reach=21); v = np.clip((np.arange(W) - 860) / 30., 0, 1)[None, :, None]; p = (pg * (1 - v) + pl * v).astype(np.float32); x = np.arange(W)[None]; y = np.arange(H)[:, None]
        m = ((gd[..., 2] < gd[..., 1] + 8) & (p[..., 3] > 200) & (x < 560) & (y < 440)).astype(np.float32); d = low((gd.astype(np.float32) - f) * m[..., None], 26) / (low(m, 26)[..., None] + .03); p[..., :3] += d * np.clip((700 - x) / 200., 0, 1)[..., None]      # the tone of the strip
        solid = (p[..., 3] > 128).astype(np.uint8); solid[-1] = 1; far = np.clip((cv2.distanceTransform(cv2.copyMakeBorder(solid, 0, 60, 60, 0, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[:H, 60:] - 60) / 90, 0, 1)
        t = np.clip((y - 338) / 118., 0, 1); t = (t * t * (3 - 2 * t) * far)[..., None]; p[..., :3] = p[..., :3] * (1 - t) + EARTH * t; deep = np.clip((y - 430) / 200., 0, 1)[..., None] * .55 * (1 - t); p[..., :3] = p[..., :3] * (1 - deep) + EARTH * deep
        k = np.clip((x - 96) / 190., 0, 1)[..., None]; k = k * k * (3 - 2 * k); A = old[..., 3:] * (1 - k) + p[..., 3:] * k; rgb = (old[..., :3] * old[..., 3:] * (1 - k) + p[..., :3] * p[..., 3:] * k) / np.maximum(A, 1e-3); q = np.dstack([rgb, A]).clip(0, 255).round().astype(np.uint8)[TOP:]
        for cx, cy, rx, ry in (((702, 266, 47, 25), (807, 325, 73, 44)) if side == "left" else ((806, 322, 73, 45), (904, 404, 48, 31))):      # grey stones have almost the colour of the wall: they are filled by hand
            e = np.hypot((x - cx) / rx, (y[:H - TOP] - cy) / ry); e = (np.clip((1 - e) * 12, 0, 1) * (q[..., 3] < 250))[..., None]; q = (q * (1 - e) + np.dstack([f[TOP:], np.full((H - TOP, W), 255)]) * e).round().astype(np.uint8)
        x1 = int(min(W, np.where(q[..., 3].max(0) > 8)[0].max() + 8)); q = q[:, :x1]; q = quiet(q); end = lambda u: int(u) if side == "left" else x1 - 1 - int(u); q = q if side == "left" else q[:, ::-1]; print(side, "fit", round(r, 3)); save("bank-" + side, q)
        pts["bank-" + side] = dict(size=[x1, H - TOP], foot=84, lastStep=end(384), water=350, slope=[[end(a), b] for a, b in ((384, 84), (600, 200), (730, 276), (860, 350))], note=("its left edge continues the right edge of ground-top" if side == "left" else "its right edge continues the left edge of ground-top") +
            "; foot: the line on which soles stand on the land; lastStep: x where the slope begins; slope: points of the way down; water: a good line for the surface, put water-top in front of the bank")
    keep()
if STEP == "log-5":
    write(["log-5"], [cut("log-5-3")], foot=(620, 256), letter=(620, 357), letterRadius=58, letterTilt=0, base=568, note=NOTE + "; base: the line of the ground or of the water")
if STEP == "stones-2":
    write(["stone-4"], [cut("stone-4-5")], foot=(381, 288), letter=(374, 476), letterRadius=98, letterTilt=0, base=944, note=NOTE + "; base: the line of the ground or of the water")
if STEP == "reeds":
    for n, raw, base in (("reeds-1", "reeds-1-1", .923), ("reeds-2", "reeds-2-1", .806), ("reeds-3", "reeds-3-1", .9)):
        p = cut(raw, green=True, hole=24, fruit=n == "reeds-2"); H = p.shape[0]; k, lab, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 20).astype(np.uint8)); big = 1 + st[1:, 4].argmax(); p[..., 3][(lab != big) & (p[..., 3] > 0) & (st[lab, 4] < 400)] = 0; p[:H // 5, :p.shape[1] // 6, 3] = 0
        write([n], [p], base=round(base * H), grows="bottom", note="base: the line of the water")
def seam(p, c, reach=110):
    """the way from top to bottom near x = c that runs along pencil outlines and gaps, so no leaf is cut through"""
    a = p[..., 3] / 255.; L = cv2.GaussianBlur(p[..., :3].mean(2).astype(np.float32), (0, 0), .7) * a; h, w = L.shape; x0, x1 = c - reach, c + reach; cost = L[:, x0:x1] + 6 + np.abs(np.arange(x0, x1) - c) * .12
    best = cost.copy(); back = np.zeros(cost.shape, int); n = x1 - x0
    for y in range(1, h):
        q = np.stack([np.pad(best[y - 1], 2, constant_values=1e9)[2 + k:2 + k + n] + abs(k) * 9 for k in (-2, -1, 0, 1, 2)]); back[y] = q.argmin(0) - 2; best[y] += q.min(0)
    x = np.zeros(h, int); x[-1] = best[-1].argmin()
    for y in range(h - 1, 0, -1): x[y - 1] = np.clip(x[y] + back[y, x[y]], 0, n - 1)
    return x + x0
def leafy(p, c, base, top, side):
    """one half of a round bush; its new inner edge is made of tufts of leaves with a pencil outline, like the rest"""
    h, w = p.shape[:2]; rs = np.random.RandomState(5 + side); H = base - top; K = 4; y = np.linspace(0, 1, 200); x = c + side * (-14 * np.sin(y * 5) + 150 * np.clip((y - .5) / .5, 0, 1) ** 2.2); Y = base - y * H      # the edge, from the ground to the top
    m = np.zeros((h * K, w * K), np.uint8); poly = [(a, b) for a, b in zip(x, Y)] + [(c + side * 900, top - 60), (c + side * 900, base + 60), (x[0], base + 60)]; cv2.fillPoly(m, [(np.array(poly) * K).astype(np.int32)], 255); i = 0
    while i < 200: r = rs.uniform(13, 27); cv2.ellipse(m, (int((x[i] + side * 4) * K), int((Y[i] + 4) * K)), (int(r * 1.15 * K), int(r * K)), rs.uniform(-30, 30), 0, 360, 255, -1); i += max(3, int(r * 1.35 / H * 200))
    a = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; line = np.zeros_like(m); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(line, cs, -1, 255, 8); line = cv2.resize(line, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * .85
    near = low(a, 16); q = p.astype(np.float32); q[..., :3] *= (1 - .22 * np.clip((1 - near) * 2, 0, 1) * (a > 0))[..., None]; q[..., :3] = q[..., :3] * (1 - line[..., None]) + np.array((74, 52, 46)) * line[..., None]; q[..., 3] *= np.maximum(a, line * (a > 0)); return q
def over(a, b):
    """b laid on a, both with premultiplied colour"""
    return b + a * (1 - b[..., 3:] / 255)
def tufts(shape, base, places):
    """low clumps of grass and flowers at the foot of a bush, so that it does not end in a straight line. places: (which, scale, x, how far it ends above the ground)"""
    p = cut("hide-3-open-4", fruit=True); h, w = p.shape[:2]; z = (p[..., 2].astype(int) > p[..., 1].astype(int) + 5) & (p[..., 2] > 110) & (p[..., 0] < 215); z = cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; p[z, 3] = 0; out = np.zeros((*shape, 4), np.float32); each = []
    for edge, x0, x1, mid in (([(470, 340), (395, 415), (378, 440), (378, 500), (398, 580), (414, 640), (411, 720)], 0, 1, 240), ([(575, 335), (640, 420), (657, 480), (655, 530), (637, 600), (627, 640), (622, 720)], w, 0, 790)):      # the painting has a stone between the two clumps
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array([(x0, 0), (edge[0][0], 0)] + edge + [(edge[-1][0], h), (x0, h)])], 1); q = p.copy(); q[m == 0] = 0; q = one(q).astype(np.float32); q[..., :3] *= q[..., 3:] / 255; each.append((q, mid))
    for which, k, x, up in places:
        q, mid = each[which]; flip = k < 0; k = abs(k); M = np.float32([[-k if flip else k, 0, x + (mid if flip else -mid) * k], [0, k, base - up - 705 * k]]); q = cv2.GaussianBlur(q, (0, 0), .42 / k) if k < .7 else q; out = over(out, cv2.warpAffine(q, M, shape[::-1], flags=cv2.INTER_LINEAR))
    return out
def ragged(p, base, seed, deep=26):
    """blades end at different heights"""
    rs = np.random.RandomState(seed); w = p.shape[1]; x = np.cumsum(rs.uniform(7, 19, w // 8)); cutline = np.interp(np.arange(w), x, rs.uniform(-3, deep, len(x))); p = p.copy(); p[..., 3] = (p[..., 3] * np.clip(base + 1 - cutline[None] - np.arange(p.shape[0])[:, None], 0, 1)).astype(np.uint8); return p
def part(p, c, base, deg, foot=0, soft=False, more=(None, None)):
    """parts a bush like a curtain: every stem stays in the ground and bends aside, the higher the more"""
    h, w = p.shape[:2]; s = cv2.medianBlur(seam(p, c).astype(np.float32)[:, None], 5)[:, 0]; q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; out = np.zeros_like(q); top = np.where(p[..., 3].max(1) > 8)[0].min(); H = base - top
    t = np.arange(0, H + 200); phi = np.radians(deg) * np.clip(t / H, 0, 1) ** .6; X = np.cumsum(np.sin(phi)) + foot; Y = np.cumsum(np.cos(phi)); yy, xx = np.mgrid[:h, :w].astype(np.float32)
    up = np.interp(base - yy, Y, t); up = np.where(yy >= base, base - yy, up); go = np.interp(np.maximum(up, 0), t, X)
    for side in (-1, 1):
        if soft: m = leafy(p, c, base, top, side); m[..., :3] *= m[..., 3:] / 255
        else:
            z = ((np.arange(w)[None] - s[:, None]) * side >= -1) & (p[..., 3] > 20); k, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(z.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))); z = np.isin(lab, 1 + np.where(st[1:, 4] > 900)[0]); m = q * np.clip(low(cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)), .7), 0, 1)[..., None]
        if more[0] is not None: m = over(m, more[side > 0])
        r = cv2.remap(m, (xx - side * go).astype(np.float32), (base - up).astype(np.float32), cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0)).clip(0, 255); out = r + out * (1 - r[..., 3:] / 255)
    out[..., :3] /= np.maximum(out[..., 3:] / 255, .004); return out.clip(0, 255).round().astype(np.uint8)
BEAM = [(155,360),(158,348),(169,340),(178,342),(170,338),(171,332),(178,330),(164,322),(165,318),(172,314),(164,302),(166,297),(176,297),(186,305),(189,296),(194,301),(200,296),(202,297),(201,288),(205,281),(211,280),(201,268),(201,261),(206,256),(214,254),(202,238),(203,232),(212,230),(224,244),(226,234),(234,229),(242,230),(248,236),(250,227),(256,226),(259,232),(258,223),(250,216),(249,211),(255,206),(260,201),(267,198),(255,192),(248,182),(252,179),(253,170),(260,170),(269,178),(278,188),(281,177),(289,172),(294,174),(297,182),(305,170),(312,160),(320,157),(309,154),(310,150),(316,149),(308,135),(308,130),(315,130),(326,140),(330,140),(335,148),(336,140),(342,126),(349,134),(356,126),(366,125),(379,126),(370,110),(372,105),(380,110),(390,122),(391,113),(398,110),(398,101),(410,107),(420,92),(420,0),(0,0),(0,360)]      # a ray of light beside hide-1-back, along the outline
if STEP == "hide":     # an animal sits between the back and the front; all layers of one bush have the same frame
    for n, raws, base, down, seat, c, fruit in ((1, ("hide-1-back-4", "hide-1-front-3"), 765, -8, (512, 700), 512, False), (2, ("hide-2-back-3", "hide-2-front-3"), 885, 230, (512, 830), 505, False), (3, ("hide-3-back-2", "hide-3-front-3"), 795, -6, (512, 740), 512, True)):
        b, f = [one(cut(r, fruit=fruit)) for r in raws]; h, w = b.shape[:2]; P = 230
        if n == 1: m = np.ones((h, w), np.uint8); cv2.fillPoly(m, [np.array(BEAM)], 0); b[m == 0] = 0; b = one(b); ink = np.zeros((h * 4, w * 4), np.uint8); cv2.polylines(ink, [np.array(BEAM[:-3]) * 4 + 4], False, 255, 7, cv2.LINE_AA); ink = (cv2.resize(ink, (w, h), interpolation=cv2.INTER_AREA) / 255. * .8)[..., None]; b = np.dstack([b[..., :3] * (1 - ink) + np.array((92, 64, 54)) * ink, np.maximum(b[..., 3:], ink * 255)]).round().astype(np.uint8)
        if n == 2:
            for p in (b, f): q = cv2.GaussianBlur(p[..., :3], (0, 0), 1).astype(int); z = (q[..., 2] > q[..., 1] + 9) & (q[..., 2] > q[..., 0] + 4) & (q[..., 2] > 135) & (p[..., 3] > 0); k_, lab, st, _ = cv2.connectedComponentsWithStats(z.astype(np.uint8)); z = z & (st[lab, 4] > 24); z = cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; p[z & (q.min(2) > 105), 3] = 0       # wall between the blades
        b, f = [np.pad(p, ((0, 0), (P, P), (0, 0))) for p in (b, f)]; f = np.roll(f, down, 0); f[:max(down, 0)] = 0; y = np.arange(h)[:, None]; k = np.clip(base + 4 - y, 0, 1)
        for p in (b, f): p[..., 3] = p[..., 3] * k
        a, o = ((9, 34), (17, 76)) if n == 1 else ((17, 14), (34, 34))
        more = (None, None) if n < 3 else [tufts(f.shape[:2], base - 5, [(i, k, x + P, up) for i, k, x, up in t]) for t in ([(1, -.5, 330, 9), (0, .6, 212, 2), (0, -.4, 428, -2)], [(0, -.52, 700, 9), (1, .6, 815, 2), (1, .42, 592, -2)])]
        f = ragged(f, base, n, (14, 24, 30)[n - 1]); f = one(f); g = f.astype(np.float32); g[..., :3] *= g[..., 3:] / 255; g = g if n < 3 else over(over(g, more[0]), more[1]); g[..., :3] /= np.maximum(g[..., 3:] / 255, .004); g = g.clip(0, 255).round().astype(np.uint8)
        write([f"hide-{n}-back", f"hide-{n}-front", f"hide-{n}-half", f"hide-{n}-open"], [b, g, part(f, c + P, base, *a, n == 1, more), part(f, c + P, base, *o, n == 1, more)], seat=(seat[0] + P, seat[1]), base=base, grows="bottom",
            note="all layers have the same size: lay them exactly on each other. back, then the animal, then front; front -> half -> open parts the leaves. seat: the animal sits here; base: the line of the ground")
    for n, W, H, sx, sy, by in ((1, 1114, 720, 552, 643, 708), (2, 896, 714, 464, 651, 702)):      # the game already knows these frames
        d = pts[f"hide-{n}-back"]; dx, dy = sx - d["seat"][0], sy - d["seat"][1]
        for l in ("back", "front", "half", "open"):
            i = Image.open(f"{OUT}/hide-{n}-{l}.webp").convert("RGBA"); q = np.zeros((H + 40, W + 40, 4), np.uint8); q[dy + 20:dy + 20 + i.height, dx + 20:dx + 20 + i.width] = np.array(i); save(f"hide-{n}-{l}", q[20:-20, 20:-20])
        print("moved", dx, dy, d["base"] + dy - by); d.update(size=[W, H], seat=[sx, sy], base=d["base"] + dy)
    keep()
def hue(p, raw, deg, gain=1., least=10, lift=0):
    """rose petals painted over in one pure colour (deg: its place on the Lab circle); light and brush strokes stay, leaves keep their colour. Above row 480 there are only petals: no holes there"""
    q = p.copy(); f = load(raw); u = cv2.morphologyEx((q[..., 3] > 128).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); _, lab, st, _ = cv2.connectedComponentsWithStats(1 - u, connectivity=4); u = (u > 0) | (st[lab, 4] < 3000)
    B, sm = wall_of(f); gaps = cv2.erode(u.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; gaps &= (np.arange(len(u))[:, None] < 440) & ((np.abs(sm - B).max(2) > 26) | (cv2.erode(u.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0)); q[..., 3][gaps] = 255; p = q
    inner = cv2.erode((p[..., 3] > 250).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; rgb = np.where(inner[..., None], load(raw), p[..., :3]); L = cv2.cvtColor((rgb / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); a, b = L[..., 1].copy(), L[..., 2].copy()
    m = (a > 3).astype(np.uint8); m[:480] = 1; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) * ((a > -4) | (np.arange(len(a))[:, None] < 480)); k, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = low(np.isin(lab, 1 + np.where(st[1:, 4] > 4000)[0]), .7)
    C = np.maximum(np.hypot(a, b), least * np.clip((L[..., 0] - 30) / 40, 0, 1)) * gain; C = np.where(C > 38, 38 + (C - 38) * .4, C); t = np.deg2rad(deg); L[..., 1] = a * (1 - m) + C * np.cos(t) * m; L[..., 2] = b * (1 - m) + C * np.sin(t) * m; L[..., 0] = np.clip(L[..., 0] + lift * m * (L[..., 0] > 45), 0, 100)
    q[..., :3] = (cv2.cvtColor(L, cv2.COLOR_LAB2RGB) * 255).clip(0, 255).round().astype(np.uint8); return q
if STEP == "petals":
    for n, cup, base, turn_ in (("petals-pot-1", (367, 356), 898, None), ("petals-pot-2", (356, 324), 850, None), ("petals-pot-3", (354, 350), 896, (252, .9)), ("petals-pot-4", (346, 312), 896, (311, .95))):
        p = cut(n + "-1", green=True, hole=24, fruit=True)
        if turn_: p = hue(p, n + "-1", *turn_)
        write([n], [p], cup=cup, base=base, grows="bottom", note="cup: the middle of the cup, things are put there; base: the line of the ground")
if STEP == "vines":   # both are cut off at the upper edge, the game hangs them from a branch or from above the screen
    write(["vine-1"], [one(cut("vine-1-3", green=True, hole=24))], grip=(320, 940), tops=[(192, 4), (448, 4)], grows="top", note="a swing of one liana; grip: the lowest part, to hold on to or to sit on; tops: where it hangs")
    write(["vine-2"], [one(cut("vine-2-4", green=True, hole=24))], grip=(238, 956), tops=[(222, 4)], grows="top", note="grip: middle of the knob of moss, to hold on to; tops: where it hangs")
def lit(p, raw):
    """second state of a cut thing: same outline, colours of the second painting; the glow on the wall stays outside"""
    f = load(raw); q = p.copy(); k = cv2.erode((p[..., 3] > 250).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; q[k, :3] = f[k]
    c = cv2.inpaint(q[..., :3], ((~k) & (p[..., 3] > 0)).astype(np.uint8), 3, cv2.INPAINT_TELEA); e = (~k) & (p[..., 3] > 0); q[e, :3] = (c[e] * .6 + p[e, :3] * .4).round().astype(np.uint8); return q
if STEP == "lamps":
    for n, raw, tie, lights, r in (("lamps-1", "lamps-1-1", (352, 58), [(352, 588)], [185]), ("lamps-2", "lamps-2-hang-2", (403, 50), [(236, 476), (580, 618)], [100, 110]), ("lamps-3", "lamps-3-hang-1", (510, 46), [(200, 504), (520, 700), (822, 440)], [110, 140, 120])):
        p = one(cut(raw)); ps = [p] + ([lit(p, f"{n}-lit-1")] if os.path.exists(f"{RAW}/{n}-lit-1.png") else []); write([n, n + "-lit"][:len(ps)], ps, tie=tie, lights=lights, grows="top", note="tie: the knot by which it hangs; lights: middle of each lantern, from the left to the right; other: the lanterns are lit, same size and place")
if STEP == "bells":   # stem and leaves are the same picture in all states, only the flowers change
    for n, base_, shut_, half_, bells in (("bells-1", "bells-1-4", "bells-1-shut-5", "bells-1-half-6", [(470, 220, 1.2)]), ("bells-2", "bells-2-3", "bells-2-shut-5", "bells-2-half-6", [(205, 210, 1.05), (625, 430, 1.05)]), ("bells-3", "bells-3-4", "bells-3-shut-5", "bells-3-half-5", [(600, 100, .92), (210, 340, .98), (830, 540, .98)])):
        o = one(flood(base_)); H, W = o.shape[:2]; box = np.zeros((H, W), np.float32)
        for x, y, k in bells: box[int(y + 2):int(y + 296 * k), max(0, int(x - 172 * k)):int(x + 172 * k)] = 1
        box = low(box, 3)[..., None]; lab = lambda p: cv2.cvtColor((p[..., :3] / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); pink = lambda p, L: (p[..., 3] > 250) & (L[..., 1] > 12) & (box[..., 0] > .5); Lo = lab(o); mo = Lo[pink(o, Lo)].mean(0); ps = []
        for raw in (shut_, half_):
            p = one(flood(raw)); L = lab(p); m = low(np.clip((L[..., 1] - 3) / 8, 0, 1), .7)[..., None]; L += m * (mo - L[pink(p, L)].mean(0)) * np.array((.6, .9, .9), np.float32); p[..., :3] = (cv2.cvtColor(L, cv2.COLOR_LAB2RGB) * 255).clip(0, 255).round().astype(np.uint8)
            a, b = o[..., 3:] * (1 - box), p[..., 3:] * box; A = a + b; ps.append(one(np.dstack([(o[..., :3] * a + p[..., :3] * b) / np.maximum(A, 1e-3), A]).clip(0, 255).round().astype(np.uint8)))
        write([n, n + "-half", n + "-lit"], ps + [lit(o, f"{n}-lit-1")], cups=[(x, y + 135 * k) for x, y, k in bells], base=965, grows="bottom", note="cups: middle of each flower, from the first to the last; base: the line of the ground; states on the same canvas: asleep, half open, open and glowing")
if STEP == "bridge":
    for n, raw in (("plank-1", "plank-1-2"), ("plank-2", "plank-2-plain-4"), ("plank-3", "plank-3-1"), ("plank-4", "plank-4-2"), ("plank-5", "plank-5-1"), ("plank-6", "plank-6-2")):
        if os.path.exists(f"{RAW}/{raw}.png"): write([n], [one(flood(raw))], high=180, foot=(480, 118), ropes=[(120, 190), (840, 190)], note="foot: where soles stand; ropes: good places for the ropes that carry the board")
    for n, raw, tie, base in (("post-1", "post-1-1", (224, 282), 895), ("post-2", "post-2-4", (224, 362), 872), ("post-3", "post-3-2", (224, 340), 880)):
        if os.path.exists(f"{RAW}/{raw}.png"): write([n], [one(cut(raw))], tie=tie, base=base, grows="bottom", note="tie: where the rope of the railing is tied; base: the line of the ground")
    p = one(cut("rope-1")); ys = np.where(p[..., 3].max(1) > 8)[0]; p = quiet(p[ys.min() - 4:ys.max() + 5]); save("rope-1", p); pts["rope-1"] = dict(size=[p.shape[1], p.shape[0]], loops=True, middle=p.shape[0] // 2, note="no seam from the right end to the left end: repeat it along the length, do not stretch it"); keep()
if STEP == "climb":     # the second level: long ladders, a tree and a rock to climb
    R = "; rungs: middle of the boards, from below; top: upper edge of the highest board; base: the line of the ground"
    p = cut("ladder-4-1", hole=24); c = cv2.GaussianBlur(p[..., :3], (0, 0), 2).astype(int); X = np.arange(p.shape[1])[None]; z = (c.max(2) - c.min(2) < 24) & (np.arange(p.shape[0])[:, None] > 1000) & (X > 184) & (X < 454) & (c.mean(2) < 170); z = cv2.morphologyEx(z.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); p[..., 3] = (p[..., 3] * (1 - np.clip(low(z, 1.2) * 1.4, 0, 1) * np.clip((X - 190) / 46., 0, 1))).astype(np.uint8)     # no painted shadow on the ground
    write(["ladder-4"], [one(p)], rungs=[(327, 879), (346, 652), (368, 424), (392, 195)], letterRadius=70, letterTilt=0, top=(392, 118), base=1072, grows="bottom", note="letterRadius: clean place around the middle of each board" + R)
    write(["ladder-5"], [one(cut("ladder-5-2", hole=24))], rungs=[(314, 1073), (336, 854), (362, 635), (390, 412), (403, 193)], letterRadius=62, letterTilt=0, top=(403, 113), base=1282, grows="bottom", note="letterRadius: clean place around the middle of each board" + R)
    write(["climb-tree"], [one(cut("climb-tree-2"))], boughs=[(657, 1047), (234, 856), (663, 674), (241, 486), (631, 317)], base=1300, grows="bottom", note="boughs: where soles stand, from below; base: the line of the ground")
    p = one(cut("rock-wall-3")); p[1252:] = 0; write(["rock-wall"], [p], holds=[(275, 1106), (644, 930), (264, 741), (644, 551), (260, 356)], top=(455, 139), base=1240, grows="bottom", note="holds: where soles stand, from below; top: one may stand on the top too; base: the line of the ground")
if STEP == "lilies":
    for n, p, foot, base in (("lily-1", cut("lily-1-1"), (496, 340), 524), ("lily-2", cut("lily-2-1"), (511, 268), 424), ("lily-3", flood("lily-3-2"), (548, 272), 428), ("lily-4", cut("lily-4-1"), (530, 340), 518), ("lily-5", cut("lily-5-1"), (630, 300), 468)):
        write([n], [one(p)], foot=foot, base=base, note="foot: where soles stand, the whole leaf may be walked on; base: the nearest edge, it lies on the water")
if STEP == "bank-deep":     # goes on below ground-top: its upper part is transparent and lies over the dark lower part of ground-top; gets darker downwards
    EARTH = np.array((57, 41, 37), np.float32); f = load("bank-deep-2").astype(np.float32); N = f.shape[1]; P = 260; y0, FADE = 150, 130; w = np.hstack([f[:, -P:], f, f[:, :P]]); l = np.log(w.mean(2) + 8)
    def guided(a, r, eps):
        """smooth light that keeps to sharp borders"""
        b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); m = b(a); v = b(a * a) - m * m; k = v / (v + eps); return b(k) * a + b(m * (1 - k))
    light = guided(l, 46, .012)[:, P:-P]; Y = np.arange(f.shape[0], dtype=np.float32); S = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((Y - a) / (b - a), 0, 1))
    even = .05 + .9 * S(400, 530); flat = (light - 5.1) * even[:, None]; c = f + 2; m = c.mean(2, keepdims=True); u = (.75 * S(430, 545))[:, None, None]; c = (c * (1 - u) + m * np.array((1.14, .98, .88)) * u) * np.array((1.03, .985, .95)); c = 178 * (c / 178) ** 1.35       # the painting has a hard border of light and dark at 550: there its light is made even
    a0, a1 = 505, 640; lw = low(l[:, P:-P], 1.5); cum = np.cumsum(lw, 0); win = lambda a, b: (cum[a0 + b:a1 + b] - cum[a0 + a:a1 + a]) / (b - a); gain = np.hstack([win(-20, -2) - win(2, 20)] * 3); n = a1 - a0; best = -gain[:, 0]; back = np.zeros(gain.shape, int)       # the border line: the way with the strongest drop of light, all around
    for x in range(1, gain.shape[1]): z = np.stack([np.pad(best, 3, constant_values=1e9)[3 + k:3 + k + n] + abs(k) * .12 for k in range(-3, 4)]); back[:, x] = z.argmin(0) - 3; best = z.min(0) - gain[:, x]
    way = np.zeros(gain.shape[1], int); way[-1] = best.argmin()
    for x in range(gain.shape[1] - 1, 0, -1): way[x - 1] = np.clip(way[x] + back[way[x], x], 0, n - 1)
    way = low(way[None].astype(np.float32), 3)[0, N:2 * N] + a0; dy = Y[:, None] - way[None]; near = np.exp(-(dy / 26) ** 2); up = (near * (dy < 0)); dn = (near * (dy >= 0)); rest = np.log(c.mean(2)) - flat; rest = np.hstack([rest[:, -P:], rest, rest[:, :P]]); mean = lambda m_: (lambda v: low(rest * v, 22) / (low(v, 22) + 1e-3))(np.hstack([m_[:, -P:], m_, m_[:, :P]]).astype(np.float32))[:, P:-P]
    step = np.clip(mean((dy < -3) & (dy > -60)) - mean((dy > 3) & (dy < 60)), -.2, 1.2); step = low(np.hstack([step[:, -P:], step, step[:, :P]]), 30)[:, P:-P]; flat = flat + step * np.where(dy < 0, .5 * np.exp(-(np.abs(dy) / 75) ** 1.3), -.5 * np.exp(-(np.abs(dy) / 75) ** 1.3))
    q = c * np.exp(-flat)[..., None] * (.58 * (1 - .3 * S(260, 540)) * (1 - .3 * S(560, 768)))[:, None, None]; e = (.8 * S(600, 768))[:, None, None]; end = EARTH * .72; q = q * (1 - e) + end * e; q[-1] = end; a = 255 * S(y0, y0 + FADE)[:, None] * np.ones((1, N))
    thin = (np.abs(dy) < 5).astype(np.uint8); w8 = np.hstack([q[:, -40:], q, q[:, :40]]).clip(0, 255).astype(np.uint8); w8 = cv2.inpaint(w8, np.hstack([thin[:, -40:], thin, thin[:, :40]]), 4, cv2.INPAINT_TELEA)[:, 40:-40]; k = low(thin, .8)[..., None]; q = q * (1 - k) + w8 * k      # a thin light thread stays on the border
    q = np.dstack([q, a])[y0:]; q[0] = 0; H = q.shape[0]; save("bank-deep", q.clip(0, 255).round().astype(np.uint8))
    pts["bank-deep"] = dict(size=[N, H], loops=True, overlap=FADE - 10, bottom="#%02x%02x%02x" % tuple(int(c) for c in end.round()), note="no seam from right to left: repeat it along the length. Draw it in front of ground-top, overlap points higher than the lower edge of ground-top: its upper part is transparent, so the roots grow together; below its lower edge fill with the colour bottom"); keep()
def blossom(raw, row, like=None, warm=None):
    """a flower: pale petals are cut by flood(), the leaves below the row by cut(), which takes the painted shadow away. like: the petals get the colour of this open flower"""
    a, b = flood(raw), cut(raw, green=True, hole=24); y = np.arange(a.shape[0])[:, None]; p = np.where((y < row)[..., None], a, b)
    if like is not None:
        L = lambda q: cv2.cvtColor((q[..., :3] / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); green = lambda q: low(np.clip((q[..., 1].astype(np.float32) - np.maximum(q[..., 0], q[..., 2]) + 2) / 8, 0, 1), 1.2); w = (1 - green(p)) * np.clip((row - y) / 20., 0, 1); w0 = (1 - green(like)) * (like[..., 3] > 250) * (y < row); l, l0 = L(p), L(like)
        k = l0[..., 0]; n_ = np.arange(101); table = [np.array([(l0[..., i] * (g := w0 * np.exp(-((k - t) / 5) ** 2))).sum() / (g.sum() + 1e-3) for t in n_]) for i in (1, 2)]      # the colour of the open petals for every lightness
        for i in (1, 2): l[..., i] += (np.interp(l[..., 0], n_, table[i - 1]) - l[..., i]) * w * .85 * (warm is None)
        l[..., 1:] *= 1 + .35 * w[..., None]; l[..., 0] += w * 14 * np.clip(l[..., 0] / 100, 0, 1) * np.clip(1.25 - l[..., 0] / 100, 0, 1)
        if warm: l[..., 1:] += np.array(warm) * (w * np.clip(l[..., 0] / 50 - .5, 0, 1))[..., None]
        p[..., :3] = (cv2.cvtColor(l, cv2.COLOR_LAB2RGB) * 255).clip(0, 255).round().astype(np.uint8)
    return one(p)
def sister(t, o, holes):
    """a bud of the same plant as the open flower o: petals with the same lights and colours, stem and leaves are the very same. holes: ellipses (the cushion) that do not count as petals"""
    p = blossom(t, 604); y, x = np.mgrid[:p.shape[0], :p.shape[1]]; lab = lambda q: cv2.cvtColor((q[..., :3] / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); l, k = lab(p), lab(o)
    green = lambda l: low(cv2.morphologyEx(((l[..., 1] < -5) & (l[..., 2] > 4) & (y > 500)).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))), 1.2); inside = lambda q: (q[..., 3] > 250) & (y < 590)
    wp = (1 - green(l)) * np.clip((612 - y) / 8., 0, 1); wo = inside(o) & (green(k) < .05); [wo.__iand__(((x - a) / c) ** 2 + ((y - b) / d) ** 2 > 1) for a, b, c, d in holes]
    Q = np.linspace(0, 100, 201); a = np.percentile(l[..., 0][inside(p) & (wp > .95)], Q); b = np.percentile(k[..., 0][wo], Q); L = np.interp(l[..., 0], a, b); L = L * .8 + l[..., 0] * .2; n_ = np.arange(101); K = k[wo]
    tab = [np.array([(K[:, i] * (g := np.exp(-((K[:, 0] - t_) / 5) ** 2))).sum() / (g.sum() + 1e-3) for t_ in n_]) for i in (1, 2)]; new = np.dstack([L] + [np.interp(L, n_, q) for q in tab]).astype(np.float32); l = l * (1 - wp[..., None]) + new * wp[..., None]
    q = p.copy(); q[..., :3] = (cv2.cvtColor(l.astype(np.float32), cv2.COLOR_LAB2RGB) * 255).clip(0, 255).round().astype(np.uint8); m = np.maximum(np.clip((y - 614) / 5., 0, 1), ((x > 484) & (y > 582)).astype(np.float32))[..., None]; return one((q * (1 - m) + o * m).round().astype(np.uint8))
def cream(p, raw, x, y, rx, ry, whole=False):
    """the pale cushion inside gets its painted colour back"""
    f = load(raw); l = cv2.cvtColor((f / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); yy, xx = np.mgrid[:f.shape[0], :f.shape[1]]; e = low((((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1).astype(np.float32), 1.5); m = (l[..., 0] > 55) & (l[..., 2] > l[..., 1] + 2) | whole & (l[..., 0] > 84) & (l[..., 1] < 7); m = low(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), 1.2) * e
    q = p.copy(); q[..., :3] = (p[..., :3] * (1 - m[..., None]) + f * m[..., None]).clip(0, 255).astype(np.uint8); return q
if STEP == "blooms":
    for n, raw, row, foot, letter, r, top, base in ((1, "bloom-1-1", 604, (486, 305), (486, 318), 80, (490, 215), 750), (2, "bloom-2-soft-3", 604, (384, 118), (384, 370), 90, (384, 165), 922), (3, "bloom-3-soft-3", 604, (384, 120), (384, 400), 60, (384, 175), 922), (4, "bloom-4-1", 640, (420, 150), (417, 391), 100, (412, 180), 955),
        (5, "bloom-5-1", 552, (549, 285), (549, 290), 78, (543, 135), 652), (6, "bloom-6-1", 622, (400, 140), (394, 309), 140, (389, 235), 972)):
        two = [f"bloom-{n}-{s}-5" for s in ("shut", "half")]
        if all(os.path.exists(f"{RAW}/{t}.png") for t in two):
            o = blossom(raw, row)
            if n == 3: o = hue(o, raw, 314, .95)
            shut, half = [blossom(t, row, o, (None if n != 4 else w_)) for t, w_ in zip(two, ((5, 17), (4, 6)))] if n not in (2, 3) else [sister(t, o, [(384, 160, 222, 84)] if n == 2 else [(384, 164, 190, 78)]) for t in two]
            if n == 3: o = cream(o, raw, 384, 164, 186, 74); half = cream(half, two[1], 384, 187, 124, 51, True)
            write([f"bloom-{n}", f"bloom-{n}-half", f"bloom-{n}-lit"], [shut, half, o], foot=foot, letter=letter, letterRadius=r, top=top, base=base, grows="bottom",
                note="closed, half open (-half), open (-lit), all of one size. foot: where soles stand on the open flower; top: where they stand on the closed one; letter: clean place on the open flower; base: the line of the ground")
if STEP == "leaf-heap":
    write(["leaf-heap"], [one(cut("leaf-heap-1", fruit=True))], foot=(545, 190), base=545, grows="bottom", note="foot: where one lands, soft: the soles may sink in by some 60 points; base: the line of the ground")
def swing(raw):
    """seat and lianas by flood(); a beam of light was painted on the wall behind the left liana, there only what is not pale lilac stays"""
    p = flood(raw); p[:6] = p[6]; f = load(raw).astype(np.float32); y, x = np.mgrid[:f.shape[0], :f.shape[1]]; lum = f.mean(2); a = np.maximum(np.clip((f[..., 1] - f[..., 2] + 2) / 12, 0, 1), np.clip((175 - lum) / 40, 0, 1)); m = (a > .5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); u = np.zeros_like(m)
    cv2.drawContours(u, [c for c in cs if cv2.contourArea(c) > 60], -1, 1, -1); a = np.maximum(a * (low(u, 1) > .05), low(cv2.erode(u, np.ones((3, 3), np.uint8)), .8)); top = np.clip((620 - y) / 6., 0, 1) * np.clip((420 - x) / 6., 0, 1)
    q = p.copy(); q[..., 3] = (p[..., 3] * (1 - top) + 255 * a * top).clip(0, 255); inner = (a > .9) & (top > .5); q[..., :3][inner] = f[inner].astype(np.uint8); return one(q)
if STEP == "swings":
    for n, raw, foot, letter, r, tops in ((1, "swing-1-4", (416, 668), (416, 776), 90, [(180, 0), (652, 0)]), (2, "swing-2-3", (416, 665), (424, 800), 78, [(170, 0), (662, 0)]), (3, "swing-3-3", (416, 712), (416, 805), 80, [(150, 0), (682, 0)]), (4, "seat-4-1", (390, 320), (390, 593), 170, [(166, 0), (594, 0)])):
        if os.path.exists(f"{RAW}/{raw}.png"): write([f"swing-{n}"], [swing(raw) if n < 4 else one(cut(raw, green=True, hole=24))], foot=foot, letter=letter, letterRadius=r, letterTilt=0, tops=tops, grows="top", note="foot: where soles stand; letter: middle of the clean pale wood; tops: here the lianas leave the picture, they go on upwards")
def amber(raw):
    """a star: everything inside its dark outline"""
    f = load(raw); l = cv2.cvtColor((f / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); m = ((l[..., 2] > 2) | (l[..., 0] < 45)).astype(np.uint8); m[:60, :90] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); u = np.zeros_like(m); cv2.drawContours(u, [max(cs, key=cv2.contourArea)], -1, 1, -1)
    a = np.clip((low(u, 1.2) - .35) / .5, 0, 1); ink = np.array((92, 58, 40)); e = np.clip((1 - low(cv2.erode(u, np.ones((3, 3), np.uint8)), .8)) * 1.2, 0, 1)[..., None]; return np.dstack([f * (1 - e) + np.minimum(f, ink) * e, a * 255]).clip(0, 255).round().astype(np.uint8)
def asleep(p):
    """the same star before it is lit: pale moon lilac, the light inside is gone"""
    l = cv2.cvtColor((p[..., :3] / 255.).astype(np.float32), cv2.COLOR_RGB2LAB); L = l[..., 0]; y, x = np.mgrid[:L.shape[0], :L.shape[1]]; n = low((p[..., 3] > 128).astype(np.float32), 26)
    light = np.clip((n - .55) / .35, 0, 1); L = L - 15 * light * np.clip((L - 70) / 20, 0, 1); L = np.where(L > 45, 62 + (L - 45) * .62, L * 62 / 45.); t = np.clip((94 - L) / 30, .12, 1); q = p.copy(); q[..., :3] = (cv2.cvtColor(np.dstack([L, 11 * t, -17 * t]).astype(np.float32), cv2.COLOR_LAB2RGB) * 255).clip(0, 255).round().astype(np.uint8); return q
if STEP == "small-stars":
    for n, c in (("star", (256, 262)), ("star-2", (256, 262)), ("star-3", (256, 262))):
        p = amber(f"star-{n[5:] or 1}-sk-4"); write([n, n + "-lit"], [asleep(p), p], center=c, note="pale and lit (-lit), one shape and size; center: the middle of the star")
if STEP == "pencil-ring":
    f = load("pencil-ring-2").astype(np.float32); d = 250 - f[..., 1]; a = np.clip((d - 6) / 62., 0, 1); w = np.clip((d - 40) / 160., 0, 1)[..., None]; c = np.array((196, 160, 236)) * (1 - w) + np.array((140, 92, 196)) * w; ys, xs = np.where(a > .2)
    write(["pencil-ring"], [np.dstack([c, a * 255]).round().astype(np.uint8)], center=(int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2)), note="a ring drawn with a violet pencil, empty inside; center: its middle")
