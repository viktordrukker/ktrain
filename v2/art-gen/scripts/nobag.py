"""python nobag.py <raw/ayat-turn-3-1.png> <out.png>      her bag has swung behind her back: under it lie her own sleeve, jacket and trousers, taken from the other side of the same painting"""
import sys
import cv2, numpy as np
f = cv2.imread(sys.argv[1]); h, w = f.shape[:2]; k = 400 / 950; P = lambda q: np.array([[230 + x * k, 350 + y * k] for x, y in q])
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ax = 230 + 482 * k; mir = cv2.remap(f, 2 * ax - xx, yy, cv2.INTER_CUBIC); arm = cv2.remap(f, 2 * ax - xx - 83 * k, yy + 2 * k, cv2.INTER_CUBIC)
def mask(q, s=.8): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32((P(q) * 16).round())], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(m, (0, 0), s).astype(np.float32)[..., None] / 255
wall = np.median(f[:30].reshape(-1, 3), 0); under = np.full(f.shape, wall, np.float32); b = mask([(271, 0), (600, 0), (600, 784), (262, 784)], .5); under = under * (1 - b) + mir * b
a = mask([(0, 0), (212, 240), (186, 400), (176, 470), (160, 480), (150, 680), (0, 784)], .5); ok = (np.abs(arm.astype(np.float32) - wall).max(2, keepdims=True) > 16); under = np.where(ok, under * (1 - a) + arm * a, under)
bag = mask([(232, 246), (272, 262), (300, 326), (338, 352), (336, 400), (256, 664), (236, 690), (118, 634), (126, 600), (121, 490), (112, 470), (116, 420), (146, 378), (160, 380)], 1); o = f * (1 - bag) + under * bag
s = mask([(300, 338), (338, 372), (272, 432), (272, 372)], .6); o = o * (1 - s) + np.array((62, 72, 124), np.float32) * s; q = (P([(300, 338), (272, 372)]), P([(338, 372), (272, 432)])); [cv2.line(o, tuple(int(v) for v in a), tuple(int(v) for v in b), (26, 24, 34), 2, cv2.LINE_AA) for a, b in q]
ink = lambda q: cv2.polylines(o, [np.int32((P(q) * 16).round())], False, (30, 28, 36), 2, cv2.LINE_AA, 4)
ink([(247, 246), (222, 284), (206, 330), (196, 380), (187, 410)]); ink([(272, 180), (270, 300), (270, 372)]); ink([(272, 432), (273, 462), (272, 560), (262, 640), (255, 668)])
cv2.imwrite(sys.argv[2], o.clip(0, 255).astype(np.uint8))
