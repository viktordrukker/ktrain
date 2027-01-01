"""Buttons, keys, mother's house, nuts and rain of the forest. python homes.py <work dir> <forest dir> : writes guides in/h-*.png and ui.json, home.json, nuts.json
Every shape is first a flat coloured sketch, so that buttons and keys have exact outlines and a clean place for a letter; the manner comes from the finished mushroom and stump."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
W, F = os.path.abspath(sys.argv[1]), sys.argv[2]; WALL = (200, 168, 240); G = f"{W}/in"; S = 4
BARK, WOOD, PAPER, MOSS, INK, DARK, HONEY = (122, 88, 64), (196, 156, 110), (246, 236, 212), (126, 156, 84), (74, 54, 46), (92, 66, 50), (224, 169, 63)
st = Image.new("RGB", (512, 512), WALL)
for n, w, y in (("mushroom-1", 330, 6), ("stump", 420, 262)):
    p = Image.open(f"{F}/{n}.webp").convert("RGBA"); p = p.resize((w, p.height * w // p.width), 3); st.paste(p, ((512 - w) // 2, y), p)
st.save(f"{G}/h-style.png")
class Draw:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGB", (w * S, h * S), WALL); s.d = ImageDraw.Draw(s.im)
    def q(s, p): return [(x * S, y * S) for x, y in p]
    def poly(s, p, c, ink=4): s.d.polygon(s.q(p), fill=c); ink and s.d.line(s.q(p + p[:2]), fill=INK, width=ink * S, joint="curve")
    def soft(s, p, c, ink=4):
        """the same outline without corners"""
        p = [np.array(q, float) for q in p]
        for _ in range(4): p = [r for a, b in zip(p, p[1:] + p[:1]) for r in (a * .75 + b * .25, a * .25 + b * .75)]
        s.poly([tuple(q) for q in p], c, ink)
    def oval(s, x, y, a, b, c, ink=4): s.d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=c, outline=INK if ink else None, width=ink * S)
    def rect(s, x0, y0, x1, y1, r, c, ink=4): s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=c, outline=INK if ink else None, width=ink * S)
    def moss(s, *spots): [s.oval(x, y, a, b, MOSS, 0) for x, y, a, b in spots]
    def save(s, n): s.im.resize((s.w, s.h), 3).save(f"{G}/h-{n}.png"); return s.w, s.h
STYLE = ("Image 1 is a rough flat colour sketch. Image 2 shows only the painting manner: a mushroom and a stump from the same game. Paint image 1 as a finished drawing in the manner of image 2: thin delicate dark-brown ink lines, soft transparent watercolour with many close tones, daylight from the upper left. "
 "Keep exactly the place, size, proportions and outline of every part of the sketch. {} The background is one completely flat even plain lilac colour #C8A8F0 everywhere, no ground, no shadow on it, nothing else. No text, no letters, no mushrooms, no stump.")
J = {"ui": [], "home": [], "nuts": []}
def job(g, n, text, size, seed=5, ref=None, **k): J[g].append(dict(id=f"h-{n}", w=size[0], h=size[1], seed=seed, ref=ref or [f"{G}/h-{n}.png", f"{G}/h-style.png"], prompt=text if ref else STYLE.format(text), **k))
# ---- buttons: a slice of a branch, bark round it, moss at the foot, the sign is carved in and filled with moss or dark wood
def slice_(mark):
    d = Draw(512, 512); d.oval(256, 276, 196, 196, BARK); d.oval(256, 256, 196, 196, BARK); d.oval(256, 254, 166, 166, PAPER, 3); mark(d); d.moss((120, 410, 46, 26), (176, 444, 50, 24), (380, 428, 44, 24), (418, 388, 26, 26)); return d
DISC = "It is one round button: a slice of a birch-pale branch with a brown bark rim, soft green moss cushions and two tiny ferns low on the rim; the cut wood is smooth and pale cream without rings. In its middle there is one big simple sign of soft thick green moss: "
job("ui", "play", DISC + "a triangle with round corners pointing to the right, filled completely with moss.", slice_(lambda d: d.poly([(206, 160), (206, 348), (350, 254)], MOSS)).save("play"))
def house(d): d.poly([(256, 146), (140, 250), (168, 250), (168, 350), (344, 350), (344, 250), (372, 250)], (176, 92, 66)); d.rect(232, 276, 280, 350, 18, PAPER, 3)
job("ui", "home", DISC.replace("of soft thick green moss", "carved of warm red-brown wood") + "a little house with a pointed roof and a pale arched door.", slice_(house).save("home"))
def arrow(f):
    d = Draw(640, 448); m = lambda p: [(x if f else 640 - x, y) for x, y in p]; a = [(60, 130), (400, 130), (400, 60), (590, 224), (400, 388), (400, 318), (60, 318)]
    d.poly(m([(x, y + 22) for x, y in a]), DARK); d.poly(m(a), BARK); d.poly(m([(86, 156), (426, 156), (426, 116), (550, 224), (426, 332), (426, 292), (86, 292)]), PAPER, 3); d.moss(*[(x if f else 640 - x, y, a_, b) for x, y, a_, b in ((92, 326, 44, 22), (150, 342, 50, 20), (414, 392, 30, 18))]); return d
for n, f in (("right", 1), ("left", 0)): job("ui", n, f"It is one wooden arrow sign pointing to the {n}: a thick board cut out as a broad arrow, brown bark edge, smooth clean pale cream wood inside without rings, grain or marks, soft green moss and a tiny fern on its lower edge.", arrow(f).save(n))
def key(w, h, point=0, face=PAPER, rim=WOOD):
    d = Draw(w, h); x0, x1, y0, y1 = 40, w - 40, 44, h - 112
    if point: a = lambda k, dy=0: [(x0 + 120 + k, y0 + k + dy), (x1 - k, y0 + k + dy), (x1 - k, y1 - k + dy), (x0 + 120 + k, y1 - k + dy), (x0 + k * 1.3, (y0 + y1) / 2 + dy)]; d.poly(a(0, 54), DARK); d.poly(a(0), rim); d.poly(a(30), face, 3)
    else: d.rect(x0, y0 + 54, x1, y1 + 54, 54, DARK); d.rect(x0, y0, x1, y1, 54, rim); d.rect(x0 + 30, y0 + 28, x1 - 30, y1 - 28, 34, face, 3)
    d.moss((x0 + 70 + 90 * point, y1 + 52, 54, 20), (x0 + 150 + 60 * point, y1 + 62, 50, 16), (x1 - 80, y1 + 54, 50, 20)); return d
CAP = "It is one {} keyboard key made by a forest craftsman: a thick rounded block of warm honey-brown wood seen almost from above, its darker front side below, and on top one big smooth perfectly clean empty pale cream paper face; soft green moss and a tiny fern along the lower edge. "
job("ui", "key", CAP.format("square"), key(448, 448).save("key")); job("ui", "key-long", CAP.format("long, wide"), key(1024, 384).save("key-long"))
def erase():
    d = key(576, 448, 1); d.d.line(d.q([(430, 122), (330, 210)]), fill=(150, 104, 66), width=15 * S); d.poly([(342, 178), (362, 202), (322, 268), (232, 276), (262, 196)], (214, 176, 104), 3); d.d.line(d.q([(336, 186), (352, 206)]), fill=(168, 70, 54), width=10 * S); return d
job("ui", "key-erase", CAP.format("wide, pointed to the left like an arrow") + "On the paper face lies one tiny broom of dry yellow grass with a wooden handle and a red string, sweeping to the left.", erase().save("key-erase"))
WAIT = "Edit image 1, a drawing of a wooden key. Keep the key, its clean empty face, its size, place and outline exactly as they are. Change only two things: the wooden frame round the face becomes warm shining honey-golden, and in the moss along the lower edge small golden-yellow flowers have opened. No text, no letters. The background stays one flat plain lilac colour #C8A8F0, no glow."
for n, s in (("key", (448, 448)), ("key-long", (1024, 384)), ("key-erase", (576, 448))): job("ui", n + "-wait", WAIT, s, ref=[f"{W}/raw/h-{n}.png"])
# ---- nuts and rain
SIDE = "Seen from the side at eye level. "
def nut(k):
    d = Draw(448, 448)
    if k == 1: d.oval(224, 262, 122, 140, (190, 130, 76)); d.soft([(96, 214), (110, 120), (190, 84), (264, 84), (338, 120), (352, 214), (290, 190), (224, 214), (160, 190)], (128, 158, 84))
    if k == 2: d.oval(224, 276, 104, 140, (186, 138, 70)); d.oval(224, 168, 124, 76, (132, 100, 66)); d.rect(212, 52, 234, 104, 8, (112, 84, 56))
    if k == 3: d.oval(224, 236, 138, 150, (206, 168, 116)); d.d.arc([170 * S, 92 * S, 286 * S, 380 * S], 90, 270, fill=INK, width=5 * S)
    if k == 4: d.soft([(224, 82), (284, 120), (352, 190), (368, 270), (320, 342), (224, 362), (128, 342), (80, 270), (96, 190), (164, 120)], (140, 82, 54)); d.oval(224, 318, 116, 44, (222, 190, 146), 3)
    return d
for k, t in enumerate(("one ripe hazelnut, smooth warm brown, sitting in its fresh green leafy husk", "one acorn standing upright, honey-brown, with a rough scaly cap and a short stalk on top", "one whole walnut with a pale wrinkled shell and one seam", "one shiny chestnut, deep red-brown, with a pale flat spot low down"), 1): job("nuts", f"nut-{k}", f"It is {t}. " + SIDE, nut(k).save(f"nut-{k}"))
def hollow():
    d = Draw(704, 960); d.poly([(150, 0), (560, 0), (548, 300), (566, 560), (600, 800), (690, 930), (560, 900), (470, 940), (380, 905), (270, 945), (190, 900), (20, 930), (112, 800), (150, 560), (160, 300)], BARK); d.oval(356, 380, 142, 168, (150, 112, 78)); d.oval(356, 384, 112, 136, (64, 46, 42), 3); d.rect(190, 520, 522, 566, 20, (158, 122, 84)); d.moss((180, 700, 50, 90), (150, 850, 90, 40), (540, 860, 90, 40), (300, 528, 90, 14)); return d
job("nuts", "hollow-1", "It is the lower part of one huge old tree trunk with furrowed warm brown bark, moss and ferns on its roots; in the middle a big friendly round hollow with a smooth rounded wooden rim, warm soft dark brown inside, empty, a squirrel's home, and below it a level wooden ledge with moss to sit on. The trunk goes up out of the picture. " + SIDE, hollow().save("hollow-1"))
def brook():
    d = Draw(1024, 384); d.poly([(0, 150), (1024, 150), (1024, 384), (0, 384)], (126, 176, 182)); [d.oval(x, y, a, b, c) for x, y, a, b, c in ((110, 262, 100, 62, (168, 164, 152)), (270, 306, 70, 40, (190, 176, 156)), (520, 318, 110, 40, (150, 152, 148)), (690, 300, 60, 36, (196, 180, 160)), (900, 268, 110, 64, (164, 162, 156)))]; return d
job("nuts", "brook", "It is a shallow clear forest brook cut from the side like a strip: the calm light blue-green water has a level upper edge with fine white ripples, on its bed lie smooth rounded grey and sandy pebbles, some with moss. Above the water there is only the flat lilac background. ", brook().save("brook"))
def bend(p):
    """a smooth line led by these points"""
    for _ in range(4): p = [p[0]] + [(a[0] * (1 - k) + b[0] * k, a[1] * (1 - k) + b[1] * k) for a, b in zip(p, p[1:]) for k in (.25, .75)] + [p[-1]]
    return p
def leaf():
    d = Draw(960, 640); d.soft([(60, 150), (130, 84), (260, 84), (420, 170), (600, 320), (760, 430), (910, 470), (900, 500), (740, 520), (560, 470), (380, 360), (220, 270), (100, 230)], (122, 160, 86)); d.d.line(d.q(bend([(70, 150), (260, 176), (440, 272), (620, 400), (780, 474), (880, 490)])), fill=(196, 208, 140), width=9 * S); d.d.line(d.q(bend([(76, 156), (84, 380), (40, 610)])), fill=(104, 136, 72), width=20 * S); return d
job("nuts", "leaf-slide", "It is one gigantic fresh green leaf on a thick curved stalk, bent into a long smooth slide that runs down from the upper left to the lower right, with a raised rounded rim on both sides, a pale middle vein and a few round raindrops on it. " + SIDE, leaf().save("leaf-slide"))
def roof():
    d = Draw(960, 832); d.rect(420, 360, 540, 800, 40, (226, 212, 186)); d.soft([(40, 430), (40, 400), (70, 260), (200, 130), (400, 66), (560, 66), (760, 130), (890, 260), (920, 400), (920, 430)], (172, 104, 76)); d.oval(480, 402, 440, 46, (232, 216, 190)); d.moss((300, 110, 90, 30), (480, 800, 150, 24), (820, 250, 50, 40)); return d
job("nuts", "mushroom-roof", "It is one very tall forest mushroom that gives shelter from the rain: a huge wide domed cap of muted rose-brown, clean without spots, fine gills below, a slim tall pale stem and plenty of free dry room under the cap on both sides; moss on the cap and at the foot. " + SIDE, roof().save("mushroom-roof"))
def drops():
    d = Draw(640, 320)
    for x, y, r in ((110, 176, 44), (300, 190, 62), (510, 180, 36)): t = np.linspace(0, 2 * np.pi, 120); d.poly([(x + 1.3 * r * np.sin(a) * np.sin(a / 2) ** 1.6, y - r * .55 - 1.55 * r * np.cos(a)) for a in t], (150, 200, 220))
    return d
job("nuts", "drops", "These are three separate clear raindrops of different size, pale blue, round below and pointed at the top, each with one soft light spot. ", drops().save("drops"))
# ---- mother's house
def home():
    d = Draw(1088, 960); R = (170, 88, 66); d.rect(250, 400, 850, 900, 20, (236, 220, 188)); d.rect(778, 120, 838, 300, 8, (168, 150, 138)); d.poly([(550, 70), (150, 420), (190, 470), (910, 470), (950, 420)], R); d.oval(550, 300, 56, 56, (88, 94, 110)); d.rect(460, 540, 640, 900, 86, (132, 92, 62)); d.oval(612, 740, 8, 8, HONEY, 2)
    for x in (300, 690): d.rect(x, 590, x + 112, 740, 22, (88, 94, 110)); d.rect(x - 10, 742, x + 122, 770, 8, (150, 108, 74)); d.moss((x + 30, 738, 28, 14), (x + 84, 738, 28, 14))
    d.rect(420, 896, 680, 926, 8, (168, 160, 150)); d.moss((230, 890, 90, 40), (880, 890, 90, 40), (330, 250, 80, 30), (760, 380, 80, 24)); return d
HOME = "It is one small cosy old house in the forest, where mother lives: clean warm cream plaster walls with dark wooden beams, a big soft red-brown tiled roof with moss, a round window under the roof, two windows with flower boxes, one round-topped wooden front door with a small brass knob, a stone chimney, one flat stone step, ferns at the corners. "
job("home", "home-dark", HOME + "The door is closed, the window panes are calm dark blue-grey, nobody is at home yet. Front view.", home().save("home-dark"))
ED = "Edit image 1, a drawing of a small house. Keep the house, its roof, walls, windows, size, place and lines exactly as they are. Change only this: {} The background stays one flat plain lilac colour #C8A8F0 without any glow."
job("home", "home-lit", ED.format("warm golden light shines behind all panes of the two windows and the round window."), (1088, 960), ref=[f"{W}/raw/h-home-dark.png"]); job("home", "home-open", ED.format("the front door stands wide open to the inside, and through the open round-topped doorway one sees only a warm golden cosy glow and a piece of a wooden floor."), (1088, 960), ref=[f"{W}/raw/h-home-lit.png"])
def gate(o=0):
    d = Draw(960, 704); C = (150, 110, 76)
    for x in (90, 790): d.rect(x, 130, x + 80, 660, 16, BARK); d.oval(x + 40, 124, 54, 26, MOSS)
    d.rect(180, 250, 780, 300, 12, C); d.rect(180, 540, 780, 590, 12, C)
    for x in range(196, 760, 96): d.rect(x, 190 + abs(x - 440) // 6, x + 70, 640, 22, WOOD)
    d.rect(300, 290, 660, 556, 26, PAPER); d.moss((130, 664, 90, 26), (830, 664, 90, 26)); return d
job("home", "gate-1", "It is one low garden gate of wooden boards between two thick mossy posts, and on its middle is fixed one large smooth perfectly clean empty pale cream board with rounded corners, where a pattern will be laid. Front view, ferns at the posts.", gate().save("gate-1"))
def table():
    d = Draw(1088, 704); d.oval(544, 300, 470, 90, WOOD); d.poly([(130, 330), (958, 330), (900, 372), (190, 372)], BARK, 0)
    for x in (190, 850): d.rect(x, 350, x + 52, 670, 14, BARK)
    d.oval(544, 292, 380, 62, PAPER, 3); d.oval(500, 190, 92, 84, (122, 150, 160)); d.oval(500, 106, 44, 16, (122, 150, 160)); d.oval(500, 90, 12, 12, WOOD, 3); d.poly([(408, 200), (340, 130), (330, 148), (400, 250)], (122, 150, 160)); d.d.arc([566 * S, 130 * S, 656 * S, 250 * S], -90, 90, fill=INK, width=14 * S)
    for x in (250, 720, 850): d.poly([(x - 40, 224), (x + 40, 224), (x + 28, 286), (x - 28, 286)], (232, 214, 190)); d.oval(x, 224, 40, 12, (176, 104, 60), 3)
    d.oval(640, 300, 64, 18, (232, 214, 190), 3); [d.oval(x, y, 20, 15, (212, 158, 90), 3) for x, y in ((612, 284), (650, 282), (634, 262))]; return d
job("home", "table-1", "It is one round wooden garden table with a clean cream linen cloth, laid for tea: a round blue-grey teapot, three cream cups with amber tea and a small plate with round golden buns. Seen from the side, a little from above. Empty of people, no chairs.", table().save("table-1"))
for k, v in J.items(): json.dump(v, open(f"{W}/{k}.json", "w"), indent=1); print(k, [x["id"] for x in v])
# ---- mother at full height: her face and clothes come from mama/1-calm.webp, the girl from aya-hop
def flat(src, n, size, box=None):
    p = Image.open(src).convert("RGBA"); p = p.crop(p.getbbox()); p = p.crop(box) if box else p; p.thumbnail((size[0] - 20, size[1] - 20), 3); im = Image.new("RGB", size, WALL); im.paste(p, ((size[0] - p.width) // 2, size[1] - p.height - 10), p); im.save(f"{G}/{n}.png"); return f"{G}/{n}.png"
M, A = flat(f"{F}/../mama/1-calm.webp", "h-mama", (448, 512)), flat(f"{F}/../aya-hop/01.webp", "h-aya", (320, 512)) if os.path.exists(f"{F}/../aya-hop/01.webp") else None
WOMAN = ("Draw the same woman as in image 1 at full height from head to feet: the same calm kind face with large dark-brown eyes, the same long straight black hair with fringe, the same moss-green knitted cardigan over an oatmeal linen blouse; below it a long dark-brown skirt and soft brown leather shoes. Natural grown-up proportions, natural hands with five fingers, mouth closed in a small warm smile. {} "
 "No knitting, no needles. The same fine dark pencil lines and soft hand-painted colours as in image 1. The whole figure is inside the picture with free space on every side. The background is one completely flat even plain lilac colour #C8A8F0, no floor, no shadow, nothing else. No text.")
L = [dict(id="h-mama-stand", w=640, h=1024, seed=5, ref=[M], prompt=WOMAN.format("She stands quietly, turned in three-quarter view to the left, looking to the left, both hands folded in front of her.")),
 dict(id="h-mama-sit", w=768, h=896, seed=5, ref=[M], prompt=WOMAN.format("She sits on a simple low wooden stool, turned in three-quarter view to the left, looking to the left, her hands resting in her lap, feet on the floor.")),
 dict(id="h-mama-hug-1", w=832, h=896, seed=5, ref=[M], prompt=WOMAN.format("She kneels on one knee, turned to the left, looking to the left at somebody small, and holds both arms wide open to the left and to the front, inviting a child into a hug."))]
if A: L.append(dict(id="h-mama-hug-2", w=832, h=896, seed=5, ref=[M, A], prompt=WOMAN.format("She kneels, turned to the left, and softly hugs the little girl from image 2, who stands at the left, much smaller than her, leaning against her with both arms round her neck; the girl has the same short black hair, ochre jacket, rust-red scarf, teal trousers and brown boots as in image 2 and is seen from the side and a little from behind. Both have their eyes closed and smile quietly with closed mouths.")))
json.dump(L, open(f"{W}/mama.json", "w"), indent=1); print("mama", [x["id"] for x in L])
