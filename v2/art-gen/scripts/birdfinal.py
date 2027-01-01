"""Painted birds -> frames for the game: cut out, set on the common ground line, one frame size per bird.   python birdfinal.py <work dir> <art-gen/forest> <bird> [frame=seed ...]"""
import glob, json, os, sys
import cv2, numpy as np
from PIL import Image
from forestcut import matte, resize
from birdpose import GROUND, N
from birds import Q, PICK, WALL
from birdframes import FR
H = 560; G = GROUND / N * Q
def bottom(a): return np.where((a > 128).sum(1) > 2)[0].max()
def cut(W, b, k, seed):
    p = matte(np.asarray(Image.open(f"{W}/raw/{b}-{k}-{seed}.png").convert("RGB")), t=15, hole=60); m = np.asarray(Image.open(f"{W}/birds-in/{b}-{k}.png").convert("RGB")).astype(int)
    d = int(round(bottom((np.abs(m - WALL).max(2) > 40) * 255.) - bottom(p[..., 3]))); M = np.float32([[1, 0, 0], [0, 1, d]]); q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255
    q = cv2.warpAffine(q, M, (Q, Q)); q[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return q.clip(0, 255).astype(np.uint8), d
def main(W, out, b, *seeds):
    S = {k: 21 for k in FR[b]} | {"sit": PICK[b]} | {a.split("=")[0]: int(a.split("=")[1]) for a in seeds}; C = {}
    for k in FR[b]:
        if os.path.exists(f"{W}/raw/{b}-{k}-{S[k]}.png"): C[k], d = cut(W, b, k, S[k]); abs(d) > 6 and print(b, k, "moved", d)
    import birdbox; x0, y0, x1, y1 = birdbox.BOX[b]; s = H / (y1 - y0); size = (round((x1 - x0) * s), H); D = f"{out}/{b}"; os.makedirs(D, exist_ok=True)
    for k, p in C.items():
        a = p[..., 3] > 40; ys, xs = np.where(a); (xs.min() < x0 or xs.max() >= x1 or ys.min() < y0 or ys.max() >= y1) and print(b, k, "leaves the frame", xs.min(), ys.min(), xs.max(), ys.max())
        im = Image.fromarray(resize(p[y0:y1, x0:x1], *size))
        for q in range(92, 60, -4):
            im.save(f"{D}/{k}.webp", quality=q, method=6, alpha_quality=95)
            if os.path.getsize(f"{D}/{k}.webp") < 60000: break
    return size, s
if __name__ == "__main__": print(main(*sys.argv[1:]))
