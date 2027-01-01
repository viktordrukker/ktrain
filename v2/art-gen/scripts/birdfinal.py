"""Painted birds -> frames for the game.   python birdfinal.py <work dir> <art-gen/forest> <bird> [frame=seed ...]
A frame with folded wings is the puppet itself. A frame with open wings comes from the model: it is laid exactly on the puppet by its head, takes the colours of the model bird, and the face of the model bird is put back."""
import os, sys
import cv2, numpy as np
from PIL import Image
from forestcut import resize
from birdcut import cut
from birdpuppet import puppet, pm, Q
from birdframes import FR, PAINT
from birdbox import BOX
H = 560
def register(f, pup, hl):
    """similarity that lays the head of the painted frame on the head of the puppet"""
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, (0, 0), 1.5); m = (cv2.erode((hl[..., 3] > 240).astype(np.uint8), np.ones((9, 9), np.uint8)) * 255).astype(np.uint8); best = (-1, np.eye(2, 3, dtype=np.float32)); ys, xs = np.where(m); c = np.array((xs.mean(), ys.mean()))
    for dx, dy in [(0, 0), (0, 14), (0, -14), (14, 0), (-14, 0), (12, -25), (-12, 25), (0, 30), (0, -30)]:
        try: cc, M = cv2.findTransformECC(g(pup), g(f), np.float32([[1, 0, dx], [0, 1, dy]]), cv2.MOTION_AFFINE, (3, 80, 1e-5), m, 5)
        except cv2.error: continue
        if cc > best[0]: best = (cc, M)
        if cc > .93: break
    cc, M = best; s = np.sqrt(abs(np.linalg.det(M[:, :2]))); a = np.arctan2(M[1, 0] - M[0, 1], M[0, 0] + M[1, 1]); R = s * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); return np.float32(np.c_[R, M @ np.r_[c, 1] - R @ c]), cc, s, np.rad2deg(a), M @ np.r_[c, 1] - c
def frame(W, b, k, seed):
    pup, hl, own = puppet(W, b, **FR[b][k][0]); pup = np.asarray(pup)
    if not PAINT(b, k): return own
    f = np.asarray(Image.open(f"{W}/raw/{b}-{k}-{seed}.png").convert("RGB")); M, cc, s, a, d = register(f, pup, hl); print(f"{b} {k} head fits {cc:.3f}, size {s:.3f}, turn {a:.1f}, moved {d.round(1)}")
    p = cut(f); q = cv2.warpAffine(pm(p), M, (Q, Q), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP).clip(0, 255)
    both = (q[..., 3] > 250) & (cv2.erode((hl[..., 3] > 250).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0); x, y = q[both][:, :3], hl[both][:, :3]; gain = np.clip(y.mean(0) / x.mean(0), .85, 1.18); q[..., :3] = np.minimum(q[..., :3] * gain, q[..., 3:])
    if cc > .8: w = cv2.GaussianBlur(cv2.erode((hl[..., 3] > 200).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 3)[..., None] * (cv2.GaussianBlur(q[..., 3:], (0, 0), 2)[..., None] > 200) ; q = q * (1 - w) + np.maximum(hl, 0) * w
    else: print("   the face is left as the model painted it")
    o = q.copy(); o[..., :3] /= np.maximum(q[..., 3:] / 255, .004); return o.round().clip(0, 255).astype(np.uint8)
def clean(p):
    """the thin line on the outline still holds a little of the violet wall: it becomes brown ink again"""
    q = p.astype(np.float32); band = cv2.GaussianBlur((cv2.erode((p[..., 3] > 250).astype(np.uint8), np.ones((9, 9), np.uint8), borderValue=0) == 0).astype(np.float32), (0, 0), 1); w = (np.clip((q[..., 2] - q[..., 1] - 2) / 8, 0, 1) * band)[..., None]
    m = q[..., :3].min(2, keepdims=True); q[..., :3] = q[..., :3] * (1 - w) + np.minimum(m * np.array((1.1, .98, .92)) + (6, 0, 0), 255) * w; return q.round().astype(np.uint8)
def save(p, path, box):
    p = clean(p)
    x0, y0, x1, y1 = box; s = H / (y1 - y0); ys, xs = np.where(p[..., 3] > 60)
    if xs.min() < x0 or xs.max() >= x1 or ys.min() < y0 or ys.max() >= y1: print("  ", path, "leaves the frame", xs.min(), ys.min(), xs.max(), ys.max())
    im = Image.fromarray(resize(p[max(y0, 0):y1, max(x0, 0):x1], round((x1 - x0) * s), H))
    for q in range(92, 50, -4):
        im.save(path, quality=q, method=6, alpha_quality=95)
        if os.path.getsize(path) < 60000: break
def main(W, out, b, *names):
    S = {k: 23 for k in FR[b]}; only = []
    for n in names: k, _, s = n.partition("="); only.append(k); S[k] = int(s or S[k])
    os.makedirs(f"{out}/{b}", exist_ok=True)
    for k in FR[b]:
        if (not only or k in only) and (not PAINT(b, k) or os.path.exists(f"{W}/raw/{b}-{k}-{S[k]}.png")): save(frame(W, b, k, S[k]), f"{out}/{b}/{k}.webp", BOX[b])
if __name__ == "__main__": main(*sys.argv[1:])
