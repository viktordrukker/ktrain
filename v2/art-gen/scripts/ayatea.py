"""Aya at the table: python ayatea.py <raw dir> <jobs/ref> <base/hop.png> <out dir>
sit-1 holds the cup, sit-2 drinks; the stool is taken from under her and saved by itself on the same sheet, 900 x 1100, scale of the hop, ground at 1040.
points.json: foot = where she sits, paw = the palm under the cup, soles = where the boots stand."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
OUT = sys.argv[4]
import ayaclimb as C, ayafinal as F
W, H, GROUND = 900, 1100, 1040; os.makedirs(OUT, exist_ok=True); D = {}; X0 = 60; floor = None
for k, r, paw in (("sit-1", "ayab-sit-tea-2", (508, 404)), ("sit-2", "ayas-drink-1", (495, 318))):
    f = F.load(r); g = f.round().astype(np.uint8); q = C.cut(g, 0, 1060).clip(0, 255).round().astype(np.uint8); yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]; m = cv2.medianBlur(g, 7).astype(np.int16); R, G, B = (m[..., i] for i in range(3)); low = yy > 628
    shade = low & (m.max(2) - m.min(2) < 26) & (m.mean(2) > 105); q[..., 3][shade & (yy > 880)] = 0      # the pencil shadow on the floor
    wood = low & (xx < 436) & (R - B > 52) & (G - B > 26) & (R - G < 62) & (q[..., 3] > 60); her = (q[..., 3] > 60) & (~low | (xx >= 436) | (G >= R - 4) | (R - G > 52) & (xx > 418) & (yy > 840)); k3 = np.ones((5, 5), np.uint8); wood, her = (cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, k3) for a in (wood & ~her, her))
    n, l, st, _ = cv2.connectedComponentsWithStats(her); her = (l == 1 + np.argmax(st[1:, 4])).astype(np.uint8); d = lambda a: cv2.distanceTransform(1 - a, cv2.DIST_L2, 5); mine = (d(her) <= d(wood) + 1.5); edge = cv2.GaussianBlur(mine.astype(np.float32), (0, 0), .7)
    a = q.copy(); a[..., 3] = (q[..., 3] * edge).astype(np.uint8); s = q.copy(); s[..., 3] = (q[..., 3] * (1 - edge)).astype(np.uint8)
    def put(a, name, biggest=True):
        a = a.copy(); n, l, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8)); keep = l == 1 + np.argmax(st[1:, 4]); a[~(cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = 0; global floor
        if floor is None: floor = int(np.where((a[..., 3] > 100).sum(1) > 5)[0].max())
        im = Image.new("RGBA", (W, H)); im.paste(Image.fromarray(a), (X0, GROUND - floor)); t = np.array(im); t[t[..., 3] == 0] = 0; Image.fromarray(t).save(f"{OUT}/{name}.webp", quality=92, method=6, exact=True); return t
    t = put(a, k); ys, xs = np.where(t[..., 3] > 60); D[k] = dict(size=[W, H], ground=GROUND, foot=[372 + X0, 668 + GROUND - floor], paw=[paw[0] + X0, paw[1] + GROUND - floor], soles=F.lows(t[..., 3]), body=[int(xs.mean()), int(ys.mean())])
    if k == "sit-1":
        # the round seat becomes whole again: the left part is mirrored, the narrow middle repeats the grain
        t = put(s, "stool"); c, a0, yy = 373, 332, 806; src = t[:yy].copy(); full = src.copy(); x = np.arange(c, c + 130); full[:, x] = src[:, 2 * c - x]; n = 2 * (c - a0); full[:, a0:a0 + n] = src[:, [a0 - 1 - min(i, n - 1 - i) % 12 for i in range(n)]]
        m = (src[..., 3] > 235).astype(np.uint8); m = cv2.erode(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((5, 5), np.uint8)); m[:, :a0] = 1; m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]; t[:yy] = (src * m + full * (1 - m)).round().astype(np.uint8)
        o = cv2.morphologyEx((t[..., 3] > 60).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); t[cv2.dilate(o, np.ones((3, 3), np.uint8)) == 0] = 0
        Y, X = np.mgrid[0:H, 0:W]; t[(Y > 955) & (Y < 1008) & (X > 482 + (Y - 968) * .25)] = 0; t[:722, 325:430] = 0; rim = np.zeros((H * 4, W * 4), np.uint8); cv2.polylines(rim, [np.int32([(x * 4, (722.5 + ((x - 373) / 48.) ** 2 * 1.6) * 4) for x in range(325, 423)])], False, 255, 8, cv2.LINE_AA); g = (cv2.resize(rim, (W, H), interpolation=cv2.INTER_AREA) / 255.)[..., None]; t[..., :3] = (t[..., :3] * (1 - g) + np.array((58, 40, 26)) * g).round(); t[..., 3] = np.maximum(t[..., 3], g[..., 0] * 255)      # the far rim as one line
        t[t[..., 3] == 0] = 0; Image.fromarray(t).save(f"{OUT}/stool.webp", quality=92, method=6, exact=True); D["stool"] = dict(size=[W, H], ground=GROUND, seat=D[k]["foot"])
json.dump(D, open(f"{OUT}/points.json", "w"), indent=1); print(D)
