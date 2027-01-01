import cv2, numpy as np
from forestcut import matte
def cut(f):
    """forestcut.matte, and then the shadow on the wall under the feet, which it can leave: no part of a bird is violet"""
    p = matte(f, t=15, hole=60); s = cv2.GaussianBlur(f, (0, 0), 1).astype(int); v = ((s[..., 0] > s[..., 1] + 5) & (s[..., 2] > s[..., 0] + 12)).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(v); ok = st[:, 4] > 25; ok[0] = False; v = cv2.GaussianBlur(cv2.dilate(ok[l].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)
    p = p.copy(); p[..., 3] = (p[..., 3] * (1 - v)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); p[..., 3][~np.isin(l, np.where(st[:, 4] > .01 * st[1:, 4].max())[0]) | (l == 0) & (p[..., 3] <= 2)] = 0; return p
