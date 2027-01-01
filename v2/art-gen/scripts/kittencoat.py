"""One coat for all frames: python kittencoat.py <raw dir>. Legs painted black come from the corrected copy, stray apricot spots become cream."""
import os, sys
import cv2, numpy as np
from PIL import Image
R = sys.argv[1]; CREAM = np.array((249, 241, 229), np.float32); lo = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
LEGS = {3: [(160, 440, 420, 620), (610, 470, 780, 620)], 4: [(210, 440, 400, 640)], 5: [(200, 480, 400, 650)], 6: [(210, 480, 430, 680)]}
SPOTS = {2: [(500, 440, 590, 555)], 3: [(500, 490, 600, 590), (215, 440, 262, 540)], 4: [(310, 395, 420, 540), (485, 430, 610, 535)], 5: [(292, 455, 372, 570)]}
for i in (2, 3, 4, 5, 6):
    f = np.array(Image.open(f"{R}/kitten-run-{i}-1.png").convert("RGB")).astype(np.float32); H, W = f.shape[:2]
    if i in LEGS:
        g = np.array(Image.open(f"{R}/run-{i}-fix.png").convert("RGB")).astype(np.float32); gm = g.mean(2); fm = f.mean(2); z = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in LEGS[i]: z[y0:y1, x0:x1] = 1
        wall = np.abs(f - np.median(f[:40], axis=(0, 1))).max(2) < 30; m = ((lo(gm, 2) - lo(fm, 2) > 26) & ~wall).astype(np.float32); m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))), np.ones((7, 7))) * z; gw = np.abs(g - np.median(g[:40], axis=(0, 1))).max(2) < 26; m = lo(m, 3)[..., None]
        warm = g * np.array((.985, .965, .94)); warm = np.where(gw[..., None], np.median(f[:40], axis=(0, 1)), warm); f = f * (1 - m) + warm * m
    for x0, y0, x1, y1 in SPOTS.get(i, []):
        x0, y0, x1, y1 = x0 - 14, y0 - 14, x1 + 14, y1 + 14; q = f[y0:y1, x0:x1]; wall = np.abs(q - np.median(f[:40], axis=(0, 1))).max(2) < 30; s = lo(q[..., 0] - q[..., 2], 1.2); m = np.clip((s - 22) / 16, 0, 1) * ~wall; h, w = m.shape; yy, xx = np.mgrid[:h, :w]; e = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx)); m = (lo(cv2.dilate(m.astype(np.float32), np.ones((7, 7))), 1.5) * np.clip(e / 22., 0, 1))[..., None]
        lum = q.mean(2, keepdims=True); k = lo(1 - m[..., 0], 14) + 1e-3; near = np.dstack([lo(q[..., c] * (1 - m[..., 0]) * (lum[..., 0] > 190) + 245 * 0, 14) for c in range(3)]) / (lo((1 - m[..., 0]) * (lum[..., 0] > 190), 14) + 1e-3)[..., None]; near = np.clip(near, CREAM * .93, CREAM * 1.02); hair = np.clip(lum / lo(lum[..., 0], 4)[..., None], 0, 1.02); f[y0:y1, x0:x1] = q * (1 - m) + near * hair * m
    Image.fromarray(f.clip(0, 255).round().astype(np.uint8)).save(f"{R}/run-{i}-coat.png")
