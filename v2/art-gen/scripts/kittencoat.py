"""One coat for all frames: python kittencoat.py <raw dir>. Legs painted black come from the corrected copy, stray apricot spots become cream."""
import os, sys
import cv2, numpy as np
from PIL import Image
R = sys.argv[1]; CREAM = np.array((249, 241, 229), np.float32); lo = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
LEGS = {3: [(160, 440, 420, 620), (610, 470, 780, 620)], 4: [(210, 440, 400, 640)], 5: [(200, 480, 400, 650)], 6: [(210, 480, 430, 680)]}
SPOTS = {2: [(500, 440, 590, 555)], 3: [(500, 490, 600, 590), (215, 440, 262, 540)], 4: [(310, 395, 420, 540), (485, 430, 610, 535)], 5: [(292, 455, 372, 570)]}
SPOTS |= {"crouch": [(462, 372, 590, 600), (296, 478, 408, 592)]}
SPOTS |= {"joy-1": [(285, 470, 372, 600), (506, 492, 600, 612)], "joy-3": [(490, 375, 522, 428), (322, 530, 376, 582), (432, 472, 486, 520)], "peek": [(508, 474, 566, 548)], "yarn-1": [(284, 478, 372, 575)], "yarn-2": [(494, 488, 596, 606)], "joy-2": [(262, 528, 330, 615), (505, 430, 590, 560)]}
WIPE = {"leap": [(261, 430), (259, 441), (259, 457), (260, 473), (262, 484), (261, 493), (250, 501), (230, 512), (200, 527), (120, 540), (120, 455), (170, 453), (200, 447), (235, 434), (254, 429)], "land": [(579, 564), (590, 580), (600, 597), (609, 613), (620, 622), (629, 626), (629, 638), (566, 640), (566, 572), (573, 562)]}   # a second tail, a fifth paw: back to wall, up to the outline of what was behind it
WIPE |= {"peek": [(602, 557), (592, 588), (570, 618), (535, 648), (522, 652), (526, 700), (720, 700), (720, 557)]}      # the leg that should be lifted
WIPE |= {"yarn-2": [(651, 553), (668, 538), (690, 525), (705, 521), (722, 524), (740, 534), (753, 550), (757, 572), (754, 592), (744, 608), (732, 618), (734, 606), (731, 592), (723, 580), (709, 572), (694, 567), (675, 562)]}      # the ball between his paws: the game puts the yarn there, behind him
BAND = {"fly": ((1.0, -.18, 424), 15)}      # one long patch becomes two again
for i in [int(a) if a.isdigit() else a for a in sys.argv[2:]] or (2, 3, 4, 5, 6):
    f = np.array(Image.open(f"{R}/kitten-run-{i}-1.png" if isinstance(i, int) else f"{R}/kitten-{i}-1.png").convert("RGB")).astype(np.float32); H, W = f.shape[:2]
    if i in LEGS:
        g = np.array(Image.open(f"{R}/run-{i}-fix.png").convert("RGB")).astype(np.float32); gm = g.mean(2); fm = f.mean(2); z = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in LEGS[i]: z[y0:y1, x0:x1] = 1
        wall = np.abs(f - np.median(f[:40], axis=(0, 1))).max(2) < 30; m = ((lo(gm, 2) - lo(fm, 2) > 26) & ~wall).astype(np.float32); m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))), np.ones((7, 7))) * z; gw = np.abs(g - np.median(g[:40], axis=(0, 1))).max(2) < 26; m = lo(m, 3)[..., None]
        warm = g * np.array((.985, .965, .94)); warm = np.where(gw[..., None], np.median(f[:40], axis=(0, 1)), warm); f = f * (1 - m) + warm * m
    for x0, y0, x1, y1 in SPOTS.get(i, []):
        x0, y0, x1, y1 = x0 - 14, y0 - 14, x1 + 14, y1 + 14; q = f[y0:y1, x0:x1]; wall = np.abs(q - np.median(f[:40], axis=(0, 1))).max(2) < 30; s = lo(q[..., 0] - q[..., 2], 1.2); m = np.clip((s - 22) / 16, 0, 1) * ~wall; h, w = m.shape; yy, xx = np.mgrid[:h, :w]; e = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx)); m = (lo(cv2.dilate(m.astype(np.float32), np.ones((7, 7))), 1.5) * np.clip(e / 22., 0, 1))[..., None]
        lum = q.mean(2, keepdims=True); k = lo(1 - m[..., 0], 14) + 1e-3; near = np.dstack([lo(q[..., c] * (1 - m[..., 0]) * (lum[..., 0] > 190) + 245 * 0, 14) for c in range(3)]) / (lo((1 - m[..., 0]) * (lum[..., 0] > 190), 14) + 1e-3)[..., None]; near = np.clip(near, CREAM * .93, CREAM * 1.02); hair = np.clip(lum / lo(lum[..., 0], 4)[..., None], 0, 1.02); soft = str(i).startswith(("joy", "yarn", "peek")); hair = np.where((lum > 118) & soft, hair ** .25, hair); m = m * (1 - lo(wall.astype(np.float32), .8)[..., None] * soft); f[y0:y1, x0:x1] = q * (1 - m) + near * hair * m
    if i in WIPE:
        z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [np.int32(WIPE[i])], 255); z = lo(z / 255., .7)[..., None]; f = f * (1 - z) + np.median(f[:40], axis=(0, 1)) * z
    if i == "peek":
        g = f.clip(0, 255).astype(np.uint8).copy(); t = np.linspace(0, 1, 24)[:, None]; c = (1 - t) ** 2 * np.array((600, 552)) + 2 * t * (1 - t) * np.array((590, 612)) + t ** 2 * np.array((524, 651)); cv2.polylines(g, [np.int32(c * 8)], False, (72, 34, 34), 2, cv2.LINE_AA, 3); [cv2.line(g, tuple(int(v) for v in a), tuple(int(v) for v in a + (5 - 4 * k / 24, 8)), (72, 34, 34), 1, cv2.LINE_AA) for k, a in enumerate(c[1:-1:2])]; f = g.astype(np.float32)
    if i in BAND:
        (a, b, c), r = BAND[i]; yy, xx = np.mgrid[:H, :W]; t = a * xx + b * (yy - 320) - c + 4 * np.sin(yy / 5.); z = np.clip((r - np.abs(t)) / 4, 0, 1) * np.clip((f[..., 0] - f[..., 2] - 30) / 25, 0, 1) * (yy > 250) * (yy < 400); z = lo(z, 1)[..., None]; lum = f.mean(2, keepdims=True); f = f * (1 - z) + CREAM * np.clip(lum / lo(lum[..., 0], 5)[..., None], .6, 1.02) * z
    Image.fromarray(f.clip(0, 255).round().astype(np.uint8)).save(f"{R}/run-{i}-coat.png" if isinstance(i, int) else f"{R}/{i}-coat.png")
