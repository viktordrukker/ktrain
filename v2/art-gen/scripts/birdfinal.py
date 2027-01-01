"""Painted birds -> frames for the game.   python birdfinal.py <work dir> <art-gen/forest> <bird> [frame ...]
Every frame is the puppet of birdpuppet.py with the poses of birdframes.py: one painted bird, so colour, size and face cannot change between frames."""
import os, sys
import cv2, numpy as np
from PIL import Image
from forestcut import resize
from birdpuppet import puppet
from birdframes import FR
from birdbox import BOX
H = 560
def clean(p):
    """the thin line on the outline still holds a little of the violet wall: it becomes brown ink again"""
    q = p.astype(np.float32); band = cv2.GaussianBlur((cv2.erode((p[..., 3] > 250).astype(np.uint8), np.ones((9, 9), np.uint8), borderValue=0) == 0).astype(np.float32), (0, 0), 1); w = (np.clip((q[..., 2] - q[..., 1] - 2) / 8, 0, 1) * band)[..., None]
    m = q[..., :3].min(2, keepdims=True); q[..., :3] = q[..., :3] * (1 - w) + np.minimum(m * np.array((1.1, .98, .92)) + (6, 0, 0), 255) * w; return q.round().astype(np.uint8)
def save(p, path, box):
    p = clean(p)
    x0, y0, x1, y1 = box; s = H / (y1 - y0); ys, xs = np.where(p[..., 3] > 60)
    if xs.min() < x0 or xs.max() >= x1 or ys.min() < y0 or ys.max() >= y1: print("  ", path, "leaves the frame", xs.min(), ys.min(), xs.max(), ys.max())
    im = Image.fromarray(resize(p[max(y0, 0):y1, max(x0, 0):x1], round((x1 - x0) * s), H))
    a = np.asarray(im).copy(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a)   # an empty point is empty in every channel
    for q in range(92, 50, -4):
        im.save(path, quality=q, method=6, alpha_quality=95, exact=True)
        if os.path.getsize(path) < 60000: break
def main(W, out, b, *names):
    os.makedirs(f"{out}/{b}", exist_ok=True)
    for k in names or FR[b]: save(puppet(W, b, **FR[b][k][0])[2], f"{out}/{b}/{k}.webp", BOX[b])
if __name__ == "__main__": main(*sys.argv[1:])
