"""Cuts the pictures of air.py and makes the files of the game.   python airfinal.py <work dir> <art-gen/forest> [group ...]
Points go to birds.json under "air"."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from birdcut import cut
def load(W, n): return np.asarray(Image.open(f"{W}/raw/air-{n}.png").convert("RGB"))
def pm(p): p = p.astype(np.float32).copy(); p[..., :3] *= p[..., 3:] / 255; return p
def un(p): q = p.copy(); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)
def over(a, b): return a * (1 - b[..., 3:] / 255) + b
def inked(f, hole=True):
    """a thing closed all round by a dark line: the wall is what can be reached from the corners; its rim takes the colour of the line"""
    g = cv2.GaussianBlur(f, (0, 0), .7); h, w = g.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
    for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)) + (((w // 2, h // 2),) if hole else ()): cv2.floodFill(g, m, p, 0, (3,) * 3, (3,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
    g = g.astype(int); v = ((g[..., 0] > g[..., 1] + 3) & (g[..., 2] > g[..., 1] + 16) & (g[..., 2] > g[..., 0] + 4) & (g.min(2) > 120)).astype(np.uint8) if not hole else 0   # the wall between twigs
    fg = 1 - ((m[1:-1, 1:-1] > 0) | (v > 0)).astype(np.float32); fg = (cv2.GaussianBlur(fg, (0, 0), 1.1) > .62).astype(np.float32); a = cv2.GaussianBlur(fg, (0, 0), .8); inn = cv2.erode(fg, np.ones((3, 3))); k = (inn > 0).astype(np.float32); near = cv2.GaussianBlur(f.astype(np.float32) * k[..., None], (0, 0), 1.6) / np.maximum(cv2.GaussianBlur(k, (0, 0), 1.6)[..., None], 1e-3)
    return np.dstack([np.where(k[..., None] > 0, f, near), a * 255]).clip(0, 255).round().astype(np.uint8)
def parts(p, n=None, join=0, least=.02):
    """the separate things of a sheet, in reading order"""
    m = (p[..., 3] > 60).astype(np.uint8); m = cv2.dilate(m, np.ones((join, join), np.uint8)) if join else m; c, l, st, ce = cv2.connectedComponentsWithStats(m); big = [i for i in range(1, c) if st[i, 4] > least * st[1:, 4].max()]; rows = sorted(big, key=lambda i: (round(ce[i][1] / (p.shape[0] / 2.01) - .5), ce[i][0])); out = []
    for i in rows: x, y, w, h = st[i, :4]; q = p[y:y + h, x:x + w].copy(); q[..., 3][l[y:y + h, x:x + w] != i] = 0; out.append((q, (x, y)))
    return out
def save(p, path, H=None, W=None, pad=6):
    ys, xs = np.where(p[..., 3] > 8); p = np.pad(p[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((pad, pad), (pad, pad), (0, 0))); s = min((H or 9e9) / p.shape[0], (W or 9e9) / p.shape[1]); s = 1 if s > 9e5 else s
    im = Image.fromarray(un(cv2.resize(pm(p), (round(p.shape[1] * s), round(p.shape[0] * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 255))); write(im, path); return im.size, lambda q: [round((q[0] - xs.min() + pad) * s), round((q[1] - ys.min() + pad) * s)]
def write(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); a = np.array(im.convert("RGBA")); a[a[..., 3] < 3] = 0; im = Image.fromarray(a)   # nothing hides in the clear points
    for q in range(92, 50, -4):
        im.save(path, quality=q, method=6, alpha_quality=95, exact=True)
        if os.path.getsize(path) < 60000: break
POSE = {1: ("folded", 80, 14), 2: ("half", 27, 52), 3: ("open", 4, 62)}   # how far the wings are raised, from how high we look
def butterflies(W, out, P):
    """one painted butterfly from above -> wings folded, half open, open; it looks to the right, the body stays in its place"""
    p = inked(load(W, "butterflies-5")); S = 380; c = np.array((184., 206.))
    for name, (q, _) in zip("abcd", parts(p)):
        h, w = q.shape[:2]; a = q[..., 3] > 100; xs = np.where(a[int(h * .3):int(h * .62)].any(0))[0]; xc = (xs.min() + xs.max()) / 2; col = a[:, int(xc)]; top = np.where(col)[0].min(); bot = np.where(col)[0].max(); yy, xx = np.mgrid[:h, :w]; dx = np.abs(xx - xc); cy = top + (bot - top) * .42
        horn = (yy < top + 6) & (dx < 19 + .68 * (top - yy)) & (dx > 2) & (yy > top - 85); u = (yy - top) / (bot - top); wid = np.interp(u, (0, .12, .2, .42, .55, .9, 1), (17, 21, 20, 23, 13, 10, 5)); body = ((dx < wid) & (u > -.02) & (u < 1.02) | horn).astype(np.float32); body = cv2.GaussianBlur(body, (0, 0), .8)[..., None]
        Q = pm(q); B = Q * body; rest = Q * (1 - horn[..., None].astype(np.float32)); s = .84
        for k, (_, f, e) in POSE.items():
            f, e = np.deg2rad(f), np.deg2rad(e); im = np.zeros((S, S, 4), np.float32); L = []
            for side in (-1, 1):   # -1 the far wing
                r = -np.sin(f) * np.cos(e) + side * np.cos(f) * np.sin(e); M = np.float32([[-.10 * side * s, -s, 0], [r * side * s, 0, 0]]); M[:, 2] = c - M[:, :2] @ (xc, cy); half = rest * ((xx - xc) * side > -1)[..., None]; t = cv2.warpAffine(half, M, (S, S), flags=cv2.INTER_AREA).clip(0, 255)
                t[..., :3] *= (np.array((.93, .93, .95)) if side < 0 else 1); L.append((t, r))
            M = np.float32([[0, -s, 0], [s * .8, 0, 0]]); M[:, 2] = c - M[:, :2] @ (xc, cy); b = cv2.warpAffine(B, M, (S, S), flags=cv2.INTER_AREA).clip(0, 255)
            for t in ([L[0][0], b, L[1][0]] if L[1][1] < 0 else [L[0][0], L[1][0], b]): im = over(im, t)
            write(Image.fromarray(un(im)), f"{out}/air/butterfly-{name}-{k}.webp")
        P[f"butterfly-{name}"] = dict(size=[S, S], body=c.astype(int).tolist(), frames=[f"butterfly-{name}-{k}" for k in POSE], note="1 folded, 2 half open, 3 open; flies 3 2 1 2")
def leaves(W, out, P):
    L = [q for q, _ in parts(inked(load(W, "leaves-5"), False))]; M = [q for q, _ in parts(inked(load(W, "leaves2-7"), False))]
    for i, q in enumerate((L[0], L[1], M[0], M[1], L[4], L[5])): size, _ = save(q, f"{out}/air/leaf-{i + 1}.webp", H=300, W=300); P[f"leaf-{i + 1}"] = dict(size=list(size))
def feather(W, out, P): q, _ = parts(cut(load(W, "feather-5")), join=5)[0]; size, _ = save(q, f"{out}/air/feather-1.webp", W=420); P["feather-1"] = dict(size=list(size))
def parachute(s, at, r, turn, k=1.):
    """a dandelion seed: at the middle of the umbrella, r its radius, turn 0 = upright"""
    c, n = np.cos(np.deg2rad(turn)), np.sin(np.deg2rad(turn)); R = np.array([[c, -n], [n, c]]); p = lambda x, y: np.array(at) + R @ (np.array((x, y)) * r); rim = [p(np.cos(a) * (1 + .05 * np.sin(a * 23)), -.15 + np.sin(a) * (.62 if np.sin(a) < 0 else .24) * (1 + .05 * np.cos(a * 19))) for a in np.linspace(0, 2 * np.pi, 90)]
    hair = []
    for i, a in enumerate(np.linspace(-172, -8, 17)): a = np.deg2rad(a); e = (np.cos(a) * .96, -.15 + np.sin(a) * .58); hair.append((np.array([p(0, .1), p(e[0] * .55, .1 + (e[1] - .1) * .62), p(*e)]), .8 * k, 120)); hair += [(np.array([p(*e), p(e[0] + np.cos(a + d) * .07, e[1] + np.sin(a + d) * .07)]), .7 * k, 130) for d in (-.6, 0, .6)]
    s.shape(rim, (252, 251, 247), 0, r * .1, .05, hair)
    s.shape([p(-.03, .1), p(.03, .1), p(.035, 1.5), p(-.02, 1.5)], (214, 206, 180), .9 * k, 1, .1); s.shape([p(.0 + .09 * np.sin(u) * (1 - .25 * np.cos(u)), 1.72 - .27 * np.cos(u)) for u in np.linspace(0, 2 * np.pi, 24)], (150, 104, 70), 1.2 * k, 2, .2)
def dandelion(W, out, P):
    """1 whole, 2 the wind takes the seeds (the same flower, bent), 3 one seed"""
    from birdwings import Wash
    f = load(W, "dandelions-5"); q, (x0, y0) = parts(cut(f), join=5)[0]; h, w = q.shape[:2]; c = (305 - x0, 243 - y0); yy, xx = np.mgrid[:h, :w]; d = np.hypot(xx - c[0], yy - c[1]).astype(np.float32); an = np.rad2deg(np.arctan2(yy - c[1], xx - c[0])); s = 540 / h; pad = 40
    m = (xx - c[0] > 13) & (d < 116) & ((yy < c[1] + 40) | (xx - c[0] > 30)); q[m] = q[yy[m], (2 * c[0] - xx[m]).clip(0, w - 1)]   # the beam of light had eaten the right half of the down
    z = (d < 116) & (q[..., 2] > q[..., 1].astype(int) - 12) & (q[..., :3].min(2) > 90); g = q[..., :3].max(2, keepdims=True); q[..., :3] = np.where(z[..., None], g * np.array((.995, .985, .955)), q[..., :3]).astype(np.uint8)
    R = 104; stray = (d > R) & (yy < c[1] + R) & ((np.abs(xx - c[0]) > 14) | (yy < c[1])); q[..., 3] = np.where(stray, (q[..., 3] * np.clip(R + 4 - d, 0, 1)), q[..., 3]).astype(np.uint8)
    def fluff(p, keep): u = np.zeros((h, w, 4), np.float32); u[..., 3] = 225 * np.clip((98 - d) / 12, 0, 1) * keep; u[..., :3] = np.array((250, 249, 244)) * u[..., 3:] / 255; return un(over(u, pm(p)))   # no wall is seen through the down
    def frame(p, seeds, bend):
        H, Wd = h + 2 * pad, w + 260; X, Y = np.meshgrid(np.arange(Wd, dtype=np.float32), np.arange(H, dtype=np.float32)); up = np.clip((h - 40 + pad - Y) / (h - 40), 0, 1.2); o = cv2.remap(pm(p), X - pad - bend * up ** 1.8, Y - pad - bend * .16 * up ** 2, cv2.INTER_LINEAR)
        if seeds:
            t = Wash(5); g = 768 / max(Wd, H)
            for x, y, r, a in seeds: parachute(t, ((x + pad) * g, (y + pad) * g), r * g, a, .9)
            t = cv2.resize(t.done(), None, fx=1 / g, fy=1 / g, interpolation=cv2.INTER_AREA); z = np.zeros_like(o); hh, ww = min(H, t.shape[0]), min(Wd, t.shape[1]); z[:hh, :ww] = t[:hh, :ww]; o = over(o, z)
        return Image.fromarray(un(cv2.resize(o, (round(Wd * s), round(H * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 255)))
    a = frame(fluff(q, 1), [], 0); write(a, f"{out}/air/dandelion-1.webp"); half = q.copy(); gone = np.clip((d - 30) / 5, 0, 1) * np.clip((62 - np.abs(an + 14) ) / 7, 0, 1) * (d < 125); half[..., 3] = (half[..., 3] * (1 - gone)).astype(np.uint8)
    write(frame(fluff(half, 1 - gone), [(c[0] + 168, c[1] - 62, 23, 24), (c[0] + 205, c[1] + 16, 25, 40), (c[0] + 262, c[1] - 92, 21, 30), (c[0] + 285, c[1] - 20, 19, 52), (c[0] + 150, c[1] + 72, 20, 46)], 64), f"{out}/air/dandelion-2.webp")
    f2 = lambda x, y: [round((x + pad) * s), round((y + pad) * s)]
    for k in (1, 2): P[f"dandelion-{k}"] = dict(size=list(a.size), foot=f2(c[0], h), head=f2(c[0] + 64 * (k - 1), c[1] + 10 * (k - 1)))
    t = Wash(4); parachute(t, (380, 300), 190, 0, 2.2); size, _ = save(un(t.done()), f"{out}/air/dandelion-3.webp", H=320); P["dandelion-3"] = dict(size=list(size))
def firefly(W, out, P): q, _ = parts(cut(load(W, "firefly-7")), join=5)[0]; size, _ = save(q, f"{out}/air/firefly-1.webp", W=360); P["firefly-1"] = dict(size=list(size))
def nest(W, out, P):
    """1 empty, 2 with the three nestlings behind its front rim; the nestlings also alone"""
    n = parts(inked(load(W, "nest-5"), False))[0]; n, (x0, y0) = n; h, w = n.shape[:2]; pad = 120; N = np.zeros((h + pad, w, 4), np.float32); N[pad:] = pm(n); yy, xx = np.mgrid[:h + pad, :w]; cx, cy = 517 - x0, 338 - y0 + pad; u = np.clip(1 - ((xx - cx) / 205) ** 2, 0, 1)
    front = np.clip((yy - (cy + 142 * np.sqrt(u))) / 2, 0, 1) * (np.abs(xx - cx) < 205) + (np.abs(xx - cx) >= 205); front = front[..., None].astype(np.float32); C = [q for q, _ in parts(cut(load(W, "nestlings-5")), join=3)]; full = N.copy()
    for i, x, y, k in ((2, 128, 40, .86), (0, -122, 60, .86), (1, -6, 124, .88)):
        q = pm(C[i]); q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); a, b = int(cx + x - q.shape[1] / 2), int(cy + y + 72 - q.shape[0]); z = np.zeros_like(full); z[b:b + q.shape[0], a:a + q.shape[1]] = q; sh = cv2.GaussianBlur(z[..., 3:], (0, 0), 7)[..., None] / 255 * .35; full[..., :3] *= 1 - sh; full = over(full, z)
    full = over(full, N * front); s = 560 / w; f = lambda x, y: [round(x * s), round(y * s)]
    for k, p in ((1, N), (2, full)): write(Image.fromarray(un(cv2.resize(p, (560, round((h + pad) * s)), interpolation=cv2.INTER_AREA).clip(0, 255))), f"{out}/air/nest-{k}.webp"); P[f"nest-{k}"] = dict(size=[560, round((h + pad) * s)], foot=f(cx, h + pad - 14), inside=f(cx, cy + 60), insideHalf=round(170 * s))
    for i, q in enumerate(C): size, t = save(q, f"{out}/air/nestling-{i + 1}.webp", H=300); P[f"nestling-{i + 1}"] = dict(size=list(size), foot=[size[0] // 2, size[1] - 12], looks="left" if i == 2 else "right")
INKED, CREAM = (78, 58, 46), (253, 250, 238)
def big(W, out, P):
    """the butterfly to colour: four wings apart from each other and from the body; a mask of pure colours fits every picture to the pixel"""
    p = inked(load(W, "big-3"), False); u = 1024 / 900; yy, xx = np.mgrid[:1024, :1024].astype(np.float32); X, Y = xx / u - 450, yy / u; pts = lambda a: np.round(np.array(a, float) * u * 16).astype(np.int32)
    core = np.zeros((1024, 1024), np.uint8); cv2.fillPoly(core, [pts([(400, 425), (392, 455), (404, 490), (416, 520), (420, 570), (432, 615), (452, 640), (472, 615), (484, 570), (488, 520), (497, 490), (510, 455), (502, 425)])], 255, cv2.LINE_AA, 4); cv2.circle(core, (int(450 * u), int(383 * u)), int(48 * u), 255, -1, cv2.LINE_AA)
    zone = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33))) > 0; lum = p[..., :3].min(2).astype(np.float32); fur = np.maximum(core / 255., np.clip((196 - lum) / 70, 0, 1) * zone * ((Y > 418) | (np.hypot(X, Y - 383) < np.where((Y < 372) & (np.abs(X) > 30), 48, 53)) | (np.abs(X) < 22)) * (np.abs(X) < np.interp(Y, (330, 420, 445, 480, 520, 580, 645), (60, 60, 72, 66, 48, 36, 12)))); horn = (Y < 338) & (np.abs(X) < 30 + (338 - Y) * .42) & (Y > 200); fur = np.maximum(fur, horn).astype(np.float32); Q = pm(p); body = np.dstack([np.clip(Q[..., :3] - np.array(CREAM) * (Q[..., 3:] / 255) * (1 - fur[..., None]), 0, 255 * fur[..., None]), Q[..., 3] * fur]).astype(np.float32); body[horn] = Q[horn]   # hairs without the white of the wing behind them
    under = cv2.dilate((fur * ~horn > .15).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; line = np.interp(np.abs(X), (0, 50, 60, 100, 150), (462, 460, 456, 447, 443)); S = 1000; c0 = np.array((450 * u, 455 * u)); c = np.array((500., 515.)); k0 = 1000 / 900 * 1.13 / u; wings = []
    for n, sx, hind in ((2, -1, 1), (3, 1, 1), (0, -1, 0), (1, 1, 0)):
        m = ((X * sx > 0) & ((Y > line) == bool(hind)) & ~horn & ~((np.abs(X) < 34) & (Y > 570)) & ~((np.abs(X) < 46) & (Y < 395))).astype(np.float32); w = Q * m[..., None]; root = under & (X * sx > 0) & ((Y > line) & (Y < 560) if hind else (Y <= line) & (Y > 395)) & (np.abs(X) < 74); w[root] = (*CREAM, 255); edge = np.zeros((1024, 1024), np.uint8); cv2.polylines(edge, [pts([(450 + sx * x, np.interp(x, (0, 50, 60, 100, 150), (462, 460, 456, 447, 443)) + (2 if hind else -2)) for x in range(50, 146, 5)])], False, 255, 6, cv2.LINE_AA, 4); e = edge[..., None] / 255. * (w[..., 3:] > 40); w = w * (1 - e) + np.array((*INKED, 255)) * e; wings.append((n, sx, hind, w.astype(np.float32)))
    COL = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]; os.makedirs(f"{out}/butterfly-big", exist_ok=True); J = dict(size=[S, S], body=[500, 515], head=[500, round(515 + (383 - 455) * u * k0)], colours="left fore #ff0000, right fore #00ff00, left hind #0000ff, right hind #ffff00", wings={})
    for name, kx in (("open", 1), ("half", .60), ("shut", .22)):
        im = np.zeros((S, S, 4), np.float32); mask = np.zeros((S, S, 3), np.uint8); J["wings"][name] = [None] * 4
        for n, sx, hind, w in wings:
            a = np.deg2rad((5 if hind else -3) * -sx * -1); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); hinge = np.array((sx * 30 * u, 0)); M = np.diag((kx, 1)) @ R * k0; t = c + hinge * k0 + np.array((sx * 4 * kx, 9 if hind else -7)) - M @ (c0 + hinge); q = cv2.warpAffine(cv2.GaussianBlur(w, (0, 0), sigmaX=max(.01, .42 * (1 / kx - 1) + .01), sigmaY=.01), np.float32(np.c_[M, t]), (S, S), flags=cv2.INTER_AREA if kx < 1 else cv2.INTER_CUBIC).clip(0, 255); im = over(im, q); mask[q[..., 3] > 127] = COL[n]
        q = cv2.warpAffine(body, np.float32(np.c_[np.eye(2) * k0, c - c0 * k0]), (S, S), flags=cv2.INTER_CUBIC).clip(0, 255); im = over(im, q); mask[q[..., 3] > 127] = 0
        for n in range(4):
            z = (mask == COL[n]).all(2).astype(np.uint8); d = cv2.distanceTransform(z, cv2.DIST_L2, 5); ys, xs = np.where(z); y, x = np.unravel_index(d.argmax(), d.shape); J["wings"][name][n] = [int(x), int(y)]
        write(Image.fromarray(un(im)), f"{out}/butterfly-big/blank-{name}.webp"); Image.fromarray(mask).save(f"{out}/butterfly-big/mask-{name}.webp", lossless=True, method=6)
    P["butterfly-big"] = J
def fork(W, out, P):
    """the tree with the seat for the nest; its thin side twigs, which the picture cuts off, are taken away"""
    f = load(W, "fork-6"); k = 768 / 450; p = inked(f, False); ed = [[(79, -3), (102, 84), (117, 144), (128, 197), (150, 291)], [(732, -3), (701, 73), (673, 160), (646, 270), (628, 350)]]; m = np.zeros(p.shape[:2], np.uint8); ink = m.copy()
    for e, x in zip(ed, (-9, 777)): cv2.fillPoly(m, [np.int32([(x, -9), *e, (x, e[-1][1])])], 1); cv2.polylines(ink, [np.int32(e)], False, 255, 3, cv2.LINE_AA)
    p[..., 3][m > 0] = 0; q = pm(p)
    a = ink[..., None] / 255. * (cv2.dilate(p[..., 3], np.ones((5, 5))) > 90)[..., None]; q = q * (1 - a) + np.array((52, 38, 30, 255)) * a; p = parts(un(q.astype(np.float32)))[0]; q, (x, y) = p; s = 1.; im = Image.fromarray(un(pm(q))); write(im, f"{out}/air/fork-1.webp"); g = lambda u, v: [round(u * k - x), round(v * k - y)]
    P["fork-1"] = dict(size=list(im.size), nest=g(226, 305), nestScale=.55, nestHalf=round(74 * k), base=g(226, 600), cut="top and bottom edges: the tree goes on")
def kite(W, out, P):
    f = inked(load(W, "kite-tail-5"), False); f[:int(168 * 512 / 330)] = 0; size, t = save(f, f"{out}/air/kite-tail.webp", H=560); ys, xs = np.where(f[..., 3] > 90); P["kite-tail"] = dict(size=list(size), tie=t((xs[ys == ys.min()].mean(), ys.min())), end=t((xs[ys == ys.max()].mean(), ys.max())))
def clouds(W, out, P):
    """white on a blue wall: how far a point is from the blue is how solid the cloud is there"""
    for i, n in enumerate(("cloud-a-5", "cloud-b-5", "cloud-c-6")):
        f = load(W, n).astype(np.float32); wall = np.median(np.concatenate([f[:12].reshape(-1, 3), f[-12:].reshape(-1, 3)]), 0); d = f[..., 0] - wall[0]; a = np.clip((d - 22) / 70, 0, 1); b = (a > .5).astype(np.uint8); c, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros_like(b); cv2.drawContours(m, [max(c, key=cv2.contourArea)], -1, 1, -1); m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(np.float32), (0, 0), 1.6); a = np.clip(m * 1.6 - .6, 0, 1)
        k = (cv2.erode((a > .9).astype(np.uint8), np.ones((3, 3))) > 0).astype(np.float32); g = cv2.GaussianBlur(k, (0, 0), 4)[..., None]; near = (cv2.GaussianBlur(f * k[..., None], (0, 0), 4) + np.array((250, 244, 232)) * .02) / (g + .02); p = np.dstack([np.where(k[..., None] > 0, f, near), a * 255]).clip(0, 255).astype(np.uint8); size, _ = save(p, f"{out}/air/cloud-{i + 1}.webp", W=(760, 760, 420)[i]); P[f"cloud-{i + 1}"] = dict(size=list(size))
def scarf(W, out, P):
    """1, 2 in the wind (one picture, the wave runs along it); 3 on the bush; 4 from a hand, held by its fold"""
    p = pm(parts(inked(load(W, "scarf-fly-5"), False))[0][0]); p = np.pad(p, ((70, 70), (20, 20), (0, 0))); h, w = p.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); s = 620 / w
    for k, (amp, ph) in ((1, (0, 0)), (2, (46, .5))): q = cv2.remap(p, xx, yy - amp * np.sin(xx / w * 2 * np.pi + ph), cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0)).clip(0, 255); q = cv2.resize(q, (620, round(h * s)), interpolation=cv2.INTER_AREA); write(Image.fromarray(un(q)), f"{out}/air/scarf-{k}.webp"); P[f"scarf-{k}"] = dict(size=[620, round(h * s)], middle=[310, round(h * s / 2)])
    c = hanging(W); tone = lambda q: q[q[..., 3] > 250][:, :3].mean(0); c[..., :3] = np.minimum(c[..., :3] * (tone(p) / tone(c)), c[..., 3:]); k = 480 / c.shape[0]; q = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); write(Image.fromarray(un(q)), f"{out}/air/scarf-4.webp"); P["scarf-4"] = dict(size=[q.shape[1], q.shape[0]], hold=[q.shape[1] // 2, 26])
    b = pm(parts(inked(load(W, "bush-6"), False))[0][0]); S = 560 / b.shape[1]; b = cv2.resize(b, None, fx=S, fy=S, interpolation=cv2.INTER_AREA); H, V = b.shape[:2]; yy = np.mgrid[:H, :V][0]; g = cv2.GaussianBlur(b, (0, 0), 2); low = ((yy > .90 * H) & (g[..., 0] > g[..., 1] - 6)).astype(np.float32); low = cv2.GaussianBlur(low, (0, 0), 2)[..., None]; lum = b[..., :3].mean(2, keepdims=True); b[..., :3] = b[..., :3] * (1 - low) + lum * np.array((1.0, 1.08, .72)) * low   # the shadow on the ground
    k = .60 * H / c.shape[0]; q = cv2.resize(c, None, fx=k * 1.3, fy=k, interpolation=cv2.INTER_AREA); x0, y0 = int(V * .5 - q.shape[1] / 2), 118; l = np.zeros_like(b); l[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; sh = cv2.GaussianBlur(np.roll(l[..., 3], (6, 7), (0, 1)), (0, 0), 6)[..., None] / 255 * .35; z = b.copy(); z[..., :3] *= 1 - sh; z = over(z, l)
    t = biggest(b[75:152, 125:204])                                # a twig of the bush lies over the fold: the scarf is caught
    for m, x, y in ((t, x0 - 32, y0 - 22), (t[:, ::-1], x0 + q.shape[1] - 46, y0 - 14)): u = np.zeros_like(z); u[y:y + m.shape[0], x:x + m.shape[1]] = m; z = over(z, u)
    write(Image.fromarray(un(z)), f"{out}/air/scarf-3.webp"); P["scarf-3"] = dict(size=[V, H], foot=[V // 2, H - 14], hold=[V // 2, y0 + 20])
def biggest(p): n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 40).astype(np.uint8)); return p * (cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)[..., None]
def hanging(W):
    """a scarf held by its middle: one half in front, the other looks out from behind it, a round fold on top; both are the clean right half of the painting"""
    c = pm(parts(inked(load(W, "scarf-hang-6"), False))[0][0]); h, w = c.shape[:2]; g = w // 2 + int(np.argmin(c[int(h * .4):int(h * .8), w // 2 - 20:w // 2 + 20, 3].sum(0))) - 20; r = c[int(h * .30):, g:]; v = (r[..., 2] > r[..., 1] + 14) & (r[..., 2] > 105); v[:int(len(r) * .78)] = False; r = biggest(r * (1 - cv2.GaussianBlur(cv2.dilate(v.astype(np.float32), np.ones((2, 2))), (0, 0), .7))[..., None]); L, B = r.shape[:2]; Z = np.zeros((L + 20, int(B * 2.3), 4), np.float32); yy, xx = np.mgrid[:Z.shape[0], :Z.shape[1]].astype(np.float32); INK = np.array((62, 30, 26, 255))
    def half(turn, x, y, arch, shade, flip):
        """the strip with a round top, turned about its top"""
        q = (r[int(r.shape[0] * .08):, ::-1] if flip else r).copy(); L = len(q); xs = np.where(q[L // 3, :, 3] > 128)[0]; a, b = xs[0], xs[-1]; m = np.ones((L, B), np.float32); Y, X = np.mgrid[:L, :B]; u = np.clip(1 - ((X - (a + b) / 2) / ((b - a) / 2 + .5)) ** 2, 0, 1); rim = arch * (1 - u ** .5); m = np.clip(Y - rim - 2, 0, 1); q[..., :3] = np.where((Y < arch * 1.6)[..., None], q[..., :3] * np.clip(.80 + .26 * (Y - rim) / arch, .8, 1.06)[..., None], q[..., :3]).clip(0, 255); q *= m[..., None]; e = np.zeros((L, B), np.uint8); cv2.polylines(e, [np.int32([(k, arch * (1 - max(0, 1 - ((k - (a + b) / 2) / ((b - a) / 2 + .5)) ** 2) ** .5) + 2) for k in range(a, b + 1)])], False, 255, 3, cv2.LINE_AA); e = e[..., None] / 255.; q = q * (1 - e) + INK * e; q[..., :3] *= shade
        t = np.deg2rad(turn); R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); o = np.array([x, y]) - R @ np.array([(a + b) / 2, 10.]); return cv2.warpAffine(q.astype(np.float32), np.float32(np.c_[R, o]), (Z.shape[1], Z.shape[0]), flags=cv2.INTER_CUBIC).clip(0, 255)
    back, front = half(-6, B * .93, 18, B * .44, .80, True), half(2.5, B * .84, 14, B * .46, 1., False); s = cv2.GaussianBlur(np.roll(front[..., 3], (4, 7), (0, 1)), (0, 0), 6)[..., None] / 255 * .4; back[..., :3] *= 1 - s; Z = over(back, front); ys, xs = np.where(Z[..., 3] > 8); return np.pad(Z[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((5, 5), (5, 5), (0, 0))).astype(np.float32)
GROUPS = dict(scarf=scarf, fork=fork, kite=kite, clouds=clouds, big=big, nest=nest, butterflies=butterflies, leaves=leaves, feather=feather, dandelion=dandelion, firefly=firefly)
def main(W, out, *g):
    J = json.load(open(f"{out}/birds.json")); P = J.setdefault("air", {})
    for k in g or GROUPS: GROUPS[k](W, out, P)
    json.dump(J, open(f"{out}/birds.json", "w"), indent=1)
if __name__ == "__main__": main(*sys.argv[1:])
