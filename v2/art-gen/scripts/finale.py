"""The end of the level: house on its lawn, the big sister with the pie, tea table, seats, friends at the table. python finale.py <work dir> <forest dir> <mama-smile.webp> : in/f-*.png, house.json, mum.json, table.json"""
import json, os, sys
import numpy as np
from PIL import Image, ImageOps
sys.argv, AV = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv
import homes
from homes import Draw, G, S, INK, BARK, WOOD, PAPER, MOSS, DARK, HONEY, WALL, flat
W = os.path.abspath(AV[1]); F = AV[2]; GRASS, LIGHT, PATH = (150, 176, 92), (196, 200, 112), (216, 196, 158)
# ---- a second manner picture: our own strip of grass, so that the lawn goes over into it
im = Image.new("RGB", (512, 512), WALL); g = Image.open(f"{F}/ground-top.webp").convert("RGBA").crop((200, 0, 712, 150)); im.paste(g, (0, 40), g); p = Image.open(f"{F}/stump.webp").convert("RGBA"); p.thumbnail((380, 300)); im.paste(p, (66, 220), p); im.save(f"{G}/f-style.png")
def lawn(w, h, x0, x1, far, near, seed=4):
    """grass in perspective: far edge, near edge with blades hanging down, both sides run out in tufts"""
    d = Draw(w, h); r = np.random.RandomState(seed); cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; n = 90; t = np.linspace(-1, 1, n)
    top = [(cx + hw * a, far + (near - far) * .55 * abs(a) ** 2.6 - r.randint(2, 20)) for a in t]; bot = [(cx + hw * a, near - (near - far) * .30 * abs(a) ** 4 + (r.randint(6, 30) if i % 2 else -4)) for i, a in enumerate(t)]
    d.poly(top + bot[::-1], GRASS, 3); d.oval(cx - hw * .42, (far + near) / 2 + 14, hw * .34, (near - far) * .22, LIGHT, 0); d.oval(cx + hw * .5, (far + near) / 2 + 10, hw * .3, (near - far) * .2, LIGHT, 0); return d
