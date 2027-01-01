"""The sister lets go of the pie, stands up, sits down; her empty stool; she turns round. Painted pictures -> frames on the canvas of sister/put-1, sit and stand.
python sisterposes.py <dir with raw sis-*.png> <../jobs/sister> <forest dir> [put-3 put-4 ...]"""
import os, sys
import numpy as np, cv2
from PIL import Image
from forestcut import matte
from sisterfree import pm, un, over, write
K = 880 / 1088
def load(f, dx, size, k=K, dy=0, hole=40):
    """cut from the wall and put on the old canvas: dx, dy in points of the canvas"""
    p = pm(matte(np.array(Image.open(f).convert("RGB")), hole=hole)); n, l, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 30).astype(np.uint8)); p *= cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3)))[..., None]
    c = p[..., :3] / np.maximum(p[..., 3:] / 255, .05); v = ((c[..., 2] > c[..., 1] + 14) & (c[..., 2] > c[..., 0] + 5) & (c.mean(2) > 75)).astype(np.uint8); p *= 1 - cv2.GaussianBlur(cv2.dilate(v, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .6)[..., None]   # nothing of hers is violet
    return cv2.warpAffine(cv2.GaussianBlur(p, (0, 0), .3), np.float32([[k, 0, dx], [0, k, dy]]), size, flags=cv2.INTER_AREA).clip(0, 255)
def old(O, n): return pm(np.array(Image.open(f"{O}/old-{n}.webp").convert("RGBA")))
def put3(R, O): return load(f"{R}/sis-put3-1.png", -20 * K, (640, 880))
def put4(R, O):
    """the painter set her feet together; she keeps standing where she stood, on the legs of put-1"""
    a = load(f"{R}/sis-put4-1.png", -51, (640, 880), K * .99, -14); q = old(O, "put-1"); yy = np.mgrid[:880, :640][0]; legs = q.copy(); legs[:624] = q[624:625]; legs[:596] = 0
    edge = np.array([np.max(np.where((a[:632, x, 3] > 128) & (a[:632, x, 0] > a[:632, x, 2] + 9))[0], initial=0) for x in range(640)]); edge = np.array([np.median(edge[max(0, x - 6):x + 7]) for x in range(640)]) + 3
    a *= np.clip(edge[None] + 1 - yy, 0, 1)[..., None]; return over(legs, a)
def down2(R, O): return load(f"{R}/sis-down2-1.png", -3 * K, (680, 880))
def area(pts, size=(680, 880), s=.7): m = np.zeros((size[1] * 4, size[0] * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.array(pts) * 4)], 255); return cv2.GaussianBlur(cv2.resize(m, size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), s)[..., None]
def down1(R, O):
    """she lowers herself on the stool: the painted body with the long skirt, under it the standing legs of put-1, behind her the stool"""
    k, dx, dy, u = 1.0726, 25, 13, 596 / 832; a = load(f"{R}/sis-down1c-put31.png", dx, (680, 880), k * u, dy); C = lambda pts: [(x * k + dx, y * k + dy) for x, y in pts]
    near = a * area(C([(0, 0), (600, 0), (600, 300), (446, 522), (430, 543), (403, 481), (376, 486), (364, 518), (342, 570), (314, 600), (299, 614), (230, 640), (0, 640)]))
    front = wood(C([(376, 440), (402, 470), (444, 522), (449, 558), (447, 592), (432, 603), (412, 600), (394, 607), (372, 603), (350, 612), (326, 606), (326, 560)]), (84, 62, 54), (3, 20), 12)
    shade = area(C([(376, 484), (403, 479), (420, 520), (412, 606), (326, 612), (342, 570), (364, 518)]), s=9); front[..., :3] *= 1 - .2 * shade; fold = area(C([(424, 528), (427, 528), (431, 600), (428, 600)]), s=.5) * .6; front[..., :3] *= 1 - fold
    far = a * area(C([(290, 540), (362, 522), (380, 560), (394, 598), (380, 640), (290, 640)]))
    q = old(O, "put-1"); legs = q.copy(); legs[:624] = q[624:625]; legs[:605] = 0; legs = cv2.warpAffine(legs.astype(np.float32), np.float32([[1, 0, 218], [0, 1, 0]]), (680, 880))
    return over(over(over(over(stool(R, O), far), legs), front), near).astype(np.float32)
Z = 4
def wood(pts, col, grain, seed=1):
    """one flat side of a board: colour, a few fine streaks along the grain (x, y), dark pencil outline"""
    m = np.zeros((880 * Z, 680 * Z), np.uint8); P = np.int32(np.array(pts) * Z); cv2.fillPoly(m, [P], 255); o = np.zeros((880 * Z, 680 * Z, 3), np.float32) + np.array(col, np.float32); r = np.random.default_rng(seed); g = np.array(grain, float); g /= np.hypot(*g); n = np.array((-g[1], g[0])); c = np.mean(pts, 0); R = np.ptp(pts, 0).max()
    for _ in range(int(R * 1.2)): k = r.uniform(.84, 1.12); a = c + n * r.uniform(-R / 2, R / 2) + g * r.uniform(-R, R); b = a + g * r.uniform(8, 34) + n * r.uniform(-.6, .6); cv2.line(o, tuple(int(v * Z) for v in a), tuple(int(v * Z) for v in b), tuple(float(v) * k for v in col), int(r.integers(2, 6)), cv2.LINE_AA)
    o = cv2.GaussianBlur(o, (0, 0), 1.6); ln = np.zeros_like(m); cv2.polylines(ln, [P], True, 255, 6, cv2.LINE_AA); l = ln[..., None] / 255.; o = o * (1 - l) + np.array((30, 22, 20)) * l; a = np.maximum(m, ln)[..., None].astype(np.float32); return cv2.resize(np.dstack([o * a / 255, a]), (680, 880), interpolation=cv2.INTER_AREA).astype(np.float32)
