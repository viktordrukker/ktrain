"""The butterfly: painted wings are cut off once and turned on their hinge, so all frames are the same butterfly.
python beastfly.py <work dir> <out dir> : writes RGBA PNG fly-1..3 and blank-1..3 (white wings with fine veins, for colouring in)"""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
from beastrig import curve
FORE = [(55, 100), (120, 92), (235, 136), (288, 198), (335, 248), (348, 262), (369, 293), (384, 320), (397, 353), (388, 371), (370, 370), (340, 353), (290, 335), (250, 325), (195, 330), (130, 335), (100, 290), (90, 240)]
HIND = [(376, 386), (366, 376), (340, 354), (290, 336), (250, 326), (200, 332), (135, 350), (135, 430), (160, 470), (115, 500), (115, 530), (150, 536), (190, 512), (230, 516), (278, 508), (312, 466), (345, 434), (370, 400)]
FAR = [(337, 249), (400, 160), (450, 120), (485, 140), (476, 230), (458, 285), (434, 312), (404, 336), (396, 350), (384, 320), (369, 293), (348, 262)]
HN, HF = (386, 368), (402, 346)   # hinges
Z = 2; SIZE = (640, 500); OFF = (16, -66)
def piece(p, poly): m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); q = p.copy(); q[..., 3] = np.minimum(q[..., 3], m); return q
def rim(p, way):
    """a side that was hidden by another wing gets its ink line"""
    c = p.copy(); cv2.polylines(c, [np.int32(np.array(way) * 8)], False, (78, 58, 54, 255), 2, cv2.LINE_AA, 3); return c
def lay(c, p, M):
    """p through the 2x3 matrix (picture points) onto the big canvas c (premultiplied floats)"""
    M = np.array(M, float); M[:, 2] += OFF; M *= Z; q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M, (SIZE[0] * Z, SIZE[1] * Z), flags=cv2.INTER_CUBIC).clip(0, 255); return q + c * (1 - q[..., 3:] / 255)
def turn(h, sy, kx=0., sx=1.):
    """foreshortening: height from the hinge times sy, and a lean kx"""
    return [[sx, kx, h[0] - sx * h[0] - kx * h[1]], [0, sy, h[1] - sy * h[1]]]
# near fore wing, near hind wing, far wing: (height, lean, width); lift of the body
BEAT = {1: ((1, 0, 1), (1, 0, 1), (1, 0, 1), 0), 2: ((.36, .10, 1.04), (.62, .10, 1.04), (.32, -.10, 1.06), -8), 3: ((-.55, -.25, .96), (.72, .30, .96), None, -20)}
if __name__ == "__main__":
    K, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); I = lambda n, **k: matte(np.array(Image.open(f"{K}/raw/{n}.png").convert("RGB")), **k); b = I("butterfly-base-1"); body = I(os.environ.get("BODY", "butterfly-calm")); f = body[..., :3].astype(np.float32); k = np.clip((f[..., 0] - f[..., 1] - 42) / 30, 0, .6)[..., None]; body[..., :3] = f * (1 - k) + np.array((186, 142, 122)) * k   # a paler cheek
    for name in ("fly", "blank"):
        W = [piece(b if name == "fly" else I("butterfly-white-1"), q) for q in (FORE, HIND, FAR)]; W[2] = rim(W[2], [(338, 250), (349, 263), (370, 294), (385, 321), (395, 346)]); W[2] = rim(W[2], curve([(337, 248), (354, 220), (377, 192), (396, 170), (422, 145), (448, 131)])[:, :2]) if name == "blank" else W[2]; W[1] = rim(W[1], [(368, 378), (341, 355), (290, 337), (250, 327), (200, 333)])
        for k, (f, h, r, dy) in BEAT.items():
            c = np.zeros((SIZE[1] * Z, SIZE[0] * Z, 4), np.float32); mv = lambda M: np.array(M) + [[0, 0, 0], [0, 0, dy]]
            c = c if r is None else lay(c, W[2], mv(turn(HF, r[0], r[1], r[2]))); c = lay(c, body, mv([[1, 0, 0], [0, 1, 0]])); c = lay(c, W[1], mv(turn(HN, h[0], h[1], h[2]))); c = lay(c, W[0], mv(turn(HN, f[0], f[1], f[2])))
            c = cv2.resize(c, SIZE, interpolation=cv2.INTER_AREA); c[..., :3] /= np.maximum(c[..., 3:] / 255, .004); Image.fromarray(c.round().clip(0, 255).astype(np.uint8)).save(f"{O}/{name}-{k}.png")
