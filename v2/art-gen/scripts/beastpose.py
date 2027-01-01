"""Mannequins of every pose of the hedgehog, squirrel, snail and frog. python beastpose.py <work dir> <animal> [pose,pose] : in/<animal>-<pose>.png and <animal>.json
The head (and the spines, the shell) are cut from the animal's calm picture raw/<animal>-calm.png, closed eyes from raw/<animal>-blink.png, so it stays the same animal."""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageOps
from beastrig import *
from beastcalm import CREAM, FACE, HEADS, SHELL
from forestcut import matte
K = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "."
def moved(poly, a, d, k): return [((x - a[0]) * k + d[0], (y - a[1]) * k + d[1]) for x, y in poly]
MASK = dict(squirrel=[(x, min(y, 358)) for x, y in moved(HEADS, (440, 280), (428, 352), 1.25)], hedgehog=moved(FACE, (450, 290), (482, 352), 1.22), snail=moved(SHELL, (300, 380), (316, 430), 1.07),
 frog=[(300, 250), (306, 205), (332, 176), (328, 140), (350, 106), (390, 92), (424, 106), (442, 120), (462, 98), (500, 98), (528, 126), (530, 176), (546, 225), (540, 262), (526, 276), (496, 306), (440, 320), (404, 322), (356, 310), (318, 285)])
_c = {}
def part(n, poly, shut=0):
    f = next(p for p in ([f"{K}/raw/{n}-blink.png"] if shut else []) + [f"{K}/raw/{n}-calm.png", f"{K}/in/calm-{n}.png"] if os.path.exists(p))
    if f not in _c: _c[f] = matte(np.array(Image.open(f).convert("RGB")))
    p = _c[f].copy(); m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); p[..., 3] = np.minimum(p[..., 3], m); return p
def belly(m, B, up=.5, r=.45, dx=10): m.chain([(x + dx, y + q * up, q * r) for x, y, q in B], CREAM, ink=0)
def apple(m, x, y): m.line([(x, y - 30), (x + 3, y - 44), (x + 10, y - 50)], 4, (104, 74, 52)); m.chain([(x + 10, y - 42, 4), (x + 24, y - 50, 8), (x + 38, y - 50, 2)], (126, 160, 84)); m.dot(x - 10, y, 30, (206, 84, 66), ink=2); m.dot(x + 11, y, 30, (206, 84, 66), ink=2); m.dot(x, y, 31, (206, 84, 66)); m.dot(x + 14, y - 12, 7, (238, 158, 130), 10)

# ---- hedgehog: the painted coat and face move as one piece, only the legs are new. feet: shift forward, height; near fore, far fore, near hind, far hind
BACK = [(60, 120), (600, 120), (700, 250), (700, 400), (540, 402), (470, 404), (400, 412), (230, 420), (100, 400)]
HEDGE = {"run-1": dict(f=[(38, 2), (-30, 6), (-32, 8), (30, 0)], y=0, a=0), "run-2": dict(f=[(6, 0), (4, 24), (2, 26), (0, 0)], y=7, a=-1.5), "run-3": dict(f=[(-30, 6), (38, 2), (30, 0), (-32, 8)], y=0, a=0), "run-4": dict(f=[(4, 24), (6, 0), (0, 0), (2, 26)], y=7, a=1.5),
 "happy": dict(f=[(4, 0), (4, 0), (0, 0), (0, 0)], y=-8, a=-7, shut=1),
 "joy-1": dict(f=[(4, 0), (4, 0), (4, 0), (4, 0)], y=16, a=2, shut=1), "joy-2": dict(f=[(26, 52), (22, 58), (-14, 0), (-14, 0)], y=-26, a=-13, shut=1), "joy-3": dict(f=[(22, 74), (18, 80), (-22, 70), (-22, 74)], y=-72, a=-2, shut=1), "joy-4": dict(f=[(22, 0), (18, 0), (-14, 40), (-14, 44)], y=-22, a=10, shut=1)}
