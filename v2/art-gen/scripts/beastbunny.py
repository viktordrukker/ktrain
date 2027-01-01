"""Mannequins of the baby hare. python beastbunny.py <work dir> [more] : writes in/bunny-<pose>.png, in/bunny-look.png and bunny.json
Poses follow design/mvp/research/motion.md, 4.1-4.6. The head and the ears are cut from the calm picture, so the face never changes."""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageOps
from beastrig import *
from forestcut import matte
W, H, G = 832, 704, 622; FUR, FAR, CREAM, TAIL = (200, 168, 136), (170, 138, 110), (247, 241, 230), (250, 247, 240)
HEAD = [(322, 228), (345, 206), (395, 203), (440, 220), (472, 270), (488, 305), (486, 335), (458, 357), (400, 360), (350, 352), (322, 326), (314, 290)]
NEAR = [(326, 226), (316, 205), (260, 105), (258, 60), (288, 54), (334, 102), (356, 155), (360, 214), (345, 240)]
AWAY = [(334, 112), (328, 75), (348, 60), (378, 72), (399, 130), (396, 210), (362, 212), (358, 155)]
def piece(rgba, poly): m = np.zeros(rgba.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); p = rgba.copy(); p[..., 3] = np.minimum(p[..., 3], m); return p
# body: hip, middle, chest, neck (x, y, radius); hind: knee, heel, toe; fore: elbow, wrist, paw; ears: turn of the near one, of the far one
POSE = {
 "hop-1": dict(body=[(305, 528, 80), (378, 486, 78), (455, 512, 60), (488, 470, 46)], head=(500, 452, 4), ears=(-14, -10), hind=[(385, 560), (285, 604), (395, 612)], hind2=[(400, 565), (310, 604), (420, 612)], fore=[(452, 572), (474, 600), (494, 612)], fore2=[(482, 575), (508, 600), (528, 612)], tail=(222, 505)),
 "hop-2": dict(body=[(318, 478, 76), (404, 432, 72), (490, 396, 58), (528, 362, 44)], head=(540, 350, 0), ears=(-52, -46), hind=[(352, 552), (244, 560), (304, 614)], hind2=[(376, 552), (272, 562), (332, 614)], fore=[(502, 478), (548, 476), (566, 498)], fore2=[(532, 462), (580, 458), (598, 480)], tail=(240, 446)),
 "hop-3": dict(body=[(322, 404, 74), (410, 426, 70), (496, 462, 58), (534, 446, 44)], head=(546, 440, 14), ears=(-26, -20), hind=[(338, 498), (238, 486), (178, 560)], hind2=[(366, 498), (268, 490), (212, 564)], fore=[(492, 540), (506, 588), (526, 612)], fore2=[(540, 532), (572, 584), (594, 612)], tail=(250, 366)),
 "hop-4": dict(body=[(348, 446, 76), (424, 386, 72), (508, 430, 58), (542, 418, 44)], head=(554, 408, 6), ears=(-4, 0), hind=[(440, 518), (356, 566), (462, 592)], hind2=[(450, 518), (370, 564), (478, 590)], fore=[(524, 530), (528, 588), (548, 612)], fore2=[(552, 528), (560, 584), (580, 610)], tail=(264, 430)),
 "crouch": dict(body=[(300, 544, 74), (374, 530, 72), (452, 538, 56), (486, 498, 44)], head=(498, 478, -12), ears=(6, 8), hind=[(388, 566), (280, 606), (390, 613)], hind2=[(404, 570), (306, 606), (416, 613)], fore=[(452, 590), (480, 606), (502, 614)], fore2=[(484, 590), (514, 606), (536, 614)], tail=(222, 528)),
 "leap": dict(body=[(330, 452, 72), (396, 376, 70), (456, 300, 56), (482, 262, 44)], head=(492, 250, -18), ears=(-44, -38), hind=[(318, 548), (234, 562), (206, 618)], hind2=[(330, 546), (250, 562), (224, 618)], fore=[(484, 388), (528, 368), (550, 388)], fore2=[(508, 368), (552, 346), (574, 366)], tail=(254, 450)),
 "fly": dict(body=[(318, 440, 74), (402, 402, 72), (490, 412, 58), (526, 384, 44)], head=(538, 374, 0), ears=(-44, -36), hind=[(316, 532), (214, 524), (142, 552)], hind2=[(330, 528), (232, 518), (162, 542)], fore=[(540, 478), (592, 488), (620, 502)], fore2=[(560, 456), (616, 462), (644, 474)], tail=(238, 420)),
 "land": dict(body=[(338, 314, 72), (416, 374, 70), (488, 440, 57), (524, 430, 44)], head=(536, 426, 10), ears=(4, 8), hind=[(366, 408), (262, 392), (216, 466)], hind2=[(394, 410), (292, 400), (250, 474)], fore=[(528, 532), (560, 582), (584, 612)], fore2=[(556, 522), (590, 574), (616, 606)], tail=(262, 284)),
}
SIT = dict(hind=[(398, 556), (300, 604), (408, 613)], hind2=[(414, 560), (326, 604), (434, 613)], tail=(238, 520))
MORE = {
 "listen": dict(SIT, body=[(322, 540, 76), (356, 452, 68), (384, 368, 54), (396, 326, 43)], head=(404, 312, -4), ears=(10, 16), fore=[(432, 420), (466, 444), (474, 468)], fore2=[(456, 408), (492, 430), (500, 454)]),
 "wash-1": dict(SIT, body=[(318, 542, 78), (356, 470, 70), (404, 410, 56), (424, 372, 45)], head=(434, 356, 8), ears=(-12, -6), fore=[(470, 452), (534, 420), (558, 376)], fore2=[(500, 446), (566, 410), (584, 366)]),
 "wash-2": dict(SIT, body=[(318, 542, 78), (360, 474, 70), (412, 420, 56), (434, 384, 45)], head=(444, 368, 24), ears=(4, 10), fore=[(486, 440), (560, 388), (556, 332)], fore2=[(514, 436), (592, 388), (590, 340)], shut=1),
 "scratch-1": dict(SIT, body=[(322, 540, 78), (386, 484, 70), (452, 466, 56), (482, 432, 45)], head=(490, 416, 20), ears=(-34, -2), hind=[(436, 506), (420, 446), (494, 372)], fore=[(470, 536), (476, 588), (496, 613)], fore2=[(500, 536), (512, 586), (532, 613)], shut=1, over=1),
 "scratch-2": dict(SIT, body=[(322, 540, 78), (386, 484, 70), (452, 466, 56), (482, 434, 45)], head=(490, 419, 23), ears=(-40, -4), hind=[(430, 512), (408, 458), (478, 390)], fore=[(470, 536), (476, 588), (496, 613)], fore2=[(500, 536), (512, 586), (532, 613)], shut=1, over=1),
 "joy-1": dict(POSE["crouch"], ears=(-8, -4), shut=1),
 "joy-2": dict(body=[(330, 436, 72), (400, 364, 70), (466, 292, 56), (494, 254, 44)], head=(504, 242, -16), ears=(-40, -34), hind=[(330, 536), (240, 548), (210, 610)], hind2=[(358, 530), (272, 552), (246, 610)], fore=[(526, 350), (580, 320), (606, 306)], fore2=[(550, 328), (604, 292), (630, 276)], tail=(252, 430)),
 "joy-3": dict(body=[(336, 358, 73), (412, 372, 70), (486, 348, 57), (520, 312, 44)], head=(530, 300, -14), ears=(-24, -16), hind=[(306, 458), (196, 430), (126, 378)], hind2=[(334, 462), (226, 446), (158, 398)], fore=[(546, 408), (600, 384), (626, 370)], fore2=[(564, 384), (620, 352), (646, 334)], tail=(258, 314), shut=1),
 "joy-4": dict(body=[(330, 408, 74), (410, 364, 72), (492, 384, 58), (528, 360, 44)], head=(540, 350, 4), ears=(2, 8), hind=[(414, 476), (322, 506), (410, 548)], hind2=[(440, 472), (352, 508), (438, 542)], fore=[(540, 450), (590, 470), (618, 490)], fore2=[(560, 430), (612, 446), (640, 462)], tail=(248, 388), shut=1),
 "joy-5": dict(POSE["land"]),
 "joy-6": dict(POSE["hop-1"], ears=(8, 14), shut=1),
}
SAY2 = {"listen": "It stands upright on its hind feet like a little post and listens: the chest upright, both front paws hanging softly at the chest, the ears straight up.",
 "wash-1": "It sits upright and washes: both front paws are lifted together to its mouth.", "wash-2": "It sits upright and washes its face: both front paws together rub its cheek and nose, the head is bent down, the eye is closed, calm curved lash line.",
 "scratch-1": "It sits and scratches its ear with one long hind foot: the near hind leg is lifted, its foot is at the cheek behind the eye, the head is bent towards the foot, the eye is closed with pleasure; the other hind foot lies flat on the ground.",
 "scratch-2": "It sits and scratches its cheek with one long hind foot: the near hind leg is lifted, its foot is at the cheek, the head is bent towards the foot, the eye is closed with pleasure; the other hind foot lies flat on the ground.",
 "joy-1": "It crouches full of joy before a jump, the eye closed in a happy curved line.", "joy-2": "It leaps up for joy: the body rises steeply, the front paws are stretched forward and up, both long hind legs stretch down and back.",
 "joy-3": "High in the air it kicks both hind legs out far behind itself for joy, the back is curved like a small boat, the eye is closed in a happy curved line.", "joy-4": "High in the air, its back arched, hind legs folded, front paws forward, the eye closed in a happy curved line.",
 "joy-5": "It comes down: the body slopes down to the right, both front legs reach straight to the ground, the hind legs are folded in the air behind, higher than the head.", "joy-6": "It has landed, gathered like a ball, ears up, the eye closed in a happy curved line."}
