"""The big sister without the pie walks with the same step as walk-1..8, her arms swing a little. Same legs, same canvas and ground as sister/stand.
python sisterfree.py <raw/sis-free-N.png> <../jobs/sister> <forest dir>  -> forest/sister/free.webp (stands), free-1..8.webp"""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
import sisterwalk as sw
SIZE = (640, 1112)
# the arms in the painted picture (its own points): what belongs to the arm, the shoulder, where the turn begins and where it is full
NEAR = [(246, 258), (257, 285), (262, 305), (262, 330), (258, 350), (253, 372), (248, 395), (241, 420), (238, 432), (237, 460), (234, 490), (232, 514), (229, 521), (229, 551), (226, 556), (232, 570), (236, 583), (236, 617), (231, 618), (226, 608), (225, 590), (223, 600), (224, 620), (228, 637), (221, 638)]
FAR = [(386, 250), (390, 290), (398, 320), (401, 350), (401, 400), (403, 440), (404, 462), (407, 488), (403, 500), (404, 512), (415, 542), (421, 546), (419, 575), (425, 606), (422, 616)]
ARM = dict(near=dict(poly=NEAR + [(200, 640), (150, 640), (150, 250)], at=(226, 268), y=(290, 440)), far=dict(poly=FAR + [(422, 640), (500, 640), (500, 250)], at=(376, 262), y=(300, 440)))
SIDE = [(220, 300), (222, 400), (227, 494), (224, 540), (220, 590), (215, 640), (212, 672)]   # the side of the cardigan and of the skirt behind the near arm
def pm(p): p = p.astype(np.float32).copy(); p[..., :3] *= p[..., 3:] / 255; return p
def un(p): q = p.copy(); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.round().clip(0, 255).astype(np.uint8)
def over(a, b): return a * (1 - b[..., 3:] / 255) + b
def area(poly, s=.7): m = np.zeros((1088, 640), np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)[..., None]
def swing(layer, arm, a):
    """turns the arm round the shoulder, the sleeve bends softly at the top"""
    yy, xx = np.mgrid[:1088, :640].astype(np.float32); (cx, cy), (y0, y1) = arm["at"], arm["y"]; k = np.clip((yy - y0) / (y1 - y0), 0, 1); r = np.deg2rad(a) * k * k * (3 - 2 * k); c, s = np.cos(r), np.sin(r)
    return cv2.remap(layer, np.float32(cx + c * (xx - cx) - s * (yy - cy)), np.float32(cy + s * (xx - cx) + c * (yy - cy)), cv2.INTER_CUBIC).clip(0, 255)
def line(pts, w=2.2):
    m = np.zeros((1088 * 4, 640 * 4), np.uint8); cv2.polylines(m, [np.int32(np.array(pts) * 4)], False, 255, round(w * 4), cv2.LINE_AA); m = cv2.resize(m, (640, 1088), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * .9; return np.dstack([m * 34, m * 27, m * 25, m * 255])
def layers(raw):
    """far arm, body, near arm; what the arms hide is painted on: the side of the cardigan and of the skirt, the inner side of the far sleeve"""
    p = pm(matte(np.array(Image.open(raw).convert("RGB")))); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); p *= cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3)))[..., None]; yy, xx = np.mgrid[:1088, :640]; yy = yy[..., None]
    a, b = area(ARM["near"]["poly"]), area(ARM["far"]["poly"]); far, near = p * b, over(p * a, line(NEAR[6:14], 1.8) * (yy > 380)); body = p * (1 - area(ARM["near"]["poly"], .9)) * (1 - b)
    def cloth(dx, poly, k): q = np.roll(p, dx, 1); q = np.dstack([q[..., :3] * k, q[..., 3:]]); return q * area(poly, .6)
    green = cloth(0, SIDE[:3] + [(270, 494), (270, 300)], .8); brown = cloth(-30, SIDE[2:] + [(238, 672), (238, 494)], .86); hide = over(over(brown, green), line(SIDE)); hide *= np.clip((yy - 330) / 40, 0, 1); body = over(hide, body)
    k = [q for q in FAR if 320 <= q[1] <= 512]; back = cloth(-14, k + [(x - 16, y) for x, y in k[::-1]], .82); far = over(back, far); return far, np.where(yy < 292, p, body).astype(np.float32), near
def pose(L, n, f): far, body, near = L; return over(over(swing(far, ARM["far"], f), body), swing(near, ARM["near"], n))
def big(q):
    """from the painted picture to the canvas of sisterwalk"""
    k = 1112 / 1088; return un(cv2.warpAffine(q, np.float32([[k, 0, -7 * k], [0, k, 0]]), SIZE, flags=cv2.INTER_CUBIC).clip(0, 255))
def write(p, path, width=506):
    q = cv2.resize(pm(p), (width, 880), interpolation=cv2.INTER_AREA); a = un(q.clip(0, 255)); a[a[..., 3] < 3] = 0; im = Image.fromarray(a); os.makedirs(os.path.dirname(path), exist_ok=True)
    for ql in range(92, 50, -4):
        im.save(path, quality=ql, method=6, alpha_quality=95, exact=True)
        if os.path.getsize(path) < 60000: break
if __name__ == "__main__":
    raw, old, out = sys.argv[1:4]; L = layers(raw); s = np.array(Image.open(f"{old}/old-stand.webp").convert("RGBA")); s = un(cv2.resize(pm(s), SIZE, interpolation=cv2.INTER_CUBIC).clip(0, 255)); _, legs = sw.parts(s)
    write(big(pose(L, 0, 0)), f"{out}/sister/free.webp")
    for i in range(8):
        t = i / 8; w = np.cos(2 * np.pi * (t - .04)); top, _ = sw.parts(big(pose(L, 2 - 6 * w, -1 + 6 * w))); write(sw.frame(s, top, legs, t), f"{out}/sister/free-{i + 1}.webp")
