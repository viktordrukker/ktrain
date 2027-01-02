"""Aya's climbing frames (900x1300) get air at both sides, so that they have the shape of the frames of a jump (9:11) and can go over into them.
art-gen/forest/aya-climb on the art branch -> public/assets/climb/sky/*.webp, places of hands, soles and knot as shares -> src/climb.json"""
import glob, json, os, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, D = f"{R}/public/assets/forest/aya-climb", f"{R}/public/assets/climb/sky"
os.makedirs(D, exist_ok=True)
P = json.load(open(f"{S}/points.json"))
M = json.load(open(f"{R}/tools/motion/aya.json"))
M["size"] = {}
SMALL = 0.8  # on the tablet she is 630 dots high: the full size only fills the memory
def save(a, name):
    a[a[..., 3] == 0] = 0
    im = Image.fromarray(a)
    M["size"][name] = im.size[1]  # joints are marked in dots of the full picture
    im.resize((round(im.size[0] * SMALL), round(im.size[1] * SMALL)), Image.LANCZOS).save(f"{D}/{name}.webp", quality=90, alpha_quality=95, method=6, exact=True)
out = {}
for name, p in P.items():
    im = Image.open(f"{S}/{name}.webp").convert("RGBA")
    w, h = im.size
    W = round(h * 900 / 1100); dx = (W - w) // 2
    c = Image.new("RGBA", (W, h)); c.paste(im, (dx, 0))
    save(np.array(c), name)
    share = lambda q: [round((q[0] + dx) / W, 4), round(q[1] / h, 4)]
    mid = lambda qs: [sum(q[0] for q in qs) / len(qs), sum(q[1] for q in qs) / len(qs)]
    e = {"knot": share(p["knot"]), "body": [share(p["body"])[0], share(p["body"])[1]], "foot": share([p["body"][0], p["lowest"]]), "k": round(1100 / h, 4)}
    if p.get("hands"): e["hands"] = share(mid(p["hands"]))
    out[name] = e
# seen from behind: the body stays in its place on the canvas, the hands and soles go down past it; she has no loose end of the scarf there
B = f"{R}/public/assets/forest/aya"
back = []
for name, p in json.load(open(f"{B}/points.json")).items():
    n = name.replace("hang", "back")
    im = Image.open(f"{B}/{name}.webp").convert("RGBA")
    w, h = im.size
    W = round(h * 900 / 1100); dx = (W - w) // 2
    c = Image.new("RGBA", (W, h)); c.paste(im, (dx, 0))
    save(np.array(c), n)
    share = lambda q: [round((q[0] + dx) / W, 4), round(q[1] / h, 4)]
    out[n] = {"knot": [-3, -3], "body": share(p["body"]), "foot": share([p["body"][0], 1131]), "k": round(1100 / h, 4), "hands": share([(p["hands"][0][0] + p["hands"][1][0]) / 2, (p["hands"][0][1] + p["hands"][1][1]) / 2])}
    M[n] = [[x + dx, y] for x, y in [*p["hands"], *p["soles"], [450, 250], [450, 470], [370, 470], [530, 470], [450, 700], [390, 760], [510, 760]]]
    back.append(n)
