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
    g = g.astype(int); v = ((g[..., 2] > g[..., 1] + 16) & (g[..., 2] > g[..., 0] + 4) & (g.min(2) > 120)).astype(np.uint8) if not hole else 0   # the wall between twigs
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
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for q in range(92, 50, -4):
        im.save(path, quality=q, method=6, alpha_quality=95)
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
    L = [q for q, _ in parts(inked(load(W, "leaves-5")))]; M = [q for q, _ in parts(inked(load(W, "leaves2-7")))]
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
GROUPS = dict(nest=nest, butterflies=butterflies, leaves=leaves, feather=feather, dandelion=dandelion, firefly=firefly)
def main(W, out, *g):
    J = json.load(open(f"{out}/birds.json")); P = J.setdefault("air", {})
    for k in g or GROUPS: GROUPS[k](W, out, P)
    json.dump(J, open(f"{out}/birds.json", "w"), indent=1)
if __name__ == "__main__": main(*sys.argv[1:])
