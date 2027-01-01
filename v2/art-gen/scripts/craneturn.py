"""The small paper crane banks in a curve: turn-1 to the right with a lean, turn-2 towards us, turn-3 to the left. The same folded bird as crane/01..04 as a body in space, measured on those frames, turned and drawn again side by side with them.
python craneturn.py <art-gen/forest> [sheet.webp]   (older frames: ../jobs/crane)"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
Z = 4; C = np.array((256., 316.)); INK = (72, 56, 52); CREASE = (150, 142, 142); WARM, COOL = np.array((246, 242, 234.)), np.array((203, 201, 207.))
def wing(s, up, L=158, back=-22):
    """s: side (1 is the one near to us when it flies to the right), up: degrees above level"""
    u = np.deg2rad(up); t = (back, L * np.sin(u), s * (16 + L * np.cos(u))); a, b = (-55, 1, s * 14), (52, -1, s * 14); m = (-4, 0, s * 14); return [([a, m, t], [(m, t)]), ([m, b, t], [])]
def crane(near, far, neck=0):
    """neck: how far it is pulled back upright, degrees"""
    c, s_ = np.cos(np.deg2rad(neck)), np.sin(np.deg2rad(neck)); U = lambda x, y, z: (42 + (x - 42) * c - (y - 17) * s_, 17 + (x - 42) * s_ + (y - 17) * c, z)
    F, B, D, T = (67, 0, 0), (-67, 0, 0), (0, -52, 0), (0, 44, 0); P = []
    for s in (1, -1):
        S = (0, 0, s * 20); P += [([F, D, S], [(D, S)]), ([D, B, S], []), ([B, T, S], [(T, S)]), ([T, F, S], [])]
        for sx, tip in ((1, U(139, 132, 0)), (-1, (-164, 125, 0))): w = (sx * 42, 17, s * 11); P += [([(sx * 30, 29, 0), w, tip], [(w, tip)]), ([w, (sx * 55, 8, 0), tip], [])]
        P += [([U(139, 132, 0), U(128, 112, s * 6), U(190, 94, 0)], [])]
    P += [([U(128, 112, 6), U(128, 112, -6), U(190, 94, 0)], [])]; return P + wing(1, near) + wing(-1, far)
def view(P, yaw, lean, nose=0, high=8):
    """yaw 0 flies to the right, 90 towards us, 180 to the left; lean: its right wing goes down; high: we look a little from above"""
    a, r, n, h = np.deg2rad((yaw, lean, nose, high)); X = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]]); Y = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); N = np.array([[np.cos(n), -np.sin(n), 0], [np.sin(n), np.cos(n), 0], [0, 0, 1]])
    M = X(h) @ Y @ N @ X(r); f = lambda p: M @ np.array(p, float); return [([f(p) for p in q], [(f(a_), f(b_)) for a_, b_ in l]) for q, l in P]
def draw(V, seed=3):
    """every sheet of paper and every line knows its depth, so paper hides only what is really behind it"""
    N = 512 * Z; r = np.random.default_rng(seed); col, al = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32); deep = np.full((N, N), -1e9, np.float32); yy, xx = np.mgrid[:N, :N].astype(np.float32); k = lambda p: 1 + p[2] / 1100; J = lambda p: np.array((C[0] + p[0] * k(p), C[1] - p[1] * k(p))) * Z; Lt = np.array((-.45, .7, .55)); Lt /= np.linalg.norm(Lt)
    grain = cv2.resize(cv2.GaussianBlur(r.normal(size=(512, 512)).astype(np.float32), (0, 0), 2.2), (N, N), interpolation=cv2.INTER_CUBIC); grain /= grain.std(); lines = {}; key = lambda a_, b_: tuple(sorted((tuple(np.round(a_, 2)), tuple(np.round(b_, 2)))))
    for q, l in V:
        n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / (np.linalg.norm(n) + 1e-9); n = n if n[2] > 0 else -n; lit = np.clip(.46 + .62 * n @ Lt, 0, 1); p = np.array([J(v) for v in q])
        for i in range(3): lines.setdefault(key(q[i], q[(i + 1) % 3]), [q[i], q[(i + 1) % 3], 0])
        for a_, b_ in l: lines[key(a_, b_)] = [a_, b_, 1]
        A = np.c_[p, np.ones(3)]
        if abs(np.linalg.det(A)) < 60: continue
        m = np.zeros((N, N), np.uint8); cv2.fillPoly(m, [np.int32(p.round())], 1); c = np.linalg.solve(A, [v[2] for v in q]); d = c[0] * xx + c[1] * yy + c[2]; m = (m > 0) & (d > deep); deep[m] = d[m]; al[m] = 1
        far = p[np.argmax(np.linalg.norm(p - p.mean(0), axis=1))]; g = np.clip(np.hypot(xx - far[0], yy - far[1]) / (np.ptp(p, 0).max() + 1), 0, 1); u = np.clip(lit + .14 - .3 * g, 0, 1)[m][:, None]; col[m] = (WARM * u + COOL * (1 - u)) * (1 + .010 * grain[m][:, None])
    for a_, b_, crease in sorted(lines.values(), key=lambda v: -v[2]):
        s, e = J(a_), J(b_); L = np.hypot(*(e - s))
        if L < 3: continue
        t = np.linspace(0, 1, 12)[:, None]; o = np.array((-(e - s)[1], (e - s)[0])) / L; c_ = s + (e - s) * t + o * (np.sin(np.pi * t) * r.normal(0, .4) * Z); ln = np.zeros((N, N), np.uint8); cv2.polylines(ln, [np.int32(c_.round())], False, 1, round((1.1 if crease else 2.0) * Z)); u = np.clip(((xx - s[0]) * (e - s)[0] + (yy - s[1]) * (e - s)[1]) / L ** 2, 0, 1); m = (ln > 0) & (a_[2] + (b_[2] - a_[2]) * u > deep - 5); col[m] = CREASE if crease else INK; al[m] = 1
    im = np.dstack([col * al[..., None], al * 255]); q = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); q = q.round().clip(0, 255).astype(np.uint8); q[q[..., 3] < 3] = 0; return Image.fromarray(q)
POSE = {1: dict(near=22, far=40, yaw=30, lean=18, high=16), 2: dict(near=24, far=24, yaw=66, lean=14, high=30, neck=40), 3: dict(near=16, far=34, yaw=142, lean=14, high=18, neck=6)}   # one curve: the wing on the inner side stays low from first to last
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(f"{out}/crane", exist_ok=True); T = {}
    for i, p in POSE.items(): T[i] = draw(view(crane(p["near"], p["far"], p.get("neck", 0)), p["yaw"], p["lean"], p.get("nose", 0), p["high"])); T[i].save(f"{out}/crane/turn-{i}.webp", quality=92, method=6, alpha_quality=95, exact=True); print(i, T[i].getbbox())
    if len(sys.argv) > 2:
        O = [Image.open(os.path.dirname(os.path.abspath(__file__)) + f"/../jobs/crane/crane-0{i}.webp").convert("RGBA") for i in (1, 2, 3, 4)]; L = [o.transpose(0) for o in O]; S = [(O[i], 90) for i in (0, 1, 2, 3, 0, 1, 2, 3)] + [(T[i], 140) for i in (1, 2, 3)] + [(L[i], 90) for i in (3, 0, 1, 2, 3, 0, 1, 2)] + [(T[i].transpose(0), 140) for i in (1, 2, 3)]; R = []
        for p, _ in S: o = Image.new("RGB", (512, 512), (206, 222, 228)); o.paste(p, (0, 0), p); R.append(o)
        R[0].save(sys.argv[2], save_all=True, append_images=R[1:], duration=[d for _, d in S], loop=0, quality=82)