for i in range(1, 5): HEDGE[f"carry-{i}"] = dict(HEDGE[f"run-{i}"], apple=1)
def hedgehog(P):
    m = Man(768, 576); L, D = (160, 122, 100), (128, 96, 80); t = np.deg2rad(P["a"]); at = lambda x, y: (350 + (x - 350) * np.cos(t) - (y - 400) * np.sin(t), 400 + (x - 350) * np.sin(t) + (y - 400) * np.cos(t) + P["y"])
    def leg(x, k, c): dx, up = P["f"][k]; h = at(x, 412); fx, fy = x + dx, 474 - up; m.chain([(*h, 29), ((h[0] + fx) / 2 + 3 + (up > 15) * 8, (h[1] + fy) / 2 + 2, 21), (fx + 4, fy - 4, 16), (fx + 22, fy + (6 if up > 15 else 0), 13)], c)
    leg(500, 1, D); leg(308, 3, D); m.chain([(*at(x, y), r) for x, y, r in ((290, 398, 62), (400, 400, 62), (480, 385, 50))], CREAM)
    if P.get("apple"): apple(m, *at(300, 184))
    m.patch(part("hedgehog", BACK, P.get("shut")), (350, 400), at(350, 400), P["a"]); leg(462, 0, L); leg(266, 2, L); return m
