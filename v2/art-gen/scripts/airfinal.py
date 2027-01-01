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
def inked(f):
    """a thing closed all round by a dark line: the wall is what can be reached from the corners; its rim takes the colour of the line"""
    g = cv2.GaussianBlur(f, (0, 0), .7); h, w = g.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
    for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, h // 2)): cv2.floodFill(g, m, p, 0, (3,) * 3, (3,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
    fg = 1 - (m[1:-1, 1:-1] > 0).astype(np.float32); fg = (cv2.GaussianBlur(fg, (0, 0), 1.1) > .62).astype(np.float32); a = cv2.GaussianBlur(fg, (0, 0), .8); inn = cv2.erode(fg, np.ones((3, 3))); k = (inn > 0).astype(np.float32); near = cv2.GaussianBlur(f.astype(np.float32) * k[..., None], (0, 0), 1.6) / np.maximum(cv2.GaussianBlur(k, (0, 0), 1.6)[..., None], 1e-3)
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
GROUPS = dict(butterflies=butterflies)
def main(W, out, *g):
    J = json.load(open(f"{out}/birds.json")); P = J.setdefault("air", {})
    for k in g or GROUPS: GROUPS[k](W, out, P)
    json.dump(J, open(f"{out}/birds.json", "w"), indent=1)
if __name__ == "__main__": main(*sys.argv[1:])
