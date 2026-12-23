"""The squat came out sitting on a stool and too big: the stool goes away, the figure gets the size of the standing girl.
python squat.py <raw> <picture> <frame> [stool polygon as x,y ...]     ->  <raw>/ns/<frame>.png"""
import sys
import cv2, numpy as np
from PIL import Image
from hopjoin import cut, head_fit
raw, src, k, *poly = sys.argv[1:]; f = np.array(Image.open(f"{raw}/{src}.png").convert("RGB")); wall = np.median(f[:30].reshape(-1, 3), 0)
if poly:
    m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [np.array([[int(v) for v in p.split(",")] for p in poly])], 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; f = (f * (1 - m) + wall * m).astype(np.uint8)
ref = np.array(Image.open(f"{raw}/base/hop.png").convert("RGB")); v, z, t, x, y = head_fit(ref, f); print("head", round(v, 2), z, t, x, y)
z = float(sys.argv[0] and __import__("os").environ.get("SCALE", 0)) or 1 / z; h, w = f.shape[:2]; M = np.float32([[z, 0, w * (1 - z) / 2], [0, z, 60 * (1 - z)]]); o = cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_AREA, borderValue=[float(c) for c in wall]); Image.fromarray(o).save(f"{raw}/ns/{k}.png"); print("then", head_fit(ref, o))
