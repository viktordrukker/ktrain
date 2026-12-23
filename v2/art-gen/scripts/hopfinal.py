"""The twelve frames of the hop on one canvas 900x1100, their movement maps, points.json and the test show.
python hopfinal.py <raw> <out dir>      needs <raw>/ns/<frame>.png (poses without the loose end of the scarf, see noscarf.py)"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from hopjoin import *
from noscarf import red
from wind import girl
# frame: painted pose, centre of the painted head, turn of the head, hair up, hair back
F = {"01": ("01", None), "02": ("01", "blink"), "03": ("01", (-7, 330, 600)), "04": ("04", (433, 151), 6, 0, 0), "05": ("05", (444, 151), 0, 0, .25), "06": ("06", (458, 152), 0, .1, .7), "07": ("07", (444, 152), 0, .55, .6),
     "08": ("08", (438, 151), 0, 1, .2), "09": ("09", (442, 154), -3, .8, 0), "10": ("10", (440, 157), 0, .25, 0), "11": ("01", (16, 560, 900)), "12": ("12", None)}
ARC = {"01": 0, "02": 0, "03": 0, "04": 0, "05": 0, "06": .6, "07": 1, "08": .5, "09": 0, "10": 0, "11": 0, "12": 0}
# soles, seen by eye on the canvas: heel and toe of the near leg (the side with the bag), then of the far one
FEET = {"01": ((362, 1022), (466, 1032), (479, 1000), (601, 1004)), "04": ((275, 938), (345, 1038), (434, 922), (552, 948)), "05": ((202, 866), (245, 940), (452, 976), (562, 1038)), "06": ((240, 966), (298, 1040), (434, 882), (466, 957)),
        "07": ((312, 916), (318, 1000), (474, 970), (545, 1038)), "08": ((284, 916), (325, 1002), (543, 1040), (647, 990)), "09": ((298, 835), (320, 935), (405, 1022), (540, 1034)), "10": ((346, 1002), (498, 1032), (453, 978), (597, 996)), "12": ((378, 1022), (482, 1033), (478, 1012), (600, 1016))}
KNOT = (455, 316)   # on the standing girl: the end comes out from under the ring here
ARM = {"05": [(425, 375), (480, 395), (545, 440), (640, 440), (670, 400), (750, 400), (750, 465), (690, 490), (610, 505), (540, 500), (470, 455), (420, 420)], "10": [(395, 560), (450, 620), (500, 680), (560, 735), (574, 800), (530, 792), (470, 725), (400, 660)]}   # an arm in front of the scarf, on the canvas

def tails(a, dx=0, dy=0):
    """ends of the scarf that fly over the empty wall behind her go away; the ring stays"""
    m = red(a); m[430:] = 0; ring = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))); h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]
    o = a.copy(); fly = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0; q = cv2.medianBlur(a[..., :3], 7).astype(np.int16); och = cv2.dilate(cv2.morphologyEx(((q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 34)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((5, 5), np.uint8)) > 0
    k = fly & (xx < np.where(yy < 256 + dy, 388, 352) + dx) & (yy < 335) & ~och; o[k, 3] = 0; n, l, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 90).astype(np.uint8)); keep = l == 1 + st[1:, 4].argmax(); o[..., 3] = np.where(cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, o[..., 3], 0); return o

def knot(k, dy):
    src, at, *p = F[k]; x, y = KNOT
    if at and len(at) == 2: t = np.deg2rad(p[0]); u, v = x - 432, y - 290; x, y = at[0] + .5 + u * np.cos(t) - v * np.sin(t), at[1] + 140 + u * np.sin(t) + v * np.cos(t)
    elif k in ("03", "11"): y += at[0]
    return x + X0, y + dy

def motion(o, k, dy=0):
    """green and blue as in wind.py; red = stays in front of the loose end: the ring of the scarf and an arm that crosses it"""
    m = np.array(girl(Image.fromarray(o))); r = red(o); r[620:] = 0; n, l, st, _ = cv2.connectedComponentsWithStats(r); r = cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((5, 5), np.uint8)) * 255
    if k in ARM: cv2.fillPoly(r, [np.array(ARM[k])], 255)
    # quieter along the face: a strong shift there made ripples
    at = F[k][1]; x, y = at if at and len(at) == 2 else (432, 150 + (at[0] if at and at != "blink" and k in ("03", "11") else 0)); z = np.zeros(r.shape, np.uint8); cv2.ellipse(z, (int(x + 27 + X0), int(y + 40 + dy)), (56, 64), 0, 0, 360, 1, -1); d = np.clip(cv2.distanceTransform(1 - z, cv2.DIST_L2, 5) / 34, 0, 1)
    m[..., 1] = m[..., 1] * (.2 + .8 * d * d * (3 - 2 * d)); m[..., 0] = cv2.GaussianBlur(r, (0, 0), 1.2); m[..., 1:][r > 0] = 0; return Image.fromarray(m)

HALF = {"01": (0,), "03": (-7,)}   # lids half way: between open eyes and the blink
def half(o, dy):
    from lids import lid
    f = o.copy()
    for x, y, a, b, side in ((441, 168, 22, 20, -1), (492, 171, 14.5, 19, 1)):
        t = f.copy(); lid(t, (x + X0, y + dy, a, b, side, 0), "half"); w = (t != f).any(2); w[:, X0 + 507:] = False; f[w] = t[w]
    return Image.fromarray(f)

def neat(o, patch, at):
    """nothing of the painted head and ring looks out from behind the known ones; no holes between ring and shoulder"""
    H0, W0 = o.shape[:2]; yy, xx = np.mgrid[0:H0, 0:W0]; mine = cv2.dilate((patch[..., 3] > 60).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; q = cv2.medianBlur(np.ascontiguousarray(o[..., :3]), 5).astype(np.int16); lum = q.max(2)
    och = cv2.morphologyEx(((q[..., 0] - q[..., 2] > 52) & (q[..., 1] - q[..., 2] > 26)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); body = cv2.dilate(och, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    left = (xx < at[0] + 20) & (xx > at[0] - 170) & (yy > at[1] + 60) & (yy < at[1] + 172); out = left & (xx < at[0] - 35); top = out & (yy < at[1] + 118); rest = left & ~out & ~mine & (red(o) > 0) & (yy > at[1] + 112)
    o[out & ~mine & ~body & (red(o) > 0), 3] = 0; o[top & ~mine, 3] = 0; o[out & ~mine & ~body & (lum < 95), 3] = 0; ringx = np.where(mine[at[1] + 112:at[1] + 172].any(0))[0].min(); big = cv2.dilate(cv2.morphologyEx(och, cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)), np.ones((5, 5), np.uint8)) > 0; o[out & ~mine & ~big & (xx < ringx + 22), 3] = 0
    dark = ((lum < 100) & (o[..., 3] > 0)).astype(np.uint8); fat = cv2.dilate(cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((7, 7), np.uint8)) > 0; ring = cv2.dilate(red(o), np.ones((5, 5), np.uint8)) > 0; bit = top & (dark > 0) & ~fat & ~ring; o[bit, 3] = 0
    drop = np.zeros((33, 33), np.uint8); drop[16:, 14:19] = 1; rise_ = drop[::-1].copy(); under = cv2.dilate(mine.astype(np.uint8), rise_); over_ = cv2.dilate(((body | (~mine & (yy > at[1] + 150))) & (o[..., 3] > 90)).astype(np.uint8), drop)
    a = (o[..., 3] > 90).astype(np.uint8); hole = (under > 0) & (over_ > 0) & (a == 0) & left & (yy > at[1] + 112) & (xx > ringx + 9) | rest; z = cv2.GaussianBlur(cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .7)[..., None]
    z = np.where(mine[..., None], 0, z); o[..., :3] = (o[..., :3] * (1 - z) + np.array([112, 76, 38]) * z).astype(np.uint8); o[..., 3] = np.maximum(o[..., 3], (z[..., 0] * 255).astype(np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 12).astype(np.uint8)); o[l != 1 + st[1:, 4].argmax(), 3] = 0; return o

def build(raw, k):
    src, at, *p = F[k]; f = f"{raw}/ns/{src}.png"
    if not os.path.exists(f): return None
    a = cut(f); ref = cut(f"{raw}/base/hop.png")
    if at and len(at) == 2: a = tails(a, at[0] - 431, at[1] - 150)
    if at == "blink": return blink(a)
    if at is None: return a
    if len(at) == 3: return rise(a, *at)
    o = rehead(a, ref, at, *p)
    if p[1] or p[2]:   # a few strands of the old hair between the lifted hair and the ring
        q = o[..., :3].astype(np.int16); dark = (q.max(2) < 100) & (q.max(2) - q.min(2) < 30); yy, xx = np.mgrid[0:o.shape[0], 0:o.shape[1]]
        fat = cv2.dilate(cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((5, 5), np.uint8)) > 0; ring = cv2.dilate(red(o), np.ones((7, 7), np.uint8)) > 0
        o[(xx < at[0] - 60) & (yy > at[1] + 60) & (yy < at[1] + 125) & ~fat & ~ring, 3] = 0
        n, l, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 12).astype(np.uint8)); o[l != 1 + st[1:, 4].argmax(), 3] = 0
    return o
if __name__ == "__main__":
    raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); pts = {}
    for k in sys.argv[3:] or F:
        a = build(raw, k)
        if a is None: print("no", k); continue
        o, dy = place(a); Image.fromarray(o).save(f"{out}/{k}.webp", quality=90, method=6); fr = lambda q: [round(q[0] / W, 4), round(q[1] / H, 4)]; f = FEET[k if k in FEET else "01"]; mk = marks(o)
        pts[k] = dict(foot=fr(mk["foot"]), body=fr(mk["body"]), knot=fr(knot(k, dy)), near=dict(heel=fr(f[0]), toe=fr(f[1])), far=dict(heel=fr(f[2]), toe=fr(f[3])), air=ARC[k]); HALF.get(k) and half(o, dy + HALF[k][0]).save(f"{out}/{k}-half.webp", quality=90, method=6); motion(o, k, dy).save(f"{out}/{k}-wind.png", optimize=True); print(k, dy, pts[k], os.path.getsize(f"{out}/{k}.webp") // 1000, "KB")
    for k in pts: json.dump(pts[k], open(f"{raw}/hop-auto-{k}.json", "w"))
