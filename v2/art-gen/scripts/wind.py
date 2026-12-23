"""Movement maps: how free is the cloth, 0 where it is fastened, 255 at the loose end. Black picture of the same size.
R scarf, G hair and bag strap, B hem of the jacket and trouser legs.
python wind.py girl <picture.webp|png ...>     writes <name>-wind.png beside every picture"""
import os, sys
import cv2, numpy as np
from PIL import Image

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def big(m, keep=1, least=200):
    n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); o = sorted(range(1, n), key=lambda i: -st[i, 4])[:keep]; return np.isin(l, [i for i in o if st[i, 4] >= least])
def close(m, k): return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
def opened(m, k): return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0

def spread(v, m, s, r=16):
    """carries the value a little over the outline into the empty air, so that a moving edge is not torn; then softens"""
    out, w = np.where(m, v, 0).astype(np.float32), m.astype(np.float32)
    a, b = cv2.GaussianBlur(out, (0, 0), r * s / 2), cv2.GaussianBlur(w, (0, 0), r * s / 2)
    d = cv2.distanceTransform(1 - m.astype(np.uint8), cv2.DIST_L2, 5); f = np.where(m, out, a / np.maximum(b, 1e-4) * np.clip(1 - d / (r * s), 0, 1)); return f

def girl(im):
    f = np.array(im.convert("RGBA")).astype(np.int16); a = f[..., 3] > 120; h, w = a.shape; r, g, b = f[..., 0], f[..., 1], f[..., 2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q = cv2.medianBlur(np.array(im.convert('RGB')), max(3, int(8 * h / 1024) | 1)).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]   # colour without pencil grain
    lum = (r * 3 + g * 6 + b) / 10; sat = q.max(2) - q.min(2); warm = (r - g) / np.maximum(r, 1)
    hair = opened(a & (lum < 92) & (sat < 26), 5) & (yy < h * .5); hair = big(hair, 1); ys, xs = np.where(hair); top = np.array([np.median(xs[ys < ys.min() + 14]), ys.min()]); H = np.ptp(ys[np.abs(xs - top[0]) < w]) ; s = H / 190   # scale against the drawing of 1024
    dark = opened(a & (lum < 98) & (sat < 26), 3) & (yy < top[1] + 225 * s); rim = cv2.dilate((~a).astype(np.uint8), np.ones((int(11 * s) | 1,) * 2, np.uint8)) > 0; n, l, st, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8)); dark = np.isin(l, [i for i in np.unique(l[rim & dark]) if i and st[i, 4] > 150 * s * s])   # locks reach the outline, eyes do not
    hair = close(dark, int(9 * s) | 1) & a & ~close(a & (lum > 150) & (warm > .08) & (yy < top[1] + 225 * s), 3)
    red = a & (warm > .392) & (g - b < 34) & (r > 84) & (lum < 150); red = close(opened(red, 3), int(9 * s) | 1) & a
    near = np.hypot(xx - top[0], yy - (top[1] + 232 * s)) < 120 * s; n, l, st, _ = cv2.connectedComponentsWithStats(red.astype(np.uint8)); hit = np.bincount(l[near & red], minlength=n); hit[0] = 0
    scarf = np.isin(l, [i for i in range(1, n) if i == hit.argmax() or (st[i, 4] > 1500 * s * s and hit[i] > 400 * s * s)])
    q = near & scarf & (yy < np.where(scarf.any(1))[0].max()); ky = np.average(yy[q], weights=np.exp(-((yy[q] - top[1] - 232 * s) / (40 * s)) ** 2)); kx = np.average(xx[q], weights=np.exp(-((yy[q] - top[1] - 232 * s) / (40 * s)) ** 2))
    d = np.hypot((xx - kx) / 1.15, yy - ky); far = max(d[scarf].max(), 150 * s); R = smooth((d - 62 * s) / (far - 62 * s)) ** .8 * 255
    dh = np.hypot(xx - top[0], yy - top[1]); G = np.clip((dh - 70 * s) / (np.percentile(dh[hair], 99.7) - 70 * s), 0, 1) ** 1.6 * 255
    brown = a & (warm > .2) & (warm < .43) & (g - b > 4) & (g - b < 34) & (lum < 116) & ~scarf & ~hair & (yy > ky - 20 * s) & (yy < h * .72); bag = opened(close(brown, int(7 * s) | 1), int(37 * s) | 1); bag = cv2.dilate(bag.astype(np.uint8), np.ones((int(9 * s) | 1,) * 2, np.uint8)) > 0
    strap = opened(brown & ~bag, 3); strap = big(close(strap, int(9 * s) | 1), 2, 500 * s * s) & ~bag
    if strap.any(): y0, y1 = np.where(strap.any(1))[0][[0, -1]]; t = (yy - y0) / max(1, y1 - y0); GS = np.sin(np.pi * np.clip(t, 0, 1)) * 96
    else: GS = np.zeros_like(yy)
    ochre = opened(a & (r - b > 62) & (g - b > 28) & (r - g > 14) & (r - g < 74) & (lum > 92) & ~scarf & ~bag, 3); ochre = close(ochre, int(9 * s) | 1) & a & (yy > ky)
    green = opened(a & (g - r > 5) & (g > b - 6) & (lum < 150) & (yy > ky + 100 * s) & ~hair, 5); green = big(close(green, int(9 * s) | 1), 2, 2500 * s * s) & a
    belt = np.where(green.sum(1) > 95 * s)[0].min(); jac = ochre & (yy > belt - 95 * s) & (yy < belt + 30 * s) & (np.abs(xx - np.median(xx[green & (yy < belt + 40 * s)])) < 125 * s)
    BJ = smooth((yy - belt + 95 * s) / (100 * s)) * 150; dl = yy - belt; leg = smooth((dl - 60 * s) / (max(dl[green].max(), 200 * s) - 60 * s)) ** .9 * 215
    boots = a & (yy > belt) & ~green & ~jac & ~scarf & ~bag; db = cv2.distanceTransform(1 - (opened(boots, 7)).astype(np.uint8), cv2.DIST_L2, 5); leg = leg * (.25 + .75 * smooth(db / (34 * s)))   # tucked into the boot
    leg *= smooth(cv2.distanceTransform(1 - cv2.dilate((scarf | bag).astype(np.uint8), np.ones((3, 3), np.uint8)) , cv2.DIST_L2, 5) / (10 * s) + .3)
    # quieter along the face: a strong shift there made ripples
    pale = opened(a & (r > 165) & (r - g > 12) & (r - g < 92) & (b > 105) & (lum > 135) & (yy < top[1] + 225 * s), 5); pale = big(pale, 1); dist = cv2.distanceTransform(1 - pale.astype(np.uint8), cv2.DIST_L2, 5); quiet = .2 + .8 * smooth(dist / (34 * s))
    o = np.dstack([spread(R, scarf, s), np.maximum(spread(G, hair, s) * quiet, spread(GS, strap, s, 6)), np.maximum(spread(BJ, jac, s, 12), spread(leg, green, s, 12))])
    face = a & ~scarf & ~hair; # nothing pulls the skin or the bag with it
    skin = face & (r > 165) & (r - g > 12) & (r - g < 92) & (b > 105) & (lum > 135); hold = cv2.GaussianBlur((opened(skin, 5) | bag).astype(np.float32), (0, 0), 2 * s)[..., None]
    o = cv2.GaussianBlur((o * (1 - hold)).astype(np.float32), (0, 0), 2.6 * s); return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))

if __name__ == "__main__":
    for p in sys.argv[2:]: girl(Image.open(p)).save(os.path.splitext(p)[0] + "-wind.png", optimize=True); print(p, os.path.getsize(os.path.splitext(p)[0] + "-wind.png") // 1000, "KB")
