"""The butterfly: painted wings are cut off once and turned on their hinge, so all frames are the same butterfly.
python beastfly.py <work dir> <out dir> : writes RGBA PNG fly-1..3 and blank-1..3 (white wings with fine veins, for colouring in)"""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
FORE = [(55, 100), (120, 92), (235, 138), (332, 225), (375, 308), (397, 356), (388, 371), (330, 347), (250, 324), (195, 330), (130, 335), (100, 290), (90, 240)]
HIND = [(390, 364), (330, 342), (250, 319), (195, 326), (135, 350), (135, 430), (160, 470), (115, 500), (115, 530), (150, 530), (200, 482), (230, 510), (275, 505), (312, 466), (345, 434), (372, 392)]
FAR = [(338, 244), (400, 160), (450, 120), (485, 140), (476, 230), (458, 285), (434, 312), (404, 336), (394, 350), (374, 304), (352, 256)]
HN, HF = (386, 368), (402, 346)   # hinges
Z = 2; SIZE = (768, 704); OFF = (100, 70)
def piece(p, poly): m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); q = p.copy(); q[..., 3] = np.minimum(q[..., 3], m); return q
def lay(c, p, M):
    """p through the 2x3 matrix (picture points) onto the big canvas c (premultiplied floats)"""
    M = np.array(M, float); M[:, 2] += OFF; M *= Z; q = p.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.warpAffine(q, M, (SIZE[0] * Z, SIZE[1] * Z), flags=cv2.INTER_CUBIC).clip(0, 255); return q + c * (1 - q[..., 3:] / 255)
def turn(h, sy, kx=0., sx=1.):
    """foreshortening: height from the hinge times sy, and a lean kx"""
    return [[sx, kx, h[0] - sx * h[0] - kx * h[1]], [0, sy, h[1] - sy * h[1]]]
# near fore wing, near hind wing, far wing: (height, lean, width); lift of the body
BEAT = {1: ((1, 0, 1), (1, 0, 1), (1, 0, 1), 0), 2: ((.36, .10, 1.04), (.62, .10, 1.04), (.32, -.10, 1.06), -8), 3: ((-.55, -.25, .96), (.72, .30, .96), (-.34, -.2, .9), -20)}
def blank(p):
    """white paper wings: the veins and the outline stay as fine brown lines"""
    f = p[..., :3].astype(np.float32); g = f.min(2) * .25 + f.mean(2) * .75; a = p[..., 3:] / 255.
    f2 = f * a + 235 * (1 - a); g = (f2.max(2)); s = cv2.GaussianBlur(g, (0, 0), 5); line = np.clip((s - cv2.GaussianBlur(g, (0, 0), .7) - 9) / 40, 0, 1)
    edge = cv2.erode((p[..., 3] > 128).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) == 0; line = np.where(edge & (p[..., 3] > 60), np.maximum(line, np.clip((170 - g) / 70, 0, 1)), line)[..., None]
    o = np.array((254, 253, 249)) * (1 - line) + np.array((104, 78, 66)) * line; return np.dstack([o, p[..., 3]]).clip(0, 255).astype(np.uint8)
if __name__ == "__main__":
    K, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); I = lambda n, **k: matte(np.array(Image.open(f"{K}/raw/{n}.png").convert("RGB")), **k); b = I("butterfly-base-1"); body = I(os.environ.get("BODY", "butterfly-body-1"))
    for name, fn in (("fly", lambda p: p), ("blank", blank)):
        W = [fn(piece(b, q)) for q in (FORE, HIND, FAR)]
        for k, (f, h, r, dy) in BEAT.items():
            c = np.zeros((SIZE[1] * Z, SIZE[0] * Z, 4), np.float32); mv = lambda M: np.array(M) + [[0, 0, 0], [0, 0, dy]]
            c = lay(c, W[2], mv(turn(HF, r[0], r[1], r[2]))); c = lay(c, body, mv([[1, 0, 0], [0, 1, 0]])); c = lay(c, W[1], mv(turn(HN, h[0], h[1], h[2]))); c = lay(c, W[0], mv(turn(HN, f[0], f[1], f[2])))
            c = cv2.resize(c, SIZE, interpolation=cv2.INTER_AREA); c[..., :3] /= np.maximum(c[..., 3:] / 255, .004); Image.fromarray(c.round().clip(0, 255).astype(np.uint8)).save(f"{O}/{name}-{k}.png")
