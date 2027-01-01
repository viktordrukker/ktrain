"""The other movements of Aya: python ayamoves.py <painted back view> <jobs dir>     after ayaback.py; adds its jobs to jobs/aya-moves.json
beam: a careful walk, heel to toe, the standing foot goes back evenly; bar: she flies holding a stick; turn: from the side to the back; pullup; sit-tea"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import gpu1figures as G, ayaback as B
from runpose import Z, INK, limb
def ik(h, a, l0=172, l1=158):
    """angles of thigh and shin that bring the ankle to a, knee to the front"""
    v = np.array(a, float) - h; d = min(np.hypot(*v), l0 + l1 - 2); base = np.degrees(np.arctan2(v[0], v[1])); up = np.degrees(np.arccos((l0 ** 2 + d * d - l1 ** 2) / (2 * l0 * d))); dn = np.degrees(np.arccos((l1 ** 2 + d * d - l0 ** 2) / (2 * l1 * d))); return base + up, base - dn
FLOOR, STEP = 1120, 74
def foot(t):
    """x before the hip, height, pitch of the boot; on the log for five eighths of the time"""
    t %= 1
    if t < .625: k = t / .625; return STEP - 2 * STEP * k, 0, 10 * max(0, (k - .8) / .2)
    k = (t - .625) / .375; e = k * k * (3 - 2 * k); return -STEP + 2 * STEP * e, 50 * np.sin(np.pi * k), 24 * (1 - k) - 10 * k * (k > .7)
def beam(i):
    t = i / 8; s = np.sin(2 * np.pi * t); hip = np.array((415 + 3 * s, 735 + 3 * np.cos(4 * np.pi * t))); legs = []
    for off, p in ((np.array((-10, 0)), t), (np.array((26, -4)), t + .5)): x, y, f = foot(p); u = np.deg2rad(f); ankle = np.array((415 + 8 + x, FLOOR - y)) - np.array((-np.sin(u), np.cos(u))) * 66; a, b = ik(hip + off, ankle); legs += [(a, b, f)]
    return (tuple(hip), 3.5 * s, legs[0], legs[1], (-82 - 13 * s, -88 - 15 * s), (82 - 13 * s, 88 - 15 * s))
BAR = {"bar-1": ((345, 740), 20, (8, -66, 62), (-8, -80, 64), (188, 180), (152, 196)), "bar-2": ((365, 748), 15, (4, -58, 60), (-10, -70, 62), (190, 180), (152, 194)), "bar-3": ((385, 752), 10, (2, -50, 58), (-10, -62, 60), (190, 182), (152, 192))}
def hands(P):
    hip, lean, near, far, an, af = P; t = np.deg2rad(lean); n = np.array(hip, float) + np.array([np.sin(t), -np.cos(t)]) * 262; h = lambda s, a: np.array(G.rot(G.rot(s, 150, a[0]), 166, a[1])); return h(n + (-56, 34), an), h(n + (52, 26), af)
def stick(im, P):
    """a wooden stick behind the fingers"""
    a, b = hands(P); u = (b - a) / np.hypot(*(b - a)); big = Image.new("RGBA", (G.AW * Z, G.AH * Z)); limb(ImageDraw.Draw(big), a - u * 74, b + u * 74, 17, 17, (196, 148, 92)); im = im.convert("RGBA"); im.alpha_composite(big.resize(im.size, Image.LANCZOS)); d = ImageDraw.Draw(im)
    for p in (a, b): [d.rounded_rectangle([p[0] - 21 + 11 * j, p[1] - 15, p[0] - 11 + 11 * j, p[1] + 13], 5, fill=(247, 206, 180), outline=INK, width=2) for j in range(4)]
    return im.convert("RGB")
UP = B.UP
LOW = {"pullup-1": ({s: (416 + s * 150, 436 + UP) for s in (-1, 1)}, {-1: (388, 880 + UP), 1: (458, 862 + UP)}, .25), "pullup-2": ({s: (416 + s * 128, 556 + UP) for s in (-1, 1)}, {-1: (382, 888 + UP), 1: (520, 690 + UP)}, .7), "raise-1": ({s: (416 + s * 128, 268 + UP - 34 * (s < 0)) for s in (-1, 1)}, {-1: (380, 872 + UP), 1: (456, 868 + UP)}, .15), "pullup-3": ({s: (416 + s * 150, 560 + UP) for s in (-1, 1)}, {s: (416 + s * 78, 752 + UP) for s in (-1, 1)}, .75)}
if __name__ == "__main__":
    src, J = sys.argv[1:3]; R = f"{J}/ref"; body, top = B.still(src); head = Image.open(f"{R}/aya-head.png").convert("RGBA"); M = [j for j in json.load(open(f"{J}/aya-moves.json")) if j["id"].split("-")[1] in ("climb", "hang")]; UP = B.UP
    def side(k, im, do, refs=True): im.save(f"{R}/aya-b-{k}.png"); return [dict(id=f"ayab-{k}-{s}", w=G.AW, h=G.AH, steps=4, seed=s, ref=[f"ref/aya-b-{k}.png"], prompt=f"This picture is a sketch of a girl who {do}. Her head with the scarf is already finished: keep it exactly as it is, the same place, the same size, the same black hair and face. Her body, arms, hands, legs and boots are only a rough mannequin of simple shapes: paint them as real ones in the same drawing style as the head, every elbow, hand, knee and boot exactly where it is in the sketch. Ochre jacket with a row of buttons, ribbed hem and cuffs, soft folds; dark-green trousers with soft folds gathered at the ankles; brown laced boots; brown leather shoulder bag with its strap. Natural small hands with five fingers, exactly two arms and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground, no rope, no tree. No text.") for s in (1, 2, 3)]
    down = head.rotate(-11, Image.BICUBIC, center=(418, 304))
    for i in range(8): M += side(f"beam-{i + 1}", G.aya(beam(i), down), "walks slowly and carefully on a narrow log which is not drawn, one foot before the other, both arms stretched out to the sides for balance")
    for k, P in BAR.items(): M += side(k, stick(G.aya(P, head), P), "flies through the air to the right, holding on with both hands to a short horizontal wooden stick above her head; the fingers of both hands are closed tightly round the stick; her knees are bent and her boots trail behind")
    for k, (h, f, flat) in LOW.items():
        B.figure(h, f, body, top, flat=flat).save(f"{R}/aya-b-{k}.png"); do = "stands with both boots on the floor and lifts both hands to take hold of something in front of her, seen exactly from behind" if k == "raise-1" else {"1": "has pulled herself up and leans with both hands on a branch which is not drawn, elbows bent out to the sides, legs hanging, seen exactly from behind", "2": "leans on both straight arms and puts one knee up on a branch which is not drawn, the other leg hangs, seen exactly from behind", "3": "crouches with both boots side by side on a branch which is not drawn, knees out, hands beside her, seen exactly from behind"}[k[-1]]
        M += [dict(id=f"ayab-{k}-{s}", w=B.W, h=B.H, steps=4, seed=s, ref=[f"ref/aya-b-{k}.png"], prompt=f"This picture is a sketch of a girl who {do}. " + B.SAME) for s in (1, 2, 3)]
    M += side("pullup-4", G.aya(((405, 850), 12, (76, -38, 2), (54, -54, 6), (-34, -8), (48, 70)), head), "has just climbed up and is rising from a crouch, seen from the side, arms a little out for balance")
    same = " The same girl in the same drawing style, the same size, standing on the same place: black bob with the yellow clip, rust-red knitted scarf as one closed ring without a loose end, ochre jacket, dark-green trousers, brown boots, brown leather shoulder bag at her right hip with its strap. Arms hang loosely, natural small hands, exactly two arms and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no text."
    M += [dict(id=f"ayab-{k}-{s}", w=832, h=1024, steps=4, seed=s, ref=["ref/aya.png"], prompt="Edit this drawing. " + t + same) for k, t in {"turn-1": "The girl has turned a little away from us: now we see her in exact side profile, facing right, body, head and boots all pointing to the right.", "turn-2": "The girl has turned away from us: now we see her from behind at three quarters, walking direction to the back right; we see the back of her hair, the edge of one cheek, her back and the bag at her right hip. Her eyes are not visible.", "sit-tea": "The girl sits in side view facing right on a small round wooden stool, back straight, knees bent, both boots on the floor, and holds a small white cup of tea in both hands in front of her, calm and content."}.items() for s in (1, 2, 3)]
    json.dump(M, open(f"{J}/aya-moves.json", "w"), indent=1); print(len(M))
