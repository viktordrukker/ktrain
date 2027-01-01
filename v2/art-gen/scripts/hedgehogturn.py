"""The hedgehog turns round: turn-1 its head looks at us, turn-2 from the front, turn-3 a step to the left; then sit, mirrored round foot x.
python hedgehogturn.py <dir with front.png, left.png> <forest dir> [sheet.webp]   (sit.webp: ../jobs/hedgehog)"""
import os, sys
import numpy as np, cv2
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from forestcut import matte
W, HT, FOOT, GROUND = 747, 560, 374, 469; SIT = f"{H}/../jobs/hedgehog/sit.webp"
pm = lambda p: np.dstack([p[..., :3].astype(np.float32) * (p[..., 3:] / 255.), p[..., 3].astype(np.float32)])
over = lambda a, b: a * (1 - b[..., 3:] / 255) + b
def un(p): q = p.copy(); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); q = q.round().clip(0, 255).astype(np.uint8); q[q[..., 3] < 3] = 0; return q
def cut(f):
    a = matte(np.array(Image.open(f).convert("RGB"))); n, l, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8)); a[cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0] = 0; return pm(a)
def put(p, k, frm, to, turn=0): c, s = k * np.cos(np.deg2rad(turn)), k * np.sin(np.deg2rad(turn)); return cv2.warpAffine(p, np.float32([[c, s, to[0] - c * frm[0] - s * frm[1]], [-s, c, to[1] + s * frm[0] - c * frm[1]]]), (W, HT), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_CUBIC).clip(0, 255)
CHIN = ([236, 262, 290, 330, 390, 450, 490, 518, 546], [250, 292, 319, 339, 350, 339, 319, 292, 250])   # the lower rim of the face in front.png
def face(front, c=(390, 250), rx=158, ry=150, seed=2):
    """the head of the front view with a wreath of quills: its rim is cut along single quills and drawn with ink"""
    r = np.random.default_rng(seed); n = 60; P = []
    for i in range(-20, n * 2 + 21):
        t = np.pi * (i + r.uniform(-.25, .25)) / n / 2; k = (1.0 if i % 2 else .88) + r.uniform(-.03, .03); P.append((c[0] + rx * k * np.cos(t), c[1] - ry * k * np.sin(t)))
    P += [(c[0] - 100, 365), (c[0] + 100, 365)]; Z = 4; h, w = front.shape[:2]; m = np.zeros((h * Z, w * Z), np.uint8); e = m.copy(); q = np.int32(np.array(P) * Z); cv2.fillPoly(m, [q], 255); cv2.polylines(e, [q[:-2]], False, 255, 6, cv2.LINE_AA); yy, xx = np.mgrid[:h, :w]
    low = np.clip(np.interp(xx, *CHIN) + 1.5 - yy, 0, 1); side = (np.abs(xx - c[0]) > 118) & (yy < 300); low = np.maximum(low, side)[..., None]; f = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)[..., None] / 255.
    chin = np.clip(1.2 - np.abs(np.interp(xx, *CHIN) + .5 - yy) / 1.6, 0, 1)[..., None] * (np.abs(xx - c[0]) < 122)[..., None] * .75
    M = f(m) * low; ink = np.maximum(f(e) * low * (front[..., 3:] / 255) * .8, chin); hd = front * M; return hd * (1 - ink) + np.dstack([np.full((h, w, 3), (74, 56, 48.)) * ink, 255 * ink])
def save(p, f):
    im = Image.fromarray(un(p))
    for q in range(92, 40, -4):
        im.save(f, quality=q, method=6, alpha_quality=92, exact=True)
        if os.path.getsize(f) < 60000: break
    print(os.path.basename(f), im.getbbox(), q, os.path.getsize(f)); return im
if __name__ == "__main__":
    D, F = sys.argv[1:3]; os.makedirs(f"{F}/hedgehog", exist_ok=True); S = pm(np.array(Image.open(SIT).convert("RGBA"))); fr, le = cut(f"{D}/front.png"), cut(f"{D}/left.png")
    low = lambda p: np.where(p[..., 3].max(1) > 128)[0].max() + 1; mid = lambda p: np.average(np.where(p[..., 3] > 128)[1])
    K = .92; AT = (508, 318); y, x = np.mgrid[:HT, :W]; body = S * (1 - np.clip((x - 548 + (y - 330) * .2) / 4, 0, 1) * (y < 385))[..., None]; one = over(body, put(face(fr), K, (389, 262), AT, 4))
    two = put(fr, .94, (455, low(fr) - 1), (FOOT + 66, GROUND), -5)   # it stands on one foot, the other one is lifted to step
    three = put(le, 1.0, (mid(le), low(le)), (FOOT, GROUND)); T = [save(p, f"{F}/hedgehog/turn-{i + 1}.webp") for i, p in enumerate((one, two, three))]
    if len(sys.argv) > 3:
        s = Image.open(SIT).convert("RGBA"); flip = lambda im: im.transform(im.size, Image.AFFINE, (-1, 0, 2 * FOOT, 0, 1, 0), Image.BILINEAR); Q = [(s, 700), (T[0], 170), (T[1], 170), (T[2], 170), (flip(s), 800), (flip(T[0]), 170), (flip(T[1]), 170), (flip(T[2]), 170)]; R = []
        for p, _ in Q: o = Image.new("RGB", (W, HT), (206, 224, 200)); o.paste((176, 196, 150), (0, GROUND - 6, W, HT)); o.paste(p, (0, 0), p); R.append(o)
        R[0].save(sys.argv[3], save_all=True, append_images=R[1:], duration=[d for _, d in Q], loop=0, quality=84)