def draw(P, parts):
    m = Man(W, H); B = P["body"]; hip, chest = B[0], B[2]; head, near, away = parts[3 if P.get("shut") else 0], parts[1], parts[2]; hx, hy, ht = P["head"]; c, s = np.cos(np.deg2rad(ht)), np.sin(np.deg2rad(ht))
    at = lambda p: (hx + (p[0] - 345) * c - (p[1] - 345) * s, hy + (p[0] - 345) * s + (p[1] - 345) * c)
    def hind(k, col, dx=0): h = (hip[0] + 8 + dx, hip[1] + 14); m.chain([(*k[0], 24), (*k[1], 14)], col); m.chain([(*k[1], 14), (*k[2], 13)], col); m.chain([(*h, 62), (*k[0], 30)], col, smooth=False)
    def fore(k, col, dx=0): m.chain([(chest[0] + 6 + dx, chest[1] + 22, 30), (*k[0], 20), (*k[1], 14), (*k[2], 15)], col)
    hind(P["hind2"], FAR, 20); fore(P["fore2"], FAR, 24); m.chain([(*P["tail"], 31), (P["tail"][0] + 14, P["tail"][1] + 6, 28)], TAIL); m.chain(B, FUR)
    low = [(x + (16 if i == 2 else 0), y + r * .52, r * .42) for i, (x, y, r) in enumerate(B[1:3])]; m.chain(low + [(B[3][0] + 14, B[3][1] + 24, 22)], CREAM, ink=0)
    fore(P["fore"], FUR); P.get("over") or hind(P["hind"], FUR)
    m.patch(away, (378, 212), at((378, 212)), P["ears"][1] + ht); m.patch(near, (342, 224), at((342, 224)), P["ears"][0] + ht); m.patch(head, (345, 345), (hx, hy), ht); P.get("over") and hind(P["hind"], FUR); return m.done()
