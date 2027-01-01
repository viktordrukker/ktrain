"""Mannequins and jobs for the kitten (all his moves) and for Aya climbing. Words alone never give a wanted pose, so each moment is first
drawn as a coloured mannequin; the model paints it in the look of the second picture.
python gpu1figures.py <dir for mannequins> <kitten picture> <aya picture> <head source> : draws them all, prints nothing"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
SS = 2; LINE = (70, 52, 46); CREAM, CREAM2, APRI, APRI2, PINK = (250, 240, 224), (226, 208, 190), (236, 178, 122), (208, 150, 100), (232, 160, 156); BACK = (200, 168, 240)
GY = 650   # where his paws stand
# body: rump, middle of the back (lift), chest; head centre and tilt; paws as (x, y above the ground): front near, front far, hind near, hind far; tail points from the rump; eyes
K = {
 "run-1": ((330, 205), 12, (580, 215), (690, 290), -4, (770, 110), (730, 70), (165, 70), (205, 40), ((-90, 20), (-170, 50)), "o"),
 "run-2": ((340, 225), 0, (570, 180), (680, 245), 2, (660, 0), (610, 20), (190, 130), (230, 100), ((-80, 40), (-150, 90)), "o"),
 "run-3": ((360, 222), 36, (560, 172), (665, 238), 4, (575, 0), (600, 14), (300, 100), (326, 112), ((-70, 50), (-130, 110)), "o"),
 "run-4": ((395, 205), 62, (545, 205), (650, 280), 2, (640, 105), (662, 118), (500, 22), (526, 32), ((-70, 30), (-140, 70)), "o"),
 "run-5": ((385, 175), 48, (545, 222), (652, 307), -4, (690, 120), (712, 134), (520, 0), (494, 8), ((-80, 20), (-150, 40)), "o"),
 "run-6": ((350, 185), 20, (570, 235), (680, 320), -6, (745, 130), (722, 112), (320, 0), (292, 8), ((-90, 10), (-170, 20)), "o"),
 "crouch": ((350, 150), 10, (545, 110), (655, 175), 0, (600, 0), (560, 0), (420, 0), (385, 0), ((-90, 0), (-160, 40)), "o"),
 "leap": ((340, 210), 0, (530, 330), (620, 430), -22, (720, 440), (690, 400), (230, 20), (265, 0), ((-60, -40), (-120, -70)), "o"),
 "fly": ((330, 270), 14, (570, 285), (680, 360), -4, (760, 230), (720, 190), (200, 190), (235, 150), ((-80, 40), (-150, 90)), "o"),
 "land": ((350, 320), 10, (560, 205), (670, 245), 10, (650, 0), (605, 10), (300, 170), (340, 150), ((-60, 60), (-110, 120)), "o"),
 "stand": ((355, 190), 2, (560, 195), (660, 300), 0, (590, 0), (545, 0), (365, 0), (325, 0), ((-70, 70), (-50, 160)), "o"),
 "walk-1": ((355, 190), 2, (560, 195), (665, 292), 0, (665, 0), (500, 8), (300, 6), (410, 0), ((-75, 70), (-60, 160)), "o"),
 "walk-2": ((355, 194), 2, (560, 198), (665, 296), 0, (590, 0), (555, 45), (365, 40), (360, 0), ((-75, 70), (-50, 160)), "o"),
 "walk-3": ((355, 190), 2, (560, 195), (665, 292), 0, (500, 8), (665, 0), (410, 0), (300, 6), ((-75, 70), (-60, 160)), "o"),
 "walk-4": ((355, 194), 2, (560, 198), (665, 296), 0, (555, 45), (590, 0), (360, 0), (365, 40), ((-75, 70), (-50, 160)), "o"),
 "pet": ((355, 220), 34, (555, 170), (660, 245), -8, (590, 0), (550, 0), (365, 0), (325, 0), ((-20, 90), (-25, 210)), "-"),
 "meow": ((355, 190), 2, (560, 200), (655, 320), -14, (590, 0), (545, 0), (365, 0), (325, 0), ((-70, 70), (-50, 160)), "m"),
 "joy-1": ((365, 190), 6, (560, 205), (655, 318), -10, (650, 95), (545, 0), (365, 0), (325, 0), ((-40, 90), (-20, 200)), "^"),
}
def spline(P, n=40):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=i == len(P) - 3): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def tube(d, P, W, c, line=LINE):
    for g, col in ((4, line), (0, c)):
        for p, w in zip(P, W): r = w / 2 + g; d.ellipse([(p[0] - r) * SS, (p[1] - r) * SS, (p[0] + r) * SS, (p[1] + r) * SS], fill=col)
def knee(a, b, l0, l1, side):
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.hypot(*v); D = min(L, (l0 + l1) * .995); q = (l0 * l0 - l1 * l1 + D * D) / (2 * D); h = np.sqrt(max(0, l0 * l0 - q * q)); u = v / L; return a + u * q + np.array([u[1], -u[0]]) * h * side, a + u * D
def paw_leg(d, top, foot, lens, side, w, c):
    k, f = knee(top, foot, *lens, side); P = spline([top, k, f]); tube(d, P, np.linspace(w, w * .62, len(P)), c); tube(d, [f + (8, -2)], [w * .8], c)
def face(d, h, tilt, eyes):
    t = np.deg2rad(tilt); R = lambda x, y: (h + np.array([x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t)]) * 1.14) * SS
    for ex in (-58, 42):   # short rounded ears
        q = [tuple(R(ex + x, -62 + y)) for x, y in ((-32, 14), (-16, -48), (0, -58), (16, -46), (34, 14))]; d.polygon(q, fill=APRI); d.line(q, fill=LINE, width=8, joint="curve"); d.polygon([tuple(R(ex + x, -62 + y)) for x, y in ((-16, 6), (-2, -38), (16, 6))], fill=PINK)
    E = lambda x, y, rx, ry, c, l=0: d.polygon([tuple(R(x + rx * np.cos(a), y + ry * np.sin(a))) for a in np.linspace(0, 2 * np.pi, 48)], fill=c)
    E(0, 0, 98, 86, LINE); E(0, 0, 94, 82, CREAM); d.polygon([tuple(R(94 * np.cos(a), 82 * np.sin(a))) for a in np.linspace(np.pi * 1.1, np.pi * 1.9, 30)] + [tuple(R(20, -14))], fill=APRI); E(34, 32, 40, 26, (255, 250, 242))
    for ex in (-10, 58):
        if eyes in "om": E(ex, 2, 17, 21, LINE); E(ex, 3, 14, 18, (126, 156, 128)); E(ex + 1, 4, 8, 12, (40, 34, 34)); E(ex + 5, -5, 5, 5, (255, 255, 255))
        else: s = 1 if eyes == "-" else -1; d.line([tuple(R(ex + x, 4 + s * (8 - x * x / 22))) for x in range(-15, 16, 3)], fill=LINE, width=9)
    E(36, 22, 8, 6, PINK); (E(36, 42, 11, 9, (190, 110, 108)) if eyes == "m" else d.line([tuple(R(x, y)) for x, y in ((22, 34), (29, 38), (36, 33), (43, 38), (50, 34))], fill=LINE, width=5))
HEAD = None
def cut_head(path):
    """his painted head with both ears, whiskers left out; centre of the face at (190, 205) of a 400 x 400 piece"""
    global HEAD; import cv2; from forestcut import matte
    f = np.array(Image.open(path).convert("RGB")); a = matte(f); m = np.zeros(f.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32([(520, 110), (570, 108), (640, 150), (700, 108), (748, 108), (752, 190), (772, 262), (772, 300), (756, 340), (710, 384), (640, 392), (560, 372), (515, 330), (506, 260), (510, 190)])], 255); a[..., 3] = np.minimum(a[..., 3], cv2.GaussianBlur(m, (0, 0), 3)); a = np.pad(a, ((40, 40), (40, 40), (0, 0))); HEAD = Image.fromarray(a[102:502, 488:888])
def cat(P):
    (rx, ry), lift, (cx, cy), (hx, hy), tilt, fn, ff, hn, hf, tail, eyes = P; im = Image.new("RGB", (960 * SS, 768 * SS), BACK); d = ImageDraw.Draw(im); g = lambda p: np.array([p[0], GY - p[1]], float); rump, chest = g((rx, ry)), g((cx, cy)); mid = (rump + chest) / 2 - (0, lift); s = np.hypot(*(chest - rump)); F = (78, 74); H = (88, 92)
    up = lambda p: g(p) - (0, 14)
    paw_leg(d, chest + (4, 20), up(ff), F, 1, 54, CREAM2); paw_leg(d, rump + (14, 14), up(hf), H, -1, 66, CREAM2)
    T = spline([rump + (-30, -14)] + [rump + (-30 + x, -14 - y) for x, y in tail]); tube(d, T, np.linspace(44, 56, len(T)), APRI); n = len(T) * 3 // 4; dot = lambda P, r, c: [d.ellipse([(p[0] - r) * SS, (p[1] - r) * SS, (p[0] + r) * SS, (p[1] + r) * SS], fill=c) for p in P]; dot(T[len(T) * 3 // 10:], 23, CREAM); dot(T[len(T) * 56 // 100: len(T) * 62 // 100], 23, APRI)
    B = spline([rump, mid, chest]); W = 158 - 12 * np.sin(np.linspace(0, np.pi, len(B))); tube(d, B, W, CREAM); [d.ellipse([(p[0] - 46) * SS, (p[1] - 64) * SS, (p[0] + 46) * SS, (p[1] + 4) * SS], fill=APRI) for p in np.vstack([B[len(B) // 7: len(B) * 3 // 8], B[len(B) // 2: len(B) * 5 // 8]])]
    h = g((hx, hy)); N = spline([chest + (8, -10), (chest + h) / 2 + (0, -4), h + (-14, 10)]); tube(d, N, np.linspace(128, 118, len(N)), CREAM); q = (chest + (8, -10)); d.ellipse([(chest[0] - 64) * SS, (chest[1] - 64) * SS, (chest[0] + 64) * SS, (chest[1] + 64) * SS], fill=CREAM)
    paw_leg(d, rump + (4, 22), up(hn), H, -1, 76, CREAM); paw_leg(d, chest + (-8, 26), up(fn), F, 1, 58, CREAM); 
    if HEAD is None: face(d, h, tilt, eyes); return im.resize((960, 768), Image.LANCZOS)
    im = im.resize((960, 768), Image.LANCZOS).convert("RGBA"); q = HEAD.rotate(-tilt, Image.BICUBIC, center=(190, 205)).resize((345, 345), Image.LANCZOS); im.alpha_composite(q, (int(h[0] - 164), int(h[1] - 177))); return im.convert("RGB")
WALL = " The background is one completely flat, even, plain lilac colour #C8A8F0, no floor, no shadow, no gradient, nothing else. No text."
LIKE = ("He looks as in the second picture: the same very young soft kitten with a big round head, short rounded ears, cream-white fluffy fur, apricot head with a cream stripe down the forehead, exactly two apricot patches on the back and plain cream shoulders, belly and legs, fluffy tail with apricot and cream rings and a white tip, big round friendly grey-green eyes, a tiny pink nose, a small closed smiling mouth, no teeth, no claws, no collar. "
        "Natural kitten anatomy with exactly four legs, two front and two hind, soft round paws, one tail. Thin delicate dark-brown pencil lines, soft watercolour and gouache shading, as in the second picture.")
WHAT = {"run": "is running fast and happily to the right", "crouch": "is crouching low, ready to jump to the right", "leap": "is jumping up to the right, stretched long", "fly": "is flying through the air in a long leap to the right", "land": "is landing on his front paws after a leap to the right", "stand": "is standing and looking to the right",
        "walk": "is walking calmly to the right", "pet": "is being stroked: back arched with pleasure, tail straight up, eyes closed, smiling", "meow": "is standing and calling softly with a tiny open mouth, no teeth", "joy": "is happy, one front paw lifted, eyes closed in a smile"}
def kit_jobs(R, seeds):
    J = []
    for k, P in K.items():
        cat(P).save(f"{R}/kitten-{k}.png"); mood = {"-": " His eyes are gently closed with pleasure.", "^": " His eyes are closed in a happy smile.", "m": " His mouth is a tiny open o, without teeth."}.get(P[-1], "")
        J += [dict(id=f"kitten-{k}-{s}", w=960, h=768, steps=4, seed=s, ref=[f"ref/kitten-{k}.png"], prompt=f"This picture is a sketch of a kitten who {WHAT[k.split('-')[0]]}. Only his head is finished; the body, legs and tail are a rough mannequin of simple shapes. Finish the painting: keep the head exactly as it is, and paint the body, the legs and the tail as real soft kitten fur in the same drawing style as the head, in exactly the pose of the sketch: every leg, every paw, the back and the tail stay at the same place with the same angle. The joints become smooth natural anatomy, no circles and no tubes remain; two legs are on his near side and two on his far side, half hidden; all four legs are the same plain cream-white from top to paw, without any dark or grey fur; there are only these four paws in the picture and no other; the neck joins the head softly." + mood + " " + LIKE.replace("He looks as in the second picture: the same", "He is a").replace(", as in the second picture", ", as in the head") + WALL) for s in seeds]
    for k, t in {"sit": "He sits upright in side view facing right, front paws together, tail round his paws, looking ahead.", "scratch-1": "He sits in side view facing right and scratches himself behind the ear with one hind paw, head tilted towards the paw, eyes half closed.", "scratch-2": "He sits in side view facing right, one hind paw lifted beside his cheek, head tilted, eyes closed with pleasure.",
                 "wash-1": "He sits in side view facing right and holds one front paw in front of his mouth, eyes half closed, washing himself.", "wash-2": "He sits in side view facing right and wipes one front paw over his ear, head bent, eyes closed, washing himself.", "roll-1": "He lies on his back, playful, all four soft paws in the air, head to the right, eyes closed in a smile.", "roll-2": "He lies on his side, playful, belly to us, front paws reaching up to catch something, head to the right, happy round eyes."}.items():
        J += [dict(id=f"kitten-{k}-{s}", w=960, h=768, steps=4, seed=s, ref=["ref/kitten.png"], prompt="Edit this drawing. The same kitten in the same drawing style, the same size of the head, seen at his own height, in a new pose. " + t + " " + LIKE.replace("second picture", "picture") + WALL) for s in seeds]
    return J + [dict(id=f"kitten-blink-{s}", w=960, h=768, steps=4, seed=s, ref=[f"out:kitten-sit-{s}"], prompt="Edit this drawing. Both eyes of the kitten are gently closed: two soft thin dark curved lines, as when he blinks, calm and happy. Everything else stays exactly as it is: head, ears, fur, colours, body, tail, paws, size, place and the plain lilac background.") for s in seeds]

# ------------------------------------------------------------------ Aya climbs
from runpose import limb, leg, arm, rot, SKIN, Z, INK, GREEN, GREEN2, OCHRE, OCHRE2, BOOT, BOOT2
AW, AH = 832, 1216
# hip, lean; legs (thigh, shin, toe) near and far; arms (upper, fore) near and far; degrees from straight down, + is to the right; 180 is straight up
C = {
 "grab-1": ((415, 800), 6, (18, -24, 30), (-14, -40, 48), (186, 196), (150, 164)), "grab-2": ((415, 770), 4, (10, -14, 40), (-12, -30, 52), (188, 186), (152, 176)), "grab-3": ((415, 760), 0, (6, -8, 46), (-6, -14, 50), (188, 180), (154, 186)),
 "hang-1": ((465, 750), -13, (34, 8, 20), (20, -8, 30), (178, 170), (148, 172)), "hang-2": ((415, 760), 0, (8, -12, 44), (-4, -20, 50), (188, 180), (154, 186)), "hang-3": ((365, 750), 13, (-16, -46, 56), (-4, -34, 50), (200, 190), (164, 194)), "hang-4": ((415, 760), 0, (-2, -18, 48), (8, -10, 42), (188, 180), (154, 186)),
 "pull-1": ((415, 690), 3, (20, -24, 30), (-4, -30, 46), (214, 164), (128, 196)), "pull-2": ((415, 620), 6, (30, -36, 30), (-2, -34, 48), (240, 160), (104, 196)), "pull-3": ((420, 560), 16, (96, -6, 8), (0, -30, 48), (40, 30), (50, 40)), "pull-4": ((420, 700), 18, (64, -28, 2), (30, -50, 24), (16, 30), (44, 60)),
 "drop-1": ((410, 700), 0, (84, 2, 18), (78, -4, 20), (-24, -4), (30, 10)), "drop-2": ((420, 680), -8, (50, 4, 28), (40, -6, 34), (-50, -20), (60, 100)), "drop-3": ((415, 680), -2, (28, -20, 26), (-6, -44, 46), (-84, -104), (84, 108)), "drop-4": ((405, 790), 14, (78, -40, 2), (52, -58, 8), (-40, -10), (56, 84)),
 "swing-1": ((370, 700), 16, (-10, -52, 60), (6, -40, 50), (196, 172), (146, 186)), "swing-2": ((415, 720), 2, (30, -36, 36), (14, -50, 46), (192, 166), (146, 194)), "swing-3": ((465, 700), -14, (58, 12, 14), (44, 0, 20), (180, 160), (142, 184)),
}
def high(d, sh, a, b, c): e = rot(sh, 150, a); w = rot(e, 128, b); h = rot(e, 166, b); limb(d, w, h, 36, 40, SKIN); limb(d, sh, e, 68, 60, c); limb(d, e, w, 60, 46, c)
def aya(P, head):
    hip, lean, near, far, an, af = P; im = Image.new("RGB", (AW * Z, AH * Z), (212, 215, 220)); d = ImageDraw.Draw(im); hip = np.array(hip, float); t = np.deg2rad(lean); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262; over = lambda a: a[0] > 90
    high(d, neck + (52, 26), *af, OCHRE2) if over(af) and af[1] > 120 else arm(d, neck + (42, 34), *af, OCHRE2); leg(d, hip + (26, -4), *far, GREEN2, BOOT2); leg(d, hip + (-10, 0), *near, GREEN, BOOT); limb(d, neck + (0, 34), hip + (6, -34), 122, 118, OCHRE); L = lambda p, q, w, c: d.line([tuple(np.array(p) * Z), tuple(np.array(q) * Z)], fill=c, width=int(w * Z))
    L(neck + (34, 30), hip + (12, -18), 3, INK); L(neck + (14, 20), hip + (-46, -40), 22, INK); L(neck + (14, 20), hip + (-46, -40), 16, (128, 72, 52)); b = hip + (-104, 0); q = [b + v for v in ((-58, -66), (52, -46), (44, 70), (-70, 50))]; d.polygon([tuple(v * Z) for v in q], fill=(140, 76, 54)); d.line([tuple(v * Z) for v in q + q[:1]], fill=INK, width=8)
    if not over(an): arm(d, neck + (-34, 38), *an, OCHRE)
    im = im.resize((AW, AH), Image.LANCZOS).convert("RGBA"); layer = Image.new("RGBA", im.size); layer.paste(head, (int(neck[0] - 418), int(neck[1] - 304))); im.alpha_composite(layer)
    if over(an):    # the near arm goes up in front of her hair
        big = Image.new("RGBA", (AW * Z, AH * Z)); high(ImageDraw.Draw(big), neck + (-56, 34), *an, OCHRE); im.alpha_composite(big.resize((AW, AH), Image.LANCZOS))
    return im.convert("RGB")
def back(i):
    """up a trunk, from behind: hands and boots take turns; the second half is the first one mirrored in time"""
    a = 2 * np.pi * i / 6; u = np.sin(a); v = np.sin(a - .9); im = Image.new("RGB", (AW * Z, AH * Z), (212, 215, 220)); d = ImageDraw.Draw(im); hip = np.array([416 + 8 * u, 700.]); neck = np.array([416 + 14 * u, 440.])
    for s in (-1, 1):
        k = v * s; knee_ = hip + (s * (96 + 22 * k), 120 - 66 * k); foot = np.array([416 + s * 70, hip[1] + 292 - 84 * k]); limb(d, hip + (s * 34, 0), knee_, 98, 84, GREEN); limb(d, knee_, foot, 82, 78, GREEN); limb(d, foot + (0, 22), foot + (-s * 18, 56), 62, 52, BOOT)
        k = u * s; hand = np.array([416 + s * 92, 214 + 76 * k]); el = np.array([416 + s * (150 + 8 * k), 372 + 46 * k]); limb(d, hand + (0, 24), hand, 36, 40, (247, 206, 180)); limb(d, neck + (s * 58, 50), el, 68, 60, OCHRE); limb(d, el, hand + (0, 34), 60, 48, OCHRE)
    limb(d, neck + (0, 48), hip + (0, -28), 166, 150, OCHRE); L = lambda p, q, w, c: d.line([tuple(np.array(p) * Z), tuple(np.array(q) * Z)], fill=c, width=int(w * Z)); L(neck + (56, 20), hip + (-62, -60), 22, INK); L(neck + (56, 20), hip + (-62, -60), 16, (128, 72, 52)); b = hip + (-76, 0); q = [b + v for v in ((-56, -60), (56, -60), (52, 62), (-52, 62))]; d.polygon([tuple(v * Z) for v in q], fill=(140, 76, 54)); d.line([tuple(v * Z) for v in q + q[:1]], fill=INK, width=8)
    limb(d, neck + (-50, 8), neck + (50, 8), 66, 66, (184, 78, 62)); h = neck + (4, -104); d.ellipse([(h[0] - 104) * Z, (h[1] - 104) * Z, (h[0] + 104) * Z, (h[1] + 96) * Z], fill=(40, 40, 46)); d.rounded_rectangle([(h[0] - 104) * Z, h[1] * Z, (h[0] + 104) * Z, (h[1] + 92) * Z], 36 * Z, fill=(40, 40, 46)); return im.resize((AW, AH), Image.LANCZOS)
LOOK = (" She looks as in the second picture: the same girl, the same size, black bob hair with the small yellow clip, the rust-red knitted scarf as one closed ring round her neck without any loose end, ochre jacket with ribbed hem, dark-green trousers with soft folds, brown laced boots, brown leather shoulder bag with its strap. Natural small hands with five fingers, exactly two arms and two legs. "
        "Fine dark pencil lines, soft hand-painted gouache colours as in the second picture. One flat even light-grey background, no shadow, no ground, no tree, no branch, no rope. No text.")
DO = {"grab": "jumps up and stretches both hands up to take hold of something above her, calm and glad", "hang": "hangs by both hands, fingers closed round a bar that is not drawn, and swings a little, legs loose, smiling", "pull": "pulls herself up with her arms, leaning on her hands, one knee coming up, concentrated and glad", "drop": "lets herself down and lands softly, arms out for balance, smiling", "swing": "holds on to a rope that is not drawn, both hands closed above her head, and swings, smiling", "climb": "climbs straight up, seen from behind; her face is not visible, only the back of her black bob, hands closed as if round rungs that are not drawn"}
def aya_jobs(R, head, seeds):
    J = []; pics = {k: aya(P, head) for k, P in C.items()} | {f"climb-{i + 1}": back(i) for i in range(6)}
    for k, im in pics.items(): im.save(f"{R}/aya-{k}.png"); J += [dict(id=f"aya-{k}-{s}", w=AW, h=AH, steps=4, seed=s, ref=[f"ref/aya-{k}.png", "ref/aya.png"], prompt=f"The first picture is a rough mannequin sketch of a girl who {DO['hang' if k == 'grab-3' else k.split('-')[0]]}; the second picture shows how the girl really looks. Paint the first picture as a finished drawing of this girl: exactly the pose of the sketch, every arm, leg, knee, hand and boot at the same place, with the same angle and the same size." + LOOK) for s in seeds]
    return J
def jobs(R, kitten, seeds):
    Image.open(kitten).convert("RGB").save(f"{R}/kitten.png"); cut_head(f"{R}/kitten.png"); return kit_jobs(R, seeds) + aya_jobs(R, Image.open(f"{R}/aya-head.png").convert("RGBA"), seeds)