pairs = [f"climb-{i}>climb-{i % 8 + 1}" for i in range(1, 9)] + ["back-1>back-2", "back-2>back-3"] + [f"back-2>climb-{i}" for i in range(1, 9)]
# the run: eight poses, two steps; joints marked by hand in the order of "joints" (arms by their place in the picture, legs by which leg it is)
RUN = {1: [(500, 150), (474, 235), (523, 265), (540, 335), (395, 290), (600, 290), (490, 375), (340, 655), (470, 670), (435, 430), (350, 505), (460, 610), (560, 430), (600, 550), (705, 455), (450, 660), (545, 820), (505, 960), (600, 1030), (430, 830), (275, 800), (200, 880)],
       2: [(500, 160), (468, 243), (517, 275), (535, 345), (390, 300), (595, 300), (485, 385), (345, 640), (470, 680), (420, 430), (290, 500), (250, 580), (555, 440), (570, 540), (670, 560), (450, 662), (550, 820), (475, 950), (550, 1030), (450, 830), (350, 770), (325, 855)],
       3: [(515, 135), (483, 213), (533, 245), (552, 318), (385, 245), (612, 290), (500, 355), (345, 630), (470, 640), (430, 420), (315, 455), (285, 545), (470, 420), (530, 530), (640, 430), (450, 631), (390, 790), (290, 910), (310, 1020), (655, 700), (600, 860), (670, 930)],
       4: [(500, 130), (473, 211), (523, 243), (540, 315), (370, 245), (600, 290), (490, 355), (345, 620), (470, 640), (420, 420), (310, 450), (275, 545), (450, 420), (520, 530), (640, 460), (450, 628), (405, 815), (250, 850), (220, 960), (630, 740), (625, 900), (715, 930)],
       5: [(500, 158), (474, 240), (523, 272), (540, 343), (392, 298), (600, 300), (490, 380), (345, 655), (470, 670), (425, 430), (320, 480), (270, 585), (450, 430), (530, 550), (640, 460), (450, 660), (425, 850), (245, 790), (185, 880), (580, 810), (540, 930), (645, 985)],
       6: [(500, 165), (468, 245), (517, 277), (535, 348), (390, 300), (595, 300), (485, 388), (345, 660), (470, 685), (420, 430), (290, 500), (250, 580), (555, 440), (570, 540), (670, 570), (450, 666), (450, 840), (345, 760), (275, 820), (580, 830), (500, 950), (585, 1030)],
       7: [(515, 138), (483, 215), (533, 247), (552, 320), (385, 245), (612, 292), (500, 357), (345, 630), (470, 645), (440, 420), (355, 480), (450, 590), (575, 430), (610, 535), (715, 430), (450, 632), (620, 700), (570, 880), (640, 935), (410, 800), (320, 920), (345, 1025)],
       8: [(500, 130), (473, 211), (523, 243), (540, 315), (370, 245), (600, 290), (490, 355), (340, 620), (470, 640), (435, 420), (355, 480), (480, 590), (555, 430), (590, 540), (700, 455), (450, 628), (590, 750), (600, 910), (685, 955), (440, 800), (285, 850), (255, 955)]}
for i, q in RUN.items():
    save(np.array(Image.open(f"{B}/run/run-{i}.webp").convert("RGBA")), f"go-{i}")
    p = json.load(open(f"{B}/run/points.json"))[f"run-{i}"]
    out[f"go-{i}"] = {"knot": [round(p["knot"][0] / 900, 4), round(p["knot"][1] / 1100, 4)], "body": [0.498, 0.52], "foot": [0.498, round(1040 / 1100, 4)], "k": 1}
    M[f"go-{i}"] = [list(z) for z in q]
# she turns her back to us before a ladder, and climbs over its upper edge; there the line of the edge is her ground, so that it stays in its place
for d, new in (("back", "away"), ("over", "over")):
    for name, p in json.load(open(f"{B}/{d}/points.json")).items():
        n = name.replace(d, new)
        im = Image.open(f"{B}/{d}/{name}.webp").convert("RGBA")
        w, h = im.size
        W = round(h * 900 / 1100); dx = (W - w) // 2
        c = Image.new("RGBA", (W, h)); c.paste(im, (dx, 0))
        save(np.array(c), n)
        x = round(((510 if name == "over-4" else p["body"][0]) + dx) / W, 4)
        out[n] = {"knot": [-3, -3], "body": [x, 0.5], "foot": [x, round(p.get("edge", p["foot"][1]) / h, 4)], "k": round(1100 / h, 4)}
# turning round, braking and starting: clean changes of paintings, as in a film; the end of the scarf is behind her back while she turns
for d in ("run", "turn", "beam"):
    for name, p in json.load(open(f"{B}/{d}/points.json")).items():
        if d == "run" and name not in ("start", "stop"): continue
        save(np.array(Image.open(f"{B}/{d}/{name}.webp").convert("RGBA")), f"{name}")
        knot = p.get("knot") or ([p["body"][0], 335] if name == "skid" else None)
        out[name] = {"knot": [round(knot[0] / 900, 4), round(knot[1] / 1100, 4)] if knot else [-3, -3], "body": [round(p["body"][0] / 900, 4), 0.52], "foot": [round(p["body"][0] / 900, 4), round(1040 / 1100, 4)], "k": 1}
