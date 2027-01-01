"""Aya climbs, all frames on one sheet 900 x 1300, as tall as in the hop and in the run: python ayaclimb.py <raw dir> <jobs/ref> <base/hop.png> <out dir> name=rawname ...
Seen from the side her head was the same picture in every sketch: it is found again, and the frame gets its planned place and size. Points come from the sketch: hands, soles, knot of the scarf."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
import gpu1figures as G
RAW, REF, BASE, OUT = sys.argv[1:5]; F = f"{OUT}/points.json"; D = json.load(open(F)) if os.path.exists(F) else {}; W, H, X0, Y0 = 900, 1300, 34, 40; HEAD = np.array(Image.open(f"{REF}/aya-head.png").convert("RGBA")); lo = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def tones(f):
    q = cv2.medianBlur(f, 7).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]; m = {"green": (g - r > 6) & (g >= b) & (r < 130), "boot": (r - g > 28) & (r - b > 40) & (g - b < 40) & (r > 70) & (r < 190), "jacket": (r - b > 70) & (g - b > 30)}
    return [np.median(f[:40].reshape(-1, 3), 0)] + [np.median(f[z], 0) for z in m.values()]
WANT = tones(np.array(Image.open(BASE).convert("RGB")))
def toned(f):
    """cloth, leather and wall as bright as in the hop"""
    T = tones(f); o = np.zeros(f.shape, np.float32)
    for c in range(3): o[..., c] = np.polyval(np.polyfit([0] + [t[c] for t in T] + [255], [0] + [t[c] for t in WANT] + [255], 2, w=[2, 1, 1.2, 1, 1.5, 2]), f[..., c].astype(np.float32))
    return o.clip(0, 255).astype(np.uint8)
BAR = None
def cut(f, top=0, low=10 ** 6):
    """top: above this row there are only hands, everything grey there is a bar she was given to hold; low: below it grey is a shadow"""
    global BAR; BAR = None; s = cv2.GaussianBlur(f, (0, 0), 1).astype(np.float32); B = np.median(s[:30].reshape(-1, 3), 0); d = np.abs(s - B).max(2); flat = (d < 15).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(flat, connectivity=4); bg = np.zeros(flat.shape, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]; bg |= (l == i) & (x == 0 or y == 0 or x + w == f.shape[1] or y + h == f.shape[0] or a > 260)
    q = cv2.medianBlur(f, 5).astype(np.int16); sat = q.max(2) - q.min(2); yy = np.arange(f.shape[0])[:, None]; warm = cv2.morphologyEx((sat > 26).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); r, g, b = q[..., 0], q[..., 1], q[..., 2]; warm = np.where(yy < top, cv2.morphologyEx((((r > 205) & (r - b > 24)) | (r - b > 78)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), warm).astype(np.uint8); keep = cv2.dilate(warm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    bg |= (yy > low) & (sat < 11) & (q.mean(2) > 105) & ~keep
    # the bar: what is painted above her head away from hands and sleeves lies on one straight line
    far = (yy < top) & ~bg & (cv2.dilate(warm, np.ones((41, 41), np.uint8)) == 0); ys, xs = np.where(far)
    if len(ys) > 400:
        c = np.polyfit(xs, ys, 1); e = np.abs(ys - np.polyval(c, xs)); ok = e < max(12, np.percentile(e, 70)); c = BAR = np.polyfit(xs[ok], ys[ok], 1); t = np.percentile(np.abs(ys[ok] - np.polyval(c, xs[ok])), 96) + 5; xx = np.arange(f.shape[1])[None]; bg |= (np.abs(yy - np.polyval(c, xx)) < t) & ~keep & (yy < top)
    fg = (~bg).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(fg); big = 1 + st[1:, 4].argmax(); fg = np.isin(l, [big] + [i for i in range(1, n) if i != big and st[i, 1] < top and (warm[l == i] > 0).sum() > 120]);      # fingers that the bar had parted from the palm stay
    e = cv2.erode(fg.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; z = np.clip((np.linalg.norm(f - B, axis=2) - 8) / 60, 0, 1); a = np.where(e, 1, np.where(cv2.dilate(fg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, z, 0)); A = a[..., None]
    return np.dstack([((f - B * (1 - A)) / np.maximum(A, .2)).clip(0, 255), a * 255]).astype(np.float32)
def fit(f, neck):
    """(goodness, scale, place of the neck) in the painting"""
    w = Image.new("RGBA", HEAD.shape[1::-1], (200, 200, 200, 255)); w.alpha_composite(Image.fromarray(HEAD)); ys, xs = np.where(HEAD[..., 3] > 200); y1 = min(ys.max(), 290); t = lo(cv2.cvtColor(np.array(w)[..., :3], cv2.COLOR_RGB2GRAY), 2); x0, x1, y0, yy = 418 + 0, 505, 130, 225; g = lo(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), 2); best = (-1,)
    for s in np.arange(.8, 1.16, .02):
        q = cv2.resize(t[y0:yy, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA); _, v, _, p = cv2.minMaxLoc(cv2.matchTemplate(g, q, cv2.TM_CCOEFF_NORMED))
        if v > best[0]: best = (v, s, np.array([p[0] + (418 - x0) * s, p[1] + (304 - y0) * s]))
    return best
def plan(k):
    """neck, hands, soles in the sketch"""
    if k not in G.C: return None
    hip, lean, near, far, an, af = G.C[k]; hip = np.array(hip, float); t = np.deg2rad(lean); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262
    def hand(at, a, up): L = (150, 166) if up else (118, 128); return np.array(G.rot(G.rot(at, L[0], a[0]), L[1], a[1]))
    up, upf = an[0] > 90, af[0] > 90 and af[1] > 120
    def sole(at, l): f = np.deg2rad(l[2]); a = np.array(G.rot(G.rot(at, 172, l[0]), 158, l[1])); return a + np.array([np.cos(f), np.sin(f)]) * 25 + np.array([-np.sin(f), np.cos(f)]) * 66
    return dict(neck=neck, knot=neck + (23, 26), hands=[hand(neck + ((-56, 34) if up else (-34, 38)), an, up), hand(neck + ((52, 26) if upf else (42, 34)), af, upf)], soles=[sole(hip + (-10, 0), near), sole(hip + (26, -4), far)])
def back(k):
    i = int(k.split("-")[1]) - 1; a = 2 * np.pi * i / 6; u, v = np.sin(a), np.sin(a - .9); return dict(neck=np.array([416 + 14 * u, 440.]), knot=np.array([416 + 14 * u, 448.]), hands=[np.array([416 + s * 92, 214 + 76 * s * u]) for s in (-1, 1)], soles=[np.array([416 + s * 52, 1068 - 84 * s * v]) for s in (-1, 1)])
def seen(q, hands, soles, face):
    """the same points where they really were painted: hands by the colour of skin, soles by the lowest pixel near by"""
    c = q.astype(np.int16); r, g, b, a = [c[..., i] for i in range(4)]; skin = ((r > 212) & (r - g > 8) & (r - g < 62) & (g - b > 2) & (g - b < 42) & (b > 140) & (a > 200)).astype(np.uint8); skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); n, l, st, mid = cv2.connectedComponentsWithStats(cv2.dilate(skin, np.ones((5, 5), np.uint8))); ok = [i for i in range(1, n) if st[i, 4] > 380 and (face is None or np.hypot(*(mid[i] - face)) > 75)]; H2, used = [], set()
    for h in hands:
        near = sorted((np.hypot(*(mid[i] - h)), i) for i in ok if i not in used and np.hypot(*(mid[i] - h)) < 170); H2.append(mid[near[0][1]] if near else None); used |= {near[0][1]} if near else set()
    S2 = []
    for x, y in soles: w = a[max(0, int(y) - 90):int(y) + 110, int(x) - 34:int(x) + 34] > 100; ys = np.where(w.any(1))[0]; S2.append((x, max(0, int(y) - 90) + ys.max()) if len(ys) else (x, y))
    return H2, S2
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for a in sys.argv[5:]:
        k, raw = a.split("="); f = toned(np.array(Image.open(f"{RAW}/{raw}.png").convert("RGB"))); p = plan(k) or back(k); v, s, neck = fit(f, p["neck"]) if k in G.C else (1, 1, p["neck"])
        if v < .55: print("!! head not found", k, round(v, 2)); continue
        z = 1 / s; M = np.array([[z, 0, p["neck"][0] - neck[0] * z + X0], [0, z, p["neck"][1] - neck[1] * z + Y0]]); q = cut(f, neck[1] - 268 * s, neck[1] + 500 * s) if k in G.C else cut(f); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255); q[..., :3] = np.where(q[..., 3:] > 1, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0).clip(0, 255); q = q.round().astype(np.uint8)
        Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6); r = lambda c: [round(float(c[0]) + X0), round(float(c[1]) + Y0)]; m = q[..., 3] > 60; ys, xs = np.where(m); o = np.array((X0, Y0)); h2, s2 = seen(q, [c + o for c in p["hands"]], [c + o for c in p["soles"]], p["neck"] + o + (40, -95) if k in G.C else None); bar = lambda x: z * np.polyval(BAR, (x - M[0, 2]) / z) + M[1, 2]; h2 = [h if h is None or BAR is None else (h[0], bar(h[0])) for h in h2]; p["hands"] = [h if h is None else np.array(h) - o for h in h2];      # hands hold where the bar was
        p["soles"] = [np.array(c) - o for c in s2]; D[k] = dict(size=[W, H], hands=[None if c is None else r(c) for c in p["hands"]], soles=[r(c) for c in p["soles"]], knot=r(p["knot"]), lowest=int(ys.max()), body=[int(xs.mean()), int(ys.mean())])
        print(k, f"fit {v:.2f} scale {z:.2f} lowest {ys.max()}", "TOUCHES EDGE" if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() else "")
    json.dump(D, open(F, "w"), indent=1)
