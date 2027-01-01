"""Finished frames of Aya, one sheet 900 x 1300, one scale: python ayafinal.py <raw dir> <jobs/ref> <base/hop.png> <out dir> name=rawname ...
From behind: head, scarf, back and bag are the same painting in every frame, so they never tremble; only arms and legs are new.
points.json: foot (middle between the soles that stand), soles, hands (middle of the closed hands), body, head."""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
import ayaclimb as C, ayaback as B, ayamoves as M, gpu1figures as G
RAW, REF, BASE, OUT = sys.argv[1:5]; F = f"{OUT}/points.json"; W, H, X0, Y0 = C.W, C.H, C.X0, C.Y0; o = np.array((X0, Y0)); BACK = ("over-1", "over-2", "over-3", "back-3", "climb", "hang", "pullup-1", "pullup-2", "pullup-3", "raise")
def still():
    a = np.max([np.array(p)[..., 3] for p in B.still(f"{REF}/aya-b-back.png")], 0); m = cv2.morphologyEx((a > 128).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))); return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]
GREEN, OCHRE = C.WANT[1], C.WANT[3]
def colours(f):
    """tones as in the hop; trousers and jacket also in hue"""
    f = C.toned(f); q = cv2.medianBlur(f, 7).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]; m = (g - r > 5) & (g >= b - 2) & (r < 140) & (g - r < 60); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); f = f.astype(np.float32)
    j = cv2.morphologyEx(((r - b > 62) & (g - b > 26) & (r > 120)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); j = cv2.morphologyEx(j, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); f = f + cv2.GaussianBlur(j.astype(np.float32), (0, 0), 1.2)[..., None] * (OCHRE - np.median(f[j > 0], 0)) * .85
    return (f + cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None] * (GREEN - np.median(f[m > 0], 0))).clip(0, 255) if m.sum() > 9000 else f
def load(r): return colours(np.array(Image.open(f"{RAW}/{r}.png").convert("RGB")))
def first():
    """head, scarf, back and bag of the first painting from behind"""
    Image.fromarray(colours(np.array(Image.open(f"{REF}/aya-b-back.png").convert("RGB"))).round().astype(np.uint8)).save("/tmp/b.png"); im = Image.new("RGBA", (B.W, B.H), (212, 215, 220, 255)); [im.alpha_composite(p) for p in B.still("/tmp/b.png")]; return np.array(im.convert("RGB")).astype(np.float32)
BOUGH = {"over-1": lambda x, y: y < 480, "over-2": lambda x, y: y < 640, "over-3": lambda x, y: (x < 196) | (x > 640) | ((y + C.Y0 > 968) & ((x + C.X0 < 338) | (x + C.X0 > 573) | (abs(x + C.X0 - 455) < 42)))}      # where the painter drew it
SKETCH = {"over-2": "pullup-2", "over-3": "pullup-3", "back-3": "raise-1", "over-1": "climb-3"}
def plan(k):
    """hands and soles in the sketch"""
    kind, i = k.rsplit("-", 1) if k[-1].isdigit() else (k, "0")
    k = SKETCH.get(k, k)
    if k in B.P: h, f = B.P[k][0](B.P[k][1]); return [h[-1], h[1]], [np.array(f[s]) + (0, 72) for s in (-1, 1)]
    if k in M.LOW: h, f, _ = M.LOW[k]; return [h[-1], h[1]], [np.array(f[s]) + (0, 72) for s in (-1, 1)]
    if kind == "beam": P = M.beam(int(i) - 1)
    elif k in M.BAR: P = M.BAR[k]; return list(M.hands(P)), None
    else: return None, None
    return None, None
def lows(a, n=2):
    """lowest points of the two boots"""
    m = (a > 100).astype(np.uint8); ys = np.where(m.any(1))[0]; y = ys.max(); xs = np.where(m[y - 6:y + 1].any(0))[0]; return [int(xs.mean()), int(y)]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); D = json.load(open(F)) if os.path.exists(F) else {}; S0 = still(); canon = None; K = S0[..., 0] > .9
    for a in sys.argv[5:]:
        k, r = a.split("="); f = load(r)
        if k.startswith(BACK):
            if canon is None: canon = first()
            q = cv2.medianBlur(f.astype(np.uint8), 7).astype(np.int16); L = q.mean(2); t = (L > 45) & (L < 140) & (q[..., 0] - q[..., 2] < 30) & (q.max(2) - q.min(2) > 3); t[:560 + B.UP] = False; t = cv2.morphologyEx(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); f = f + cv2.GaussianBlur(t.astype(np.float32), (0, 0), 1.2)[..., None] * (GREEN - np.median(f[t > 0], 0))      # trousers that came out brownish
            f = (f + 0 * (np.median(canon[K], 0) - np.median(f[K], 0)) * .6).clip(0, 255); f = f * (1 - S0) + canon * S0; M3 = np.float32([[1, 0, X0], [0, 1, Y0]]); note = ""; g = f.round().astype(np.uint8)
            if k in BOUGH:      # a grey bough she was given to hold: only coloured things stay
                v = cv2.medianBlur(g, 5).astype(np.int16); yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]; near = np.min([np.hypot(xx - a, yy - b) for a, b in plan(k)[0]], 0) < 62; v = (v.max(2) - v.min(2) > np.where(near | (k == "over-3"), 17, 30)).astype(np.uint8); v = cv2.dilate(cv2.morphologyEx(v, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0; v |= cv2.dilate((S0[..., 0] > .1).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]; g[~v & BOUGH[k](xx, yy)] = np.median(g[:30].reshape(-1, 3), 0)
            q = C.cut(g, 0, 880 if k == "over-3" else 1060)
        else:
            f = f.round().astype(np.uint8); v, s, neck = C.fit(f, None); want = {"beam": lambda: None}.get(k.split("-")[0]); z = 1 / s; note = f"head {v:.2f} scale {z:.2f}"; M3 = np.float32([[1, 0, X0], [0, 1, Y0]]); q = C.cut(f, 0, neck[1] + 560 * s)
        q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M3, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255); q[..., :3] = np.where(q[..., 3:] > 1, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0).clip(0, 255); q = q.round().astype(np.uint8)
        h, so = plan(k); e = dict(size=[W, H]); t = lambda c: [round(float(c[0])), round(float(c[1]))]
        if h: p, s2 = C.seen(q, [np.array(c) + o for c in h], [np.array(c) + o for c in (so or [])], None); e["hands"] = [t(x if x is not None else np.array(c) + o) for x, c in zip(p, h)]; e["soles"] = [t(c) for c in s2]
        m = q[..., 3] > 60; ys, xs = np.where(m); e["foot"] = lows(q[..., 3]); e["body"] = [450, 620] if k.startswith(BACK) else [int(xs.mean()), int(ys.mean())]; 
        if k.startswith("climb"): e["rise"] = 38      # her body goes up by this much from one frame to the next, then the closed hand stays on its rung
        D[k] = e; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6); print(k, note, e.get("hands"), e["foot"], "TOUCHES EDGE" if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() else "")
    json.dump(D, open(F, "w"), indent=1)