# what she does with her hands: the body is the one of the first picture of the jump, so the joints are its joints, and the arms have their own
A = {k: dict(zip(M["joints"], M["01"])) for k in ("give", "knock-1", "knock-2", "wave-1", "wave-2")}
A["give"].update(elB=(505, 522), haB=(622, 530), elF=(610, 480), haF=(717, 503))
A["knock-1"].update(shF=(550, 400), elF=(580, 488), haF=(688, 356))
A["knock-2"].update(shF=(545, 400), elF=(602, 475), haF=(750, 397))
A["wave-1"].update(shF=(545, 400), elF=(610, 400), haF=(610, 241))
A["wave-2"].update(shF=(545, 400), elF=(625, 375), haF=(656, 236))
KNEEL = [(487, 290), (457, 375), (530, 395), (517, 460), (385, 440), (592, 440), (475, 512), (342, 787), (517, 800), (417, 587), (480, 712), (553, 784), (555, 587), (617, 687), (665, 762), (450, 793), (460, 985), (305, 962), (255, 1000), (617, 787), (605, 950), (667, 1012)]
PET = [(532, 295), (490, 375), (570, 395), (552, 455), (425, 440), (612, 440), (512, 512), (345, 787), (500, 800), (457, 587), (520, 725), (569, 789), (570, 580), (657, 612), (778, 657), (450, 787), (457, 987), (320, 962), (270, 1012), (620, 800), (607, 950), (670, 1012)]
A["kneel"] = dict(zip(M["joints"], KNEEL))
A["pet-1"] = dict(zip(M["joints"], PET))
A["pet-2"] = A["pet-1"] | {"elF": (668, 595), "haF": (795, 616)}
A["pull-1"] = dict(zip(M["joints"], [(540, 193), (512, 274), (560, 305), (570, 383), (445, 350), (628, 350), (520, 420), (350, 690), (505, 695), (450, 440), (530, 570), (640, 665), (585, 470), (640, 560), (735, 640), (450, 690), (475, 830), (430, 950), (440, 1030), (565, 815), (500, 950), (565, 1020)]))
A["pull-2"] = dict(zip(M["joints"], [(370, 166), (337, 254), (392, 275), (395, 350), (275, 330), (465, 320), (380, 400), (345, 665), (510, 640), (340, 430), (450, 500), (600, 515), (455, 425), (545, 450), (665, 495), (450, 670), (500, 800), (525, 975), (625, 1025), (590, 770), (595, 940), (695, 975)]))
for name, p in json.load(open(f"{B}/act/points.json")).items():
    if name.endswith("-blink") or name in ("swing-2", "swing-3", "wind-1", "push", "carry"): continue  # nobody asks for them yet
    save(np.array(Image.open(f"{B}/act/{name}.webp").convert("RGBA")), f"act-{name}")
    out[f"act-{name}"] = {"knot": [round(p["knot"][0] / 900, 4), round(p["knot"][1] / 1100, 4)], "body": [0.5, 0.52], "foot": [0.5, round(1040 / 1100, 4)], "k": 1}
    if name.startswith("pull"): out[f"act-{name}"]["body"][0] = round((p["foot"][0] - 41) / 900, 4)  # her soles stay where they are
    if name in A: M[f"act-{name}"] = [list(A[name][j]) for j in M["joints"]]
pairs += ["01>act-give", "01>act-knock-1", "act-knock-1>act-knock-2", "01>act-knock-2", "01>act-wave-1", "act-wave-1>act-wave-2", "01>act-wave-2", "01>act-kneel", "act-kneel>act-pet-1", "act-pet-1>act-pet-2", "01>act-pull-1", "act-pull-1>act-pull-2", "01>act-pull-2"]
pairs += [f"go-{i}>go-{i % 8 + 1}" for i in (1, 3, 4, 5, 7, 8)] + [f"01>go-{i}" for i in (3, 4, 5, 6)] + ["04>go-5"]  # where the legs cross one another a clean change of paintings is better
M["pairs"] = [q for q in M["pairs"] if "climb" not in q and "back" not in q and "go-" not in q and "down-" not in q and "act-" not in q] + pairs
json.dump(M, open(f"{R}/tools/motion/aya.json", "w"))
json.dump(out, open(f"{R}/src/climb.json", "w"), indent=1)
print(out)