def curl():
    m = Man(768, 576); D = dict(shut=1); disc = [(262 + 104 * np.cos(t), 318 + 92 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]; m.chain([(372, 372, 104), (392, 372, 104)], (176, 140, 102)); coat = part("hedgehog", disc)
    for x, y, a in ((340, 392, -60), (420, 420, -120), (440, 340, 40), (350, 340, 0), (384, 376, -20)): m.patch(coat, (262, 318), (x, y), a, .72)
    m.patch(part("hedgehog", moved(FACE, (450, 290), (482, 352), 1.22), 1), (482, 352), (432, 404), 42, .78); m.patch(part("hedgehog", [(x * .7 + 262 * .3, y * .5 + 318 * .5) for x, y in disc], 0), (262, 318), (424, 350), 30, 1.); return m

# ---- squirrel: B hip, middle, chest; H head (x, y, turn); T tail; hind knee, heel, toe; fore elbow, wrist, paw
S_ = {
 "run-1": dict(B=[(300, 470, 74), (376, 440, 66), (440, 412, 54)], H=(468, 394, 0), T=[(250, 462, 30), (186, 430, 50), (116, 436, 56), (56, 410, 34)], hind=[(282, 556), (206, 566), (152, 612)], hind2=[(308, 552), (236, 566), (184, 612)], fore=[(498, 470), (556, 476), (592, 494)], fore2=[(524, 456), (582, 456), (620, 472)]),
 "run-2": dict(B=[(312, 404, 72), (384, 428, 64), (444, 462, 52)], H=(470, 446, 8), T=[(262, 378, 30), (200, 316, 52), (128, 286, 58), (66, 316, 34)], hind=[(326, 500), (240, 492), (184, 546)], hind2=[(352, 498), (268, 494), (214, 548)], fore=[(446, 538), (462, 590), (484, 614)], fore2=[(488, 532), (512, 586), (536, 612)]),
 "run-3": dict(B=[(322, 462, 74), (388, 408, 68), (450, 428, 52)], H=(476, 408, 2), T=[(264, 436, 32), (194, 358, 54), (146, 264, 60), (78, 248, 34)], hind=[(376, 540), (302, 578), (386, 610)], hind2=[(396, 538), (330, 578), (414, 610)], fore=[(474, 510), (474, 572), (502, 612)], fore2=[(504, 506), (512, 568), (542, 610)]),
 "run-4": dict(B=[(314, 502, 78), (378, 450, 68), (436, 416, 54)], H=(462, 398, -5), T=[(256, 484, 32), (182, 434, 54), (130, 352, 60), (66, 342, 34)], hind=[(376, 560), (322, 602), (402, 614)], hind2=[(398, 562), (348, 602), (430, 614)], fore=[(466, 484), (514, 474), (538, 490)], fore2=[(494, 470), (544, 456), (568, 472)]),
 "leap": dict(B=[(306, 462, 72), (366, 388, 66), (420, 318, 54)], H=(442, 296, -18), T=[(262, 478, 30), (196, 508, 50), (124, 540, 54), (72, 600, 32)], hind=[(306, 556), (222, 568), (194, 614)], hind2=[(332, 550), (252, 568), (226, 614)], fore=[(478, 360), (534, 326), (562, 306)], fore2=[(504, 340), (558, 302), (586, 282)]),
 "fly": dict(B=[(304, 428, 74), (380, 408, 68), (446, 398, 54)], H=(474, 380, -2), T=[(252, 404, 30), (182, 352, 54), (108, 330, 58), (48, 364, 34)], hind=[(300, 522), (212, 516), (150, 540)], hind2=[(326, 516), (242, 508), (182, 528)], fore=[(504, 460), (566, 452), (604, 440)], fore2=[(528, 442), (588, 426), (624, 412)]),
 "climb-1": dict(B=[(404, 520, 74), (396, 436, 66), (410, 356, 54)], H=(414, 326, -48), T=[(354, 566, 30), (284, 606, 50), (206, 580, 56), (156, 500, 34)], hind=[(484, 560), (532, 620), (564, 560)], hind2=[(480, 500), (546, 530), (570, 470)], fore=[(480, 320), (536, 272), (562, 236)], fore2=[(484, 380), (540, 392), (566, 360)]),
 "climb-2": dict(B=[(408, 510, 76), (388, 432, 68), (410, 362, 54)], H=(414, 332, -46), T=[(356, 560, 30), (282, 590, 50), (210, 552, 56), (172, 470, 34)], hind=[(486, 530), (536, 576), (564, 516)], hind2=[(484, 520), (548, 560), (570, 500)], fore=[(484, 360), (538, 340), (564, 304)], fore2=[(486, 380), (544, 372), (568, 336)]),
 "climb-3": dict(B=[(404, 520, 74), (396, 436, 66), (410, 356, 54)], H=(414, 326, -48), T=[(354, 568, 30), (288, 616, 50), (210, 604, 56), (150, 532, 34)], hind=[(480, 500), (540, 534), (564, 474)], hind2=[(486, 560), (540, 616), (570, 556)], fore=[(484, 384), (536, 396), (562, 364)], fore2=[(482, 316), (542, 266), (568, 230)]),
 "climb-4": dict(B=[(408, 510, 76), (388, 432, 68), (410, 362, 54)], H=(414, 332, -46), T=[(356, 562, 30), (284, 600, 50), (208, 572, 56), (160, 490, 34)], hind=[(486, 520), (538, 560), (564, 500)], hind2=[(486, 534), (546, 580), (570, 520)], fore=[(486, 378), (538, 372), (564, 338)], fore2=[(484, 358), (544, 336), (568, 300)]),
 "nibble-1": dict(sit=1, B=[(338, 530, 88), (374, 452, 76), (412, 388, 58)], H=(428, 356, 6), T=[(300, 590, 34), (222, 540, 58), (196, 430, 64), (214, 312, 70), (176, 214, 64), (108, 226, 34)], hind=[(392, 572), (330, 614), (440, 620)], hind2=[(410, 590), (400, 618), (488, 618)], fore=[(462, 458), (528, 430), (552, 392)], fore2=[(484, 448), (548, 418), (574, 388)], nut=(570, 372)),
 "nibble-2": dict(sit=1, B=[(338, 530, 88), (374, 454, 76), (412, 392, 58)], H=(428, 362, 10), T=[(300, 590, 34), (222, 540, 58), (194, 430, 64), (206, 312, 70), (166, 216, 64), (98, 232, 34)], hind=[(392, 572), (330, 614), (440, 620)], hind2=[(410, 590), (400, 618), (488, 618)], fore=[(462, 462), (526, 438), (548, 404)], fore2=[(484, 452), (546, 426), (570, 400)], nut=(566, 388), shut=1)}
_sit = lambda **k: dict(S_["nibble-1"], nut=None, shut=1, **k)
S_.update({"joy-1": dict(S_["run-4"], shut=1, H=(462, 404, 2)), "joy-2": dict(S_["leap"], shut=1), "joy-3": dict(B=[(330, 400, 74), (384, 334, 68), (432, 276, 54)], H=(452, 256, -14), T=[(284, 420, 30), (212, 400, 52), (136, 340, 58), (100, 250, 36)], hind=[(408, 462), (340, 510), (420, 548)], hind2=[(430, 456), (372, 508), (452, 540)], fore=[(498, 300), (552, 250), (566, 214)], fore2=[(520, 286), (580, 244), (600, 210)], shut=1), "joy-4": dict(S_["run-2"], shut=1)})
def squirrel(P):
    m = Man(768, 704); C, D = (214, 124, 66), (176, 96, 52); B = P["B"]; hip, chest = B[0], B[2]; m.chain(P["T"], C)
    def hind(k, c, dx=0): m.chain([(*k[0], 22), (*k[1], 14)], c); m.chain([(*k[1], 14), (*k[2], 13)], c); m.chain([(hip[0] + 6 + dx, hip[1] + 14, 60 if not P.get("sit") else 68), (*k[0], 32)], c, smooth=False)
    def fore(k, c, dx=0): m.chain([(chest[0] + 6 + dx, chest[1] + 20, 24), (*k[0], 17), (*k[1], 13), (*k[2], 14)], c)
    hind(P["hind2"], D, 14); fore(P["fore2"], D, 16); m.chain(B, C)
    climb = P["H"][2] < -40; m.chain([(x + (34 if climb else 14 + 26 * bool(P.get("sit"))), y + (0 if climb else r * .5), r * .42) for x, y, r in B[1:]], CREAM, ink=0)
    hind(P["hind"], C); x, y, t = P["H"]; P.get("nut") and m.chain([(*P["nut"], 17), (P["nut"][0] + 6, P["nut"][1] + 12, 13)], (190, 138, 76)); m.patch(part("squirrel", MASK["squirrel"], P.get("shut")), (428, 352), (x, y), t); fore(P["fore"], C); return m

# ---- snail: how far the head and the tail are, shell shift
SNAIL = {"crawl-1": (0, 0, 0, 0), "crawl-2": (-34, 36, 6, 9), "crawl-3": (20, 18, -6, -4)}
def snail(P):
    m = Man(768, 576); B, L = (222, 214, 180), (240, 234, 206); hx, tx, sh, lift = P; f = lambda k: 3 * k
    m.chain([(592 + hx, 318 - lift, 7), (612 + hx, 262 - lift, 6), (622 + hx - lift * 2, 226 - lift, 6)], B); m.dot(624 + hx - lift * 2, 218 - lift, 13, B, ink=2)
    m.chain([(92 + tx, 462, 5), (180 + tx * .7, 448 - lift * .4, 18), (320 + sh, 432 - lift * .5, 34), (440 + hx * .3, 418 - lift * .5, 46), (528 + hx * .8, 398, 50), (566 + hx, 350 - lift, 58)], B); m.chain([(120 + tx, 463, 3), (320, 462, 5), (520 + hx, 452, 8)], L, ink=0)
    m.patch(part("snail", MASK["snail"]), (314, 428), (314 + sh, 428 - lift * .7), sh * .25); m.chain([(556 + hx, 308 - lift, 8), (556 + hx, 250 - lift, 7), (562 + hx - lift * 2, 212 - lift, 7)], B); m.dot(564 + hx - lift * 2, 203 - lift, 14, B, ink=2)
    m.eye(584 + hx, 342 - lift, 17); m.dot(556 + hx, 374 - lift, 14, (240, 190, 168), 9); m.line([(588 + hx, 376 - lift), (602 + hx, 383 - lift), (616 + hx, 374 - lift)], 2.6); return m
def hide():
    """only the shell, resting on the ground: cut from the calm picture, nothing is painted again"""
    p = part("snail", [(100, 300), (100, 120), (500, 120), (488, 334), (489, 354), (458, 372), (400, 394), (320, 413), (300, 430), (262, 448), (215, 456), (170, 436), (130, 400)]); f = cv2.GaussianBlur(p[..., :3], (0, 0), 1.5).astype(int); yy, xx = np.mgrid[0:576, 0:768]
    soft = (f[..., 0] - f[..., 2] < 78) & (f[..., 0] - f[..., 1] < 14) & (f.max(2) > 90) & ((yy > 352) & (xx > 250) | (yy > 392)); soft = cv2.morphologyEx(soft.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); p[soft > 0, 3] = 0
    n, l, st, _ = cv2.connectedComponentsWithStats(cv2.erode((p[..., 3] > 60).astype(np.uint8), np.ones((3, 3), np.uint8))); k = 1 + st[1:, 4].argmax(); p[..., 3] = np.where(cv2.dilate((l == k).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, p[..., 3], 0)
    a = (p[..., 3] > 60).astype(np.uint8); p[..., 3] = np.where(cv2.dilate(cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (7, 7))), np.ones((3, 3), np.uint8)) > 0, p[..., 3], 0)
    m = Man(768, 576); m.patch(p, (314, 428), (330, 462), 9); return m

