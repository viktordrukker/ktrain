"""python ayarunfinal.py <raw dir> <jobs dir> <base/hop.png> <out dir> name=rawname ...      the new run on the sheet of the hop, 900 x 1100, ground at 1040
The head of every frame is the known one, as in the hop; body, arms and legs are painted. points.json: foot, soles, body, knot, hip, air (the soles are this much over the ground)."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2] + "/ref", *sys.argv[3:]]
import ayaclimb as C, ayafinal as F, ayarun as R, ayaposes as PO
from hopjoin import lift
from shade import peel
W, H, GROUND = 900, 1100, 1040; X0, Y0 = 25, GROUND - R.FLOOR
MOVED = {"swing-2": 78, "swing-3": 53}      # the ropes and the board the painter added; the places are read from the finished sheet
WIPE = {"swing-2": [[(500, 0), (605, 0), (594, 478), (586, 492), (578, 497), (566, 493)], [(260, 550), (300, 550), (315, 640), (326, 700), (328, 717), (318, 720), (311, 728), (302, 748), (290, 740)]], "swing-3": [[(700, 90), (800, 90), (668, 484), (657, 479), (648, 484), (640, 486), (628, 478)]]}
TOP = {"slide": 330, "knock-2": 760, "ride-sit": 330}      # how far over the lowest point the grey shadow may begin
def frame(k): P = R.beam(int(k[5:]) - 1) if k.startswith("beam") else PO.POSES[k] if k in PO.POSES else R.RUN[(int(k[4:]) - 1) % 4] if k.startswith("run") else R.MORE[k]; hip = np.array([425., R.FLOOR - (P[5] or R.low(P[0]))]); t = np.deg2rad(P[4]); return P, hip, hip + np.array([np.sin(t), -np.cos(t)]) * 262
def head_of(J, P, neck): h = Image.fromarray(lift(np.array(Image.open(f"{J}/aya-head.png").convert("RGBA")), P[6], P[7])).rotate(-P[4] * .35, Image.BICUBIC, center=(418, 304)); w = Image.new("RGBA", (832, 1024)); w.paste(h, (int(neck[0] - 418), int(neck[1] - 304))); return np.array(w)
if __name__ == "__main__":
    RAW, J, BASE, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True); f0 = f"{OUT}/points.json"; D = json.load(open(f0)) if os.path.exists(f0) else {}
    for a in sys.argv[5:]:
        k, r = a.split("="); P, hip, neck = frame(k); f = F.load(r); h = head_of(J, P, neck); sole = (f.max(2) - f.min(2) < 26) & (f.mean(2) < 150) & (f.mean(2) > 45) & (np.arange(f.shape[0])[:, None] > R.FLOOR - 50) & (k in ("beam-1", "beam-2", "beam-5", "beam-6")); sole = cv2.GaussianBlur(sole.astype(np.float32), (0, 0), .7)[..., None]; f = f * (1 - sole) + np.minimum(f * (1.12, .84, .68), 255) * sole; yy, xx = np.mgrid[0:1024, 0:832]; q = cv2.medianBlur(f.round().astype(np.uint8), 5).astype(np.int16); och = cv2.morphologyEx(((q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 34)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); och = cv2.dilate(och, np.ones((7, 7), np.uint8)) > 0
        low = (k in ("run-6", "run-7", "stop", "knock-1", "knock-2", "ride-sit", "wind-2")) & (yy > hip[1] + 100) & (q[..., 0] - q[..., 2] > 48) & (q[..., 1] - q[..., 2] > 26) & (q[..., 0] - q[..., 1] < 56) & (q[..., 0] > 95); low &= (k != "ride-sit") | (yy > 816) & (yy < 850); low = cv2.morphologyEx(low.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0; g = cv2.GaussianBlur(cv2.dilate(low.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1)[..., None] * (f.max(2, keepdims=True) > 70); f = f * (1 - g) + F.GREEN * (f.mean(2, keepdims=True) / 128) * g; och &= ~low      # a yellow band at the ankle becomes green
        zone = (yy < neck[1] + 34) & (xx > neck[0] - (190 if not k.startswith("crouch") else np.clip(70 - (yy - neck[1]) * 1.2, 40, 190))) & (xx < neck[0] + 96) & ~och; w = np.median(f[:30].reshape(-1, 3), 0); 
        coat = cv2.morphologyEx(och.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8)) > 0; gap = zone & coat & (yy > neck[1] - 20) & (xx > neck[0] - 62) & (xx < neck[0] + 78); f = cv2.inpaint(f.round().astype(np.uint8), (cv2.dilate(gap.astype(np.uint8), np.ones((5, 5), np.uint8)) & (yy < neck[1] + 42)).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32); zone &= ~gap      # jacket under the edge of the scarf
        f[zone] = w; q = C.cut(f.round().astype(np.uint8), 0, int(neck[1] + 560)); q[..., 3] = np.where(zone, 0, q[..., 3])
        A = h[..., 3:].astype(np.float32) / 255; b = q[..., 3:] / 255; o = A + b * (1 - A); c = (h[..., :3] * A + q[..., :3] * b * (1 - A)) / np.maximum(o, .01); im = Image.new("RGBA", (W, H)); im.paste(Image.fromarray(np.dstack([c, o * 255]).clip(0, 255).round().astype(np.uint8)), (X0, Y0)); q = np.array(im)
        if k == "run-5": q[1030:, 556:, 3] = 0      # a stroke of shadow by the heel
        if k == "ride-sit":      # a bit of the grey wall shut in between the arm and the knee
            z = q[..., :3].astype(np.int16); hole = ((z.max(2) - z.min(2) < 24) & (z.min(2) > 125)).astype(np.uint8); hole[:, :480] = 0; hole[:, 720:] = 0; hole[:560] = 0; hole[735:] = 0; hole[:690, 634:] = 0; hole = cv2.dilate(cv2.morphologyEx(hole, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)); print("hole", int(hole.sum())); q[..., 3] = np.where(hole > 0, 0, q[..., 3])
        for p in WIPE.get(k, []): z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [np.int32(p) - (0, MOVED[k])], 255); q[..., 3] = (q[..., 3] * (1 - cv2.GaussianBlur(z / 255., (0, 0), .7))).astype(np.uint8)
        if k == "swing-2": z = np.zeros((H, W), np.uint8); cv2.ellipse(z, (451, 553 - MOVED[k]), (17, 15), 0, 0, 360, 255, -1); b = cv2.medianBlur(q[..., :3], 3).astype(np.int16); z[(b[..., 0] - b[..., 1] > 62) & (b[..., 1] < 105) & (q[..., 3] > 200)] = 0; z = cv2.GaussianBlur(z / 255., (0, 0), 1.5)[..., None]; q[..., :3] = q[..., :3] * (1 - z) + np.array((208, 155, 72)) * z; q[..., 3] = np.maximum(q[..., 3], (z[..., 0] * 255).astype(np.uint8))      # a grey smear under the scarf
        if k.startswith("knock") or k == "ride-sit":      # the painter drew thin lines of a door
            o = cv2.morphologyEx((q[..., 3] > 60).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))); n, l, st, _ = cv2.connectedComponentsWithStats(o); q[..., 3] = (q[..., 3] * cv2.GaussianBlur(cv2.dilate((l == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), .7)).astype(np.uint8)
        if k in ("beam-4", "beam-8") or k in PO.POSES: q = peel(q, int(np.where((q[..., 3] > 100).any(1))[0].max()) - (60 if k not in TOP else TOP[k]), k in TOP)
        if k in ("kneel", "pet-1", "pet-2"):      # the toe of the kneeling leg comes up to the floor of the front boot
            a = q[..., 3] > 100; c = 470; low1, low2 = (int(np.where(z.any(1))[0].max()) for z in (a[:, :c], a[:, c:])); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); z = q.astype(np.float32); z[..., :3] *= z[..., 3:] / 255; z = cv2.remap(z, XX, YY + (low1 - low2) * np.clip((420 - XX) / 190, 0, 1) * np.clip((YY - 800) / 90, 0, 1), cv2.INTER_LINEAR); z[..., :3] = np.where(z[..., 3:] > 1, z[..., :3] * 255 / np.maximum(z[..., 3:], 1), 0); q = z.clip(0, 255).round().astype(np.uint8); print(k, "toe up", low1 - low2)
        lowest = int(np.where((q[..., 3] > 100).any(1))[0].max()); air = 0
        if k in ("run-4", "run-8"): air = GROUND - lowest
        else: q = np.roll(q, GROUND - lowest, 0)
        dy = 0 if air else GROUND - lowest; q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6, exact=True); m = q[..., 3] > 60; ys, xs = np.where(m); pt = lambda p: [round(float(p[0]) + X0), round(float(p[1]) + Y0 + dy)]
        D[k] = dict(size=[W, H], ground=GROUND, foot=F.lows(q[..., 3]), hip=pt(hip), knot=pt(neck + (23, 26)), body=[int(xs.mean()), int(ys.mean())], air=air)
        if k in PO.POSES: arm = lambda sh, a: pt(R.rot(R.rot(neck + sh, 118, a[0]), 134, a[1])); D[k]["hands"] = [arm((-34, 38), P[2]), arm((42, 36), P[3])]      # near, far
        print(k, "moved", dy, "air", air, "TOUCHES EDGE" if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() else "")
    json.dump(D, open(f0, "w"), indent=1)
