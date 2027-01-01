"""One colour of the boots in all frames of a folder: python boots.py <dir> <height from which the boots may begin> name ...    (run once, right after ayarunfinal.py)"""
import sys
import cv2, numpy as np
from PIL import Image
T = np.array((146., 82., 60.))
for k in sys.argv[3:]:
    p = f"{sys.argv[1]}/{k}.webp"; q = np.array(Image.open(p).convert("RGBA")); f = q[..., :3].astype(np.float32); m = cv2.medianBlur(q[..., :3], 5).astype(np.int16); s = (q[..., 3] > 60) & (np.arange(q.shape[0])[:, None] > int(sys.argv[2])) & (m[..., 0] - m[..., 1] > 16) & (m[..., 0] - m[..., 2] > 24); s = cv2.morphologyEx(cv2.morphologyEx(s.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    v = f[s]; mid = np.median(v[v.mean(1) > 50], 0); w = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 1.2)[..., None]; q[..., :3] = (f * (1 - w) + np.clip(f * (T / mid), 0, 255) * w).round().astype(np.uint8); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(p, quality=92, method=6, exact=True); print(k, mid.round())