# ---- frog
F_ = {
 "crouch": dict(B=[(258, 424, 72), (318, 392, 80), (380, 356, 76)], H=(390, 346, -4), fore=[(396, 436), (394, 466), (414, 484), (452, 488)], fore2=[(450, 430), (470, 466), (490, 486), (522, 488)], hind=[(330, 430), (218, 478), (330, 488)]),
 "leap": dict(B=[(262, 356, 60), (322, 296, 72), (380, 240, 68)], H=(394, 236, -16), fore=[(394, 318), (376, 372), (350, 396), (330, 412)], fore2=[(430, 300), (420, 356), (398, 384), (378, 400)], hind=[(272, 444), (190, 458), (130, 488)], hind2=[(300, 440), (220, 460), (164, 488)]),
 "fly": dict(B=[(262, 322, 58), (330, 292, 70), (396, 272, 68)], H=(410, 272, -4), fore=[(414, 348), (440, 398), (486, 408), (514, 418)], fore2=[(450, 332), (486, 376), (532, 380), (558, 388)], hind=[(204, 384), (122, 366), (50, 392)], hind2=[(232, 368), (150, 346), (78, 366)]),
 "land": dict(B=[(262, 312, 62), (326, 332, 74), (388, 356, 72)], H=(402, 352, 6), fore=[(402, 420), (420, 456), (442, 484), (480, 488)], fore2=[(452, 412), (480, 452), (504, 482), (540, 488)], hind=[(300, 400), (206, 398), (160, 446)], hind2=[(328, 404), (236, 406), (192, 452)]),
 "croak": dict(B=[(262, 408, 78), (318, 356, 88), (384, 300, 84)], H=(390, 296, -6), fore=[(390, 380), (388, 436), (414, 482), (452, 488)], fore2=[(450, 400), (466, 450), (490, 486), (520, 488)], hind=[(318, 428), (226, 478), (338, 488)], sack=1)}
