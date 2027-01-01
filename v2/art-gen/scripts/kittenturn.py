"""The kitten turns round: python kittenturn.py <raw dir> <forest/kitten dir>
stands right > turn-1 the head looks round to us > turn-2 he faces us, one paw steps > turn-3 the same with the other paw > turn-4 already to the left, front paw in the air > the mirrored standing kitten"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from forestcut import matte
RAW, OUT = sys.argv[1:3]; W, H, GROUND = 900, 700, 640; K = 960 / 444
def cut(r): q = matte(np.array(Image.open(f"{RAW}/{r}.png").convert("RGB"))); return q if isinstance(q, np.ndarray) else np.array(q)
def warp(q, s, a, b):
    """scale s, point a goes to b"""
    p = q.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.warpAffine(p, np.float32([[s, 0, b[0] - a[0] * s], [0, s, b[1] - a[1] * s]]), (W, H), flags=cv2.INTER_AREA if s < .9 else cv2.INTER_CUBIC); p[..., :3] = np.where(p[..., 3:] > 1, p[..., :3] * 255 / np.maximum(p[..., 3:], 1), 0); return p.clip(0, 255).round().astype(np.uint8)
def feet(q): return int(np.where((q[..., 3] > 100).sum(1) > 6)[0].max())
def poly(p, soft): m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([tuple(c) for c in p], fill=255); return cv2.GaussianBlur(np.array(m).astype(np.float32) / 255, (0, 0), soft)
def over(a, b): A = b[..., 3:] / 255.; B = a[..., 3:] / 255.; o = A + B * (1 - A); return np.dstack([(b[..., :3] * A + a[..., :3] * B * (1 - A)) / np.maximum(o, .01), o * 255]).clip(0, 255).round().astype(np.uint8)
front = cut("kitten-turn-3-1"); Z = .76; stand = np.array(Image.open(f"{OUT}/stand.webp").convert("RGBA")); ys, xs = np.where(stand[..., 3] > 60); mid = (xs.min() + xs.max()) // 2
F = warp(front, Z, (223 * K, 0), (mid + 20, 0)); F = np.roll(F, GROUND - feet(F), 0)
# the front head on the standing body
c = np.array((298 * K - 30, 184 * K - 50)); h = warp(front, Z * 1.02, (223 * K, 127 * K), c); P = lambda q: [c + (np.array(p) - (223, 127)) * K * Z * 1.02 for p in q]; h[..., 3] = (h[..., 3] * poly(P([(150, 40), (300, 40), (300, 150), (282, 168), (262, 180), (225, 187), (186, 180), (166, 166), (150, 145)]), 2.2)).astype(np.uint8)
body = stand.copy(); old = [(x * K - 30, y * K - 50) for x, y in ((246, 125), (360, 125), (360, 212), (318, 236), (292, 226), (262, 214), (246, 200))]; body[..., 3] = (body[..., 3] * (1 - poly(old, 1.2))).astype(np.uint8); one = over(body, h)
four = warp(cut("kitten-turn-2-1"), .92, (0, 0), (0, 0)); ys, xs = np.where(four[..., 3] > 60); four = np.roll(np.roll(four, GROUND - feet(four), 0), mid - (xs.min() + xs.max()) // 2, 1)[:, ::-1]; D = json.load(open(f"{OUT}/points.json"))
print(stand.shape, mid, feet(stand))
for k, q in {"turn-1": one, "turn-2": F, "turn-3": F[:, ::-1], "turn-4": four}.items():
    q = q.copy(); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6, exact=True); ys, xs = np.where(q[..., 3] > 60); D[k] = dict(size=[W, H], ground=GROUND, body=[int(xs.mean()), int(ys.mean())])
json.dump(D, open(f"{OUT}/points.json", "w"), indent=1)
