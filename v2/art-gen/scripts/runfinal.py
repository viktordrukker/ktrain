"""The run on the canvas of the hop.   python runfinal.py <raw> <out dir> <frame> ...   then   python runfinal.py <raw> <out dir> points"""
import json, os, sys
import numpy as np
from PIL import Image
import hopfinal as Hf
from hopjoin import *
# centre of the painted head, hair up, hair back
HEAD_AT = {"up-01": ((457, 149), .2, 0), "up-02": ((441, 150), .5, 0), "up-03": ((442, 150), 0, .1), "up-04": ((446, 140), 0, .3), "up-05": ((457, 149), .2, 0), "up-06": ((442, 151), .5, 0), "up-07": ((444, 150), 0, .1), "up-08": ((452, 138), 0, .3)}
# soles seen by eye on the painted picture: heel, toe of the near leg (side of the bag), heel, toe of the far one
SOLE = {"up-01": ((530, 858), (660, 855), (262, 868), (350, 964)), "up-02": ((443, 935), (575, 948), (247, 805), (305, 910)), "up-03": ((435, 935), (570, 950), (237, 808), (305, 915)), "up-04": ((312, 902), (425, 978), (537, 775), (668, 780)),
        "up-05": ((223, 878), (310, 978), (563, 858), (692, 863)), "up-06": ((212, 808), (290, 903), (492, 928), (618, 936)), "up-07": ((362, 808), (472, 866), (455, 946), (580, 953)), "up-08": ((502, 783), (630, 793), (367, 913), (480, 970))}
ON = {"up-01": "near", "up-02": "near", "up-03": "near", "up-04": None, "up-05": "far", "up-06": "far", "up-07": "far", "up-08": None}
BAG = {"up-06": 575}   # the bag itself does not wave
ARM = {"up-04": [(400, 350), (440, 400), (480, 385), (590, 335), (625, 370), (580, 425), (480, 465), (440, 450), (400, 400)], "up-05": [(420, 320), (490, 380), (580, 370), (615, 345), (635, 370), (610, 410), (500, 470), (390, 370)]}
if __name__ == "__main__":
    raw, out, *ks = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    if ks == ["points"]:
        P = {k: json.load(open(f"{raw}/run-auto-{k}.json")) for k in SOLE if os.path.exists(f"{raw}/run-auto-{k}.json")}
        json.dump(dict(size=[900, 1100], note="as in aya-hop/points.json; on = the leg that carries her in this frame, null = in the air: put its toe and heel on the step; the red of the map stays in front of the loose end of the scarf", frames=P), open(f"{out}/points.json", "w"), indent=1); print(len(P)); sys.exit()
    for k in ks:
        at, up, back = HEAD_AT[k]; Hf.F[k] = (k, at, 0, up, back); Hf.ARC[k] = 0; ref = cut(f"{raw}/base/hop.png"); a = cut(f"{raw}/ns/{k}.png", ground=False); a = Hf.neat(rehead(a, ref, at, 0, up, back), rehead(np.zeros_like(a), ref, at, 0, up, back), at); o, dy = place(a); fr = lambda q: [round(float(q[0]) / W, 4), round(float(q[1]) / H, 4)]; f = [(x + X0, y + dy) for x, y in SOLE[k]]; mk = marks(o)
        if k in ARM: Hf.ARM[k] = [(x + X0, y + dy) for x, y in ARM[k]]
        json.dump(dict(foot=fr(mk["foot"]), body=fr(mk["body"]), knot=fr(Hf.knot(k, dy)), near=dict(heel=fr(f[0]), toe=fr(f[1])), far=dict(heel=fr(f[2]), toe=fr(f[3])), on=ON[k]), open(f"{raw}/run-auto-{k}.json", "w"))
        Image.fromarray(o).save(f"{out}/{k}.webp", quality=90, method=6); m = np.array(Hf.motion(o, k, dy)); m[BAG.get(k, H):, :, 1] = 0; Image.fromarray(m).save(f"{out}/{k}-wind.png", optimize=True); print(k, dy)
