"""The other foot in front: python ayacrouchfar.py <raw dir>     ayal-crouch-3: the painter always puts the near leg in front, so here the front leg gets the shade of the far side and the one behind the light"""
import sys
import cv2, numpy as np
from PIL import Image
R = sys.argv[1]; f = np.array(Image.open(f"{R}/ayal-crouch-3-1.png").convert("RGB")).astype(np.float32); m = cv2.medianBlur(f.astype(np.uint8), 7).astype(np.int16); wall = np.abs(m - np.median(m[:40].reshape(-1, 3), 0)).max(2) < 22; yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]
legs = ~wall & ((m[..., 1] > m[..., 0]) & (yy > 600) | (yy > 800)); z = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(z, [np.int32([(340, 600), (347, 645), (400, 700), (440, 745), (468, 790), (452, 850), (425, 885), (420, 1020), (700, 1020), (700, 600)])], 255); s = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)[..., None]; front, back = s(legs & (z > 0), 1.2), s(legs & (z == 0), 1.2)
Image.fromarray((f * (1 - .24 * front) * (1 + .16 * back)).clip(0, 255).round().astype(np.uint8)).save(f"{R}/ayal-crouch-3-far.png")