F_.update({"joy-1": dict(F_["crouch"], shut=1), "joy-2": dict(F_["leap"], shut=1, fore=[(424, 320), (470, 300), (500, 270), (516, 250)], fore2=[(452, 296), (506, 270), (536, 236), (552, 216)]),
 "joy-3": dict(B=[(272, 330, 60), (332, 284, 72), (388, 240, 68)], H=(402, 236, -8), fore=[(426, 316), (478, 312), (512, 286), (530, 266)], fore2=[(452, 290), (512, 284), (552, 254), (570, 234)], hind=[(216, 402), (134, 392), (84, 440)], hind2=[(300, 420), (246, 456), (300, 486)], shut=1), "joy-4": dict(F_["land"], shut=1)})
def frog(P):
    m = Man(704, 576); C, D = (150, 192, 134), (120, 162, 106); B = P["B"]; hip, chest = B[0], B[2]
    def toes(p, q, c, k=1.): u = np.array(q, float) - p; u /= np.hypot(*u) + 1e-6; n = np.array([-u[1], u[0]]); [m.chain([(*q, 7), (*(np.array(q) + (u * 20 + n * s * 11) * k), 6)], c) for s in (-1, 0, 1)]
    def hind(k, c, dx=0): m.chain([(*k[0], 20), (*k[1], 13)], c); toes(k[1], k[2], c); m.chain([(*k[1], 13), (*k[2], 9)], c); m.chain([(hip[0] - 6 + dx, hip[1] + 18, 48), (*k[0], 30 if "hind2" in P else 40)], c, smooth=False)
    def fore(k, c, dx=0): toes(k[2], k[3], c, .8); m.chain([(chest[0] + 2 + dx, chest[1] + 40, 26), (*k[0], 20), (*k[1], 15), (*k[2], 12), (*k[3], 9)], c)
    fore(P["fore2"], D, 30); "hind2" in P and hind(P["hind2"], D, 20); m.chain(B, C); m.chain([(B[1][0] + 30, B[1][1] + 44, 42), (chest[0] + 26, chest[1] + 36, 44)], CREAM, ink=0)
    if P.get("sack"): m.dot(478, 326, 52, (250, 240, 214), 48, ink=2.2)
    x, y, t = P["H"]; m.patch(part("frog", MASK["frog"], P.get("shut")), (390, 296), (x, y), t); fore(P["fore"], C); hind(P["hind"], C); return m

