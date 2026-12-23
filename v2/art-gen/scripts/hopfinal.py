"""The twelve frames of the hop on one canvas 900x1100, their movement maps, points.json and the test show.
python hopfinal.py <raw> <out dir>      needs <raw>/ns/<frame>.png (poses without the loose end of the scarf, see noscarf.py)"""
import json, os, sys
import cv2, numpy as np
from PIL import Image
from hopjoin import *
from noscarf import red
# frame: painted pose, centre of the painted head, turn of the head, hair up, hair back
F = {"01": ("01", None), "02": ("01", "blink"), "03": ("01", (-7, 330, 600)), "04": ("04", (433, 151), 6, 0, 0), "05": ("05", (444, 151), 0, 0, .25), "06": ("06", (458, 152), 0, .1, .7), "07": ("07", (444, 152), 0, .55, .6),
     "08": ("08", (438, 151), 0, 1, .2), "09": ("09", (434, 150), 0, .8, 0), "10": ("10", (432, 150), 0, .3, 0), "11": ("01", (16, 560, 900)), "12": ("12", None)}
ARC = {"01": 0, "02": 0, "03": 0, "04": 0, "05": 0, "06": .6, "07": 1, "08": .5, "09": 0, "10": 0, "11": 0, "12": 0}

def tails(a):
    """ends of the scarf that fly over the empty wall behind her go away; the ring stays"""
    m = red(a); m[430:] = 0; ring = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))); h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]
    o = a.copy(); fly = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0; q = cv2.medianBlur(a[..., :3], 7).astype(np.int16); och = cv2.dilate(cv2.morphologyEx(((q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 34)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((5, 5), np.uint8)) > 0
    k = fly & (xx < 334) & (yy < 330) & ~och; o[k, 3] = 0; n, l, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 90).astype(np.uint8)); keep = l == 1 + st[1:, 4].argmax(); o[..., 3] = np.where(cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, o[..., 3], 0); return o

def build(raw, k):
    src, at, *p = F[k]; f = f"{raw}/ns/{src}.png"
    if not os.path.exists(f): return None
    a = tails(cut(f)); ref = cut(f"{raw}/base/hop.png")
    if at == "blink": return blink(a)
    if at is None: return a
    if len(at) == 3: return rise(a, *at)
    return rehead(a, ref, at, *p)
if __name__ == "__main__":
    raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); pts = {}
    for k in F:
        a = build(raw, k)
        if a is None: print("no", k); continue
        o, dy = place(a); Image.fromarray(o).save(f"{out}/{k}.webp", quality=90, method=6); pts[k] = marks(o) | dict(air=ARC[k]); print(k, dy, pts[k], os.path.getsize(f"{out}/{k}.webp") // 1000, "KB")
    json.dump(pts, open(f"{raw}/hop-auto.json", "w"))
