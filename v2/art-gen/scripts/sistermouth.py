"""Soft lips of the big sister laid on her one painted face, so that nothing else ever changes while she speaks.
python sistermouth.py <1-calm.webp> <sheet.png>      mouths: M[name] = (width, lift of the corners, opening, roundness)"""
import sys
import numpy as np, cv2
from PIL import Image
C = (356., 366.); SL = -.13   # middle of the mouth on the 832x1024 portrait, slope of the head
M = {"calm": (21, 4.0, 0, 0), "smile": (25, 7.6, 0, 0), "talk-1": (20, 3.0, 4.5, .1), "talk-2": (19.5, 2.6, 11, .35), "talk-3": (11, .3, 12.5, .95)}
def clean(f):
    """the face without a mouth: the line goes, skin and paper grain stay"""
    f = f.copy(); x0, y0, x1, y1 = 318, 340, 402, 388; c = f[y0:y1, x0:x1].copy(); g = c.astype(int); dark = ((cv2.GaussianBlur(c, (0, 0), 7).astype(int) - g).max(2) > 9).astype(np.uint8); m = np.zeros(c.shape[:2], np.uint8); cv2.line(m, (334 - x0, 371 - y0), (385 - x0, 358 - y0), 1, 24); cv2.ellipse(m, (352 - x0, 375 - y0), (20, 8), -8, 0, 360, 1, -1); m = (cv2.dilate(m & dark, np.ones((5, 5), np.uint8)) | cv2.erode(m, np.ones((9, 9), np.uint8)))
    r = cv2.inpaint(c, m, 7, cv2.INPAINT_TELEA).astype(np.float32); s = cv2.GaussianBlur(r, (0, 0), 5); rng = np.random.default_rng(2); n = cv2.GaussianBlur(rng.standard_normal(c.shape[:2]).astype(np.float32), (0, 0), .8)[..., None] * 4; k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6)[..., None]; f[y0:y1, x0:x1] = np.clip(c * (1 - k) + (s + n) * k, 0, 255); return f
def mouth(f, w, lift, op, rnd):
    Z = 8; x0, y0, x1, y1 = 310, 330, 410, 400; B = f[y0:y1, x0:x1].astype(np.float32); H, W = (y1 - y0) * Z, (x1 - x0) * Z; t = np.linspace(-1, 1, 81); pers = 1 + .12 * t   # the far half is shorter: the head is turned
    X = C[0] + w * t * pers; base = C[1] + SL * (X - C[0]) - lift * (np.abs(t) ** 2.1 - .4); arch = (1 - t * t) ** (.5 + .0 * rnd); bow = .5 * np.exp(-(t / .24) ** 2) * (1 - rnd)   # a small dip in the middle of the upper lip
    up = base - op * (.30 + .18 * rnd) * arch + bow * .6; lo = base + op * (.70 - .14 * rnd) * arch; px = lambda Y, X=X: np.stack([(X - x0) * Z, (Y - y0) * Z], 1).astype(np.int32)
    def soft(P, blur): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), blur * Z); return cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]
    def line(Y, wd, a, b=-1., e=1.):
        m = np.zeros((H, W), np.uint8); P = px(Y)
        for i in range(80):
            if b <= t[i] <= e: cv2.line(m, tuple(map(int, P[i])), tuple(map(int, P[i + 1])), 255, max(1, int(Z * wd * (.35 + .65 * (1 - t[i] ** 2) ** .5))), cv2.LINE_AA)
        return cv2.resize(cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .35 * Z), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None] * a
    lip = 1 - t * t; U = np.concatenate([px(up), px(up - (2.3 + .5 * rnd) * lip ** .8 + bow)[::-1]]); L = np.concatenate([px(lo), px(lo + (3.6 + .4 * rnd) * lip ** .75)[::-1]]); rose = np.array((214, 128, 118.)); mix = lambda o, c, m: o * (1 - m) + np.array(c) * m
    o = mix(B, rose, soft(U, .5) * .62); o = mix(o, rose, soft(L, .6) * .62); o = mix(o, (255, 232, 220), soft(np.concatenate([px(lo + 1.4 * lip), px(lo + 2.3 * lip)[::-1]]), .5) * (np.ones(1)) * .22)
    if op: o = mix(o, (140, 62, 62), soft(np.concatenate([px(up), px(lo)[::-1]]), .25) * .88); o = mix(o, (206, 112, 108), soft(np.concatenate([px(np.maximum(lo - op * .34 * lip, up)), px(lo)[::-1]]), .5) * .55)   # tongue, never teeth
    o = mix(o, (112, 62, 56), line(up, 1.9, .9)); o = mix(o, (150, 84, 76), line(lo, 1.0, .5)) if op else o; f = f.copy(); f[y0:y1, x0:x1] = np.clip(o, 0, 255); return f
def faces(src): a = np.array(Image.open(src).convert("RGBA")); b = clean(a[..., :3]); return {n: np.dstack([mouth(b, *v), a[..., 3]]) for n, v in M.items()}
if __name__ == "__main__":
    R = faces(sys.argv[1]); S = Image.new("RGB", (len(R) * 380, 420), (243, 240, 228))
    for i, (n, f) in enumerate(R.items()): p = Image.fromarray(f).crop((240, 180, 500, 467)).resize((380, 420), 3); S.paste(p, (i * 380, 0), p)
    S.save(sys.argv[2])