LOOK = dict(
 hedgehog="the same baby hedgehog as in image 2: the same coat of soft blunt tufts, cream face, {eye}, small black nose, round brown ear; exactly four short brown legs with round soft paws",
 squirrel="the same baby red squirrel as in image 2: the same round head with tufted ears, {eye}, small smile, slim rust-orange body, cream-white chest and belly, one big fluffy tail with a soft fluffy outline; exactly two front legs and two hind legs with soft paws",
 snail="the same baby snail as in image 2: the same honey-brown shell, smooth warm cream-olive body, {eye}, small smile, two long feelers with round ends",
 frog="the same baby frog as in image 2: the same big round head, {eye}, gentle closed smile, matt fresh leaf-green skin, cream-white throat and belly; exactly two slim front legs and two long hind legs, small rounded toes")
WHO = dict(hedgehog="a baby hedgehog with a soft brush of a coat, cream face and {eye}", snail="a baby snail", frog="a tiny baby frog with {eye}", squirrel="a baby red squirrel with {eye}")
OPEN, SHUT = "big round dark friendly eye", "the eye gently closed, one happy curved dark line"
SAY = {"run": "It runs, the legs are wide apart in the middle of a step.", "carry": "It walks and carries one small red apple with a leaf on top of its back.", "happy": "It lifts its nose, happy.", "joy": "It hops for joy.", "curl": "It has rolled itself up into one soft round ball of tufts: the legs are hidden, only the sleeping face with its closed eye peeps out.", "leap": "It jumps up steeply, the hind legs stretched down and back to the toes.",
 "fly": "It flies through the air, body long and level.", "climb": "It climbs straight up, belly to the right, nose up, all paws reach to the right as if to a tree; the tree itself is not drawn.", "nibble": "It sits upright and nibbles a small brown nut held in both front paws.", "crawl": "It crawls.", "hide": "The snail hides inside its shell: no head, no feelers, only the shell standing on the ground with a narrow soft edge of the body below.",
 "crouch": "It crouches low before a jump.", "land": "It lands on its front legs, the hind legs still folded in the air.", "croak": "It sings: the round pale throat bubble under the chin is blown up, mouth closed."}
