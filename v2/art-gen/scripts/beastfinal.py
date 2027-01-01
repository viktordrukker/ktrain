"""Painted animals -> frames for the game. python beastfinal.py <raw dir> <forest dir> <animal> <name=raw picture> ...
All frames of one animal: one canvas, one scale, one ground line. Points go to <forest dir>/beasts.json (part of width and height)."""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte, resize
HIGH = 560
def load(path, size, ground, shift=None):
    """RGBA on the animal's canvas; shift: where the picture's own corner lies on the canvas"""
    p = matte(np.array(Image.open(path).convert("RGB"))); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); k = 1 + st[1:, 4].argmax(); ok = cv2.dilate((l == k).astype(np.uint8), np.ones((5, 5), np.uint8)); p[..., 3] *= ok
    c = np.zeros((size[1], size[0], 4), np.uint8); x, y = shift or (0, 0); h, w = p.shape[:2]; X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, size[0]), min(y + h, size[1]); c[Y0:Y1, X0:X1] = p[Y0 - y:Y1 - y, X0 - x:X1 - x]; return c
def low(p): return int(np.where((p[..., 3] > 128).sum(1) > 3)[0].max())
def save(p, path):
    h, w = p.shape[:2]; p = resize(p, round(w * HIGH / h), HIGH)
    for q in (90, 84, 78, 70, 60):
        Image.fromarray(p).save(path, quality=q, method=6, alpha_quality=95)
        if os.path.getsize(path) < 60000: break
    return p.shape[1], p.shape[0], os.path.getsize(path) // 1024
