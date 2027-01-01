"""Aya flies holding a stick: python ayabarfinal.py <raw dir> <jobs dir> <base/hop.png> <out dir> name=rawname ...
Sheet 900 x 1100, scale of the hop. The known head goes under her near arm, her hands and the stick. points.json: hands on the stick, grip (the middle between them), foot, body."""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
RAW, J, BASE, OUT = sys.argv[1:5]; names = sys.argv[5:]; sys.argv = sys.argv[:5]; sys.argv[2] = J
import ayarunfinal as N
import ayarun as R, ayaclimb as C, ayafinal as F
W, H, X0, Y0 = 900, 1100, 25, 60; os.makedirs(OUT, exist_ok=True); D = {}; Z = R.Z
for a in names:
    k, r = a.split("="); P = R.BAR[k]; hip = np.array([425., R.FLOOR - P[5]]); t = np.deg2rad(P[4]); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262; f = F.load(r); h = N.head_of(f"{J}/ref", P, neck)
    im = Image.new("RGB", (832 * Z, 1024 * Z)); d = ImageDraw.Draw(im); R.long(d, neck + (-34, 38), *P[2], (255, 255, 255)); g0, g1 = R.grip(P); u = (g1 - g0) / np.hypot(*(g1 - g0)); R.limb(d, g0 - u * 74, g1 + u * 74, 22, 22, (255, 255, 255)); [d.ellipse([(p[0] - 30) * Z, (p[1] - 24) * Z, (p[0] + 30) * Z, (p[1] + 26) * Z], fill=(255, 255, 255)) for p in (g0, g1)]
    m = np.array(im.resize((832, 1024), Image.LANCZOS)).max(2); m = cv2.GaussianBlur(cv2.dilate((m > 20).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1); h[..., 3] = (h[..., 3] * (1 - m)).astype(np.uint8)
    q = C.cut(f.round().astype(np.uint8), 0, 1060).astype(np.float32); wall = np.median(f[:30].reshape(-1, 3), 0); air = np.abs(cv2.GaussianBlur(f, (0, 0), .8) - wall).max(2) < 15; air[int(g1[1]) + 70:880] = False; air = cv2.dilate(cv2.morphologyEx(air.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)) > 0; q[..., 3][air] = 0; A = h[..., 3:].astype(np.float32) / 255; b = q[..., 3:] / 255; o = A + b * (1 - A); c = (h[..., :3] * A + q[..., :3] * b * (1 - A)) / np.maximum(o, .01); s = Image.new("RGBA", (W, H)); s.paste(Image.fromarray(np.dstack([c, o * 255]).clip(0, 255).round().astype(np.uint8)), (X0, Y0)); q = np.array(s)
    n, l, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 30).astype(np.uint8)); q[cv2.dilate((l == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0] = 0; 
    if q[Y0 + 1022, :, 3].max() > 100:      # the toe met the edge of the picture: round it off with its own ink
        y = Y0 + 1023; xs = np.where(q[y - 2, :, 3] > 100)[0]; x0, x1 = xs.min(), xs.max(); yy, xx = np.mgrid[0:H, 0:W]; e = y - 3 * np.abs((xx - (x0 + x1) / 2) / ((x1 - x0) / 2 + 1)) ** 3; z = (xx >= x0) & (xx <= x1) & (yy > y - 14); q[z & (yy > e)] = 0; ink = z & (yy > e - 3) & (yy <= e) & (q[..., 3] > 60); q[ink, :3] = (46, 30, 26)
    q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=92, method=6, exact=True); pt = lambda p: [round(float(p[0]) + X0), round(float(p[1]) + Y0)]; ys, xs = np.where(q[..., 3] > 60); D[k] = dict(size=[W, H], hands=[pt(g0), pt(g1)], grip=pt((g0 + g1) / 2), foot=F.lows(q[..., 3]), body=[int(xs.mean()), int(ys.mean())]); print(k, D[k])
json.dump(D, open(f"{OUT}/points.json", "w"), indent=1)