PROMPT = ("Image 1 is a rough mannequin sketch of a baby animal. Image 2 shows how this animal really looks. Paint image 1 as a finished drawing of {}. {} Exactly the pose of the sketch: the head, the body and every leg and paw at the same place, with the same angle and the same size as in image 1, seen from the side, facing right. "
 "Thin delicate dark-brown ink lines, soft transparent watercolour washes, no claws, no teeth. The background is one completely flat even plain lilac colour #C8A8F0 everywhere, no ground, no shadow, no light, nothing else.")
# where the calm picture is too much like the pose the painter copies it instead of the sketch: there it gets the sketch alone
ALONE = os.environ.get("ALONE", "hedgehog snail frog squirrel").split()
FINISH = ("This is an unfinished drawing of {}. {} {} already finished and stays exactly as it is. The flat coloured parts are still a rough sketch: paint them as finished parts of the same drawing, each at exactly the same place, with the same angle, length and outline as in the sketch: {}. "
 "Thin delicate dark-brown ink lines, soft transparent watercolour washes, no claws, no teeth. The background is one completely flat even plain lilac colour #C8A8F0 everywhere, no ground, no shadow, no light, nothing else.")
REST = dict(hedgehog=("The head with the furry back is", "the four short brown legs, soft and a little furry, with small round paws, each leg in its own step, and the soft cream belly"), snail=("The shell is", "the smooth soft cream-olive body"),
 frog=("The head is", "the smooth matt leaf-green back and legs in the same soft green watercolour as the head, with gentle light and shade, the cream-white belly, the small rounded toes"),
 squirrel=("The head is", "the slim body in soft rust-orange fur like the head, with fine fur strokes, the cream-white belly, the legs of the same rust-orange fur right down to the small soft round paws, and the big fluffy bushy tail of long soft rust-orange hair with a light tip"))
ALL = dict(hedgehog=(hedgehog, HEDGE, {"curl": curl}), squirrel=(squirrel, S_, {}), snail=(snail, SNAIL, {"hide": hide}), frog=(frog, F_, {}))
if __name__ == "__main__":
    n = sys.argv[2]; fn, T, X = ALL[n]; only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(T) + list(X); J = []
    look = f"{K}/raw/{n}-calm.png"; look = look if os.path.exists(look) else f"{K}/in/calm-{n}.png"; ImageOps.contain(Image.open(look).convert("RGB"), (512, 512)).save(f"{K}/in/{n}-look.png")
    for p in only: m = X[p]() if p in X else fn(T[p]); m.done().save(f"{K}/in/{n}-{p}.png"); s = p not in X and isinstance(T[p], dict) and T[p].get("shut"); J.append(dict(id=f"{n}-{p}", w=m.w, h=m.h, seed=11, ref=[f"{K}/in/{n}-{p}.png"] + [f"{K}/in/{n}-look.png"] * (n not in ALONE), prompt=(FINISH.format(WHO[n].format(eye=SHUT if s else OPEN), SAY[p.split("-")[0]], *REST[n]) if n in ALONE else PROMPT.format(LOOK[n].format(eye=SHUT if s else OPEN), SAY[p.split("-")[0]]))))
    json.dump(J, open(f"{K}/{n}.json", "w"), indent=1)
