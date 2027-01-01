"""Pale paws of the squirrel get the warm tan of her other paws. python beastsocks.py <forest dir>"""
import sys
import numpy as np, cv2
from PIL import Image
BOX = {"fly": (70, 380, 215, 560), "leap": (110, 470, 240, 560), **{f"climb-{i}": (392, 200, 560, 560) for i in (1, 2, 3, 4)}}
for n, (x0, y0, x1, y1) in BOX.items():
    f = f"{sys.argv[1]}/squirrel/{n}.webp"; p = np.array(Image.open(f)); c = p[y0:y1, x0:x1, :3].astype(np.float32); sat = (c.max(2) - c.min(2)) / np.maximum(c.max(2), 1)
    k = np.clip((.42 - sat) / .25, 0, 1) * np.clip((c.max(2) - 110) / 60, 0, 1); k = cv2.GaussianBlur(k, (0, 0), 1)[..., None]; g = c.mean(2, keepdims=True) / 245; p[y0:y1, x0:x1, :3] = np.clip(c * (1 - k) + np.array((236, 178, 136)) * g * k, 0, 255); Image.fromarray(p).save(f, quality=88, method=6, alpha_quality=95)
