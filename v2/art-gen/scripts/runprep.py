"""Painted mannequins -> <raw>/ns/<frame>.png: the colours of the hop, extra things painted over.   python runprep.py <raw> <frame> ..."""
import sys
import cv2, numpy as np
from PIL import Image
raw = sys.argv[1]
EDGE = {"down-08": [(391, 680), (396, 702), (399, 725), (400, 748), (397, 778), (393, 806), (388, 832)]}   # the outline that was hidden by it
GONE = {"down-08": [(391, 681), (396, 702), (399, 725), (400, 748), (397, 778), (393, 806), (388, 833), (345, 830), (305, 905), (225, 905), (225, 750), (290, 725), (360, 690), (376, 676)],
        "down-04": [(376, 695), (379, 712), (379, 740), (377, 790), (373, 822), (368, 842), (320, 905), (228, 905), (222, 745), (300, 720), (370, 695)],   # a third leg
        "up-06": [(510, 498), (545, 498), (553, 522), (564, 550), (562, 582), (548, 588), (528, 583), (519, 566), (516, 560), (515, 540), (513, 518)]}   # a third hand
MEND = {"up-02": [(481, 328), (503, 328), (500, 346), (480, 392), (430, 476), (418, 482), (415, 466), (424, 444), (464, 374), (478, 348)]}   # a second strap
def tones(f):
    q = cv2.medianBlur(f, 7).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]; h = f.shape[0]; yy = np.mgrid[0:h, 0:f.shape[1]][0]; o = {}
    m = {"wall": None, "jacket": (r - b > 70) & (g - b > 30) & (yy > 300) & (yy < 640), "green": (g - r > 6) & (g >= b) & (yy > 540) & (r < 130), "boot": (r - g > 28) & (r - b > 40) & (g - b < 40) & (yy > 760) & (r > 70)}
    for k, z in m.items(): o[k] = np.median(f[:40].reshape(-1, 3), 0) if z is None else np.median(f[z], 0)
    return o
want = tones(np.array(Image.open(f"{raw}/base/hop.png").convert("RGB")))
for k in sys.argv[2:]:
    f = np.array(Image.open(f"{raw}/runp/{k}.png").convert("RGB")); wall = np.median(f[:40].reshape(-1, 3), 0)
    if k in GONE:
        m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(GONE[k])], 1); f[m > 0] = wall.astype(np.uint8)
        if k in EDGE: q = np.array(EDGE[k]) * 16; cv2.polylines(f, [q.reshape(-1, 1, 2)], False, (30, 32, 32), 2, cv2.LINE_AA, 4)
    if k in MEND:
        m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(MEND[k])], 1); m = cv2.dilate(m, np.ones((3, 3), np.uint8)); q = f.astype(np.float32); ok = ((q[..., 0] - q[..., 2] > 72) & (q[..., 0] > 165) & (m == 0)).astype(np.float32)[..., None]; g = cv2.GaussianBlur(q * ok, (0, 0), 9) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 9), 1e-3)[..., None]; rng = np.random.default_rng(2); g += cv2.GaussianBlur(rng.standard_normal(m.shape).astype(np.float32), (0, 0), .8)[..., None] * 12 * m[..., None]; w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; f = np.clip(f * (1 - w) + g * w, 0, 255).astype(np.uint8)
    # pencil shadow on the ground: whatever has no colour and does not touch the boots
    q = cv2.medianBlur(f, 5).astype(np.int16); col = ((q[..., 0] - q[..., 2] > 20) | (q[..., 1] - q[..., 0] > 6)).astype(np.uint8); low = 908; col = cv2.morphologyEx(cv2.morphologyEx(col, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)); col = cv2.dilate(col, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))); col[:low] = 1; n, l = cv2.connectedComponents((col == 0).astype(np.uint8)); rim = np.unique(np.r_[l[-1], l[low:, 0], l[low:, -1]]); col[(l > 0) & ~np.isin(l, rim)] = 1; f = np.where(col[..., None] > 0, f, wall).astype(np.uint8)
    t = tones(f); lut = np.zeros((256, 3), np.float32); keys = ("green", "boot", "jacket", "wall"); g = f.astype(np.float32); o = np.zeros_like(g)
    for c in range(3):
        p = np.polyfit([0] + [t[n][c] for n in keys] + [255], [0] + [want[n][c] for n in keys] + [255], 2, w=[2, 1, 1, 1, 1.5, 2]); o[..., c] = np.polyval(p, g[..., c])
    # what is left of the difference goes into each cloth by itself
    q = cv2.medianBlur(f, 7).astype(np.float32); add = np.zeros_like(g); s = np.zeros(f.shape[:2], np.float32)
    for n in keys[:3]: d = np.linalg.norm(q / (q.sum(2, keepdims=True) + 1) - t[n] / (t[n].sum() + 1), axis=2); w = np.exp(-(d / .035) ** 2) * (q.max(2) - q.min(2) > 14); now = np.array([np.polyval(np.polyfit([0] + [t[m][c] for m in keys] + [255], [0] + [want[m][c] for m in keys] + [255], 2, w=[2, 1, 1, 1, 1.5, 2]), t[n][c]) for c in range(3)]); add += w[..., None] * (want[n] - now); s += w
    add = cv2.GaussianBlur(add / np.maximum(s, 1)[..., None], (0, 0), 1.5); Image.fromarray(np.clip(o + add * np.clip(g / 90, 0, 1), 0, 255).astype(np.uint8)).save(f"{raw}/ns/{k}.png"); print(k, {n: (t[n].astype(int).tolist(), want[n].astype(int).tolist()) for n in keys})
