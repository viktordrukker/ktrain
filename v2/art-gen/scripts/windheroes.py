"""Movement maps of the other heroes, marked by hand: what hangs, where it is fastened and where its loose end is.
R hanging things, G hair, tails, manes, B hems and cloaks; 0 fastened, up to 255 loose. The machines have nothing that the wind could move.
python windheroes.py <heroes dir> [hero ...]"""
import sys
import cv2, numpy as np
from PIL import Image
from wind import smooth, spread
G, B, R = 1, 2, 0
# channel, outline, fastened point, loose end, most, colour ("round": centre, inner and outer radius)
P = {"snow": [(G, [(108, 60), (165, 60), (165, 186), (108, 192)], (140, 85), (130, 190), 140, "dark"), (G, [(275, 60), (332, 60), (332, 178), (285, 176)], (300, 75), (312, 178), 140, "dark"), (B, [(100, 480), (330, 480), (375, 650), (345, 695), (70, 695), (70, 640)], (220, 500), (220, 690), 200, "cloth"), (R, [(0, 385), (108, 385), (108, 540), (0, 540)], (58, 388), (62, 535), 90, "any")],
     "sound": [(G, [(196, 138), (256, 145), (256, 262), (205, 262)], (204, 150), (236, 252), 220, "dark"), (G, [(292, 150), (327, 150), (327, 302), (292, 302)], (312, 160), (310, 298), 140, "cloth"), (G, [(398, 150), (432, 150), (432, 208), (396, 208)], (414, 150), (412, 210), 60, "cloth"), (G, "round", (566, 150), 62, 112, 110, "dark"),
               (B, [(262, 560), (470, 560), (492, 728), (238, 728)], (360, 565), (360, 725), 170, "any"), (B, [(495, 545), (655, 545), (714, 785), (690, 822), (468, 822), (468, 780)], (590, 560), (590, 812), 210, "cloth"), (B, [(60, 640), (236, 640), (254, 838), (60, 838)], (150, 645), (150, 836), 90, "any")],
     "swift": [(G, [(212, 45), (262, 45), (262, 162), (212, 162)], (258, 72), (224, 155), 200, "cloth"), (G, [(396, 92), (424, 92), (424, 168), (394, 168)], (408, 96), (410, 162), 120, "cloth"), (B, [(240, 300), (244, 500), (262, 600), (205, 690), (130, 775), (0, 735), (0, 640)], (238, 330), (60, 720), 255, "blue"), (B, [(408, 370), (470, 370), (611, 660), (611, 680), (490, 695), (408, 620)], (418, 395), (570, 670), 255, "blue")],
     "steppe": [(G, [(10, 250), (132, 238), (112, 400), (108, 560), (60, 690), (0, 690)], (118, 256), (40, 665), 255, "dark"), (G, [(440, 175), (520, 125), (640, 60), (715, 50), (705, 120), (640, 190), (560, 262), (440, 240)], (620, 80), (545, 255), 130, "dark"), (G, [(738, 60), (835, 60), (835, 138), (738, 130)], (770, 66), (795, 138), 100, "dark"), (G, [(432, 0), (474, 0), (474, 112), (440, 112)], (426, 45), (466, 100), 90, "dark"),
                (G, [(712, 332), (747, 332), (747, 398), (712, 398)], (735, 335), (728, 396), 120, "cloth"), (G, [(796, 332), (838, 332), (834, 402), (794, 402)], (816, 335), (808, 400), 120, "cloth"), (B, [(690, 500), (840, 500), (935, 670), (935, 700), (860, 738), (662, 738)], (780, 510), (795, 732), 200, "red"), (B, [(222, 480), (440, 480), (440, 595), (222, 595)], (330, 492), (330, 592), 100, "cloth")],
     "cubs": [(G, [(0, 585), (140, 585), (146, 795), (40, 790)], (146, 710), (25, 605), 200, "any"), (G, [(398, 655), (452, 655), (452, 802), (398, 802)], (456, 730), (402, 780), 100, "fur"), (G, [(702, 595), (770, 595), (770, 780), (702, 780)], (700, 700), (764, 625), 110, "fur"), (G, [(1050, 445), (1134, 445), (1134, 780), (1002, 795), (1002, 510)], (1000, 740), (1100, 475), 200, "any")]}

