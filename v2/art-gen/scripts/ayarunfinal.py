"""python ayarunfinal.py <raw dir> <jobs dir> <base/hop.png> <out dir> name=rawname ...      the new run on the sheet of the hop, 900 x 1100, ground at 1040
The head of every frame is the known one, as in the hop; body, arms and legs are painted. points.json: foot, soles, body, knot, hip, air (the soles are this much over the ground)."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2] + "/ref", *sys.argv[3:]]
import ayaclimb as C, ayafinal as F, ayarun as R
from hopjoin import lift
W, H, GROUND = 900, 1100, 1040; X0, Y0 = 25, GROUND - R.FLOOR
def frame(k): P = R.RUN[(int(k[4:]) - 1) % 4] if k.startswith("run") else R.MORE[k]; hip = np.array([425., R.FLOOR - (P[5] or R.low(P[0]))]); t = np.deg2rad(P[4]); return P, hip, hip + np.array([np.sin(t), -np.cos(t)]) * 262
def head_of(J, P, neck): h = Image.fromarray(lift(np.array(Image.open(f"{J}/aya-head.png").convert("RGBA")), P[6], P[7])).rotate(-P[4] * .35, Image.BICUBIC, center=(418, 304)); w = Image.new("RGBA", (832, 1024)); w.paste(h, (int(neck[0] - 418), int(neck[1] - 304))); return np.array(w)
if __name__ == "__main__":
    RAW, J, BASE, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True); f0 = f"{OUT}/points.json"; D = json.load(open(f0)) if os.path.exists(f0) else {}
    for a in sys.argv[5:]:
        k, r = a.split("="); P, hip, neck = frame(k); f = F.load(r); h = head_of(J, P, neck); yy, xx = np.mgrid[0:1024, 0:832]; q = cv2.medianBlur(f.round().astype(np.uint8), 5).astype(np.int16); och = cv2.morphologyEx(((q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 34)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); och = cv2.dilate(och, np.ones((7, 7), np.uint8)) > 0
        zone = (yy < neck[1] + 34) & (xx > neck[0] - 190) & (xx < neck[0] + 96) & ~och; w = np.median(f[:30].reshape(-1, 3), 0); f[zone] = w; q = C.cut(f.round().astype(np.uint8), 0, int(neck[1] + 560)); q[..., 3] = np.where(zone, 0, q[..., 3])
        A = h[..., 3:].astype(np.float32) / 255; b = q[..., 3:] / 255; o = A + b * (1 - A); c = (h[..., :3] * A + q[..., :3] * b * (1 - A)) / np.maximum(o, .01); im = Image.new("RGBA", (W, H)); im.paste(Image.fromarray(np.dstack([c, o * 255]).clip(0, 255).round().astype(np.uint8)), (X0, Y0)); q = np.array(im)
        lowest = int(np.where((q[..., 3] > 100).any(1))[0].max()); air = 0
        if k in ("run-4", "run-8"): air = GROUND - lowest
        else: q = np.roll(q, GROUND - lowest, 0)
        dy = 0 if air else GROUND - lowest; q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6, exact=True); m = q[..., 3] > 60; ys, xs = np.where(m); pt = lambda p: [round(float(p[0]) + X0), round(float(p[1]) + Y0 + dy)]
        D[k] = dict(size=[W, H], ground=GROUND, foot=F.lows(q[..., 3]), hip=pt(hip), knot=pt(neck + (23, 26)), body=[int(xs.mean()), int(ys.mean())], air=air); print(k, "moved", dy, "air", air, "TOUCHES EDGE" if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() else "")
    json.dump(D, open(f0, "w"), indent=1)
