"""Painted buttons, keys, house, mother and things -> forest/<ui|home|nuts|rain>/*.webp, points to beasts.json. python homesfinal.py <raw dir> <forest dir> <set> [id,id]
Points are given in the pixels of the sketch (homes.py); states of one thing share one crop, so they can be swapped without a jump."""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte, resize
K, KL, KE = (448, 448), (1024, 384), (576, 448)
# set: id -> (raw picture, whose crop, longest side, points)
def key(h, x0, x1): y0, y1 = 44 + 28, h - 112 - 28; return dict(letter=[(x0 + x1) / 2, (y0 + y1) / 2], letterRadius=(y1 - y0) / 2 * .86, press=34)
SET = dict(
 ui={"play": ("play", "play", 400, {}), "home": ("home", "home", 400, {}), "left": ("left", "left", 400, {}), "right": ("right", "right", 400, {}),
  **{f"{k}{s}": (k + ("-wait" if s == "-wait" else ""), k, w, key(h, a, b)) for k, w, h, a, b in (("key", 360, 448, 70, 378), ("key-long", 840, 384, 70, 954), ("key-erase", 460, 448, 200, 506)) for s in ("", "-wait", "-press")}},
 home={"home-dark": ("home-dark", "home-dark", 860, dict(door=[550, 898], windows=[[356, 664], [746, 664], [550, 300]])), "home-lit": ("home-lit", "home-dark", 860, {}), "home-open": ("home-open", "home-dark", 860, {}),
  "gate-1": ("gate-1", "gate-1", 800, dict(board=[480, 423], boardSize=[330, 240])), "table-1": ("table-1", "table-1", 860, dict(top=[544, 292], topWidth=760)),
  **{f"mama-{n}": (f"mama-{n}", f"mama-{n}", 760, {}) for n in ("stand", "sit", "hug-1", "hug-2")}},
 nuts={**{f"nut-{k}": (f"nut-{k}", f"nut-{k}", 300, {}) for k in (1, 2, 3, 4)}, "hollow-1": ("hollow-1", "hollow-1", 900, dict(hollow=[356, 384], hollowSize=[224, 272], ledge=[356, 522])), "brook": ("brook", "brook", 1024, dict(water=150))},
 rain={"leaf-slide": ("leaf-slide", "leaf-slide", 900, dict(slide=[[80, 154], [247, 172], [375, 225], [495, 300], [645, 398], [780, 458], [890, 484]])), "mushroom-roof": ("mushroom-roof", "mushroom-roof", 860, dict(under=[480, 440])), **{f"drop-{i}": ("drops", f"drop-{i}", 150, {}) for i in (1, 2, 3)}})
def cut(path):
    p = matte(np.array(Image.open(path).convert("RGB"))); f = p[..., :3].astype(int); v = cv2.morphologyEx(((f[..., 2] > f[..., 1] + 34) & (f[..., 2] > f[..., 0] + 14)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); p[cv2.dilate(v, np.ones((5, 5), np.uint8)) > 0, 3] = 0; return p
def press(p, h, d=34):
    """the cap goes down over its own side: everything above the side is moved, the side gets lower, the foot with its moss stays"""
    y = h - 112; o = p.copy(); o[:y + d] = 0; cap = p[:y]; o[d:y + d] = cap; side = cv2.resize(p[y:y + 56].astype(np.float32), (p.shape[1], 56 - d), interpolation=cv2.INTER_AREA); o[y + d:y + 56] = side.round().astype(np.uint8); return o
def ring(p, cut=6, n=12):
    """the right edge goes on into the left one: tone evened over 120 px, then a short cross-fade"""
    p = p[:, cut:-cut].astype(np.float32); p[:, :, 3] = np.minimum(p[:, :, 3], 255); r = np.arange(len(p)) > len(p) * .3; p[r, :, 3] = 255; A, B = p[r][:, :n, :3].mean((0, 1)), p[r][:, -n:, :3].mean((0, 1)); k = np.clip(1 - np.arange(p.shape[1]) / 120, 0, 1)[None, :, None] / 2
    p[..., :3] += (B - A) * k + (A - B) * k[:, ::-1]; u = np.linspace(0, 1, n)[None, :, None]; p[:, :n] = p[:, :n] * u + p[:, -n:] * (1 - u); return p[:, :-n].clip(0, 255).round().astype(np.uint8)
if __name__ == "__main__":
    R, F, s = sys.argv[1:4]; T = SET[s]; J = f"{F}/beasts.json"; P = json.load(open(J)); P.setdefault(s, {}); os.makedirs(f"{F}/{s}", exist_ok=True); only = sys.argv[4].split(",") if len(sys.argv) > 4 else T
    for n in only:
        r, own, big, pts = T[n]; f = f"{R}/h-{r}.png"
        if not os.path.exists(f): print("missing", n); continue
        p = cut(f); q = p if r == own else cut(f"{R}/h-{own}.png") if not own.startswith("drop-") else None
        if q is None:
            k, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 60).astype(np.uint8)); ids = sorted([i for i in range(1, k) if st[i, 4] > 400], key=lambda i: st[i, 0]); i = ids[int(n[-1]) - 1]; p[cv2.dilate((l == i).astype(np.uint8), np.ones((5, 5))) == 0, 3] = 0; q = p
        if n.endswith("-press"): p = press(p, p.shape[0])
        ys, xs = np.where(q[..., 3] > 20); x0, y0, x1, y1 = max(xs.min() - 8, 0), max(ys.min() - 8, 0), min(xs.max() + 9, q.shape[1]), min(ys.max() + 9, q.shape[0]); ground = np.where((q[..., 3] > 128).sum(1) > 3)[0].max()
        p = p[y0:y1, x0:x1]; z = min(big / max(p.shape[:2]), 1); W, H = round(p.shape[1] * z), round(p.shape[0] * z); p = resize(p, W, H)
        if n == "brook": p = ring(p); W = p.shape[1]
        for Q in (90, 84, 78, 70, 60):
            Image.fromarray(p).save(f"{F}/{s}/{n}.webp", quality=Q, method=6, alpha_quality=95)
            if os.path.getsize(f"{F}/{s}/{n}.webp") < 60000: break
        def at(k, v): return round(v * z) if k in ("letterRadius", "press", "topWidth") else round((v - y0) * z) if k == "water" else [round(a * z) for a in v] if k.endswith("Size") else [at("", a) for a in v] if isinstance(v[0], list) else [round((v[0] - x0) * z), round((v[1] - y0) * z)]
        d = {k: at(k, v) for k, v in pts.items()}
        if n.endswith("-press"): d["letter"][1] += d["press"]
        P[s][n] = dict(size=[W, H], ground=round((ground - y0) * z), **d); print(n, W, H, os.path.getsize(f"{F}/{s}/{n}.webp") // 1024, "KB", d)
    json.dump(P, open(J, "w"), indent=1)