def colour(f):
    q = cv2.medianBlur(np.ascontiguousarray(f[..., :3]), 5).astype(np.int16); r, g, b = q[..., 0], q[..., 1], q[..., 2]; lum = (r * 3 + g * 6 + b) / 10; skin = (r > 150) & (r - g > 14) & (r - g < 95) & (g - b > 4) & (b > 85) & (lum > 125)
    any_ = np.ones_like(skin); return dict(any=any_, dark=lum < 105, cloth=any_, blue=b - r > 8, red=(r - g > 22), fur=(r - b > 34) | (lum > 150)), skin, lum

def make(h, im):
    f = np.array(im.convert("RGBA")); a = f[..., 3] > 100; H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c, skin, lum = colour(f); o = np.zeros((H, W, 3), np.float32)
    for ch, poly, *p in P[h]:
        if isinstance(poly, str): (x, y), r0, r1, most, kind = p; t = (np.hypot(xx - x, yy - y) - r0) / (r1 - r0); z = np.hypot(xx - x, yy - y) < r1 + 12; z &= yy < y + r0 + 4
        else: (x, y), (u, v), most, kind = p; t = ((xx - x) * (u - x) + (yy - y) * (v - y)) / ((u - x) ** 2 + (v - y) ** 2); z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [np.array(poly)], 1); z = z > 0
        m = z & a & c[kind]; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0; m &= z & a; o[..., ch] = np.maximum(o[..., ch], spread(smooth(t) * most, m, 1.0, 14))
    face = {"snow": [(205, 125, 75, 78)], "sound": [(140, 155, 48, 60), (373, 100, 50, 60), (577, 158, 52, 58)], "swift": [(350, 110, 58, 70)], "steppe": [(395, 135, 48, 62), (535, 365, 58, 50), (765, 280, 58, 58), (770, 150, 32, 24)], "cubs": []}[h]
    hold = np.zeros((H, W), np.uint8)
    for x, y, p, q in face: cv2.ellipse(hold, (x, y), (p, q), 0, 0, 360, 1, -1)
    keep = smooth(cv2.distanceTransform(1 - hold, cv2.DIST_L2, 5) / 26); o[..., 1] *= .15 + .85 * keep; return Image.fromarray(np.clip(cv2.GaussianBlur(o, (0, 0), 3), 0, 255).astype(np.uint8))

if __name__ == "__main__":
    d = sys.argv[1]
    for h in sys.argv[2:] or P: make(h, Image.open(f"{d}/{h}-calm.webp")).save(f"{d}/{h}-calm-wind.png", optimize=True)
    # the same in the size of the game: only the lids are laid over the game's own picture
    g = sys.argv and __import__("os").environ.get("GAME")
    if g:
        import os; os.makedirs(f"{d}/game", exist_ok=True)
        for h in [*P, "spark"]:
            own = np.array(Image.open(f"{g}/{h}-calm.webp").convert("RGBA")); size = own.shape[1::-1]; a = np.array(Image.open(f"{d}/{h}-calm.webp").convert("RGBA")).astype(int)
            for k in ("half", "shut"):
                n = np.array(Image.open(f"{d}/{h}-calm-{k}.webp").convert("RGBA")); m = ((np.abs(n.astype(int) - a)[..., :3].max(2) > 30) & (a[..., 3] > 250)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1)
                m = cv2.resize(m, size, interpolation=cv2.INTER_AREA)[..., None]; q = np.array(Image.fromarray(n).resize(size, Image.LANCZOS)); o = own.copy(); o[..., :3] = own[..., :3] * (1 - m) + q[..., :3] * m; Image.fromarray(o).save(f"{d}/game/{h}-calm-{k}.webp", quality=92, method=6)
            if h in P: Image.open(f"{d}/{h}-calm-wind.png").resize(size, Image.LANCZOS).save(f"{d}/game/{h}-calm-wind.png", optimize=True)
