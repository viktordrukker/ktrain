"""Painted poses -> frames on one canvas. Cuts out without a neural cutter: the wall is plain and every figure has a closed pencil outline."""
import cv2, numpy as np
from PIL import Image

def cut(path, t=13):
    f = np.array(Image.open(path).convert("RGB")); h, w = f.shape[:2]
    # the wall is not quite even: its colour is estimated from the border, row by row and column by column
    s = cv2.GaussianBlur(f, (0, 0), 1.0).astype(np.float32); bg = np.median(np.concatenate([s[:20].reshape(-1, 3), s[:, :20].reshape(-1, 3), s[:, -20:].reshape(-1, 3)]), 0)
    d = np.abs(s - bg).max(2); wall = d < t
    # pencil shadow on the floor: grey, no colour, lighter than the ink and near the bottom of the figure
    fig = ~wall; ys = np.where(fig.sum(1) > 12)[0]; low = int(ys.max() - 0.16 * h) if len(ys) else h
    sat = s.max(2) - s.min(2); shade = (sat < 13) & (s.mean(2) > 92); shade[:low] = False
    legs = (sat < 15) & (s.mean(2) > 165) & (d < 34); legs[:int(h * .52)] = False; wall = wall | legs   # the wall seen between the legs is darker
    free = (wall | shade).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(free, connectivity=4); out = np.zeros((h, w), bool)
    for i in range(1, n):
        x, y, a, b, area = st[i]; edge = x == 0 or y == 0 or x + a == w or y + b == h
        if edge or (area > 130 and not (190 < y < 300 and 380 < x < 520)): out |= l == i   # also the closed gaps, e.g. between arm and bag, but not the white collar
    m = (~out).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, 4])); m = (l == k).astype(np.uint8)
    a = np.clip(cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8), 0, 1)[..., None]
    rgb = np.where(a > .98, f, np.clip((f - bg * (1 - a)) / np.maximum(a, .35), 0, 255)); return np.dstack([rgb, a * 255]).astype(np.uint8)

HEAD = (318, 50, 545, 250)  # the head in <raw>/base/hop.png
def head_fit(ref, im):
    """scale and place of the head of `ref` in `im` by looking for the face at several scales and angles"""
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY), (0, 0), 1.5); x0, y0, x1, y1 = HEAD; T = g(ref)[y0:y1, x0:x1]; I = g(im); best = (-1,)
    for a in range(-16, 17, 4):
        for z in np.arange(.80, 1.14, .02):
            h, w = T.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), a, z); t = cv2.warpAffine(T, M, (w, h), borderValue=215); m = 12
            r = cv2.matchTemplate(I, t[m:-m, m:-m], cv2.TM_CCOEFF_NORMED); _, v, _, p = cv2.minMaxLoc(r)
            if v > best[0]: best = (v, z, a, p[0] - m + w / 2, p[1] - m + h / 2)
    return best
