"""Motion between painted poses. Joints marked by hand (tools/motion/*.json) give the way of every part of the body, the rest is found
by comparing the two pictures; the game pulls one painting into the next along these maps, so there is a new picture on every frame.
Writes public/assets/motion/<who>.bin (half floats: way a to b, way b to a; the first row is the lowest) and src/demo/motion.json."""
import json, os, sys, glob
import numpy as np, cv2
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TALL = 360
def load(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:]
    s = TALL / a.shape[0]
    return cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), s
def eye(a, b):
    g = lambda x: (np.clip((x[..., :3] @ np.array([.3, .59, .11], np.float32) + 1 - x[..., 3]) * .75, 0, 1) * 255).astype(np.uint8)
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    d.setFinestScale(1); d.setVariationalRefinementIterations(10)
    return cv2.GaussianBlur(d.calc(g(a), g(b), None), (0, 0), 5)
def plate(P, D, h, w, soft=20.):
    n = len(P)
    U = lambda r2: np.where(r2 > 0, r2 * np.log(r2 + 1e-9), 0) * .5
    A = np.zeros((n + 3, n + 3))
    A[:n, :n] = U(((P[:, None] - P[None]) ** 2).sum(-1)) + soft * np.eye(n)
    A[:n, n] = 1; A[:n, n + 1:] = P; A[n:, :n] = A[:n, n:].T
    c = np.linalg.solve(A, np.vstack([D, np.zeros((3, 2))]))
    X, Y = np.meshgrid(np.arange(w), np.arange(h))
    o = c[n] + X[..., None] * c[n + 1] + Y[..., None] * c[n + 2]
    for i in range(n): o = o + U((X - P[i, 0]) ** 2 + (Y - P[i, 1]) ** 2)[..., None] * c[i]
    return o.astype(np.float32)
def grid(h, w): return np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
def pull(im, F, k):
    X, Y = grid(*im.shape[:2]); x, y = X, Y
    for _ in range(5):
        f = cv2.remap(F, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        x, y = X - k * f[..., 0], Y - k * f[..., 1]
    return cv2.remap(im, x, y, cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
def way(a, b, pa, pb):
    h, w = a.shape[:2]
    if pa is None: return eye(a, b)
    f = plate(pa, pb - pa, h, w)
    X, Y = grid(h, w)
    return f + cv2.remap(eye(pull(a, f, 1), b), X + f[..., 0], Y + f[..., 1], cv2.INTER_LINEAR)
index = {}
for path in sorted(glob.glob(f"{ROOT}/tools/motion/*.json")):
    who = os.path.basename(path)[:-5]
    J = json.load(open(path))
    gw, gh = J["grid"]
    def pic(n):
        for d in J["dir"]:
            if os.path.exists(f"{ROOT}/{d}/{n}.webp"):
                a, k = load(f"{ROOT}/{d}/{n}.webp")
                return a, TALL / J["size"][n] if n in J.get("size", {}) else k
    out, names, rows = [], [], []
    for pair in J["pairs"]:
        a, b = pair.split(">")
        A, B = pic(a), pic(b)
        if A is None or B is None: print(who, pair, "no picture"); continue
        pa, pb = (np.array(J[a], float) * A[1], np.array(J[b], float) * B[1]) if a in J and b in J else (None, None)
        (A, _), (B, _) = A, B
        h, w = A.shape[:2]
        f, g = way(A, B, pa, pb), way(B, A, pb, pa)
        small = np.dstack([cv2.resize(x, (gw, gh), interpolation=cv2.INTER_AREA) / np.array([w, -h], np.float32) for x in (f, g)])[::-1]
        out.append(small.astype("<f2").tobytes()); names.append(pair)
        if len(sys.argv) > 1:
            big = cv2.resize(small[::-1].astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) * np.array([w, -h, w, -h], np.float32)
            r = [A]
            for k in (.25, .5, .75):
                m = np.clip((k - .3) / .4, 0, 1); m = m * m * (3 - 2 * m)
                r.append(pull(A, big[..., :2].copy(), k) * (1 - m) + pull(B, big[..., 2:].copy(), 1 - k) * m)
            r = np.hstack([x[..., :3] + (1 - x[..., 3:]) * np.array([.75, .85, .8]) for x in r + [B]])
            r = cv2.resize(r, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
            rows.append(r if not rows else cv2.resize(r, rows[0].shape[1::-1]))
    os.makedirs(f"{ROOT}/public/assets/motion", exist_ok=True)
    open(f"{ROOT}/public/assets/motion/{who}.bin", "wb").write(b"".join(out))
    index[who] = {"w": gw, "h": gh, "pairs": names}
    if rows:
        while len(rows) % 3: rows.append(np.ones_like(rows[0]))
        Image.fromarray((np.clip(np.vstack([np.hstack(rows[i:i + 3]) for i in range(0, len(rows), 3)]), 0, 1) * 255).astype(np.uint8)).save(f"{sys.argv[1]}/{who}.png")
    print(who, len(names), sum(map(len, out)))
json.dump(index, open(f"{ROOT}/src/demo/motion.json", "w"), separators=(",", ":"))