PROMPT = ("Image 1 is a rough mannequin sketch of a baby hare in motion. Image 2 shows how this baby hare really looks. Paint image 1 as a finished drawing of the same baby hare: exactly the pose of the sketch, the head, both ears, the back, the tail and every leg and paw at the same place, with the same angle and the same size as in the sketch. {} "
          "The same young hare as in image 2: the same round head and friendly eye, pink nose, closed smiling mouth, ears with dark tips, warm light-brown fur, cream-white chest and belly, round white fluffy tail. Exactly two front legs and two long hind legs with soft paws, no claws. Thin delicate dark-brown ink lines, soft transparent watercolour with gentle fur strokes. Flat even plain lilac background of colour #C8A8F0, no ground, no shadow, nothing else.")
SEED = {"hop-4": 13, "leap": 12, "fly": 12}
SAY = {"hop-1": "It is gathered like a ball, the long hind feet flat under the body.", "hop-2": "It pushes off from the ground with both stretched hind feet, heels lifted; the chest rises, the front paws are tucked under the chest, the ears blow back.",
 "hop-3": "It has landed on its two front paws; the rump is higher than the shoulders, both long hind legs are in the air behind it.", "hop-4": "It stands on both straight front paws, its back is humped high, and both hind legs are folded together under the belly: the two long hind feet, side by side, hang just above the ground and point forward. No leg points backwards, no leg is stretched.",
 "crouch": "It crouches low before a jump and looks up.", "leap": "It jumps up steeply: the body rises, both long hind legs side by side are stretched down and back to the toes, no leg steps forward, the front paws are tucked to the chest, the ears blow back.",
 "fly": "It flies through the air, body level, front paws reaching forward, both hind legs together stretched far back.", "land": "It comes down: the body slopes down to the right, both front legs reach straight to the ground, the hind legs are folded in the air behind, higher than the head."}
def parts_of(raw): r = matte(np.array(Image.open(raw).convert("RGB"))); return [piece(r, p) for p in (HEAD, NEAR, AWAY)]
if __name__ == "__main__":
    K = os.path.abspath(sys.argv[1]); more = len(sys.argv) > 2; parts = parts_of(f"{K}/raw/bunny-base-1.png"); J = []; say = dict(SAY, **SAY2)
    parts.append(parts_of(f"{K}/raw/bunny-blink.png")[0] if more and os.path.exists(f"{K}/raw/bunny-blink.png") else parts[0])
    ImageOps.contain(Image.open(f"{K}/raw/bunny-base-1.png").convert("RGB"), (512, 512)).save(f"{K}/in/bunny-look.png")
    for n, P in (MORE if more else POSE).items(): p = f"{K}/in/bunny-{n}.png"; draw(P, parts).save(p); J.append(dict(id=f"bunny-{n}", w=W, h=H, seed=SEED.get(n, 11), ref=[p, f"{K}/in/bunny-look.png"], prompt=PROMPT.format(say[n])))
    json.dump(J, open(f"{K}/bunny{'-more' * more}.json", "w"), indent=1)
