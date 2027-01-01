"""The new run: python ayarun.py <jobs dir>      -> jobs/ref/aya-r-*.png, jobs/aya-run.json
Every moment follows a runner seen from the side: contact, the body sinks, push-off from the toes, flight. 5-8: the other leg and the other arm; the bag stays on its side.
Angles in degrees from straight down, + is forward: (thigh, shin, pitch of the boot), (upper arm, forearm)."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from runpose import limb, rot, arm, Z, SKIN, INK, GREEN, GREEN2, OCHRE, OCHRE2, BOOT, BOOT2
from hopjoin import lift
FLOOR = 965
#        leg that carries        the other leg       arm of the carrying side, other arm   lean  hip over the floor (None: from the leg)  hair up, back
RUN = [((27, -7, -2), (-12, -98, 100), (-46, 44), (34, 126), 9, None, .15, .45), ((25, -25, 0), (16, -122, 112), (-4, 88), (-4, 90), 8, None, .0, .5), ((-22, -31, 46), (62, -12, 8), (34, 126), (-50, 36), 11, None, .2, .6), ((-18, -64, 70), (44, 10, -6), (24, 116), (-38, 48), 9, 412, .5, .6)]
MORE = {"up": ((72, -40, 0), (58, -52, 4), (-44, -12), (46, 74), 16, None, .0, .0), "start": ((-34, -40, 48), (52, -28, 12), (40, 128), (-56, 24), 17, None, .1, .3), "stop": ((44, 34, -24), (10, -42, 10), (-70, -48), (60, 100), -12, 352, .0, .0)}
def leg(d, hip, t, s, foot, c, b):
    """trousers wide at the shin and gathered over the boot, no turn-up"""
    k = rot(hip, 172, t); a = rot(k, 158, s); f = np.deg2rad(foot); u, v = np.array([np.cos(f), np.sin(f)]), np.array([-np.sin(f), np.cos(f)]); A = np.array(a); base = A + v * 34
    limb(d, A - v * 14, base, 52, 56, b); limb(d, base - u * 16 + v * 6, base + u * 68 + v * 12, 46, 44, b); s0, s1 = base - u * 42 + v * 32, base + u * 92 + v * 34; d.line([tuple(s0 * Z), tuple(s1 * Z)], fill=(74, 44, 34), width=9 * Z)
    e, g = np.array(rot(k, 118, s)), np.array(rot(k, 146, s)); limb(d, e, g, 92, 50, c); limb(d, hip, k, 98, 84, c); limb(d, k, e, 82, 90, c); q = np.array(rot(k, 60, s)); w = np.array(rot(k, 112, s)); d.line([tuple(q * Z), tuple(w * Z)], fill=c, width=80 * Z)
def low(l):
    """how far the sole is under the hip"""
    f = np.deg2rad(l[2]); u, v = np.array([np.cos(f), np.sin(f)]), np.array([-np.sin(f), np.cos(f)]); a = np.array(rot(rot((0, 0), 172, l[0]), 158, l[1])) + v * 68; return max((a - u * 42)[1], (a + u * 92)[1])
def bag(J):
    """her real bag, cut out of the painted view from behind"""
    import ayaback as B
    b = np.array(B.still(f"{J}/ref/aya-b-back.png")[0]); m = Image.new("L", (B.W, B.H)); ImageDraw.Draw(m).polygon([(x, y + B.UP) for x, y in ((444, 474), (456, 466), (520, 473), (531, 484), (533, 530), (534, 592), (524, 602), (462, 604), (446, 596), (443, 540))], fill=255); b[..., 3] = np.minimum(b[..., 3], np.array(m)); return Image.fromarray(b).crop((434, 455 + B.UP, 546, 615 + B.UP))
BAG = None
def beam(i):
    """a careful walk on a log: small steps, the standing foot goes back evenly, she leans a little both ways"""
    import ayamoves as M
    t = i / 8; w = np.sin(2 * np.pi * t); hip = np.array((415. + 3 * w, M.FLOOR - 385 + 3 * np.cos(4 * np.pi * t))); legs = []
    for off, p in ((np.array((-10, 0)), t), (np.array((26, -4)), t + .5)): x, y, f = M.foot(p); u = np.deg2rad(f); legs += [(*M.ik(hip + off, np.array((423 + x, M.FLOOR - y)) - np.array((-np.sin(u), np.cos(u))) * 66), f)]
    return (*legs, (-80 - 12 * w, -86 - 14 * w), (80 - 12 * w, 86 - 14 * w), 3.5 * w, M.FLOOR - hip[1], .0, .0)
BAR = {"bar-1": ((8, -66, 62), (-8, -80, 64), (186, 180), (154, 194), 20, 300, .1, .5), "bar-2": ((4, -58, 60), (-10, -70, 62), (188, 180), (154, 192), 15, 305, .1, .35), "bar-3": ((2, -50, 58), (-10, -62, 60), (190, 182), (154, 190), 10, 310, .0, .2)}
def grip(P):
    """both hands on the stick"""
    hip = np.array([425., FLOOR - P[5]]); t = np.deg2rad(P[4]); n = hip + np.array([np.sin(t), -np.cos(t)]) * 262; h = lambda s, a: np.array(rot(rot(s, 146, a[0]), 150, a[1])); return h(n + (-34, 38), P[2]), h(n + (42, 36), P[3])
def long(d, sh, a, b, c): e = rot(sh, 146, a); w = rot(e, 122, b); limb(d, w, rot(e, 148, b), 34, 38, SKIN); limb(d, sh, e, 64, 58, c); limb(d, e, w, 58, 46, c)
def over(im, P):
    """her near arm in front of the hair, then the stick and the fingers round it"""
    b = im.resize((832 * Z, 1024 * Z), Image.LANCZOS).convert("RGB"); d = ImageDraw.Draw(b); hip = np.array([425., FLOOR - P[5]]); t = np.deg2rad(P[4]); long(d, hip + np.array([np.sin(t), -np.cos(t)]) * 262 + (-34, 38), *P[2], OCHRE); h0, h1 = grip(P); u = (h1 - h0) / np.hypot(*(h1 - h0)); limb(d, h0 - u * 74, h1 + u * 74, 17, 17, (196, 148, 92))
    for p in (h0, h1):
        for j in range(4): d.rounded_rectangle([(p[0] - 21 + 11 * j) * Z, (p[1] - 15) * Z, (p[0] - 11 + 11 * j) * Z, (p[1] + 13) * Z], 5 * Z, fill=(247, 206, 180), outline=INK, width=2 * Z)
    return b.resize((832, 1024), Image.LANCZOS)
def draw(P, swap, head):
    lead, back, a0, a1, lean, hh, up, bk = P; im = Image.new("RGB", (832 * Z, 1024 * Z), (212, 215, 220)); d = ImageDraw.Draw(im); hip = np.array([425., FLOOR - (hh or low(lead))]); t = np.deg2rad(lean); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262
    near, far, an, af = (back, lead, a1, a0) if swap else (lead, back, a0, a1)
    gone = af[0] < -20      # the far arm swings back: clearly seen behind her back, hand away from the bag, or the painter adds a third one
    L = lambda p, q, w, c: d.line([tuple(np.array(p) * Z), tuple(np.array(q) * Z)], fill=c, width=int(w * Z))
    arm(d, neck + (-16, 44), -74, -38, OCHRE) if gone else (long if af[0] > 140 else arm)(d, neck + (42, 36), *af, OCHRE2); leg(d, hip + (22, -2), *far, GREEN2, BOOT2); leg(d, hip + (-10, 0), *near, GREEN, BOOT); limb(d, neck + (0, 34), hip + (4, -34), 122, 118, OCHRE); L(neck + (36, 30), hip + (20, -18), 3, INK)
    for i in range(5): q = neck + (36, 30) + (hip + (20, -18) - neck - (36, 30)) * (i + .5) / 5; d.ellipse([(q[0] - 14) * Z, (q[1] - 5) * Z, (q[0] - 4) * Z, (q[1] + 5) * Z], fill=(120, 70, 40))
    L(neck + (14, 20), hip + (-46, -40), 22, INK); L(neck + (14, 20), hip + (-46, -40), 16, (128, 72, 52)); b = hip + (-100 - 10 * bk, 0 - 26 * up); q = BAG.transpose(Image.FLIP_LEFT_RIGHT).resize((118 * Z, 168 * Z), Image.LANCZOS).rotate(-7 - 12 * bk, Image.BICUBIC, expand=True); im.paste(q, (int(b[0] * Z - q.width / 2), int(b[1] * Z - q.height / 2)), q); d = ImageDraw.Draw(im)
    (long if an[0] > 140 else arm)(d, neck + (-34, 38), *an, OCHRE); im = im.resize((832, 1024), Image.LANCZOS).convert("RGBA"); h = Image.fromarray(lift(np.array(head), up, bk)).rotate(-lean * .35, Image.BICUBIC, center=(418, 304)); w = Image.new("RGBA", im.size); w.paste(h, (int(neck[0] - 418), int(neck[1] - 304))); im.alpha_composite(w); return im.convert("RGB")
TEXT = ("Her head with the scarf and the blown-back hair and her brown bag are already finished: keep them exactly as they are, the same place, the same size, the same face, the scarf rust-red. Her body, arms, hands, legs and boots are only a rough mannequin of simple shapes: paint them as real ones in the same drawing style as the head, every elbow, hand, knee and boot exactly where it is in the sketch, at the same angle. "
        "Ochre jacket with a row of buttons, a flap pocket at the hip, ribbed hem and cuffs, its hem lifted a little by the wind; dark-green trousers with soft folds, both trouser legs gathered above the boots by a narrow knitted band; brown laced boots; the thin brown strap of the bag across her jacket. Natural small hands, loosely closed, with five fingers; exactly two arms, one in front and one behind, and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground, no speed lines. No text.")
DO = ["is running fast to the right and just touches the ground with the front foot, the other shin folded up behind her", "is running fast to the right, standing for a moment on one bent leg, the other leg folded so that the heel is at her seat", "is running fast to the right and pushes off from the toes of the leg behind her, the other knee high in front", "is running fast to the right and flies, both feet off the ground"]
if __name__ == "__main__":
    J = sys.argv[1]; BAG = bag(J); head = Image.open(f"{J}/ref/aya-head.png").convert("RGBA"); out = []
    for k, (P, sw, do) in ({f"run-{i + 1}": (RUN[i % 4], i > 3, DO[i % 4]) for i in range(8)} | {"start": (MORE["start"], False, "starts to run to the right: she leans far forward and pushes off from the toes behind her"), "up": (MORE["up"], False, "has just climbed up and is rising from a deep crouch to the right, both boots on the floor, arms a little out for balance"), "stop": (MORE["stop"], False, "stops after a run: she leans back and brakes with the heel in front of her, both arms out for balance, one behind her, one in front of her; one single strap crosses her jacket")}).items():
        draw(P, sw, head).save(f"{J}/ref/aya-r-{k}.png"); out += [dict(id=f"ayar-{k}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-{k}.png"], prompt=f"This picture is a sketch of a girl who {do}. " + TEXT) for s in (1, 2, 3)]
    T = TEXT.replace(" and the blown-back hair", "").replace(", its hem lifted a little by the wind", "")
    for i in range(8):
        draw(beam(i), False, head).save(f"{J}/ref/aya-r-beam-{i + 1}.png"); out += [dict(id=f"ayar-beam-{i + 1}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-beam-{i + 1}.png"], prompt="This picture is a sketch of a girl who walks very slowly and carefully to the right with small steps, one boot right in front of the other, both arms stretched out sideways to keep her balance. " + T + " No log, no branch.") for s in (1, 2)]
    for k, P in BAR.items():
        over(draw(P, False, head), P).save(f"{J}/ref/aya-r-{k}.png"); out += [dict(id=f"ayar-{k}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-{k}.png"], prompt="This picture is a sketch of a girl who flies to the right through the air, hanging by both hands from a short wooden stick above her head, her fingers closed round it, both shins tucked back. " + T.replace("one in front and one behind", "both raised to the stick") + " The stick is plain round wood, nothing else is fastened to it.") for s in (1, 2)]
    json.dump(out, open(f"{J}/aya-run.json", "w"), indent=1)
