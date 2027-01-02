"""Takes away what the painter added to the kitten: python kittenclean.py <raw dir> <jobs/ref>     a tree, a second tail, a ball, a red spot: back to the plain wall, outlines mended"""
import sys
import cv2, numpy as np
from PIL import Image
R, REF = sys.argv[1:3]; INK = (74, 48, 38)
WIPE = {
 "scratch-2": [[(692, 0), (688, 100), (684, 200), (682, 262), (681, 280), (681, 304), (690, 304), (700, 308), (707, 317), (710, 330), (709, 345), (704, 355), (692, 363), (680, 370), (677, 378), (676, 388), (674, 420), (668, 560), (662, 640), (652, 700), (636, 767), (959, 767), (959, 0)],
   [(312, 503), (317, 512), (314, 522), (313, 536), (316, 550), (320, 560), (300, 600), (150, 640), (140, 510), (200, 530), (240, 538), (270, 526), (295, 508)]],
 "yarn-1": [[(752, 470), (751, 484), (747, 494), (736, 501), (735, 509), (728, 515), (718, 518), (713, 523), (700, 528), (700, 600), (830, 600), (830, 470)]],
 "yarn-2": [[(80, 560), (117, 582), (118, 625), (80, 630)]],
}
LINE = {"scratch-2": [[(679, 281), (682, 290), (681, 303)], [(677, 372), (678, 380), (676, 388)]]}
for k, P in WIPE.items():
    f = np.array(Image.open(f"{R}/kittenm-{k}-1.png").convert("RGB")).astype(np.float32); wall = np.median(f[:, :60].reshape(-1, 3), 0); z = np.zeros(f.shape[:2], np.uint8)
    for p in P: cv2.fillPoly(z, [np.int32(p)], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(z / 255., (0, 0), .7)[..., None]; f = (f * (1 - m) + wall * m).clip(0, 255).round().astype(np.uint8).copy()
    for p in LINE.get(k, []): cv2.polylines(f, [np.int32(p)], False, INK, 2, cv2.LINE_AA)
    Image.fromarray(f).save(f"{REF}/kitten-{k}-clean.png")
