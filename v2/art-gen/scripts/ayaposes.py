"""What Aya does with her hands: python ayaposes.py <jobs dir>      -> jobs/ref/aya-p-*.png, jobs/aya-poses.json      finish with ayarunfinal.py
P as in ayarun.py: (thigh, shin, boot) of the near leg, of the far leg, (upper arm, forearm) near, far, lean, hip over the floor (None: from the leg), hair up, back."""
import json, sys
from PIL import Image
import ayarun as R
A, B = (-3, -7, 0), (13, 5, 0); K0, K1 = (84, -4, 0), (2, -88, 78); KH = 205
POSES = {
 "knock-1": (A, B, (-8, 6), (62, 142), 2, None, 0, 0), "knock-2": (A, B, (-8, 6), (70, 112), 5, None, 0, .05),
 "wave-1": (A, B, (-8, 4), (106, 178), 0, None, 0, 0), "wave-2": (A, B, (-8, 4), (112, 160), 2, None, 0, 0),
 "give": (A, B, (28, 82), (38, 88), 4, None, 0, 0),
 "kneel": (K0, K1, (8, 44), (20, 52), 6, KH, 0, 0), "pet-1": (K0, K1, (6, 40), (58, 78), 12, KH, 0, 0), "pet-2": (K0, K1, (6, 40), (64, 92), 14, KH, 0, 0),
 "pull-1": ((34, -22, 0), (18, -34, 0), (30, 46), (38, 52), 16, None, 0, 0), "pull-2": ((46, 12, -6), (26, -4, 0), (70, 78), (74, 82), -16, None, 0, .1),
 "wind-1": ((12, -10, 0), (-14, -8, 4), (62, 112), (70, 116), 4, None, 0, 0), "wind-2": ((16, -16, 0), (-12, -12, 6), (34, 62), (44, 66), 16, None, 0, 0),
 "slide": ((70, 60, -18), (62, 52, -14), (-52, -20), (92, 104), -18, 190, .2, .6), "ride-sit": ((84, 10, 0), (78, 4, 0), (34, 56), (42, 62), 0, 300, 0, .1),
 "ride-stand": ((20, -18, 0), (-4, -22, 0), (-44, -30), (48, 66), 4, None, .05, .15),
 "swing-1": ((84, 4, 0), (78, -2, 0), (62, 138), (70, 150), 0, 330, 0, .1), "swing-2": ((80, 46, -14), (74, 38, -10), (78, 124), (86, 134), -16, 330, 0, .0), "swing-3": ((76, -38, 30), (70, -46, 34), (48, 142), (56, 154), 12, 330, 0, .3),
 "crouch-1": ((80, -4, 0), (26, -76, 56), (8, 52), (38, 84), 28, None, 0, 0), "crouch-2": ((62, -38, 0), (62, -72, 30), (18, 62), (28, 74), 30, None, 0, 0), "crouch-3": ((26, -76, 56), (80, -4, 0), (30, 76), (16, 62), 28, None, 0, 0), "crouch-4": ((62, -72, 30), (62, -38, 0), (22, 66), (24, 70), 30, None, 0, 0),
 "push": ((40, -8, 0), (-14, -44, 26), (66, 88), (72, 92), 20, None, 0, 0), "carry": ((6, -6, 0), (-8, -8, 0), (14, 92), (24, 96), -3, None, 0, 0),
}
DO = {
 "knock-1": "stands and has lifted one hand in a small fist to knock at a door which is not drawn; the other arm hangs at her side", "knock-2": "stands and knocks with one small fist at a door which is not drawn; the other arm hangs at her side",
 "wave-1": "stands and waves hello with one open hand high beside her head; the other arm hangs at her side", "wave-2": "stands and waves hello with one open hand, her arm stretched a little to the front; the other arm hangs at her side",
 "give": "stands and holds both open hands out in front of her, palms up, side by side, as if she gave something small; her hands are empty",
 "kneel": "has gone down on one knee, the front boot flat on the floor, both hands resting on the front knee", "pet-1": "has gone down on one knee and reaches forward with one flat open hand, palm down, as if she stroked a small animal which is not drawn; the other hand rests on her knee", "pet-2": "has gone down on one knee and strokes with one flat open hand, palm down, a small animal which is not drawn; the other hand rests on her knee",
 "pull-1": "bends forward with soft knees, both small fists held low in front of her, one beside the other, ready to pull; her hands are empty, she has one single bag", "pull-2": "leans far back and pulls with all her might, both arms stretched to the front, both hands closed round something which is not drawn, her heels pressed into the floor",
 "wind-1": "stands with both forearms stretched out in front of her at the height of her chest, two small fists side by side, far away from her face; her hands are empty", "wind-2": "bends forward and turns a crank which is not drawn, both hands closed together low in front of her",
 "slide": "sits and slides down happily, both legs stretched to the front, leaning back, one arm behind her, one arm up in front; nothing is drawn under her", "ride-sit": "sits upright as on a low seat which is not drawn, knees bent, both boots level, both hands on her knees",
 "ride-stand": "stands with soft knees and keeps her balance, arms a little out, as if the floor moved slowly",
 "swing-1": "sits upright as on the seat of a swing which is not drawn, knees bent, and holds on with both small hands closed at the height of her face, one above the other", "swing-2": "swings happily: she sits leaning back, both legs stretched out to the front, and holds on with both small hands closed in front of her", "swing-3": "swings happily: she sits leaning a little to the front, both shins folded back under her, and holds on with both small hands closed in front of her",
 "crouch-1": "walks very low, bent forward with deep bent knees, as in a low tunnel which is not drawn: the front boot stands flat in front, the other leg is behind on its toes", "crouch-2": "walks very low, bent forward with deep bent knees, as in a low tunnel which is not drawn: one boot stands flat under her, the other foot is lifted a little beside it", "crouch-3": "walks very low, bent forward with deep bent knees, as in a low tunnel which is not drawn: the leg on the far side stands flat in front, the leg nearest to us is behind on its toes", "crouch-4": "walks very low, bent forward with deep bent knees, as in a low tunnel which is not drawn: the far boot stands flat under her, the foot nearest to us is lifted a little",
 "push": "leans forward and pushes with both flat open hands at the height of her chest against something big which is not drawn, one leg stretched behind her", "carry": "stands and holds both forearms out level in front of her, palms up, as if she carried something; her arms are empty",
}
ARMS = {"wave": "one raised and one hanging", "knock": "one raised and one hanging"}
if __name__ == "__main__":
    J = sys.argv[1]; R.BAG = R.bag(J); head = Image.open(f"{J}/ref/aya-head.png").convert("RGBA"); out = []; T = R.TEXT.replace(" and the blown-back hair", "").replace(", its hem lifted a little by the wind", "").replace("loosely closed, with five fingers", "with five fingers")
    for k, P in POSES.items():
        R.draw(P, False, head).save(f"{J}/ref/aya-p-{k}.png"); t = T.replace("one in front and one behind", ARMS.get(k.split("-")[0], "both as in the sketch")); out += [dict(id=f"ayap-{k}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-p-{k}.png"], prompt=f"This picture is a sketch of a girl who {DO[k]}. " + t) for s in (1, 2)]
    json.dump(out, open(f"{J}/aya-poses.json", "w"), indent=1)
