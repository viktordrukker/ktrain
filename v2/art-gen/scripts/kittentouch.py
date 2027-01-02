"""Last touches: python kittentouch.py <dir> <forest/kitten>     yarn-1/2 get the orange of `stand` and the place of the ball; scratch-1 is scratch-2 stretched up along the trunk (the hind paws stand)"""
import json, sys
import cv2, numpy as np
from PIL import Image
D, K = sys.argv[1:3]; op = lambda p: np.array(Image.open(p).convert("RGBA")); F = f"{D}/points.json"; P = json.load(open(F)); orange = lambda q: (q[..., 3] > 250) & (q[..., 0] > 200) & (q[..., 0].astype(int) - q[..., 2] > 90)
def save(q, k): q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{D}/{k}.webp", quality=90, method=6, exact=True)
st = op(f"{K}/stand.webp"); want = np.median(st[orange(st)][:, :3], 0)
for k in ("yarn-1", "yarn-2"):
    q = op(f"{D}/{k}.webp"); have = np.median(q[orange(q)][:, :3], 0); c = q[..., :3].astype(np.float32); w = np.clip((c[..., 0] - c[..., 2] - 20) / 90, 0, 1)[..., None] * (c[..., :1] > 150); q[..., :3] = (c + (want - have) * w).clip(0, 255).round().astype(np.uint8); save(q, k); print(k, have, "->", want)
q = op(f"{D}/scratch-2.webp").astype(np.float32); q[..., :3] *= q[..., 3:] / 255; h, w = q.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); sx, sy = xx.copy(), yy.copy()
def move(a, b): t = np.clip((500 - b) / 260, 0, 1); t = t * t * (3 - 2 * t); arm = np.clip((a - 540) / 130, 0, 1) * np.clip((b - 215) / 40, 0, 1) * np.clip((430 - b) / 60, 0, 1); return 5 * t, -20 * t - 30 * arm ** 1.2
for _ in range(20): dx, dy = move(sx, sy); sx, sy = xx - dx, yy - dy
z = cv2.remap(q, sx, sy, cv2.INTER_CUBIC, borderValue=0); z[..., :3] = np.where(z[..., 3:] > 1, z[..., :3] * 255 / np.maximum(z[..., 3:], 1), 0); z = z.clip(0, 255).round().astype(np.uint8); save(z, "scratch-1"); ys, xs = np.where(z[..., 3] > 60); P["scratch-1"] = dict(P["scratch-2"], body=[int(xs.mean()), int(ys.mean())]); print("top", ys.min())
json.dump(P, open(F, "w"), indent=1)