def house():
    w, h = 1280, 1024; d = lawn(w, h, 30, 1250, 700, 950); q = d.q; R = (170, 88, 66); ox = 90
    d.poly([(556, 782), (724, 782), (760, 830), (830, 890), (900, 952), (560, 956), (572, 890), (566, 830)], PATH, 3)   # the path from the step to us
    r = np.random.RandomState(2); xs = np.linspace(545, 915, 30); d.poly([(x, 926 + r.randint(0, 14) - 16 * (i % 2)) for i, x in enumerate(xs)] + [(x, 958 + (20 if i % 2 else -2)) for i, x in enumerate(xs)][::-1], GRASS, 3)   # its near end is lost in the grass
    for x in range(70, 330, 46): d.rect(x, 700 - (x - 70) // 30, x + 24, 800 - (x - 70) // 30, 8, PAPER, 3)
    for x in range(960, 1220, 46): d.rect(x, 692 + (x - 960) // 30, x + 24, 792 + (x - 960) // 30, 8, PAPER, 3)
    d.rect(60, 730, 330, 746, 5, PAPER, 3); d.rect(950, 728, 1224, 744, 5, PAPER, 3)
    d.rect(350, 350, 930, 780, 14, (236, 220, 188)); d.rect(840, 90, 900, 260, 8, (168, 150, 138)); d.poly([(640, 46), (270, 356), (306, 404), (974, 404), (1010, 356)], R); d.oval(640, 250, 52, 52, (88, 94, 110))
    d.rect(560, 478, 720, 782, 76, (132, 92, 62)); d.oval(694, 640, 8, 8, HONEY, 2); d.poly([(540, 782), (740, 782), (752, 812), (528, 812)], (176, 168, 156))
    for x in (400, 776): d.rect(x, 500, x + 106, 640, 20, (88, 94, 110)); d.rect(x - 8, 642, x + 114, 670, 8, (150, 108, 74)); d.moss((x + 28, 638, 26, 14), (x + 78, 638, 26, 14))
    d.moss((370, 782, 60, 34), (480, 788, 40, 24), (800, 788, 44, 24), (910, 784, 60, 34), (470, 300, 60, 22))
    for x, y, c in ((380, 766, (226, 150, 130)), (350, 782, (238, 226, 200)), (900, 768, (226, 150, 130)), (930, 786, (150, 160, 206)), (300, 860, (238, 226, 200)), (1010, 850, (226, 150, 130)), (1060, 880, (238, 226, 200)), (220, 830, (150, 160, 206))): d.oval(x, y, 9, 9, c, 2)
    return d.save and d
MAN = ("Image 1 is a rough flat colour sketch. Image 2 shows only the painting manner and the colours: grass and a stump from the same game. Paint image 1 as a finished drawing in the manner of image 2: thin delicate dark-brown ink lines, soft transparent watercolour with many close tones, daylight from the upper left. Keep exactly the place, size, proportions and outline of every part of the sketch. {} "
 "Outside the drawing one completely flat even plain lilac colour #C8A8F0 everywhere: no sky, no trees, no shadow. No white areas on the grass. No people, no text.")
d = house(); d.save("finale-house"); H = [dict(id=f"f-home-1-{s}", w=1280, h=1024, seed=s, ref=[f"{G}/h-finale-house.png", f"{G}/f-style.png"], prompt=MAN.format(
 "It is one small cosy old house where mother lives, standing firmly on its own front garden, seen from the front and a little from above: cream plaster walls with dark wooden beams, a big soft red-brown tiled roof with moss, a round window under the roof, two windows with dark blue-grey panes and flower boxes, one closed round-topped wooden door with a small brass knob, a flat stone step. "
 "Round the house and in front of it lies a broad sunny yellow-green lawn in perspective, a sandy trodden path runs from the step towards us and gets wider, its near end is covered by grass blades, a low cream picket fence on both sides, small flowers and ferns at the walls. The near edge of the lawn ends in a row of many fine grass blades pointing down, the left and right ends of the lawn run out in tufts of grass.")) for s in (5, 6)]
json.dump(H, open(f"{W}/house.json", "w"), indent=1)
# ---- the big sister with the pie: the bust looks to the left, so it is mirrored
p = ImageOps.mirror(Image.open(AV[3]).convert("RGBA")); p = p.crop(p.getbbox()); p.thumbnail((430, 500), 3); im = Image.new("RGB", (448, 512), WALL); im.paste(p, ((448 - p.width) // 2, 512 - p.height), p); im.save(f"{G}/f-mum.png"); M = f"{G}/f-mum.png"
MUM = ("Draw the same young woman as in image 1 at full height, from the top of her head to her shoes: the same kind face with large dark-brown eyes and light blush, the same long straight black hair with fringe lying over her back, the same moss-green knitted cardigan over an oatmeal linen blouse; below it a long plain dark-brown skirt down to the calves, dark stockings and brown leather ankle boots. Natural grown-up proportions, small head, natural hands. Her mouth is closed in a gentle warm smile. {} "
 "No knitting, no needles, no scarf. The same fine dark pencil lines and soft hand-painted colours as in image 1. The whole figure is inside the picture with free space on every side. The background is one completely flat even plain lilac colour #C8A8F0, no floor, no shadow, nothing else. No text.")
PIE = "a round plate with one big golden round berry pie with a lattice top"
json.dump([dict(id=f"f-mum-stand-{s}", w=640, h=1088, seed=s, ref=[M], prompt=MUM.format(f"She stands upright, turned in three-quarter view to the right towards us, looking to the right, and carries in both hands in front of her waist {PIE}. Both feet stand side by side on the ground with a clear gap between the two boots, toes to the right and towards us.")) for s in (5, 6, 7)], open(f"{W}/mum.json", "w"), indent=1)
# ---- low long tea table, seen a little from above like the house, the middle stays free for the pie
def table():
    d = Draw(1152, 512); C, B = (236, 222, 194), (122, 150, 160)
    for x in (130, 980): d.rect(x, 250, x + 44, 470, 12, BARK)
    d.poly([(150, 130), (1002, 130), (1096, 290), (56, 290)], WOOD); d.poly([(56, 290), (1096, 290), (1096, 322), (56, 322)], BARK); d.poly([(214, 130), (938, 130), (1010, 290), (1004, 376), (860, 352), (700, 380), (540, 352), (380, 380), (250, 352), (148, 376), (142, 290)], PAPER, 3); d.d.line(d.q([(142, 290), (1010, 290)]), fill=(206, 190, 160), width=3 * S)
    d.oval(308, 168, 64, 56, B); d.oval(308, 112, 30, 11, B); d.oval(308, 99, 9, 9, WOOD, 3); d.poly([(366, 176), (424, 124), (432, 140), (374, 206)], B); d.d.arc([206 * S, 130 * S, 268 * S, 206 * S], 90, 270, fill=INK, width=10 * S)
    for x, y in ((210, 246), (424, 250), (760, 250), (930, 244), (836, 168)): d.oval(x, y + 24, 42, 12, C, 3); d.poly([(x - 30, y - 18), (x + 30, y - 18), (x + 20, y + 22), (x - 20, y + 22)], C, 3); d.oval(x, y - 18, 30, 9, (176, 104, 60), 3)
    return d
table().save("finale-table"); TEA = MAN.format("It is one low long wooden garden table for a tea party in the garden, seen from the front and a little from above, with a clean cream linen cloth hanging down in front with a fine green embroidered hem, a round blue-grey teapot on the left and five small cream cups on saucers filled with amber tea; the middle of the table between the cups is free and empty. No chairs, no flowers, no grass.")
PUT = f"Edit image 1, a drawing of a garden table. Keep the table, the cloth, the teapot and the cups, their size, place and lines exactly as they are. Add only one thing: in the free middle of the table stands {PIE}. The background stays one flat plain lilac colour #C8A8F0. No people, no text."
L = [dict(id="f-tea-table", w=1152, h=512, seed=5, ref=[f"{G}/h-finale-table.png", f"{G}/f-style.png"], prompt=TEA), dict(id="f-tea-table-pie", w=1152, h=512, seed=5, ref=[f"{W}/raw/f-tea-table.png"], prompt=PUT)]
def seat(k):
    d = Draw(384, 320)
    if k == 1: d.poly([(92, 110), (292, 110), (304, 262), (340, 290), (44, 290), (80, 262)], BARK); d.oval(192, 110, 100, 34, PAPER)
    if k == 2: d.rect(50, 130, 334, 280, 70, (176, 92, 72)); d.oval(192, 150, 124, 34, (200, 118, 92), 3)
    if k == 3: d.rect(76, 150, 104, 290, 8, BARK); d.rect(280, 150, 308, 290, 8, BARK); d.poly([(70, 96), (314, 96), (344, 136), (40, 136)], WOOD); d.rect(40, 136, 344, 160, 6, BARK)
    if k == 4: d.rect(146, 160, 238, 288, 26, (232, 218, 190)); d.poly([(192 + 150 * np.cos(t) * (1 if np.sin(t) < 0 else 1), 156 + (82 if np.sin(t) < 0 else 30) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 72)], (198, 120, 88)); d.oval(192, 104, 92, 22, (214, 142, 108), 2); d.moss((192, 288, 90, 14))
    if k == 5: d.poly([(80, 92), (304, 92), (326, 136), (58, 136)], WOOD); d.rect(58, 136, 326, 288, 8, WOOD); [d.d.line(d.q([(58, y), (326, y)]), fill=INK, width=3 * S) for y in (186, 238)]; d.rect(150, 150, 234, 172, 10, DARK, 3)
    return d
for k, t in enumerate(("one low tree stump to sit on, flat pale sawn top, brown bark, a little moss and a fern", "one thick round garden cushion to sit on, soft terracotta-red linen with cream stitches and a button in the middle", "one small low wooden bench with two legs, honey-brown boards", "one small sturdy mushroom to sit on, a wide flat muted apricot cap without spots, thick pale stem, moss at the foot", "one old wooden apple box turned over to sit on, pale boards, a grip hole in the front, no writing"), 1):
    seat(k).save(f"stool-{k}"); L.append(dict(id=f"f-stool-{k}", w=384, h=320, seed=5, ref=[f"{G}/h-stool-{k}.png", f"{G}/f-style.png"], prompt=MAN.format(f"It is {t}, seen from the front and a little from above. It stands alone.")))
json.dump(L, open(f"{W}/table.json", "w"), indent=1)
# ---- the other poses of the big sister are painted from the chosen standing one (raw/f-mum-stand-7.png)
T7 = f"{W}/raw/f-mum-stand-7.png"
if os.path.exists(T7):
    a = Image.open(T7).convert("RGB"); a.resize((400, 680), 3).save(f"{G}/f-mum-full.png"); U = f"{G}/f-mum-full.png"; flat(f"{F}/../aya-hop/01.webp", "f-aya", (448, 832)); A = f"{G}/f-aya.png"
    SAME = ("Draw the woman from image 1 again in another pose, exactly the same person of exactly the same age: the same kind face, light blush, long straight black hair with fringe, moss-green knitted cardigan, oatmeal linen blouse, long dark-brown skirt, dark stockings, brown ankle boots, the same size, the same fine dark pencil lines and soft colours. Natural proportions, natural hands with five fingers, mouth closed in a gentle warm smile. {} "
     "The whole picture is inside the frame with free space on every side. The background is one completely flat even plain lilac colour #C8A8F0, no floor, no shadow, nothing else. No text.")
    L = [dict(id="f-sister-put-1", w=832, h=1088, seed=5, ref=[U], prompt=SAME.format(f"She stands turned to the right, seen almost from the side, bends forward a little at the hips and holds {PIE} out in front of her with both arms, at the height of her hips, looking down at the pie. Both feet on the ground.")),
     dict(id="f-sister-put-2", w=832, h=1088, seed=5, ref=[U], prompt=SAME.format(f"She stands turned to the right, seen almost from the side, bends far forward at the hips with slightly bent knees and with both stretched arms sets {PIE} down in front of her at the height of her knees, as if on a low table which is not drawn, looking down at the pie. Both feet on the ground.")),
     dict(id="f-sister-hug-2", w=832, h=896, seed=5, ref=[U, A], prompt=SAME.format("No pie, no plate. She kneels on the ground, turned to the left, and softly holds her younger sister, the girl from image 2, in her arms. The girl stands at the left, turned to the right, her head as high as the head of her big sister, and has put both arms round her neck; she is exactly the same schoolgirl as in image 2, of the same age, slim, with the same long legs and the same proportions: short black bob hair with a yellow hair clip, white shirt collar, ochre-yellow jacket with buttons, thick rust-red knitted scarf wound round the neck, dark bottle-green trousers, brown lace-up boots, and her brown leather satchel hanging at her hip on a strap across the body. Their cheeks touch, both have their eyes closed in calm happy curved lines and smile with closed mouths. Exactly two people.")),
     dict(id="f-sister-hug-1", w=832, h=896, seed=5, ref=[f"{W}/raw/f-sister-hug-2.png"], prompt="Edit image 1, a drawing of a big sister hugging her little sister. Keep both people, their clothes, hair, arms, size, place and lines exactly as they are. Change only the eyes: both have their dark-brown eyes open and look at each other with a gentle smile, mouths closed. The background stays one flat plain lilac colour #C8A8F0. No text."),
     dict(id="f-sister-sit", w=704, h=896, seed=5, ref=[U], prompt=SAME.format("No pie, no plate. She sits at ease on a low wooden stool, turned in three-quarter view to the right, looking to the right, and holds a small cream cup of tea in both hands in front of her. Both feet on the ground."))]
    json.dump(L, open(f"{W}/sisterposes.json", "w"), indent=1)
