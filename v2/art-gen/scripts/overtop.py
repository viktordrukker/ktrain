"""The last frame of climbing over the edge: python overtop.py <dir with up.webp from ayarunfinal.py> <dir with over-1..3>
The strap under the scarf is closed again, the boots go onto the edge where the hands of over-3 lie. Writes the edge of every frame: keep it in one place on the screen."""
import json, sys
import cv2, numpy as np
from PIL import Image
SRC, OUT = sys.argv[1:3]; D = json.load(open(f"{OUT}/points.json")); q = np.array(Image.open(f"{SRC}/up.webp").convert("RGBA"))
n, l, st, _ = cv2.connectedComponentsWithStats((q[..., 3] < 128).astype(np.uint8)); band = np.zeros(q.shape[:2], np.uint8); cv2.fillPoly(band, [np.int32([(378, 556), (414, 556), (456, 510), (444, 494), (424, 510)])], 1); hole = (band > 0) & (q[..., 3] < 250)
strap = np.median(q[575:590, 365:375, :3].reshape(-1, 3), 0); g = cv2.GaussianBlur(cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)[..., None]; c = np.full(q.shape[:2] + (3,), strap, np.float32); rng = np.random.default_rng(1); c += cv2.GaussianBlur(rng.normal(0, 14, q.shape[:2]).astype(np.float32), (0, 0), 1.2)[..., None]; q[..., :3] = (q[..., :3] * (1 - g) + c * g).clip(0, 255); q[..., 3] = np.maximum(q[..., 3], g[..., 0] * 255)
e = lambda k: int(np.mean([h[1] for h in D[k]["hands"]])); edge = {k: e(k) for k in ("over-1", "over-2", "over-3")}; edge["over-4"] = edge["over-3"]
for k, y in edge.items():
    if k in D: D[k]["edge"] = y
y = int(np.where((q[..., 3] > 100).sum(1) > 5)[0].max()); ys, xs = np.where(q[..., 3] > 60); t = np.zeros((1300, 900, 4), np.uint8); t[:q.shape[0]] = q; t = np.roll(t, (edge["over-4"] - y, 450 - int(xs.mean())), (0, 1)); assert t[0].max() == 0, "the head is cut"; t[t[..., 3] == 0] = 0; Image.fromarray(t).save(f"{OUT}/over-4.webp", quality=92, method=6, exact=True)
ys, xs = np.where(t[..., 3] > 60); f = np.where((t[edge["over-4"] - 8:edge["over-4"] + 1, :, 3] > 100).any(0))[0]; D["over-4"] = dict(size=[900, 1300], foot=[int(f.mean()), edge["over-4"]], body=[int(xs.mean()), int(ys.mean())], edge=edge["over-4"]); json.dump(D, open(f"{OUT}/points.json", "w"), indent=1); print(edge)
