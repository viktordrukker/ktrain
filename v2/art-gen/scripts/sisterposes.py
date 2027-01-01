"""The sister lets go of the pie, stands up, sits down; her empty stool; she turns round. Painted pictures -> frames on the canvas of sister/put-1, sit and stand.
python sisterposes.py <dir with raw sis-*.png> <../jobs/sister> <forest dir> [put-3 put-4 ...]"""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
from sisterfree import pm, un, over, write
K = 880 / 1088
def load(f, dx, size, k=K, dy=0, hole=40):
    """cut from the wall and put on the old canvas: dx, dy in points of the canvas"""
    p = pm(matte(np.array(Image.open(f).convert("RGB")), hole=hole)); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); p *= cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3)))[..., None]
    return cv2.warpAffine(cv2.GaussianBlur(p, (0, 0), .3), np.float32([[k, 0, dx], [0, k, dy]]), size, flags=cv2.INTER_AREA).clip(0, 255)
def old(O, n): return pm(np.array(Image.open(f"{O}/old-{n}.webp").convert("RGBA")))
def put3(R, O): return load(f"{R}/sis-put3-1.png", -20 * K, (640, 880))
def put4(R, O):
    """the painter set her feet together; she keeps standing where she stood, on the legs of put-1"""
    a = load(f"{R}/sis-put4-1.png", -51, (640, 880), K * .99, -14); q = old(O, "put-1"); yy = np.mgrid[:880, :640][0]; legs = q.copy(); legs[:624] = q[624:625]; legs[:596] = 0
    edge = np.array([np.max(np.where((a[:632, x, 3] > 128) & (a[:632, x, 0] > a[:632, x, 2] + 9))[0], initial=0) for x in range(640)]); edge = np.array([np.median(edge[max(0, x - 6):x + 7]) for x in range(640)]) + 3
    a *= np.clip(edge[None] + 1 - yy, 0, 1)[..., None]; return over(legs, a)
def down2(R, O): return load(f"{R}/sis-down2-1.png", -3 * K, (680, 880))
def stool(R, O): return load(f"{R}/sis-stool-1.png", -3 * K, (680, 880))
MAKE = {"put-3": put3, "put-4": put4, "down-2": down2, "stool": stool}
if __name__ == "__main__":
    R, O, F = sys.argv[1:4]
    for n in sys.argv[4:] or MAKE: q = MAKE[n](R, O); write(un(q), f"{F}/sister/{n}.webp", q.shape[1]); print(n, os.path.getsize(f"{F}/sister/{n}.webp") // 1024, "KB")
