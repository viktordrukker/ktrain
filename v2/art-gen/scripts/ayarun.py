"""The new run: python ayarun.py <jobs dir>      -> jobs/ref/aya-r-*.png, jobs/aya-run.json
Every moment follows a runner seen from the side: contact, the body sinks, push-off from the toes, flight. 5-8: the other leg and the other arm; the bag stays on its side.
Angles in degrees from straight down, + is forward: (thigh, shin, pitch of the boot), (upper arm, forearm)."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from runpose import limb, rot, leg, arm, Z, INK, GREEN, GREEN2, OCHRE, OCHRE2, BOOT, BOOT2
from hopjoin import lift
FLOOR = 965
#        leg that carries        the other leg       arm of the carrying side, other arm   lean  hip over the floor (None: from the leg)  hair up, back
RUN = [((27, -7, -2), (-12, -98, 100), (-46, 44), (34, 126), 9, None, .15, .45), ((25, -25, 0), (16, -122, 112), (-4, 88), (-4, 90), 8, None, .0, .5), ((-22, -31, 46), (62, -12, 8), (34, 126), (-50, 36), 11, None, .2, .6), ((-18, -64, 70), (44, 10, -6), (24, 116), (-38, 48), 9, 412, .5, .6)]
MORE = {"start": ((-34, -40, 48), (52, -28, 12), (40, 128), (-56, 24), 17, None, .1, .3), "stop": ((44, 34, -24), (10, -42, 10), (-40, 4), (52, 96), -12, 352, .0, .0)}
def low(l):
    """how far the sole is under the hip"""
    f = np.deg2rad(l[2]); u, v = np.array([np.cos(f), np.sin(f)]), np.array([-np.sin(f), np.cos(f)]); a = np.array(rot(rot((0, 0), 172, l[0]), 158, l[1])) + v * 68; return max((a - u * 42)[1], (a + u * 92)[1])
def draw(P, swap, head):
    lead, back, a0, a1, lean, hh, up, bk = P; im = Image.new("RGB", (832 * Z, 1024 * Z), (212, 215, 220)); d = ImageDraw.Draw(im); hip = np.array([425., FLOOR - (hh or low(lead))]); t = np.deg2rad(lean); neck = hip + np.array([np.sin(t), -np.cos(t)]) * 262
    near, far, an, af = (back, lead, a1, a0) if swap else (lead, back, a0, a1)
    L = lambda p, q, w, c: d.line([tuple(np.array(p) * Z), tuple(np.array(q) * Z)], fill=c, width=int(w * Z))
    arm(d, neck + (42, 36), *af, OCHRE2); leg(d, hip + (22, -2), *far, GREEN2, BOOT2); leg(d, hip + (-10, 0), *near, GREEN, BOOT); limb(d, neck + (0, 34), hip + (4, -34), 122, 118, OCHRE); L(neck + (36, 30), hip + (20, -18), 3, INK)
    for i in range(5): q = neck + (36, 30) + (hip + (20, -18) - neck - (36, 30)) * (i + .5) / 5; d.ellipse([(q[0] - 14) * Z, (q[1] - 5) * Z, (q[0] - 4) * Z, (q[1] + 5) * Z], fill=(120, 70, 40))
    L(neck + (14, 20), hip + (-46, -40), 22, INK); L(neck + (14, 20), hip + (-46, -40), 16, (128, 72, 52)); b = hip + (-106 - 10 * bk, -6 - 26 * up); q = [b + v for v in ((-58, -66), (52, -46), (44, 70), (-70, 50))]; d.polygon([tuple(v * Z) for v in q], fill=(140, 76, 54)); d.line([tuple(v * Z) for v in q + q[:1]], fill=INK, width=8); L(q[0] + (-3, 58), q[1] + (-3, 56), 4, INK)
    arm(d, neck + (-34, 38), *an, OCHRE); im = im.resize((832, 1024), Image.LANCZOS).convert("RGBA"); h = Image.fromarray(lift(np.array(head), up, bk)).rotate(-lean * .35, Image.BICUBIC, center=(418, 304)); w = Image.new("RGBA", im.size); w.paste(h, (int(neck[0] - 418), int(neck[1] - 304))); im.alpha_composite(w); return im.convert("RGB")
TEXT = ("Her head with the scarf and the blown-back hair is already finished: keep it exactly as it is, the same place, the same size, the same face. Her body, arms, hands, legs and boots are only a rough mannequin of simple shapes: paint them as real ones in the same drawing style as the head, every elbow, hand, knee and boot exactly where it is in the sketch, at the same angle. "
        "Ochre jacket with a row of buttons, ribbed hem and cuffs, its hem lifted a little by the wind; dark-green trousers with soft folds gathered at the ankles; brown laced boots; brown leather shoulder bag with its strap. Natural small hands, loosely closed, with five fingers; exactly two arms and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground, no speed lines. No text.")
DO = ["is running fast to the right and just touches the ground with the front foot, the other shin folded up behind her", "is running fast to the right, standing for a moment on one bent leg, the other leg folded so that the heel is at her seat", "is running fast to the right and pushes off from the toes of the leg behind her, the other knee high in front", "is running fast to the right and flies, both feet off the ground"]
if __name__ == "__main__":
    J = sys.argv[1]; head = Image.open(f"{J}/ref/aya-head.png").convert("RGBA"); out = []
    for k, (P, sw, do) in ({f"run-{i + 1}": (RUN[i % 4], i > 3, DO[i % 4]) for i in range(8)} | {"start": (MORE["start"], False, "starts to run to the right: she leans far forward and pushes off from the toes behind her"), "stop": (MORE["stop"], False, "stops after a run: she leans back and brakes with the heel in front of her, arms out for balance")}).items():
        draw(P, sw, head).save(f"{J}/ref/aya-r-{k}.png"); out += [dict(id=f"ayar-{k}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-{k}.png"], prompt=f"This picture is a sketch of a girl who {do}. " + TEXT) for s in (1, 2, 3)]
    json.dump(out, open(f"{J}/aya-run.json", "w"), indent=1)
