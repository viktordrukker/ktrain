"""Both frames of the hug from one painted picture (raw/f-hug-c.png): the skirt is cut from the cloth of the standing sister, the open eyes come from raw/f-hug-g.png.
python sisterhugjoin.py <work dir> : raw/f-hug-shut.png, raw/f-hug-open.png"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
W = sys.argv[1]; R = lambda n: np.array(Image.open(f"{W}/raw/{n}.png").convert("RGB")).astype(np.float32); c = R("f-hug-c"); h, w = c.shape[:2]; S = 4; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); INK = np.array((40, 30, 28.))
def curve(P, n=14, close=True):
    P = np.float32(P); N = len(P); o = []
    for i in range(N if close else N - 1):
        a, b, d, e = (P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]) if close else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, N - 1)])
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    return np.array(o if close else o + [P[-1]])
def area(P): im = Image.new("L", (w * S, h * S)); ImageDraw.Draw(im).polygon([tuple(v * S) for v in P], fill=255); return np.array(im.resize((w, h), 3)).astype(np.float32) / 255
def line(P, wd, taper=True, close=False):
    m = np.zeros((h * S, w * S), np.uint8); n = len(P)
    for i in range(n if close else n - 1): k = 1 if not taper else .35 + .65 * np.sin(np.pi * min(1, (i + 1) / n)) ** .6; cv2.line(m, tuple(int(v * S) for v in P[i]), tuple(int(v * S) for v in P[(i + 1) % n]), 255, max(1, int(wd * k * S)), cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
OUTL = curve([(458, 524), (500, 578), (604, 540), (640, 610), (634, 700), (602, 768), (566, 812), (500, 840), (420, 851), (350, 840), (305, 806), (302, 754), (340, 690), (400, 622), (438, 566)]); A = area(OUTL)
# cloth: a patch of the painted skirt, mirrored to cover the area
k = R("f-sister-put-1")[560:760, 320:480]; k = (1 + (k / cv2.GaussianBlur(k, (0, 0), 9) - 1) * .5) * np.median(k.reshape(-1, 3), 0); k = np.hstack([k, k[:, ::-1]]); k = np.vstack([k, k[::-1]]); cloth = np.tile(k, (4, 4, 1))[:h, :w]
d = cv2.distanceTransform((A > .5).astype(np.uint8), cv2.DIST_L2, 5); sh = .80 + .20 * np.clip(d / 60, 0, 1) + .12 * np.exp(-((xx - 470 - .35 * (620 - yy)) / 46) ** 2) * (yy < 790) - .15 * np.clip((yy - 760) / 90, 0, 1); FOLD = [([(478, 600), (448, 680), (398, 770), (360, 826)], 1.0), ([(522, 590), (510, 690), (478, 780), (452, 838)], 1.0), ([(584, 566), (588, 660), (560, 750), (532, 808)], 1.0), ([(440, 640), (408, 700), (372, 750)], .6), ([(556, 620), (552, 700), (536, 748)], .6), ([(424, 800), (412, 830), (404, 848)], .7), ([(610, 620), (612, 690), (596, 742)], .6)]
ink = np.zeros((h, w), np.float32)
for P, s in FOLD:
    q = curve(P, close=False); l = line(q, 2.4 * s); ink = np.maximum(ink, l * .85); side = cv2.GaussianBlur(line(q + (9, 2), 15 * s), (0, 0), 7); sh -= .20 * side * s; sh += .08 * cv2.GaussianBlur(line(q - (12, 2), 13 * s), (0, 0), 7)
p = np.clip(cloth * sh[..., None], 0, 255); ink = np.maximum(ink * A, line(OUTL, 3.4, False, True)); keep = np.clip((yy - 500) / 6, 0, 1)
# the cardigan and the girl stay in front: only what was trousers, or lies outside her, is covered
card = (c[..., 1] > c[..., 0] + 3) & (c[..., 1] > c[..., 2] + 8) & (yy < 585); card = cv2.GaussianBlur(cv2.morphologyEx(card.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), .8); a = (A * keep * (1 - card))[..., None]; o = c * (1 - a) + p * a; i = (ink * keep * (1 - card))[..., None]; o = o * (1 - i) + INK * i
# a loose black thread before her neck goes
m = ((cv2.GaussianBlur(o, (0, 0), 6).mean(2) - o.mean(2) > 12) & (xx > 486) & (xx < 501) & (yy > 190) & (yy < 296)).astype(np.uint8); o = cv2.inpaint(o.clip(0, 255).astype(np.uint8), cv2.dilate(m, np.ones((3, 3), np.uint8)), 4, cv2.INPAINT_TELEA).astype(np.float32)
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(f"{W}/raw/f-hug-shut.png")
g = R("f-hug-g"); gray = lambda q: cv2.cvtColor(q.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32); r = o.copy()
for (x0, y0, x1, y1), (ex, ey, ea, eb) in (((200, 110, 380, 290), (346, 205, 20, 17)), ((365, 50, 555, 260), (412, 174, 46, 23))):
    s = (slice(y0, y1), slice(x0, x1)); (dx, dy), v = cv2.phaseCorrelate(gray(o)[s], gray(g)[s], cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F)); print("eyes shift", round(dx, 1), round(dy, 1), round(v, 2)); q = cv2.warpAffine(g, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h)); e = np.clip((1.15 - np.sqrt(((xx - ex) / ea) ** 2 + ((yy - ey) / eb) ** 2)) / .3, 0, 1); skin = (e > .1) & (o.min(2) > 150) & (q.min(2) > 150); q = q + np.median((o - q)[skin], 0); e = cv2.GaussianBlur(e * cv2.erode((o[..., 2] < o[..., 1] + 22).astype(np.float32), np.ones((3, 3))), (0, 0), 1)[..., None]; r = r * (1 - e) + q * e
Image.fromarray(r.clip(0, 255).astype(np.uint8)).save(f"{W}/raw/f-hug-open.png")
