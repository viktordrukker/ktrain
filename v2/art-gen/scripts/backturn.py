"""She turns her back to us: python backturn.py <raw dir> <dir>   (after ayafinal.py wrote back-1, back-2 and back-3 there)
Both boots go down to the floor of back-3, the pencil shadow goes away; the eye of back-1 was painted nearly white, so it gets its brown iris again."""
import json, sys
import cv2, numpy as np
from PIL import Image
RAW, OUT = sys.argv[1:3]
def eye(src, dst):
    """iris and pupil in the white of the eye, four times larger for a smooth edge"""
    f = np.array(Image.open(src).convert("RGB")); x0, y0 = 440, 150; c = cv2.resize(f[y0:y0 + 50, x0:x0 + 50], None, fx=8, fy=8, interpolation=cv2.INTER_CUBIC); g = c.astype(np.int16); white = ((g.min(2) > 168) & (g.max(2) - g.min(2) < 34)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(white); i = 1 + int(np.argmax(st[1:, 4])); w = cv2.dilate((l == i).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; x, y, ww, hh = st[i][:4]; p = c.copy(); m = (int(x + ww * .74), int(y + hh * .52))
    cv2.ellipse(p, m, (int(ww * .40), int(hh * .56)), 0, 0, 360, (40, 26, 22), -1, cv2.LINE_AA); cv2.ellipse(p, m, (int(ww * .31), int(hh * .47)), 0, 0, 360, (104, 70, 52), -1, cv2.LINE_AA); cv2.ellipse(p, (m[0], m[1] - 4), (int(ww * .18), int(hh * .30)), 0, 0, 360, (28, 20, 20), -1, cv2.LINE_AA); cv2.circle(p, (m[0] - int(ww * .13), m[1] - int(hh * .24)), int(ww * .10), (250, 250, 248), -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2)[..., None]; f[y0:y0 + 50, x0:x0 + 50] = cv2.resize((c * (1 - a) + p * a).astype(np.uint8), (50, 50), interpolation=cv2.INTER_AREA); Image.fromarray(f).save(dst)
if len(sys.argv) > 3: eye(f"{RAW}/ayab-turn-1-2.png", f"{RAW}/ayab-turn-1-eye.png"); sys.exit()
def peel(q, top):
    """the pencil shadow is light grey and touches the air; the ink round the boots stops us"""
    v = q[..., :3].astype(np.int16); low = np.arange(q.shape[0])[:, None] > top; air = (q[..., 3] < 40); grey = low & ~air & (v.max(2) - v.min(2) < 34) & (v.mean(2) > 84); n, l = cv2.connectedComponents((grey | (air & low)).astype(np.uint8), connectivity=4); big = np.unique(l[air & low]); gone = np.isin(l, big[big > 0]) & low
    body = cv2.morphologyEx(((q[..., 3] > 40) & ~gone).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); keep = cv2.GaussianBlur(body.astype(np.float32), (0, 0), .8); q = q.copy(); q[..., 3] = np.where(low, np.minimum(q[..., 3], keep * 255), q[..., 3]).astype(np.uint8); return q
D = json.load(open(f"{OUT}/points.json")); floor = D["back-3"]["foot"][1]
if "over-3" in D:
    q = peel(np.array(Image.open(f"{OUT}/over-3.webp").convert("RGBA")), 940); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/over-3.webp", quality=92, method=6, exact=True)
for k in ("back-1", "back-2"):
    q = np.array(Image.open(f"{OUT}/{k}.webp").convert("RGBA")); y = np.where((q[..., 3] > 100).any(1))[0].max(); q = peel(q, y - 75)
    n, l, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 0).astype(np.uint8)); q[l != 1 + np.argmax(st[1:, 4])] = 0; m = (q[..., 3] > 100).sum(1) > 5; y = np.where(m)[0].max(); d = int(floor - y); q = np.roll(q, d, 0); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=92, method=6, exact=True); xs = np.where((q[floor - 8:floor + 1, :, 3] > 100).any(0))[0]; ys, xx = np.where(q[..., 3] > 60); D[k]["foot"] = [int(xs.mean()), int(floor)]; D[k]["body"] = [int(xx.mean()), int(ys.mean())]; print(k, "down", d)
json.dump(D, open(f"{OUT}/points.json", "w"), indent=1)
