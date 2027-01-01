"""Friends at the tea table: cat, bunny, duck, chick sit, front paws or a wing at the edge of the table. python beasttea.py <work dir> <forest dir> <ref dir> : in/tea-*.png, tea.json
Head and back are cut from the finished calm frames (ref: forest-duck-sit.webp, forest-chick-sit.webp, kit-run-1.webp), only the front limbs are new. Same canvas and scale as those frames."""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from beastrig import *
K, F, R = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
def rgba(f, size=None): im = Image.open(f).convert("RGBA"); return np.array(im.resize(size, 3) if size else im)
def only(p, poly, drop=False): m = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); p = p.copy(); p[..., 3] = np.minimum(p[..., 3], 255 - m if drop else m); return p
def bunny():
    z = 704 / 560; m = Man(832, 704); Q = lambda *c: [tuple(round(v * z) for v in q) for q in c]; C, D, W = (190, 160, 132), (160, 132, 110), (248, 242, 232); p = rgba(f"{F}/bunny/sit.webp", (832, 704))
    p = only(p, Q((322, 372), (352, 348), (420, 384), (470, 384), (470, 520), (372, 520), (368, 470), (334, 440)), True)
    m.chain(Q((418, 352, 22), (470, 372, 15), (518, 352, 13), (532, 352, 14)), D); m.chain(Q((376, 320, 60), (366, 400, 54), (352, 452, 44)), W); m.chain(Q((352, 340, 50), (336, 420, 56)), C, ink=0); m.chain(Q((300, 496, 9), (380, 498, 10), (418, 496, 12)), C)
    m.patch(p, (0, 0), (0, 0), 0); m.chain(Q((366, 344, 30), (424, 388, 18), (486, 366, 14), (506, 364, 15)), C); return m
def duck():
    m = Man(592, 560); p = only(rgba(f"{R}/forest-duck-sit.webp"), [(0, 0), (592, 0), (592, 452), (330, 462), (200, 452), (0, 430)]); O, G, E = (222, 136, 52), (160, 150, 142), (128, 118, 112)
    for x, c in ((356, E), (322, O)): m.chain([(x, 520, 9), (x + 44, 528, 9), (x + 70, 524, 11)], O)
    m.chain([(372, 408, 24), (430, 436, 18), (482, 424, 12)], E); m.chain([(250, 470, 66), (330, 462, 72)], (244, 238, 226)); m.patch(p, (0, 0), (0, 74), 0)
    m.chain([(286, 408, 40), (350, 438, 30), (412, 446, 22), (456, 436, 12)], G); [m.chain([(420, 440, 9), (470 + 6 * k, 424 + 11 * k, 6)], G) for k in (0, 1, 2)]; return m
def chick():
    m = Man(528, 560); p = only(rgba(f"{R}/forest-chick-sit.webp"), [(0, 0), (528, 0), (528, 440), (330, 466), (200, 466), (0, 430)]); O, Y, E = (232, 146, 52), (246, 220, 110), (226, 192, 84)
    for x in (318, 280): m.chain([(x, 516, 9), (x + 46, 526, 8), (x + 72, 522, 10)], O)
    m.chain([(350, 380, 28), (420, 412, 20), (462, 402, 12)], E); m.patch(p, (0, 0), (0, 70), 0)
    m.chain([(206, 404, 42), (280, 420, 38), (350, 432, 26), (404, 424, 14)], Y); [m.chain([(370, 428, 10), (418 + 5 * k, 410 + 11 * k, 7)], Y) for k in (0, 1, 2)]; return m
def cat():
    m = Man(896, 704); W, O, D = (250, 244, 234), (236, 164, 98), (220, 208, 196); head = only(rgba(f"{R}/kit-run-1.webp"), [(528, 400), (532, 300), (556, 240), (600, 276), (650, 280), (718, 230), (726, 290), (752, 360), (764, 400), (738, 446), (690, 466), (640, 468), (590, 450), (556, 426)])
    m.chain([(286, 612, 24), (206, 616, 26), (150, 580, 27), (136, 520, 24), (152, 474, 20)], W); m.chain([(192, 616, 24), (168, 600, 24)], O, ink=0); m.chain([(138, 544, 23), (138, 514, 22)], O, ink=0)
    m.chain([(486, 420, 28), (556, 452, 19), (622, 430, 16), (642, 428, 19)], D); m.chain([(470, 616, 20), (520, 620, 19)], D)
    m.chain([(344, 548, 92), (380, 460, 78), (428, 386, 62)], W); m.chain([(292, 500, 26), (318, 450, 28)], O, ink=0); m.chain([(338, 412, 22), (372, 372, 22)], O, ink=0)
    m.patch(head, (645, 372), (484, 306), 0); m.chain([(376, 566, 62), (420, 586, 46)], W, smooth=False); m.chain([(400, 618, 21), (476, 620, 20)], W)
    m.chain([(428, 428, 36), (500, 482, 23), (572, 456, 18), (594, 452, 20)], W); return m
WHO = dict(bunny=(bunny, "a young brown hare", "head, ears, back and hind leg", "the two front legs with soft round paws, stretched forward and resting lightly on something in front of it, the cream-white chest and belly, the hind foot"),
 duck=(duck, "a mallard duck", "head, neck, back and tail", "the grey-brown feathered wing stretched forward like an arm with three soft feather tips, the pale belly, the two orange webbed feet pointing forward"),
 chick=(chick, "a fluffy yellow baby chick", "head, back and tail", "the small fluffy yellow wing stretched forward like an arm with three soft feather tips, the two little orange feet pointing forward"),
 cat=(cat, "a white kitten with orange patches", "head is", "the soft white furry body with orange patches on the back, the white tail with orange rings curled at the side, the folded hind leg, the two white front legs with round paws stretched forward and resting lightly on something in front of it"))
T = ("This is an unfinished drawing of {}, sitting upright and seen from the side. The {} already finished and {} exactly as {}. The flat coloured parts are still a rough sketch: paint them as finished parts of the same drawing, each at exactly the same place, with the same angle, length and outline as in the sketch: {}. "
 "Thin delicate dark-brown ink lines, soft transparent watercolour washes, fine fur or feather strokes, no claws, no teeth. No table, no cup. The background is one completely flat even plain lilac colour #C8A8F0 everywhere, no ground, no shadow, no light, nothing else.")
if __name__ == "__main__":
    J = []
    for n, (fn, who, done, rest) in WHO.items():
        m = fn(); m.done().save(f"{K}/in/tea-{n}.png"); one = done.endswith(" is"); J.append(dict(id=f"tea-{n}", w=m.w, h=m.h, seed=11, ref=[f"{K}/in/tea-{n}.png"], prompt=T.format(who, done if one else done + " are", "stays" if one else "stay", "it is" if one else "they are", rest)))
    json.dump(J, open(f"{K}/tea.json", "w"), indent=1)
