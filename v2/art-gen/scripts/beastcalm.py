"""Young, soft versions of the calm pictures: a mannequin with a bigger head and a rounder body, painted again. python beastcalm.py <work dir> : in/calm-*.png and calm.json"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageOps
from beastrig import *
from forestcut import matte
CREAM = (248, 241, 226)
def cutout(K, n, poly): p = matte(np.array(Image.open(f"{K}/raw/{n}.png").convert("RGB"))); m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); p[..., 3] = np.minimum(p[..., 3], m); return p
FACE = [(414, 232), (440, 206), (470, 214), (545, 202), (578, 250), (614, 262), (612, 294), (560, 320), (500, 335), (455, 332), (428, 290)]
def hedgehog(K):
    m = Man(768, 576); S, D = (226, 196, 150), (150, 112, 80); leg = lambda x, c, s=1: m.chain([(x, 420, 30), (x + 4, 455, 21), (x + 8, 472, 17), (x + 24 * s, 474, 14)], c)
    leg(498, (128, 96, 80)); leg(312, (128, 96, 80)); m.chain([(290, 398, 62), (400, 400, 62), (480, 385, 52)], CREAM)
    coat(m, [(262, 340, 112), (345, 322, 126), (425, 328, 104), (486, 316, 72)], S, D, line_y=lambda x: 418 - .10 * (x - 200)); leg(462, (160, 122, 100)); leg(266, (160, 122, 100)); m.patch(cutout(K, "hedgehog-base-1", FACE), (450, 290), (482, 352), 2, 1.22); return m
HEADS = [(398, 205), (390, 112), (404, 96), (452, 150), (468, 95), (494, 98), (505, 155), (548, 190), (578, 250), (552, 300), (500, 306), (445, 300), (408, 268)]
def squirrel(K):
    m = Man(768, 704); C, D = (214, 124, 66), (176, 96, 52); m.chain([(300, 590, 34), (222, 540, 58), (196, 430, 64), (214, 312, 70), (176, 214, 64), (108, 226, 34)], C)
    m.chain([(372, 590, 26), (430, 618, 14), (488, 618, 13)], D); m.chain([(430, 420, 20), (480, 458, 14), (520, 440, 14)], D); m.chain([(338, 530, 88), (374, 452, 76), (412, 388, 58)], C); m.chain([(432, 530, 40), (444, 460, 40), (450, 400, 34)], CREAM, ink=0)
    m.chain([(338, 560, 66), (376, 566, 52)], C); m.chain([(340, 614, 15), (440, 620, 13)], C); m.chain([(412, 424, 23), (452, 472, 15), (508, 450, 14)], C); m.patch(cutout(K, "squirrel-base-1", HEADS), (440, 280), (428, 352), 0, 1.25); return m
SHELL = [(118, 290), (130, 205), (195, 152), (280, 138), (365, 165), (428, 238), (464, 296), (460, 320), (380, 354), (300, 370), (275, 396), (215, 410), (155, 386)]
def snail(K):
    m = Man(768, 576); B, L = (222, 214, 180), (240, 234, 206); m.chain([(592, 318, 7), (612, 262, 6), (622, 226, 6)], B); m.dot(624, 218, 13, B, ink=2)
    m.chain([(92, 462, 5), (180, 448, 18), (320, 432, 34), (440, 418, 46), (528, 398, 50), (566, 350, 58)], B); m.chain([(120, 463, 3), (320, 462, 5), (520, 452, 8)], L, ink=0);
    m.patch(cutout(K, "snail-base-1", SHELL), (300, 380), (314, 428), 0, 1.0); m.chain([(556, 308, 8), (556, 250, 7), (562, 212, 7)], B); m.dot(564, 203, 14, B, ink=2); m.eye(584, 342, 17); m.dot(556, 374, 14, (240, 190, 168), 9); m.line([(588, 376), (602, 383), (616, 374)], 2.6); return m
def frog(K, D=0):
    m = Man(704, 576); C, D, L = (142, 184, 104), (112, 152, 82), (168, 206, 126); m.chain([(450, 400, 24), (466, 450, 14), (490, 486, 11), (520, 488, 9)], D); m.chain([(330, 440, 40), (400, 470, 16)], D); m.dot(476, 152, 42, C, ink=2.2); m.eye(486, 150, 24, (222, 180, 92))
    m.chain([(262, 408, 78), (318, 356, 88), (384, 300, 84)], C); m.chain([(352, 424, 56), (414, 372, 58), (446, 306, 54)], CREAM, ink=0); m.chain([(392, 234, 88), (450, 238, 78)], C); m.chain([(420, 296, 24), (500, 284, 20)], CREAM, ink=0)
    m.dot(388, 150, 46, C, ink=2.2); m.chain([(392, 205, 50), (430, 210, 50)], C, ink=0); m.eye(394, 150, 29, (222, 180, 92)); m.line([(404, 262), (436, 283), (486, 284), (526, 258)], 3); m.dot(404, 244, 15, (238, 176, 150), 9); m.dot(512, 216, 2.6, INK); m.dot(498, 214, 2.6, INK)
    m.chain([(390, 380, 27), (388, 436, 16), (414, 482, 13), (452, 488, 9)], C); m.chain([(250, 430, 58), (318, 428, 40)], C); m.chain([(226, 478, 15), (300, 486, 12), (338, 488, 9)], C); return m
FLYHEAD = [(396, 352), (410, 318), (440, 300), (490, 240), (552, 250), (556, 292), (495, 320), (508, 380), (482, 410), (440, 414), (408, 402)]
def butterfly(K): m = Man(640, 640); m.chain([(412, 376, 34), (352, 424, 32), (300, 462, 22), (270, 486, 9)], (142, 112, 94)); m.line([(454, 312), (468, 284), (500, 262)], 2.2); m.dot(505, 257, 7, (150, 116, 100), 8, ink=1.5); m.patch(cutout(K, "butterfly-base-1", FLYHEAD), (440, 360), (440, 360)); return m
SAY = dict(hedgehog="a baby hedgehog standing on four short feet. Its coat is like a thick soft brush: many fine straw-brown hairs lying smoothly backwards, as in the sketch, with a calm rounded outline; soft blunt ends, not scales, not leaves, no sharp needles. Cream face with a big round dark friendly eye, rosy cheek, small black nose, small smile, round brown ear; short brown legs with round soft paws without claws",
 squirrel="a baby red squirrel sitting upright. Big round head, tufted ears, big dark friendly eye, small smile; a small slim fluffy body, thin short arms with both little paws held together on the chest, cream-white chest and belly, one big fluffy rust-orange tail standing in an S-curve behind the back with a soft fluffy outline and a rounded tip; soft paws without claws",
 snail="a baby garden snail. The same honey-brown shell with its spiral and stripes; a smooth soft warm cream-olive body whose flat foot lies straight on the ground; a smooth round head with a big round dark friendly eye, rosy cheek and a tiny smile; two long feelers with round ends",
 frog="a tiny baby frog sitting. Big round head, two big round dark friendly eyes with a thin golden ring and a soft light, rosy cheek, a closed gentle smile with the corner turned up; smooth matt fresh leaf-green skin, cream-white throat and belly, slim front legs, folded hind leg with a long foot, small rounded toes",
 butterfly="the little furry body of a butterfly without wings and without legs: a round furry brown head with a big friendly eye, rosy cheek, small smile and two thin feelers, and a slim rounded soft brown furry body that narrows to the lower left. Just this body, hanging in the air, no wings, no legs")
PROMPT = ("Image 1 is a rough flat mannequin sketch. Image 2 shows the real animal, its colours and the way it is painted. Paint image 1 as a finished drawing: {}. Exactly the pose, outline, place and proportions of the sketch in image 1, every part at the same place and of the same size. "
 "Thin delicate dark-brown ink lines, soft transparent watercolour washes with gentle paper light, like image 2. Gentle, friendly, no teeth, no claws. The background is one completely flat even plain lilac colour #C8A8F0 everywhere, no ground, no shadow, no light, nothing else.")
if __name__ == "__main__":
    K = os.path.abspath(sys.argv[1]); J = []
    for n in SAY:
        m = globals()[n](K); im = m.done(); im.save(f"{K}/in/calm-{n}.png"); ImageOps.contain(Image.open(f"{K}/raw/{n}-base-1.png").convert("RGB"), (448, 448)).save(f"{K}/in/{n}-base.png")
        J.append(dict(id=f"{n}-calm", w=m.w, h=m.h, seed=11, ref=[f"{K}/in/calm-{n}.png", f"{K}/in/{n}-base.png"], prompt=PROMPT.format(SAY[n])))
    json.dump(J, open(f"{K}/calm.json", "w"), indent=1)
