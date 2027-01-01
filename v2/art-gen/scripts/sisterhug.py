"""The hug: raw/f-hug-c.png has the right Aya, but the sister got trousers. A flat skirt is laid over them and only that is painted. python sisterhug.py <work dir>"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
W = os.path.abspath(sys.argv[1]); S = 3; im = Image.open(f"{W}/raw/f-hug-c.png").convert("RGB"); w, h = im.size; im = im.resize((w * S, h * S), 3); d = ImageDraw.Draw(im); INK = (44, 32, 30)
def curve(P, n=14):
    P = np.float32(P); N = len(P); o = []
    for i in range(N):
        a, b, c, e = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) * S))
    return o
d.polygon(curve([(458, 520), (500, 574), (606, 538), (640, 610), (632, 700), (592, 772), (560, 812), (500, 838), (420, 850), (352, 838), (304, 800), (300, 752), (340, 690), (400, 622), (436, 566)]), fill=(84, 64, 58), outline=INK, width=4 * S)
for P in ([(470, 590), (430, 690), (380, 800)], [(530, 590), (510, 700), (470, 820)], [(590, 570), (590, 690), (545, 800)]): d.line([tuple(v * S for v in p) for p in P], fill=(62, 46, 42), width=3 * S, joint="curve")
im.resize((w, h), 3).save(f"{W}/in/f-hug-skirt.png")
T = ("This is an unfinished drawing of a big sister who kneels and hugs her younger sister. Everything is finished and stays exactly as it is, except the flat dark-brown skirt of the kneeling sister: it is still a rough sketch. Paint it in the same place and outline as one long wide dark-brown woollen skirt, one single piece of cloth spread over both knees, with soft folds, fine dark ink lines and quiet shading like the rest of the drawing. Her ankle boot is plain smooth brown leather. "
 "Exactly two people, eyes closed, soft smiles. The background is one flat plain lilac colour. No text.")
E2 = ("Edit image 1, a drawing of a big sister hugging her younger sister. Keep both people, their clothes, hair, arms, size, place and lines exactly as they are. Change only the eyes: both have their dark-brown eyes open and look at each other with a gentle smile, mouths closed. The background stays one flat plain lilac colour #C8A8F0. No text.")
json.dump([dict(id="f-hug-f", w=w, h=h, seed=5, ref=[f"{W}/in/f-hug-skirt.png"], prompt=T)], open(f"{W}/queue/0100-hugf.json", "w"), indent=1)
json.dump([dict(id="f-hug-g", w=w, h=h, seed=5, ref=[f"{W}/raw/f-hug-f.png"], prompt=E2)], open(f"{W}/queue/0101-hugg.json", "w"), indent=1)
