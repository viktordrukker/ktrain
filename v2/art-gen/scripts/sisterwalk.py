"""The big sister walks towards us and to the right with the pie: eight even frames made from one painted picture, so face, clothes and pie never change.
python sisterwalk.py <raw/f-mum-stand-7.png> <out dir> : stand.png, walk-1..8.png (RGBA, one canvas). Legs: hip, knee, ankle with fixed bone lengths; the foot that stands moves back evenly, the other one swings forward; hem and hair follow."""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
N = 8; HEM = 798
# cut lines in the painted picture; pivot of hip, knee, ankle; lowest line of the boot
LEG = dict(near=dict(poly=[(205, 790), (303, 790), (290, 850), (285, 944), (290, 978), (300, 1003), (308, 1016), (318, 1027), (342, 1037), (354, 1046), (352, 1078), (205, 1078)], hip=(262, 470), knee=(262, 775), ankle=(262, 972), cuff=942),
 far=dict(poly=[(303, 790), (384, 790), (384, 925), (402, 978), (456, 1022), (456, 1046), (380, 1046), (340, 1032), (328, 1022), (311, 1022), (308, 1000), (309, 960), (311, 925), (313, 880), (305, 850)], hip=(345, 455), knee=(345, 765), ankle=(345, 953), cuff=922))
STEP = np.array((50., 17.))   # half a step on the ground: to the right and towards us
def warp(p, M): q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M[:2].astype(np.float64), (p.shape[1], p.shape[0]), flags=cv2.INTER_LINEAR); return q
def over(c, q): return q + c * (1 - q[..., 3:] / 255)
def turn(src, dst, a): t = np.deg2rad(a); c, s = np.cos(t), np.sin(t); return np.array([[c, -s, dst[0] - c * src[0] + s * src[1]], [s, c, dst[1] - s * src[0] - c * src[1]], [0, 0, 1]])
def parts(p):
    o = {}
    for k, L in LEG.items():
        m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(L["poly"])], 255); q = p.copy(); q[..., 3] = np.minimum(q[..., 3], m); y = HEM + 8; q[y - 44:y] = q[y:y + 1]   
        h = np.clip((y + 26 - np.arange(len(q))) / 34, 0, 1)[:, None, None] * .86; q[..., :3] = (q[..., :3] * (1 - h) + np.array((27, 26, 30)) * h).round().astype(np.uint8)   # the leg goes on under the skirt, in its shade
        shin, boot = q.copy(), q.copy(); shin[L["cuff"] + 20:, :, 3] = 0; boot[:L["cuff"]] = 0; c = L["cuff"]; o[k] = (shin, boot)
    top = p.copy(); low = np.zeros(p.shape[:2], np.uint8)
    for L in LEG.values(): cv2.fillPoly(low, [np.int32(L["poly"])], 1)
    # everything of the legs goes, the hem with its dark line stays
    f = p[..., :3].astype(int); brown = (f[..., 0] - f[..., 2] > 12); edge = np.zeros(p.shape[:2], bool); yy = np.arange(p.shape[0])[:, None]; hem = np.zeros(p.shape[1])
    for x in range(p.shape[1]): ys = np.where(brown[700:815, x] & (p[700:815, x, 3] > 128))[0]; hem[x] = 700 + ys.max() + 4 if len(ys) else 0
    hem = np.array([np.median(hem[max(x - 9, 0):x + 10]) if hem[x] else 0 for x in range(len(hem))])
    for x in range(len(hem)): edge[int(max(hem[x], 760)):, x] = True
    top[edge & (yy > 760), 3] = 0; return top, o
def gait(u):
    """u 0..1: how far the foot is before the body (1 .. -1), how high, turn of the boot (+ toe down)"""
    if u < .58: s = u / .58; return 1 - 2 * s, 0., -13 * max(0, 1 - s / .16) + 20 * max(0, (s - .72) / .28) ** 1.4
    s = (u - .58) / .42; e = s * s * (3 - 2 * s); return -1 + 2 * e, 30 * np.sin(np.pi * s) ** 1.1, 20 * (1 - s) ** 2 * (1 - s) + 12 * np.sin(np.pi * s) * (1 - s) - 13 * s ** 3
def frame(p, top, legs, t):
    w2 = 2 * np.pi * t; bob = -4.5 + 5.5 * np.cos(2 * w2 - .25); sway = 3.2 * np.sin(w2 + .2); out = np.zeros(p.shape, np.float32); knees = {}
    for k in ("far", "near"):
        L = LEG[k]; s, up, a = gait((t + (.5 if k == "far" else 0)) % 1); hip = np.array(L["hip"], float) + (sway * .5, bob); an = np.array(L["ankle"], float) + STEP * s - (0, up)
        # the boot turns on its heel when it lands, on its toe when it leaves
        if a: pv = np.array((-18., 48.) if a < 0 else (58., 62.)); r = np.deg2rad(a); an = an + pv - np.array((np.cos(r) * pv[0] - np.sin(r) * pv[1], np.sin(r) * pv[0] + np.cos(r) * pv[1])) if up == 0 else an
        l1, l2 = np.hypot(*np.subtract(L["knee"], L["hip"])), np.hypot(*np.subtract(L["ankle"], L["knee"])); v = an - hip; d = min(np.hypot(*v), l1 + l2 - .05); b = np.arccos(np.clip((l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d), -1, 1)); g = np.arctan2(v[1], v[0]) - b; kn = hip + l1 * np.array((np.cos(g), np.sin(g))); knees[k] = kn[0] - L["knee"][0]
        rest = np.arctan2(*np.subtract(L["ankle"], L["knee"])); now = np.arctan2(*(an - kn)); shin, boot = legs[k]
        out = over(out, warp(shin, turn(L["ankle"], an, np.rad2deg(rest - now)))); q = warp(boot, turn(L["ankle"], an, a)); out = over(out, q)
    H, W = p.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); k = np.clip((yy - 440) / (HEM - 440), 0, 1.1) ** 1.5; side = np.clip((xx - 215) / 190, 0, 1); side = side * side * (3 - 2 * side)
    dx = k * .62 * (knees["near"] * (1 - side) + knees["far"] * side) + sway * (1 - k); hair = np.clip((yy - 90) / 210, 0, 1) ** 1.6 * np.clip((262 - xx) / 50, 0, 1) * np.clip((385 - yy) / 50, 0, 1); dx += hair * 3.5 * np.sin(w2 * 2 - 1.1); dy = np.full_like(dx, bob) - k * 2 * np.cos(2 * w2)
    q = top.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; out = over(out, cv2.remap(q, np.float32(xx - dx), np.float32(yy - dy), cv2.INTER_LINEAR)); a = np.maximum(out[..., 3:], 1e-3); return np.dstack([(out[..., :3] * 255 / a).clip(0, 255), out[..., 3:]]).round().astype(np.uint8)
if __name__ == "__main__":
    p = matte(np.array(Image.open(sys.argv[1]).convert("RGB"))); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); b = 1 + st[1:, 4].argmax(); p[..., 3] *= (cv2.dilate((l == b).astype(np.uint8), np.ones((3, 3))))
    p = np.pad(p, ((0, 24), (0, 0), (0, 0))); os.makedirs(sys.argv[2], exist_ok=True); top, legs = parts(p); Image.fromarray(p).save(f"{sys.argv[2]}/stand.png")
    for i in range(N): Image.fromarray(frame(p, top, legs, i / N)).save(f"{sys.argv[2]}/walk-{i + 1}.png")