def stool(R, O):
    """the stool of `sit`: what is seen of it stays as painted, what the sister covers is drawn on in the same wood"""
    q = old(O, "sit"); D, M = (98, 72, 62), (110, 80, 67); o = np.zeros_like(q)
    for w in (wood([(326, 570), (338, 568), (396, 781), (386, 777)], D, (17, 60), 2), wood([(338, 568), (347, 570), (407, 774), (396, 781)], M, (17, 60), 3), wood([(297, 586), (334, 574), (336, 590), (298, 604)], D, (70, -25), 4),
              wood([(150, 544), (222, 518), (363, 553), (290, 578)], (106, 78, 67), (140, 34), 5), wood([(290, 578), (363, 553), (363, 568), (290, 589)], M, (73, -25), 6), wood([(271, 586), (285, 588), (285, 660), (271, 660)], M, (1, 60), 7), wood([(285, 588), (298, 589), (299, 660), (285, 660)], M, (1, 60), 8), wood([(150, 544), (290, 578), (290, 589), (150, 560)], M, (140, 32), 9)): o = over(o, w)
    keep = np.zeros((880, 680), np.uint8)
    for k in ([(140, 536), (184, 522), (188, 535), (196, 548), (212, 558), (235, 565), (258, 572), (270, 580), (278, 592), (288, 606), (302, 618), (306, 640), (306, 820), (128, 820), (128, 560)], [(298, 650), (350, 664), (357, 668), (361, 683), (298, 722)]): cv2.fillPoly(keep, [np.int32(k)], 255)
    return over(o, q * (cv2.GaussianBlur(keep, (0, 0), 1.1)[..., None] / 255.)).astype(np.float32)
def turn(k):
    """1 the head looks at us already, 2 she steps, seen from the front, 3 she steps to the left; then `free`, mirrored round the foot point"""
    def make(R, O):
        front = f"{R}/sis-front-1.png"
        if k == 2: return load(front, -4, (506, 880), K, -5, 8)
        if k == 3: p = pm(np.array(Image.open(f"{sys.argv[3]}/sister/free-8.webp").convert("RGBA"))); return cv2.warpAffine(p, np.float32([[-1, 0, 2 * 261], [0, 1, 0]]), (506, 880))
        import sisterfree as sf
        L = sf.layers(f"{R}/sis-free-1.png"); a = sf.pose(L, 0, 0); h = np.roll(load(front, 0, (640, 1088), 1), -6, 1); yy, xx = np.mgrid[:1088, :640]; dark = (h[..., :3].max(2) < 78) & (h[..., 3] > 0); dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0; n, l, st, _ = cv2.connectedComponentsWithStats((dark & (yy < 300)).astype(np.uint8)); dark = l == 1 + st[1:, 4].argmax(); dark[206:] &= (xx[206:] < 284) | (xx[206:] > 352)
        m = (yy < 206) | (yy < 252) & dark & ((xx < 296) | (xx > 340)) & (xx < 392 - np.clip(yy - 226, 0, 99) * .5); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; g = np.zeros((1088, 640), np.uint8); cv2.fillPoly(g, [np.int32([(0, 0), (639, 0), (639, 203), (0, 203)])], 255)
        a = a * (1 - cv2.GaussianBlur(g, (0, 0), 1)[..., None] / 255.); z = np.zeros((1088 * 4, 640 * 4), np.uint8)   # the hair on her back joins the turned head
        for k_ in ([(246, 96), (238, 120), (229, 150), (224, 176), (219, 200), (216, 222), (214, 240), (226, 240), (262, 214), (262, 96)], [(338, 190), (385, 190), (384, 236), (362, 238), (351, 231), (345, 210)]): cv2.fillPoly(z, [np.int32(np.array(k_) * 4)], 255, cv2.LINE_AA)
        z = cv2.resize(z, (640, 1088), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; z[240:] = 0; a = over(a.astype(np.float32), np.dstack([z * 40, z * 41, z * 46, z * 255]).astype(np.float32)); q = over(a, (h * m).astype(np.float32)); return cv2.warpAffine(q, np.float32([[K, 0, -7 * K], [0, K, 0]]), (506, 880), flags=cv2.INTER_AREA).clip(0, 255)
    return make
MAKE = {"put-3": put3, "put-4": put4, "down-1": down1, "down-2": down2, "stool": stool, **{f"turn-{k}": turn(k) for k in (1, 2, 3)}}
if __name__ == "__main__":
    R, O, F = sys.argv[1:4]
    for n in sys.argv[4:] or MAKE: q = MAKE[n](R, O); write(un(q), f"{F}/sister/{n}.webp", q.shape[1]); print(n, os.path.getsize(f"{F}/sister/{n}.webp") // 1024, "KB")
