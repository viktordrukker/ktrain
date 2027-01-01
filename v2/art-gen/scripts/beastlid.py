"""Closed eyes: only the eye comes from the edited picture, the lid gets the colour of the fur. python beastlid.py <open.png> <closed.png> <out.png> x y rx ry [r g b = lid colour]"""
import sys
import numpy as np, cv2
from PIL import Image
a, b, o = sys.argv[1:4]; x, y, rx, ry = map(float, sys.argv[4:8]); col = np.array(list(map(float, sys.argv[8:11])) or (0, 0, 0))
A, B = (np.array(Image.open(f).convert("RGB")).astype(np.float32) for f in (a, b)); yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]; d = np.hypot((xx - x) / rx, (yy - y) / ry)
if len(sys.argv) > 8:
    lid = np.clip((.92 - d) * 14, 0, 1)[..., None]; g = np.minimum(B.mean(2, keepdims=True) / 250, 1); w = cv2.GaussianBlur(np.random.default_rng(1).standard_normal(A.shape[:2]), (0, 0), 3.5); w = (w / w.std() * 4 - 5 * (yy - y) / ry)[..., None]
    B = B * (1 - lid) + (col + w) * g * lid
k = np.clip((1.45 - d) * 5, 0, 1)[..., None]; Image.fromarray((A * (1 - k) + B * k).clip(0, 255).astype(np.uint8)).save(o)
if len(sys.argv) > 11:   # "draw": no edited picture needed, a plain lid and one calm line
    import math
    lid = np.clip((1 - d) * 9, 0, 1)[..., None]; C = A * (1 - lid) + col * lid; L = np.zeros(A.shape[:2], np.uint8)
    cv2.polylines(L, [np.int32([((x + rx * .86 * math.cos(t)) * 16, (y - ry * .1 + ry * .62 * math.sin(t)) * 16) for t in np.linspace(math.pi * .97, math.pi * .03, 24)])], False, 255, 2, cv2.LINE_AA, 4)
    L = (L / 255.)[..., None]; Image.fromarray((C * (1 - L) + np.array((58, 42, 38)) * L).clip(0, 255).astype(np.uint8)).save(o)
