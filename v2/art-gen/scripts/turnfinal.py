"""Aya turns round: python turnfinal.py <raw dir> <jobs dir> <base/hop.png> <aya-hop/01.webp> <out dir>
stands right > turn-1 the head turns first > turn-2 body to us, head already to the left, one foot steps > turn-3 the same step over the other foot, the bag is behind her back > turn-4 body to the left, hair still flies > turn-5 stands left (the mirrored standing girl).  skid: she brakes, her head already looks round."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
RAW, J, BASE, HOP, OUT = sys.argv[1:6]; sys.argv = ["x", RAW, J, BASE, OUT]
import ayarunfinal as N, ayafinal as F, ayaclimb as C, ayarun as R
from hopjoin import lift, head_patch
W, H, GROUND = 900, 1100, 1040; HEAD = np.array(Image.open(f"{J}/ref/aya-head.png").convert("RGBA"))      # its neck is at 418,304 of a 832 wide sheet
def sheet(f, zone=None, low=900): q = C.cut(f.round().astype(np.uint8), 0, low); return q if zone is None else np.dstack([q[..., :3], np.where(zone, 0, q[..., 3])])
def over(q, h): A = h[..., 3:].astype(np.float32) / 255; b = q[..., 3:] / 255; o = A + b * (1 - A); return np.dstack([(h[..., :3] * A + q[..., :3] * b * (1 - A)) / np.maximum(o, .01), o * 255])
def put(h, neck, flip=False, src=(418, 304)): h = Image.fromarray(h.astype(np.uint8)); x = src[0]; h, x = (h.transpose(0), h.width - 1 - x) if flip else (h, x); w = Image.new("RGBA", (832, 1024)); w.paste(h, (int(neck[0] - x), int(neck[1] - src[1]))); return np.array(w)
def final(q, k, D, drop=True):
    im = Image.new("RGBA", (W, H)); im.paste(Image.fromarray(q.clip(0, 255).round().astype(np.uint8)), (34, 75)); q = np.array(im); low = int(np.where((q[..., 3] > 100).any(1))[0].max()); q = np.roll(q, GROUND - low, 0); q[q[..., 3] == 0] = 0; Image.fromarray(q).save(f"{OUT}/{k}.webp", quality=90, method=6, exact=True); ys, xs = np.where(q[..., 3] > 60); D[k] = dict(size=[W, H], ground=GROUND, foot=F.lows(q[..., 3]), body=[int(xs.mean()), int(ys.mean())])
def scarf(q): m = cv2.medianBlur(q[..., :3].clip(0, 255).astype(np.uint8), 5).astype(np.int16); return (m[..., 0] - m[..., 1] > 55) & (m[..., 1] - m[..., 2] < 24) & (q[..., 3] > 60)
def front():
    """the head that looks at us, with its scarf"""
    f = F.colours(np.array(Image.open(f"{RAW}/ayat-front.png").convert("RGB"))); q = C.cut(f.round().astype(np.uint8)); m = np.zeros(f.shape[:2], np.uint8); p = [(80, 20), (530, 20), (530, 440), (452, 445), (474, 488), (483, 520), (466, 568), (415, 598), (345, 612), (270, 597), (210, 562), (160, 536), (128, 545), (104, 540), (100, 500), (125, 470), (80, 430)]
    cv2.fillPoly(m, [np.int32([(280 + x / 2.107, 40 + y / 2.107) for x, y in p])], 255, cv2.LINE_AA); c = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(c, [np.int32([(280 + x / 2.107, 40 + y / 2.107) for x, y in ((238, 424), (385, 424), (378, 478), (350, 500), (305, 502), (262, 484))])], 255); q[c > 0] = np.dstack([f, np.full(f.shape[:2], 255.)])[c > 0]; q[..., 3] *= m / 255.; return q      # the white collar is not a hole
def swap(f, head, neck=(418, 304), ring=False):
    """another head on the same body; the jacket goes on under the edge of the scarf"""
    yy, xx = np.mgrid[0:1024, 0:832]; q = cv2.medianBlur(f.round().astype(np.uint8), 5).astype(np.int16); och = cv2.morphologyEx(((q[..., 0] - q[..., 2] > 60) & (q[..., 1] - q[..., 2] > 34)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); och = cv2.dilate(och, np.ones((7, 7), np.uint8)) > 0
    red = cv2.dilate(((q[..., 0] - q[..., 1] > 42) & (q[..., 1] - q[..., 2] < 30) & (q[..., 0] > 90)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    zone = (yy < neck[1] + 32) & (xx > neck[0] - 190) & (xx < neck[0] + 120) & ~och; coat = cv2.morphologyEx(och.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8)) > 0; gap = zone & coat & ~(ring & red) & (yy > neck[1] - 24) & (xx > neck[0] - 84) & (xx < neck[0] + 84); f = cv2.inpaint(f.round().astype(np.uint8), (cv2.dilate(gap.astype(np.uint8), np.ones((5, 5), np.uint8)) & (yy < neck[1] + 40)).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32); zone &= ~gap; zone &= ~(ring & red & (yy > neck[1] - 22)); f[zone] = np.median(f[:30].reshape(-1, 3), 0)
    o = over(sheet(f, zone), head); a = (o[..., 3] > 128).astype(np.uint8); y = int(neck[1]); c = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) * (1 - a); c[:y - 34] = 0; c[y + 44:] = 0; x = int(neck[0]); c[:, :x - 74] = 0; c[:, x + 74:] = 0; g = cv2.GaussianBlur(cv2.dilate(c, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)[..., None] * (1 - head[..., 3:].astype(np.float32) / 255)
    o[..., :3] = o[..., :3] * (1 - g) + np.array((122, 82, 40)) * g; o[..., 3] = np.maximum(o[..., 3], g[..., 0] * 255); return o      # small gaps between scarf and shoulder
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); D = {}; load = lambda p: F.colours(np.array(Image.open(p).convert("RGB"))); side, body, bare = load(f"{J}/ref/aya.png"), load(f"{RAW}/ayat-turn-3-1.png"), load(f"{RAW}/ayat-front.png"); hf = front(); n = (418, 304)
    final(swap(side, hf), "turn-1", D); final(swap(body, put(HEAD, n, True), ring=True), "turn-2", D); final(swap(bare, put(HEAD, n), ring=True)[:, ::-1], "turn-3", D); final(swap(side, put(lift(HEAD, .15, .6), n))[:, ::-1], "turn-4", D)
    b = np.array(Image.open(HOP).convert("RGBA"))[:, ::-1]; Image.fromarray(b).save(f"{OUT}/turn-5.webp", quality=92, method=6, exact=True); ys, xs = np.where(b[..., 3] > 60); D["turn-5"] = dict(size=[W, H], ground=GROUND, foot=F.lows(b[..., 3]), body=[int(xs.mean()), int(ys.mean())])
    P, hip, neck = N.frame("stop"); h = Image.fromarray(hf.clip(0, 255).astype(np.uint8)).rotate(-P[4] * .35, Image.BICUBIC, center=n); final(swap(load(f"{RAW}/ayar-stop-2.png"), put(np.array(h), neck), neck), "skid", D); json.dump(D, open(f"{OUT}/points.json", "w"), indent=1)
