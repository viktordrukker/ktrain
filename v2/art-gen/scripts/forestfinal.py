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
json.dump(pts, open(PJ, "w"), indent=1, ensure_ascii=False)
