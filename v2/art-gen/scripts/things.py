"""Jobs for the things of the forest platformer (folder forest/, points in forest/things.json). Usage: python things.py <work dir> <forest dir>
Same wall, same style words as forest.py; the finished forest pictures are the style reference. Paint with thingsgen.py, cut with thingsfinal.py."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, F = sys.argv[1:3]; G = os.path.abspath(os.path.join(W, "things-guides")); R = os.path.abspath(os.path.join(W, "things-raw")); os.makedirs(G, exist_ok=True); os.makedirs(R, exist_ok=True); os.makedirs(os.path.join(W, "things-jobs"), exist_ok=True)
WALL = (200, 168, 240); HEXW = "#C8A8F0"
def sheet(name, size, *parts):
    c = Image.new("RGB", size, WALL)
    for n, x, y, w, box in parts:
        i = Image.open(f"{F}/{n}.webp").convert("RGBA"); i = i.crop(box) if box else i; i = i.resize((w, round(w * i.height / i.width)), 3); c.paste(i, (x, y), i)
    c.save(f"{G}/{name}.png")
sheet("moss", (848, 448), ("ground-top", 0, 28, 848, (1120, 0, 1968, 420)))
sheet("set", (1024, 512), ("stump", 10, 130, 500, None), ("mushroom-2", 530, 50, 470, None))
sheet("earth", (1024, 288), ("ground-top", 0, 0, 1024, (980, 130, 2004, 440)))
STYLE = ("Hand-painted background art from a warm hand-drawn 2D anime feature film: very thin, delicate, slightly broken dark-brown pencil lines, rich soft watercolour and gouache shading with many close tones and painted light, muted natural forest greens and warm browns, "
         "gentle daylight from the upper left. Use only the drawing style, the line and the colours of image 1, not its composition and not its objects. Not a flat cartoon, no thick black outlines. ")
CUT = f" It stands alone on one completely flat, even, plain lilac background of colour {HEXW}, no floor, no water, no shadow on the background, no gradient, no border, nothing else in the picture. The whole object is inside the picture with free space on every side. Friendly and calm, no face. No text, no letters, no signs."
SIDE = (" It is big and fills most of the picture. Painted with the same care as image 1: many close tones, soft forest shade, warm reflected light, fine texture, thin broken pencil lines; subdued colours, no shine, no pure white. The object itself is clean and simple, not an icon, not clip art.")
def job(id, text, w, h, seeds=(1, 2), ref="moss", **k): return [dict(id=f"{id}-{s}", prompt=STYLE + text, w=w, h=h, seed=s, ref=[f"{G}/{r}.png" for r in ref.split()], **k) for s in seeds]
def thing(id, text, w, h, seeds=(1, 2), ref="moss", **k): return job(id, text + SIDE + CUT, w, h, seeds, ref, **k)
SAME = " Everything else stays exactly as it is: the same place, size, outline, details and pencil lines, and the flat plain lilac background, without any glow on the background."
def edit(id, src, text, w, h, seeds=(1,)): return [dict(id=f"{id}-{s}", prompt="Edit this painting. " + text + SAME, w=w, h=h, seed=s, ref=[f"{R}/{src}.png"]) for s in seeds]
PICK = json.load(open(f"{W}/things-pick.json")) if os.path.exists(f"{W}/things-pick.json") else {}   # chosen paintings that get a second state
ORDER = ("bank-deep lamps lamps-hang lamps-lit bells bells-2 bells-shut planks3 posts t4-rope bridge-again hide hide-front hide-open ladders climb-tree rock-wall a4-lilies blooms-lit seats blooms g8 t8-a log-bridge t6-water t6-deep banks a0-5-reeds petals a0-1-ladder a0-1-ladder-2 basket a0-6-islet vines a7-stars a7-stars-lit a5-turtles a5-turtles-awake holds cliff a2-logs a3-stones "
         "splash a0-7-burrow a0-7-burrow-back play   t8-rail flowers").split()   # crystals and boughs are painted in the branch v2-art, butterflies, fireflies and leaves in v2-art-birds
def put(name, jobs):
    if name in ORDER: json.dump(jobs, open(os.path.join(W, "things-jobs", f"{ORDER.index(name):02d}-{name}.json"), "w"), indent=1, ensure_ascii=False); print(name, len(jobs))

def v(*groups): return [j for z in zip(*groups) for j in z]      # one of each first
STONE = (" The top is a calm, level, broad platform, seen as a narrow ellipse, covered with soft velvety green moss that hangs a little over the edge. The front of the stone is one big smooth clean area of muted pale warm grey without spots, cracks or pattern, towards the sides it turns softly into deep slate and warm brown-grey shade; no frame and no ring around the light area. "
         "A few velvety moss cushions on one shoulder and at the foot, one small fern and some clover leaves at the foot; the lowest part is a little darker, as if wet from a brook. A natural, slightly uneven, rounded outline like a stone polished by water.")
put("t1-stones", thing("stone-1", "One single tall old mossy boulder, like a high step to jump on, almost twice as high as wide, standing upright, as wide at the top as at the foot." + STONE, 704, 1152, (1, 2)) +
  thing("stone-2", "One single big old mossy boulder, like a high step to jump on, clearly higher than wide, standing upright, as wide at the top as at the foot." + STONE, 768, 1152, (3, 4)) +
  thing("stone-3", "One single big old mossy boulder, like a step to jump on, a little higher than wide, as wide at the top as at the foot." + STONE, 832, 1024, (1, 2)))

CRY = (" In front of all stands one very broad, stout, upright crystal, three times as broad as the others and only a little higher, like a big plump block with a softly rounded blunt top; its whole front is one big smooth clean area of pale colour without lines or reflections, and towards its sides it turns into deeper colour. "
       "The smaller crystals lean apart behind it and beside it, filled with richer watercolour colour, darker at the foot, with softly rounded blunt worn tips like sea glass. Seen from the side. Gentle, soft, rounded, not sharp, not a tower, not a monument. ")
put("t2-crystals", v(thing("crystal-1", "One single dense cluster of gentle forest crystals, muted sea green and teal." + CRY + "Four small crystals, two at each side. All grow out of one low rounded grey stone with soft green moss and a fern.", 896, 832, (5, 6)),
  thing("crystal-2", "One single wide low cluster of gentle forest crystals, muted dusty rose and peach pink." + CRY + "Eight short small crystals of different height around it like a low crown, wider than high. All grow out of a flat cushion of moss with clover leaves and three small pebbles, without a big stone.", 1024, 768, (5, 6)),
  thing("crystal-3", "One single cluster of gentle forest crystals, muted honey yellow and amber." + CRY + "One long slender crystal stands high behind its left side and two tiny ones at its right foot. All grow out of two flat layered mossy stones with a small fern at the right.", 832, 960, (5, 6))))

put("t3-lantern", thing("lantern", "One single round paper lantern, hanging from one small loop of brown cord above it. Warm cream paper over thin horizontal bamboo hoops, hardly visible; a dark wooden ring at the top and at the bottom, one short soft tassel below. The whole front is one big smooth clean area of muted pale cream paper without pattern, towards the sides it turns into soft honey brown shade. The lantern is not lit.", 704, 1024, (1, 2, 3)))

PL = " Old soft grey-brown wood with fine grain, rounded worn edges, a little moss at one corner. No nails, no holes, no rope."
BOARD = " It is a piece of a small footbridge, lying flat and level, seen from the front and slightly from above: a broad light top face and below it the darker front edge, both exactly horizontal, short and thick, about twice as wide as high. Old soft wood with fine grain, rounded worn edges. No nails, no holes, no rope."
put("a6-planks", [j for n, t, x in ((1, "grey-brown wood, a little moss at the left corner", ""), (2, "honey brown wood with one round knot", ""), (3, "reddish brown wood, one corner worn round", ""), (4, "pale driftwood with long wavy grain", ""), (5, "dark brown wood, made from a half log with bark left on the front edge", ""), (6, "olive grey wood with soft moss along the front edge and one tiny clover leaf", "")) for j in thing(f"plank-{n}", f"One single short thick wooden board, {t}." + BOARD, 832, 512, (1, 2))])
put("t4-bridge", thing("post", "One single upright round wooden post, like the end post of a small rope bridge: straight, slim, with a rounded top, two turns of brown rope tied around its upper part, moss and short grass at its foot.", 512, 1024))
put("t4-rope", job("rope", "One single thick old brown hemp rope, twisted of three strands, running perfectly straight and level across the whole picture from the left edge to the right edge, exactly in the middle, everywhere equally thick, as thick as a third of the picture height, tiny loose fibres." + f" Above and below only a flat plain even lilac background of colour {HEXW}. No knots, no ends, no moss, no text.", 1024, 256, (1, 2), "moss", tile="x"))

STAR = " A hand-carved wooden toy, plump, seen from the front, upright. Covered with old pale paint, quiet greyish cream, a little wood grain shining through, a thin darker rim. It does not shine. No cord, no hole."
put("a7-stars", v(thing("star-1", "One single five-pointed star with five short, softly rounded points, symmetrical." + STAR, 768, 768), thing("star-2", "One single five-pointed star with five slender but rounded points, each with one soft carved ridge from the middle to the tip, slightly tilted." + STAR, 768, 768),
  thing("star-3", "One single very plump five-pointed star like a soft cushion or a biscuit, with a smaller star carved into its middle as a thin line." + STAR, 768, 768), thing("star-4", "One single six-pointed star with six short rounded points and a small round carved knob in the middle." + STAR, 768, 768)))

put("t6-water", job("water-top", "A calm forest brook seen exactly from the side as one wide horizontal strip of water. The upper edge of the water is almost straight and level, with tiny soft low ripples, a thin light line of reflected sky along it; below it clear muted blue-green water with a few long soft horizontal ripple strokes, turning calm and a little deeper towards the bottom edge. "
    f"Above the water only a flat plain even lilac background of colour {HEXW}. No foam, no splashes, no plants, no stones, no fish, no shore, no text.", 2048, 384, (1, 2), "moss", tile="x", steps=5))
def crop(src, box, size, name):
    p = f"{R}/{src}.png"; q = f"{G}/{name}.png"
    if os.path.exists(p): Image.open(p).convert("RGB").crop(box).resize(size, 3).save(q)
crop("water-top-1", (0, 150, 480, 384), (976, 480), "water")
put("t6-deep", [dict(id=f"water-deep-{k}", w=1024, h=1024, seed=k, ref=[f"{G}/water.png"], tile="xy", prompt="Image 1 is a small piece of painted water. Fill the whole picture from edge to edge with only this same water, calm and deep, muted blue-green, in soft wide watercolour washes with very close tones, a few faint long horizontal brush strokes, low contrast, everywhere equally light. An abstract even texture of water, seen from the side under the surface. No landscape, no trees, no bank, no sky, no horizon, no reflections of things, no plants, no fish, no stones, no pencil lines, no text.") for k in (3, 4)])

put("t7-earth", job("earth", "The inside of a high earth bank, cut open, as in image 1, filling the whole picture from edge to edge: dark warm brown earth in soft watercolour washes, several thin winding old tree roots in different directions, thin root hairs, a few small rounded grey stones and pebbles here and there. Calm, low contrast, everywhere equally dark, evenly spread. No grass, no sky, no moss, no holes, no caves, no bones, no animals, no text.", 1024, 1024, (1, 2, 3), "earth", tile="xy", steps=5))

put("t8-a", thing("ladder-rung", "One single wide flat wooden step of a ladder, a broad board lying exactly level, seen from the front and slightly from above: light top face, darker front edge, worn smooth in the middle, a turn of thin brown rope around the left end and around the right end.", 1024, 448) +
  thing("swing", "One single swing seat: a thick smooth wooden board lying exactly level, seen from the front and slightly from above, rounded corners; near its left end and near its right end a thick brown rope comes straight up out of the board and is cut off a short way above it, under the board a knot on each side.", 1024, 640) +
  thing("leaf-heap", "One big soft heap of fallen autumn leaves, a wide low rounded hill, calm flat top, many leaves of oak, maple and birch in muted honey, rust, ochre and some green, single leaves at its foot. No holes.", 1088, 704) +
  thing("hold-1", "One single stone ledge, a step that sticks out of a rock wall, seen from the front and slightly from above: broad level top with soft green moss, rounded grey stone below it, becoming narrower downwards. Wide and low.", 896, 576) +
  thing("hold-2", "One single stone ledge, a step that sticks out of a rock wall, seen from the front and slightly from above: broad level top with moss hanging over the front in a short fringe and one tiny fern at the left, rounded warm grey stone below it. Wide and low.", 896, 576) +
  thing("hold-3", "One single stone ledge, a step that sticks out of a rock wall, seen from the front and slightly from above: broad level top of two flat layered stones, a cushion of moss at the right and a small clover. Wide and low.", 896, 576))
put("t8-rail", job("ladder-rail", "One single straight round wooden pole, running perfectly upright through the whole picture from the top edge to the bottom edge, exactly in the middle, everywhere equally thick, as thick as a third of the picture width, peeled old grey-brown wood with fine long grain and two small knots." + f" Left and right only a flat plain even lilac background of colour {HEXW}. No ends, no branches, no rope, no text.", 256, 1024, (1, 2), "moss", tile="y") +
  job("rock-wall", "One tall steep grey rock cliff, seen exactly from the front like a broad stone pillar, running through the whole picture from the top edge to the bottom edge: rounded blocks of warm grey stone with soft watercolour spots, fine cracks, cushions of green moss, a few tiny ferns. Its left and right outline are gently uneven, upright, with free space beside them." + f" Left and right only a flat plain even lilac background of colour {HEXW}. No top, no foot, no holes, no caves, no faces, calm, low contrast, no text.", 832, 1280, (1, 2), "moss", tile="y"))
BF = (" seen from the side and slightly from above, so that the blossom is a wide flat open dish: a very broad round soft level cushion in the middle, good to jump on, clean, and short rounded petals all around it like a low rim. It stands on one thick straight green stem with two big leaves.")
put("t8-flower", thing("big-flower-1", "One single giant forest flower" + BF + " Petals muted rose, middle pale cream.", 1024, 960) + thing("big-flower-2", "One single giant forest flower" + BF + " Petals muted cornflower blue, middle pale honey.", 1024, 960))

put("t9-a", thing("flower-1-c", "One single forest flower, fully open blossom with six wide soft petals, muted warm rose with a cream middle, on a slim slightly bent green stem with two long leaves at the foot.", 576, 896) +
  thing("flower-2-c", "One single forest flower, a fully open blue bell-shaped blossom like a wide campanula with five rounded tips, on a slim green stem with three small leaves.", 576, 896) +
  thing("flower-3-c", "One single forest flower, a fully open round daisy with many soft honey-yellow petals and a brown middle, on a slim green stem with two notched leaves.", 576, 896) +
  thing("butterfly-1-open", "One single gentle butterfly in flight, exact side view, flying to the right, both wings raised and wide open, soft rounded wings in muted apricot and cream with a thin brown rim, slim small brown body, two fine feelers. No spots like eyes.", 768, 768) +
  thing("butterfly-2-open", "One single gentle butterfly in flight, exact side view, flying to the right, both wings raised and wide open, soft rounded wings in muted sky blue and cream with a thin grey-brown rim, slim small brown body, two fine feelers. No spots like eyes.", 768, 768) +
  [dict(j, prompt=j["prompt"].replace("Friendly and calm, no face. ", "")) for j in thing("firefly-1", "One single small kind firefly, round and soft like a toy, flying to the right, side view: big calm dark eye with a small light in it, a tiny smile, two short feelers, two pairs of pale clear wings raised up, a small brown wing cover, a plump tail end glowing in soft warm yellow. Tiny tucked legs. No teeth.", 768, 768, (1, 2, 3))] +
  thing("leaf-fall-1", "One single fallen maple leaf, slightly curled, muted rust and honey, with a short stem, floating in the air.", 640, 640) + thing("leaf-fall-2", "One single fallen oak leaf with rounded lobes, slightly bent, muted ochre brown, with a short stem, floating in the air.", 640, 640) +
  thing("leaf-fall-3", "One single small birch leaf, slightly curled, clear soft yellow with a little green, with a short stem, floating in the air.", 640, 640))

# ---- variants: no two equal things may stand on one screen, so each has its own outline, height and details. Painted first
STUMP = (" The top is sawn level, seen as a narrow ellipse, pale wood with fine year rings, clean and empty, good to stand on. On the front the bark has fallen off in one large rounded place, and the bare wood there is one big smooth clean area of muted pale cream without cracks, lines or rings; around it dark warm furrowed bark with moss.")
put("a1-stumps", v(thing("stump-2", "One single tall, narrow old tree stump, like a high step to jump on, clearly higher than wide, straight like a column, a cushion of moss on its left shoulder, short strong roots and one fern at the foot." + STUMP, 768, 1088),
  thing("stump-3", "One single very wide, low old tree stump, like a step to jump on, twice as wide as high; on its right side grow three small round honey-brown shelf mushrooms one above the other, two tiny mushrooms at its foot, short mossy roots." + STUMP, 1152, 768),
  thing("stump-4", "One single old tree stump, like a step to jump on, as high as wide, a little crooked; from its left side grows one young green shoot, a thin upright twig with a few fresh round leaves, long winding mossy roots to the right." + STUMP, 960, 960)))
LOG = (" It lies level on the ground, exact side view, long and horizontal, its whole length visible. Its upper side is an almost straight level line with a soft strip of short moss, good to walk on. In the middle of its front the bark has come off in one wide rounded place, and the bare wood there is one big smooth clean area of muted pale cream without cracks or lines; around it furrowed bark.")
put("a2-logs", v(thing("log-2", "One single thick fallen tree trunk; its right end shows the round sawn cut with year rings, dark brown bark, two ferns at its foot." + LOG, 1152, 640),
  thing("log-3", "One single very thick, short fallen birch trunk with pale grey-white bark and fine dark dashes; its left end shows the round sawn cut with year rings, clover leaves and small stones at its foot." + LOG, 1088, 704),
  thing("log-4", "One single long, slimmer fallen tree trunk with one short broken-off branch stub pointing up at the right end, rounded worn ends, a row of small honey-brown mushrooms growing at its left end, grass at its foot." + LOG, 1216, 608),
  thing("log-5", "One single thick old tree trunk of reddish brown wood that lies across two low round mossy stones, one stone under each end, so that it is raised a little above the ground; both ends are rounded, worn and complete, a small ivy with few leaves over its left end, one fern beside the right stone. No roots, no branches." + LOG, 1216, 704, (3, 4))))
put("a3-stones", v(thing("stone-4", "One single tall old mossy boulder, like a high step to jump on, one and a half times as high as wide, made of two stones lying on one another: a broad high lower stone and a flat slab on top as a platform." + STONE, 768, 1152, (5, 6)),
  thing("stone-5", "One single wide old mossy boulder, like a step to jump on, wider than high, warm sandy brown stone with soft horizontal layers, one shoulder lower than the other at the left like a small step." + STONE, 1024, 832, (5, 6)),
  thing("stone-6", "One single old mossy boulder, like a step to jump on, as high as wide, blue-grey stone, narrow at the foot and broad at the top like a mushroom or an egg with a flat top, three small round pebbles at its foot and one tiny white flower." + STONE, 896, 960, (5, 6))))
LILY = " It floats flat on water that is not shown, seen from the side and slightly from above, as a very wide flat ellipse, with fine veins and one broad smooth empty middle, good to stand on. The leaf is thick and a little raised at the rim."
put("a4-lilies", v(thing("lily-1", "One single big round water lily leaf like a wide low green dish with a small notch at the front; behind its right end one open water lily blossom, soft white with pale rose." + LILY, 1024, 640),
  thing("lily-2", "One single big water lily leaf, fresh green with a thin reddish rim curled up softly all around." + LILY, 1024, 512),
  thing("lily-3", "One single big water lily leaf of deep blue-green colour, a little longer, with a deep notch at the left side, a tiny young leaf beside it at the right." + LILY, 1088, 512),
  thing("lily-4", "One single big water lily leaf, yellow-green, with two closed pale rose buds on short stems behind its left end." + LILY, 1024, 640),
  thing("lily-5", "Two big water lily leaves grown together, the larger one in front, the smaller one half hidden behind it at the left, olive green with soft brown spots at the rim." + LILY, 1088, 576)))
TUR = (" It is asleep. Exact side view, the head at the right, lying low on its front feet, eyes closed in calm curved lines, a small peaceful smile. The whole middle of the shell is one large smooth clean muted pale cream plate without pattern. Natural animal with natural proportions, no clothes.")
AW = "The tortoise has just woken up: its head is lifted a little on its neck and looks to the right, the eye is open, dark, round and friendly with a small light in it, and it smiles kindly."
T2 = [thing("turtle-2", "One single small round friendly old forest tortoise. A very high, round shell like half a ball with a calm broad top; around the big middle plate run dark green plates with fine honey lines, a little moss on top, no ferns." + TUR, 960, 832), thing("turtle-3", "One single very big long friendly old forest tortoise. A long, low, flat shell with a level top; around the big middle plate run reddish brown plates with fine rings, a thick carpet of moss with tiny white flowers on the back end." + TUR, 1216, 704),
  thing("turtle-4", "One single sturdy friendly old forest tortoise. A shell with a softly wavy rim and three low rounded bumps along the top; around the big middle plate run grey-blue plates, two small mushrooms and a clover grow on the back end." + TUR, 1088, 768)]
put("a5-turtles", [dict(j, prompt=j["prompt"].replace("no face. ", "")) for j in v(*T2)])

# ---- second states: they wait until the chosen painting is there
GLOW = "The crystals now glow softly from inside, lit from below: warm golden light is brightest at the foot of the crystals and fades upwards; the large middle crystal is filled with calm even light and its big front face stays clean and empty; a little golden light falls on the moss and the stone. Still watercolour, no rays, no sparks."
LITSTAR = "The wooden star is now painted in warm honey gold and glows softly from inside in calm golden light, brightest in the middle. Still a carved wooden toy in watercolour, no rays, no sparks."
# ---- the land of the path: painted before everything else
THORN = " Wider than high, a loose airy thicket of arching thin stems with many small jagged leaves in soft muted greens, a few tiny short blunt thorns, light gaps between the stems. Friendly and soft, not spiky, not dark, not scary."
BOUGH = (" It grows out of the picture at the left edge: there it is thickest and is cut off straight by the edge of the picture. It goes almost level to the right. Its upper side is an almost straight level line with a soft strip of short moss, good to stand on. In the middle of its front the bark has come off in one wide rounded place, and the bare wood there is one big smooth clean area of muted pale cream without cracks or lines. At its right end a few clusters of fresh oak-like leaves. Exact side view.")
E2 = CUT.replace("The whole object is inside the picture with free space on every side. ", "")
def cutoff(id, text, w, h, seeds=(1, 2)): return job(id, text + SIDE + E2, w, h, seeds)
# the ladder: a coloured sketch gives exactly four steps and the lean
RUNGS = [(384 + round((608 - y) * .2), y) for y in (948, 704, 460, 216)]
g = Image.new("RGB", (768, 1216), WALL); d = ImageDraw.Draw(g)
for dx in (-172, 172): d.line([(384 + dx - 108, 1150), (384 + dx + 108, 70)], fill=(122, 92, 68), width=44)
for x, y in RUNGS: d.rounded_rectangle((x - 216, y - 52, x + 216, y + 52), 16, fill=(232, 214, 180), outline=(122, 92, 68), width=5); d.rectangle((x - 205, y - 47, x + 205, y - 32), fill=(246, 234, 206)); [d.rectangle((x + e - 13, y - 58, x + e + 13, y + 58), fill=(150, 108, 70)) for e in (-168, 168)]
g.filter(ImageFilter.GaussianBlur(1.5)).save(f"{G}/ladder.png")
put("a0-1-ladder", [j for j in job("ladder-1", "Image 2 is a rough colour sketch: paint it as a finished rustic ladder, with exactly the same place, size and outline. One flat ladder of two long parallel round branches with bark as side poles, leaning to the right, without any back legs, and exactly four very broad flat level wooden steps; the front of every step is one big smooth clean area of muted pale cream wood without lines, "
  "its thin top edge a little lighter. Brown rope is tied around each step and pole. A little moss, two small ivy leaves on the poles, a few short grasses at the foot." + SIDE + CUT, 768, 1216, (4, 5), "moss ladder")])
# the low one: three very broad steps, so that a letter on them is big on a tablet
R2 = [(384 + round((500 - y) * .14), y) for y in (772, 496, 220)]
g = Image.new("RGB", (768, 1024), WALL); d = ImageDraw.Draw(g)
for dx in (-212, 212): d.line([(384 + dx - 66, 975), (384 + dx + 64, 45)], fill=(122, 92, 68), width=50)
for x, y in R2: d.rounded_rectangle((x - 268, y - 104, x + 268, y + 104), 26, fill=(232, 214, 180), outline=(122, 92, 68), width=5); d.rectangle((x - 250, y - 98, x + 250, y - 78), fill=(246, 234, 206)); [d.rectangle((x + e - 14, y - 110, x + e + 14, y + 110), fill=(150, 108, 70)) for e in (-212, 212)]
g.filter(ImageFilter.GaussianBlur(1.5)).save(f"{G}/ladder-2.png")
put("a0-1-ladder-2", job("ladder-2", "Image 2 is a rough colour sketch: paint it as a finished rustic ladder, with exactly the same place, size and outline. One flat squat ladder of two thick parallel round branches with bark as side poles, leaning a little to the right, without any back legs, and exactly three very high, very broad flat level wooden planks as steps; the front of every plank is one big smooth clean area of muted pale cream wood without lines, cracks or spots, "
  "its thin top edge a little lighter. Brown rope is tied around each plank and pole. A little moss, one small ivy twig on the right pole, a few short grasses and one tiny white flower at the foot." + SIDE + CUT, 768, 1024, (1, 2), "moss ladder-2"))
put("a0-2-brambles", v(thing("bramble-1", "One single low wide wild blackberry thicket with black-blue and some red berries." + THORN, 1152, 704), thing("bramble-2", "One single wide wild rose-hip bush, higher in the middle like a round hill, with small orange-red oval hips and two open pale pink wild roses." + THORN, 1088, 768),
  thing("bramble-3", "One single wide raspberry-like thicket of three long stems arching from the left to the right like low waves, with muted red berries and tiny white flowers." + THORN, 1216, 640), thing("bramble-4", "One single dense wide thicket of young blackberry shoots with fresh yellow-green leaves, curled young tips like little spirals, and a few unripe pink berries, high at the left and low at the right." + THORN, 1088, 704)))
def bough_sketch(name, w, h, top, low, place, twigs, leaves, bark):
    """top, low: outline of the branch from the left edge to its thin end; place: clean bare wood; twigs: lines; leaves: soft clusters"""
    g = Image.new("RGB", (w, h), WALL); d = ImageDraw.Draw(g); rs = np.random.RandomState(7)
    for pts_, t in twigs: d.line(pts_, fill=bark, width=t, joint="curve")
    for x, y, r in leaves:
        for k in range(16): a_, e = rs.uniform(0, 6.28), r * rs.uniform(.2, 1); X, Y = x + e * np.cos(a_), y + .75 * e * np.sin(a_); q = r * .3; d.ellipse((X - q, Y - q * .7, X + q, Y + q * .7), fill=((126, 158, 84), (150, 178, 100), (98, 134, 78))[k % 3])
    d.polygon(top + low[::-1], fill=bark); d.line(top, fill=(140, 168, 88), width=26, joint="curve"); d.rounded_rectangle(place, 60, fill=(240, 224, 194), outline=(84, 60, 46), width=5)
    g.filter(ImageFilter.GaussianBlur(2)).save(f"{G}/{name}.png")
bough_sketch("bough-1", 1152, 640, [(-9, 230), (300, 222), (760, 226), (960, 236)], [(-9, 500), (300, 440), (760, 410), (960, 300)], (330, 252, 600, 412), [([(940, 268), (1060, 220)], 16), ([(900, 290), (1020, 360)], 14)], [(1000, 190, 90), (1060, 290, 70), (960, 390, 70)], (122, 92, 68))
bough_sketch("bough-2", 1152, 704, [(-9, 300), (240, 318), (620, 318), (880, 290), (1010, 240)], [(-9, 540), (240, 510), (620, 500), (880, 420), (1010, 290)], (290, 344, 540, 490), [([(1000, 262), (1080, 200)], 16), ([(700, 480), (740, 590)], 14)], [(1040, 170, 84), (960, 210, 60), (750, 600, 60)], (128, 116, 100))
bough_sketch("bough-3", 960, 704, [(-9, 250), (250, 244), (560, 246), (690, 236)], [(-9, 560), (250, 500), (560, 470), (690, 380)], (210, 276, 440, 456), [([(670, 290), (820, 200)], 40), ([(670, 330), (830, 420)], 36)], [(830, 170, 84), (850, 430, 80), (760, 250, 50)], (136, 88, 66))
BOUGH = (" Image 2 is a rough colour sketch: paint it as a finished painting with exactly the same place, size and outline. The branch grows out of the picture at the left edge, there it is thickest and cut off straight by the edge of the picture; it goes level to the right, gets thinner and ends in living thin twigs with clusters of fresh green oak-like leaves. Its upper side is an almost straight level line with a soft strip of short moss, good to stand on. "
  "In its middle the bark is off in one wide rounded place, and the bare wood there is one big smooth clean area of muted pale cream without cracks or lines. Exact side view. No broken stubs, no cut ends, no holes, it does not look like an animal.")
put("a0-3-boughs", [j for n, t in ((1, "One single thick old oak branch with furrowed brown bark."), (2, "One single thick branch with smooth grey-brown bark, gently sagging, a small leafy twig hanging from it."), (3, "One single very thick short branch with reddish brown bark, forked at its right end into two leafy twigs.")) for j in job(f"bough-{n}", t + BOUGH + SIDE + E2, *((1152, 640), (1152, 704), (960, 704))[n - 1], (3, 4), f"moss bough-{n}")])
put("a0-4-vines", thing("vine-1", "One single long green-brown liana hanging straight down from above, twisted of two thin stems, with a few small heart-shaped leaves; at its lower end it is bent into one big round open loop, like a handle to hold on to.", 448, 1216) + thing("vine-2", "One single long brown liana hanging down from above in a gentle S curve, with small round leaves in pairs and one tiny white flower; at its lower end one wide drop-shaped open loop tied with a soft knot, like a handle to hold on to.", 512, 1152))
put("a0-5-reeds", v(thing("reeds-1", "One single clump of tall cattail reeds with four brown velvety heads and long narrow leaves, growing up from one narrow foot.", 640, 1024), thing("reeds-2", "One single wide low clump of water grass and short rushes with two small brown heads, and three yellow iris flowers.", 896, 768), thing("reeds-3", "One single slender clump of tall reeds with soft feathery pale plumes, all bent gently to the right as if by the wind.", 704, 1024)))
put("a0-6-islet", thing("islet-1", "One single wide flat stone like a small island in a brook, much wider than high, seen from the side at eye level with the top slightly visible; its top is one broad level platform with a thin carpet of moss, good to stand on; in the middle of its front one smooth clean area of muted pale warm grey without spots or cracks, a small tuft of grass at its left end, the lowest part darker as if wet.", 1152, 576))
put("a0-7-burrow", thing("burrow-1", "One single friendly round archway made of thick old winding tree roots under a low grassy mound, seen exactly from the side, wide and high enough to walk through. The opening is completely open and empty: through it one sees the same flat plain lilac background as around the mound. Soft grass and moss on top, a fern and three tiny white flowers at the sides, the floor of the opening level with the foot of the mound. Cosy and light.", 1152, 896))

# ---- the full list of the owner (v2/design/mvp/art-list.md, part B)
PLACE = " In the middle of its front is one big smooth clean area of {0}, without pattern, cracks or lines, at least a third as high as the thing itself, softly painted, without a frame around it."
put("basket", thing("basket-1", "One single big empty wicker basket for a child to sit in, woven of honey-brown willow twigs, seen from the side and slightly from above, so that the wide open rim is a flat ellipse and the light empty inside of the back wall is visible; a high round handle from the left to the right end of the rim, a soft cream cloth hangs over the front of the rim." + PLACE.format("plain cream cloth"), 896, 960))
# the first vine is a wide U like a swing of one liana, never a closed ring at the end of a rope
g = Image.new("RGB", (640, 1152), WALL); d = ImageDraw.Draw(g); xs = np.linspace(-1, 1, 60); path = [(190, -9), (196, 500)] + [(320 + 128 * np.sin(t * 1.57), 760 + 190 * np.cos(t * 1.57)) for t in xs] + [(444, 500), (450, -9)]
d.line(path, fill=(112, 104, 62), width=34, joint="curve"); [d.ellipse((X - 26, Y - 15, X + 26, Y + 15), fill=(126, 158, 84)) for X, Y in ((158, 120), (224, 250), (160, 420), (226, 610), (478, 90), (414, 300), (482, 470), (410, 640))]
g.filter(ImageFilter.GaussianBlur(1.5)).save(f"{G}/vine-1.png")
put("vines", job("vine-1", "Image 2 is a rough colour sketch: paint it as a finished painting with exactly the same place, size and outline. One single thick strong living liana, hanging from above as a long wide open U like the seat of a swing: it comes down from the top edge of the picture, bends round softly and goes up again to the top edge. Twisted of two smooth green-brown stems, small soft heart-shaped leaves, the lowest part thicker, with a soft pad of moss, good to hold on to. No thorns, no knots, no ring." + SIDE + E2, 640, 1152, (3, 4), "moss vine-1") +
  cutoff("vine-2", "One single long thick brown liana, as thick as an arm, hanging down from the top edge of the picture in a gentle S curve, with round soft leaves in pairs and two tiny white flowers; its lower end is one thick soft round knob of moss with a tuft of leaves below it, to hold on to. No thorns, no ring, no loop.", 448, 1216, (3, 4)))
put("lanterns", v(thing("lantern-1", "One single round paper lantern like a ball, hanging from one small loop of brown cord above it, a dark wooden ring at the top and at the bottom, one short soft tassel. The whole front is one big smooth clean area of muted pale cream paper without pattern, towards the sides it turns into soft honey brown shade. It is not lit.", 704, 960),
  thing("lantern-2", "One single small garden lantern of honey-brown wood with a pointed little bark roof and a ring of cord on top, standing upright, much higher than wide, one big frosted glass pane on the front, smooth, clean, pale grey cream, without bars. It is not lit.", 704, 960),
  thing("lantern-3", "One single wide low paper lantern like a flat pumpkin, hanging from a curved twig with two green leaves. The whole front is one big smooth clean area of muted pale peach paper without pattern, towards the sides it turns into soft rose brown shade. It is not lit.", 832, 832)))
ROCK = " Warm grey stone in soft watercolour, rounded, with a little moss, its back side flat as if it grew out of a rock wall. Its top is a level platform, good to stand on, seen from the front and very slightly from above." + PLACE.format("muted pale warm grey stone")
put("holds", v(thing("hold-1", "One single stone ledge that sticks out of a rock wall, a broad half-round shelf with a carpet of moss on top." + ROCK, 896, 576), thing("hold-2", "One single stone ledge that sticks out of a rock wall, long and narrow, made of two flat layers, two little ferns below its left end." + ROCK, 1024, 512),
  thing("hold-3", "One single stone ledge that sticks out of a rock wall, a plump round knob like half a ball with a flat top, a clover on its right shoulder." + ROCK, 768, 704), thing("hold-4", "One single stone ledge that sticks out of a rock wall, like a wedge, high at the left and thin at the right, moss hanging down in a short fringe at the right." + ROCK, 960, 640),
  thing("hold-5", "One single stone ledge that sticks out of a rock wall, like an upside-down pyramid with soft rounded corners, broad on top, a tiny white flower growing at its right end." + ROCK, 832, 704)))
put("cliff", job("cliff-1", "One broad steep friendly rock wall, seen exactly from the front like a wide stone pillar, running through the whole picture from the top edge to the bottom edge: big smooth rounded blocks of warm grey-beige stone with soft watercolour spots, moss in the joints, a few tiny ferns and flowers. Its left and right sides end in soft rounded stones, with free space beside them." + f" Left and right only a flat plain even lilac background of colour {HEXW}. No top, no foot, no holes, no caves, no dark places, no faces, calm, low contrast, no text.", 896, 1280, (1, 2), "moss", tile="y"))
SEAT = " Two lianas come straight down from the top edge of the picture, one to each end of the seat, and are tied around it; between them only the background is seen. The seat hangs exactly level, seen from the front and very slightly from above." + PLACE.format("muted pale cream wood")
def hung(id, text, w, h): return job(id, text + SEAT + SIDE + E2, w, h)
put("seats", v(hung("seat-1", "One single swing with a wide thick smooth wooden board as a seat, straight, with rounded corners.", 832, 1024), hung("seat-2", "One single swing with a seat made of a thick half log, the flat side up, brown bark on its rounded front with one big place where the bark is off.", 832, 1024),
  hung("seat-3", "One single swing with a seat carved of wood like a shallow smile, both ends curved up a little, a row of tiny white flowers winding up the left liana.", 832, 1024), hung("seat-4", "One single swing with a round seat, a thick slice of a tree trunk like a drum, its bark rim with one big place where the bark is off, large leaves at the knots.", 768, 1024)))
CUSH = " It stands on one short thick green stem with big leaves on the ground. Seen from the side and slightly from above; its middle is one broad soft level cushion, good to stand on." + PLACE.format("plain soft pale petal")
put("blooms", v(thing("bloom-1", "One single giant low forest flower with many short wide overlapping pale rose petals like a round cushion." + CUSH, 960, 832), thing("bloom-2", "One single giant bell flower turned upwards like a wide bowl, clear rose pink petals with rolled rims, a pale yellow cushion in it." + CUSH, 896, 960),
  thing("bloom-3", "One single giant daisy with long rounded white petals hanging down a little all around a broad honey-yellow cushion." + CUSH, 1024, 768), thing("bloom-4", "One single giant tulip, wide open, three big coral petals in front like a high cup, a pale cushion on top." + CUSH, 832, 1024),
  thing("bloom-5", "One single giant water-lily-like flower with two rows of broad pointed cream petals with peach tips, very wide and low." + CUSH, 1088, 704), thing("bloom-6", "One single giant globe flower like a ball of round butter-yellow petals, flattened on top, on a slim high stem with two long leaves." + CUSH, 768, 1088)))
WET = " Clear pale aqua and white water in soft watercolour with thin broken blue-grey lines, calm and friendly, small." 
put("splash", [j for n, t in ((1, "One single small splash of water, just begun: a low crown of five little round drops and short water tongues."), (2, "One single splash of water at its highest: a wide open crown of soft water tongues and eight round drops above it."), (3, "One single splash of water at its end: a low flat ring and a few small round drops falling back.")) for j in thing(f"splash-{n}", t + WET, 768, 576)] +
  [j for n, t in ((1, "One single small flat ring of ripples on water, one thick ellipse."), (2, "One single wide flat group of ripples on water, two thin ellipses, one inside the other."), (3, "One single very wide flat group of ripples on water, three very thin broken ellipses, one inside the other, almost gone.")) for j in thing(f"ring-{n}", t + " Seen from the side and slightly from above, very flat. Only the lines and light of the ripples, between them the background." + WET, 896, 384)])
put("play", v(thing("winch-1", "One single small old wooden winch, like over a well: a thick round wooden drum with brown rope wound around it, lying level between two short strong posts, a big wooden crank handle at the right end.", 896, 832), thing("kite-1", "One single paper kite in the shape of a rhombus with soft rounded corners, cream and muted coral paper on a thin wooden cross, slightly tilted, a short loose cord below it, without a tail." , 832, 960),
  thing("yarn-1", "One single big round soft ball of muted red wool, one loose thread curls away from it to the right.", 832, 704), thing("carrot-1", "One single plump friendly orange carrot standing upright with a high thick tuft of fresh feathery green leaves on top, whole from the tip to the leaves, a little earth on it.", 640, 1024)))
put("flowers", v(*(thing(f"flower-{n}-c", t, 576, 896) for n, t in ((1, "One single forest flower, fully open blossom with six wide soft petals, muted warm rose with a cream middle, on a slim slightly bent green stem with two long leaves at the foot."), (2, "One single forest flower, a fully open blue bell-shaped blossom with five rounded tips, on a slim green stem with three small leaves."), (3, "One single forest flower, a fully open round daisy with many soft honey-yellow petals and a brown middle, on a slim green stem with two notched leaves.")))))

# ---- a log as a bridge over the brook
g = Image.new("RGB", (1216, 448), WALL); d = ImageDraw.Draw(g); d.rounded_rectangle((70, 128, 1146, 322), 60, fill=(122, 92, 68)); d.ellipse((1078, 132, 1150, 318), fill=(232, 210, 172), outline=(84, 60, 46), width=5); d.rounded_rectangle((90, 116, 1090, 150), 14, fill=(140, 168, 88))
g.filter(ImageFilter.GaussianBlur(2)).save(f"{G}/log-bridge.png")
put("log-bridge", edit("log-bridge-knot", "log-bridge-1", "The round knot in the right half of the bark is gone, there is only plain bark with long level furrows, like next to it. Only the left knot stays, and it is smaller and plainer, without rings around it.", 1216, 448, (1, 2)) + job("log-bridge", "Image 2 is a rough colour sketch: paint it as a finished painting with exactly the same place, size and outline. One single long old tree trunk used as a bridge, lying exactly level, exact side view: its upper side is one almost straight level line with a soft thin strip of short moss only on top, good to walk on; its front is natural brown furrowed bark with two small round knots, its lower edge is clean bare bark, a little darker. The right end is a clean round sawn cut with year rings, the left end is rounded and worn. "
  "Nothing grows at the sides or below: no mushrooms, no ferns, no grass below, no stones, no branches, no bare place on the bark." + SIDE + CUT, 1216, 448, (1, 2), "moss log-bridge"))
# ---- the two banks: a piece of the finished ground that goes down into the water; the painter finishes the slope, thingsfinal.py puts the old strip back at the join
BW, BH, LINE = 1024, 640, 330      # LINE: the line of the water
strip = Image.new("RGB", (2048, BH), WALL); o = Image.open(f"{F}/ground-top.webp").convert("RGBA"); ImageDraw.Draw(strip).rectangle((0, 400, 2048, BH), fill=(56, 42, 37)); strip.paste(o, (0, 48), o)
def bank(p):   # the land stays at the left
    p = np.array(p).astype(np.float32); x = np.arange(BW); y = np.arange(BH)[:, None]; top = np.interp(x, [0, 370, 470, 600, 760, 900, 985, BW], [96, 96, 142, 235, 330, 430, 640, 700]) + 5 * np.sin(x / 23.); t = top[None]; on_ = (x > 370)[None]
    a = (y < t) & on_; p[a] = WALL; band = lambda u, v_: (y >= t + u) & (y < t + v_) & on_; p[band(0, 46) & (x < 720)[None]] = (136, 162, 90); p[band(46, 70) & (x < 700)[None]] = (98, 130, 74); p[band(0, 60) & (x >= 720)[None]] = (168, 144, 108)
    im_ = Image.fromarray(p.astype(np.uint8)); d = ImageDraw.Draw(im_)
    for X, Y, r in ((700, 318, 40), (806, 372, 62), (905, 452, 42)): d.ellipse((X - r * 1.25, Y - r * .8, X + r * 1.25, Y + r * .8), fill=(150, 148, 142), outline=(84, 76, 70), width=4)
    return im_.filter(ImageFilter.GaussianBlur(1.2))
bank(strip.crop((0, 0, BW, BH))).save(f"{G}/bank-left.png"); bank(strip.crop((2048 - BW, 0, 2048, BH)).transpose(0)).transpose(0).save(f"{G}/bank-right.png")
put("banks", [j for a_, b_ in (("left", "right"), ("right", "left")) for j in [dict(id=f"bank-{a_}-{k}", w=BW, h=BH, seed=k, ref=[f"{G}/bank-{a_}.png"], prompt=f"Edit this painting of a forest ground strip. On the {b_} side the ground goes down in a soft slope, like the gentle bank of a river: finish this slope in the same style, thin pencil lines and soft watercolour. Short grass and moss cover the upper part of the slope, lower down there is damp sand and brown earth with a few smooth rounded grey stones of different size, half sunk in the sand, and one natural clump of green sedge with long thin bending leaves growing between the stones. The earth in the cut stays dark brown and calm, darker towards the bottom. "
  f"Everything at the {a_} side stays exactly as it is. {b_.capitalize()} of the slope and above the grass only the flat plain even lilac background. No water, no shadow on the background, no holes, no text.") for k in (3, 4)]])
# ---- flowers with paint in them: violet and blue are painted rose and turned later, because the wall is lilac
POT = " Its blossom is one wide open cup turned upwards, very broad and shallow like a bowl, seen from the side and a little from above, so that the smooth clean inside of the cup is visible as a wide ellipse; all petals have one clear pure colour: {0}. It stands on one sturdy green stem with two big leaves. Friendly, rounded petals."
put("petals", v(thing("petals-pot-1", "One single big flower like an open poppy with four very broad round petals." + POT.format("warm bright red"), 704, 1024), thing("petals-pot-2", "One single big flower like a marsh marigold with many round petals in two rows." + POT.format("sunny yellow"), 704, 1024),
  thing("petals-pot-3", "One single big flower like a wide bellflower turned upwards, with five softly pointed tips." + POT.format("clear rose pink"), 704, 1024), thing("petals-pot-4", "One single big flower like a wide open tulip with six long rounded petals and a slightly bent stem." + POT.format("clear rose pink"), 704, 1024)))

# ---- orders-2.md, part C (after the owner's remarks): paper lanterns, bell flowers instead of crystals, parts of the bridge, bushes to hide in
def draw(name, size, f):
    """a rough colour sketch for image 2"""
    g = Image.new("RGB", size, WALL); f(ImageDraw.Draw(g)); g.filter(ImageFilter.GaussianBlur(1.5)).save(f"{G}/{name}.png")
ROPE = (124, 88, 56); WOOD = (96, 62, 40); CREAM = (232, 220, 192); DARK = (206, 180, 140)
def lamp(d, x, y, kind, k=1.):
    """rope end at (x, y), paper body below it"""
    r = lambda a, b, c, e, f: d.rounded_rectangle((x + a * k, y + b * k, x + c * k, y + e * k), 9 * k, fill=f)
    w, h = dict(ball=(150, 290), tall=(95, 350), flat=(165, 200), pear=(125, 300), barrel=(118, 260))[kind]; top, bot = y + 26 * k, y + (26 + h) * k
    if kind in ("ball", "flat"): d.ellipse((x - w * k, top, x + w * k, bot), fill=CREAM)
    elif kind == "pear": d.ellipse((x - w * k, bot - 2 * w * k, x + w * k, bot), fill=CREAM); d.polygon([(x - 42 * k, top), (x + 42 * k, top), (x + w * .92 * k, bot - w * 1.35 * k), (x - w * .92 * k, bot - w * 1.35 * k)], fill=CREAM)
    else: d.rounded_rectangle((x - w * k, top, x + w * k, bot), (30 if kind == "tall" else 74) * k, fill=CREAM)
    r(-44, 8, 44, 34, WOOD); d.rounded_rectangle((x - 44 * k, bot - 10 * k, x + 44 * k, bot + 14 * k), 9 * k, fill=WOOD); d.polygon([(x - 7 * k, bot + 14 * k), (x + 7 * k, bot + 14 * k), (x + 20 * k, bot + 72 * k), (x - 20 * k, bot + 72 * k)], fill=ROPE)
def ropes(d, top, *ends):
    for x, y in ends: d.line([top, (top[0] + (x - top[0]) * .8, top[1] + (y - top[1]) * .45), (x, y + 12)], fill=ROPE, width=11, joint="curve")
    d.ellipse((top[0] - 24, top[1] - 24, top[0] + 24, top[1] + 24), fill=ROPE)
draw("lamps-1", (704, 1024), lambda d: (ropes(d, (352, 60), (352, 380)), lamp(d, 352, 380, "ball", 1.25)))
draw("lamps-2", (832, 1024), lambda d: (ropes(d, (416, 60), (236, 250), (580, 470)), lamp(d, 236, 250, "tall", 1.15), lamp(d, 580, 470, "flat", 1.2)))
draw("lamps-3", (1024, 1024), lambda d: (ropes(d, (512, 60), (200, 330), (520, 530), (820, 250)), lamp(d, 200, 330, "barrel", 1.1), lamp(d, 520, 530, "ball", 1.05), lamp(d, 820, 250, "pear", 1.15)))
SKETCH = "Image 2 is a rough colour sketch: paint it as a finished painting with exactly the same place, size and outline of every part. "
LAMPS = " Warm cream paper over thin bamboo hoops, a small dark wooden ring at the top and the bottom of each, one short soft tassel below. The ropes come together at the top in one small round knot. The lanterns are not lit, calm pale paper in soft shade, honey brown towards the sides."
put("lamps", v(job("lamps-1", SKETCH + "One big round paper lantern hanging on one thin brown rope; a faint painted pattern of three fern leaves low on its paper." + LAMPS + SIDE + CUT, 704, 1024, (1, 2), "moss lamps-1"),
  job("lamps-2", SKETCH + "Two paper lanterns hanging on thin brown ropes: a tall slender cylinder with a faint painted pattern of soft waves, and lower a wide flat one like a pumpkin with soft vertical ribs." + LAMPS + SIDE + CUT, 832, 1024, (1, 2), "moss lamps-2"),
  job("lamps-3", SKETCH + "Three paper lanterns hanging on thin brown ropes at different heights: at the left a plump barrel with a faint pattern of small leaves, in the middle and lowest a round ball with a faint pattern of little blossoms, at the right one like a pear with faint horizontal stripes." + LAMPS + SIDE + CUT, 1024, 1024, (1, 2), "moss lamps-3")))

ROSE, LEAF, STEM = (226, 150, 166), (110, 146, 76), (122, 150, 80)
# the ropes came out as bent sticks: the lanterns stay, above them now a twig with straight hanging ropes
def rehang(src, name, top, twig, ends):
    p = f"{R}/{src}.png"
    if not os.path.exists(p): return
    g = Image.open(p).convert("RGB"); w = np.array(g); wall = tuple(int(c) for c in np.median(w[:, :30].reshape(-1, 3), 0)); d = ImageDraw.Draw(g); low_ = min(y for _, y, _ in ends)
    d.rectangle((0, 0, g.width, low_ + 4), fill=wall); [d.rectangle((x - b, 0, x + b, y + 6), fill=wall) for x, y, b in ends]
    for x, y, _ in ends: d.line([(x, twig), (x, y + 14)], fill=ROPE, width=10); d.ellipse((x - 15, twig - 17, x + 15, twig + 17), fill=ROPE)
    x0, x1 = min(e[0] for e in ends) - 62, max(e[0] for e in ends) + 62; d.line([(x0, twig + 8), ((x0 + x1) / 2, twig - 6), (x1, twig + 5)], fill=(118, 90, 62), width=24, joint="curve"); d.ellipse((x1 - 4, twig - 34, x1 + 40, twig - 8), fill=LEAF); d.ellipse((x0 - 30, twig - 30, x0 + 12, twig - 6), fill=LEAF)
    d.line([(top[0] - 90, twig), top, (top[0] + 90, twig)], fill=ROPE, width=10, joint="curve"); d.ellipse((top[0] - 20, top[1] - 20, top[0] + 20, top[1] + 20), fill=ROPE); g.save(f"{G}/{name}.png")
rehang("lamps-2-2", "lamps-2-hang", (408, 50), 170, ((236, 250, 60), (580, 470, 228))); rehang("lamps-3-2", "lamps-3-hang", (512, 46), 160, ((200, 330, 60), (520, 530, 90), (820, 250, 60)))
put("lamps-hang", [dict(id=f"lamps-{n}-hang-{k}", w=w, h=1024, seed=k, ref=[f"{G}/lamps-{n}-hang.png"], prompt="Edit this painting. The upper part is only a rough sketch: paint it as carefully as the lanterns. One natural thin brown forest twig with a few small green leaves lies level; from it each lantern hangs on one soft twisted brown hemp cord, straight down, tied round the twig with a small knot; above the twig two soft cords go up and meet in one small knot." + SAME) for n, w in ((2, 832), (3, 1024)) for k in (1, 2)])
def bell(d, x, y, k=1., tilt=0):
    """open bell, hanging; (x, y): where the stem holds it"""
    c, s_ = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); P = lambda a: [(x + (X * c - Y * s_) * k, y + (X * s_ + Y * c) * k) for X, Y in a]
    d.polygon(P([(-40, 14), (40, 14), (82, 60), (98, 150), (150, 232), (96, 222), (52, 262), (0, 226), (-52, 262), (-96, 222), (-150, 232), (-98, 150), (-82, 60)]), fill=ROSE); d.polygon(P([(-46, 30), (0, -12), (46, 30), (20, 62), (0, 40), (-20, 62)]), fill=LEAF)
def curve(p, n=14):
    """a soft line through the points"""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n)[:, None]; return [tuple(c) for a, b, c_, e in zip(q, q[1:], q[2:], q[3:]) for c in .5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - e) * t ** 2 + (3 * b - a - 3 * c_ + e) * t ** 3)]
def leaf(d, x, y, dx, dy, w=46):
    """long soft leaf that bends down a little at its tip"""
    t = np.linspace(0, 1, 30)[:, None]; v = np.array((dx, dy)); n = np.array((-dy, dx)) / np.hypot(dx, dy); mid = np.array((x, y)) + v * t + np.array((0, abs(dx) * .35)) * (t ** 2 - t) * 1.0; b = np.sin(np.pi * t ** .8) ** .9 * w * .95; d.polygon([tuple(c) for c in np.vstack([mid + n * b, (mid - n * b)[::-1]])], fill=LEAF)
def stem(d, *p): d.line(curve(p), fill=STEM, width=22, joint="curve")
draw("bells-1", (704, 1024), lambda d: (stem(d, (300, 975), (285, 700), (280, 400), (310, 210), (380, 130), (450, 150), (470, 210)), bell(d, 470, 220, 1.2), leaf(d, 292, 860, -210, -250, 56), leaf(d, 292, 900, 260, -190, 56)))
draw("bells-2", (832, 1024), lambda d: (stem(d, (410, 975), (420, 700), (410, 420), (350, 190), (270, 120), (215, 150), (205, 200)), stem(d, (415, 560), (480, 400), (560, 340), (615, 370), (625, 420)), bell(d, 205, 210, 1.05), bell(d, 625, 430, 1.05), leaf(d, 412, 900, -300, -110, 50), leaf(d, 414, 930, 260, -150, 50), leaf(d, 418, 700, -190, -130, 38)))
draw("bells-3", (1024, 1024), lambda d: (stem(d, (512, 975), (512, 700), (512, 380), (520, 90), (560, 50), (600, 90)), stem(d, (512, 480), (400, 300), (290, 250), (215, 290), (210, 330)), stem(d, (512, 620), (640, 500), (750, 450), (825, 490), (830, 530)), bell(d, 600, 100, .92), bell(d, 210, 340, .98), bell(d, 830, 540, .98), leaf(d, 510, 940, -330, -90, 44), leaf(d, 514, 940, 250, -60, 44), leaf(d, 512, 800, -210, -160, 36)))
BELL = " Every bell hangs down, is big, wide open at its lower rim with five softly rolled tips, smooth petals, a small green cup of sepals on top. Friendly and rounded."
put("bells", v(job("bells-1", SKETCH + "One big forest bellflower: a bent green stem with exactly one huge hanging bell of clear rose pink, two broad leaves at the foot." + BELL + SIDE + CUT, 704, 1024, (3, 4), "moss bells-1"),
  job("bells-2", SKETCH + "One forest bellflower with one forked green stem and exactly two big hanging bells of clear rose pink, one high at the left and one lower at the right, long leaves." + BELL + SIDE + CUT, 832, 1024, (3, 4), "moss bells-2"),
  job("bells-3", SKETCH + "One forest bellflower with one green stem and two side stems and exactly three big hanging bells of clear rose pink, one at the top, one at the left, one lower at the right, narrow leaves." + BELL + SIDE + CUT, 1024, 1024, (3, 4), "moss bells-3")))

draw("plank", (960, 416), lambda d: (d.rounded_rectangle((66, 90, 894, 330), 30, fill=(160, 126, 88)), d.rounded_rectangle((66, 90, 894, 160), 26, fill=(196, 168, 124))))
put("planks3", [j for n, t in ((1, "grey-brown wood with calm fine grain and a little moss at its left end"), (2, "honey brown wood with two soft waves of grain around one small knot near the right end"), (3, "reddish brown wood, its right end worn round and lower"), (4, "pale silvery driftwood with long wavy grain and a slightly wavy lower edge"), (5, "a split half log: smooth light wood on top, dark brown bark along the whole front"), (6, "olive brown wood with soft moss along the whole front edge and one tiny clover leaf"))
  for j in job(f"plank-{n}", SKETCH + f"One single long thick wooden board of a small footbridge, lying exactly level, seen from the side: a narrow light top edge and below it the broad front; {t}. Old soft wood, rounded worn ends. No nails, no holes, no rope, no second board." + SIDE + CUT, 960, 416, (1, 2), "moss plank")])
put("posts", v(thing("post-1", "One single upright round wooden post, the railing post of a small rope bridge: straight, sturdy, about five times as high as wide, with a rounded top, two turns of brown rope tied around its upper part, short grass at its foot.", 448, 1024), thing("post-2", "One single upright post of a small rope bridge, made of a natural birch trunk: straight, pale bark with a few soft grey strokes, cut level at the top, two turns of brown rope tied around its upper part, moss at its foot.", 448, 1024),
  thing("post-3", "One single upright square wooden post, the railing post of a small rope bridge: straight, sturdy, a small carved round wooden knob on top, two turns of brown rope tied around its upper part, one thin ivy with few leaves winding up around it.", 448, 1024)))

put("bridge-again", job("plank-2-plain", SKETCH + "One single long thick wooden board of a small footbridge, lying exactly level, seen from the side: a narrow light top edge and below it the broad front; plain honey brown wood with long soft level grain lines and two warm stripes, no knots at all, no circles. Old soft wood, rounded worn ends. No nails, no holes, no rope." + SIDE + CUT, 960, 416, (3, 4), "moss plank") +   # knots and birch marks looked like eyes
  thing("post-2", "One single upright round post of a small rope bridge, made of a young pale birch trunk: straight, smooth cream white bark with only a few very short thin level dashes, cut level at the top, two turns of brown rope tied around its upper part, short grass and moss at its foot. No knots, no dark marks, no eyes, no cracks, no hollow.", 448, 1024, (3, 4)))
HIDE = ((1, "One single big lush round forest bush with many soft small leaves in many close greens, a few tiny white blossoms, dense, broad and friendly, standing on the ground", "a low wide part of the same bush: soft small leaves in many close greens, a few tiny white blossoms", 1024, 896), (2, "One single thick wide sheaf of tall cattail reeds, long narrow leaves standing close together like a fan, six brown velvety heads, dense", "a low wide row of the same reeds: many long narrow green leaves of different height, close together, two small brown heads", 960, 1024), (3, "One single wide thick tuft of high soft meadow grass with yellow buttercups, white daisies and small red clover heads between the blades, dense", "a low wide row of the same meadow grass with yellow buttercups, white daisies and small red clover heads", 1024, 896))
GR = ((96, 132, 70), (118, 152, 80), (138, 168, 92), (108, 144, 84))
def bush(d, x0, x1, top, base, seed=1, flowers=9):
    """a mound of leaves that reaches the ground, without a trunk"""
    r = np.random.RandomState(seed); w = (x1 - x0) / 2; cx = (x0 + x1) / 2; h = base - top; d.pieslice((x0, top, x1, base + h), 180, 360, fill=GR[0])
    for _ in range(90): t = r.uniform(0, np.pi); q = r.uniform(.2, 1.02); R_ = r.uniform(26, 52); X, Y = cx + np.cos(t) * q * w, base - np.sin(t) * q * h; Y = min(Y, base - R_ * .6); d.ellipse((X - R_, Y - R_ * .7, X + R_, Y + R_ * .7), fill=GR[r.randint(4)])
    for _ in range(flowers): t = r.uniform(.2, np.pi - .2); q = r.uniform(.3, .85); X, Y = cx + np.cos(t) * q * w, base - np.sin(t) * q * h; d.ellipse((X - 9, Y - 9, X + 9, Y + 9), fill=(244, 240, 226))
def blades(d, x0, x1, top, base, seed=1, heads=0, flowers=0, lean=0., n=120):
    """a broad row of grass or reeds; lean: bent to one side, in heights"""
    r = np.random.RandomState(seed); h = base - top; w = x1 - x0; cx = (x0 + x1) / 2
    for i in range(n):
        X = r.uniform(x0 + w * .1, x1 - w * .1); u = (X - cx) / w * 2; H_ = h * (1 - .45 * u * u) * r.uniform(.55, 1); tx = X + (u * .28 + lean * r.uniform(.7, 1.1) + r.uniform(-.08, .08)) * H_; b = r.uniform(7, 12); mx = X + (tx - X) * .3
        d.polygon(curve([(X - b, base), (mx - b, base - H_ * .55), (tx, base - H_)], 8) + curve([(tx, base - H_), (mx + b, base - H_ * .55), (X + b, base)], 8), fill=GR[r.randint(4)])
    for i in range(heads): X = x0 + w * (.14 + .72 * (i + .5) / heads); u = (X - cx) / w * 2; H_ = h * (1 - .2 * u * u) * (.96 if i % 2 else .84); tx = X + (u * .2 + lean) * H_; d.line([(X, base), (tx, base - H_)], fill=GR[1], width=8); ex = X + (tx - X) * .78; d.line([(ex, base - H_ * .78), (tx, base - H_)], fill=(122, 78, 48), width=34)
    for i in range(flowers): X = r.uniform(x0 + w * .15, x1 - w * .15); u = (X - cx) / w * 2; Y = base - h * (1 - .45 * u * u) * r.uniform(.45, .85); X += lean * (base - Y); c = ((244, 240, 226), (232, 190, 70), (190, 70, 66))[i % 3]; d.ellipse((X - 15, Y - 12, X + 15, Y + 12), fill=c)
draw("hide-1-back", (1024, 832), lambda d: bush(d, 70, 954, 80, 760)); draw("hide-1-front", (1024, 832), lambda d: bush(d, 90, 934, 400, 770, 2, 6))
draw("hide-1-open", (1024, 832), lambda d: (bush(d, 40, 400, 440, 770, 3, 3), bush(d, 624, 984, 440, 770, 4, 3)))
draw("hide-2-back", (1024, 960), lambda d: blades(d, 90, 934, 130, 890, 1, 7)); draw("hide-2-front", (1024, 960), lambda d: blades(d, 90, 934, 500, 900, 2, 2))
draw("hide-2-open", (1024, 960), lambda d: (blades(d, 170, 440, 500, 900, 3, 1, 0, -.2, 60), blades(d, 584, 854, 500, 900, 4, 1, 0, .2, 60)))
draw("hide-3-front", (1024, 896), lambda d: blades(d, 90, 934, 430, 800, 5, 0, 12)); draw("hide-3-open", (1024, 896), lambda d: (blades(d, 170, 440, 430, 800, 6, 0, 6, -.2, 60), blades(d, 584, 854, 430, 800, 7, 0, 6, .2, 60)))
KIND = {1: ("one big lush round forest bush that reaches down to the ground on all sides, only soft small leaves in many close greens and a few tiny white blossoms, no trunk and no branches visible", "a low wide hedge of the same bush"), 2: ("one very broad thick stand of cattail reeds, as wide as high, growing from a broad foot, many long narrow green leaves close together, brown velvety heads", "a low wide row of the same reeds"), 3: ("one wide thick tuft of high soft meadow grass with yellow buttercups, white daisies and small red clover heads", "a low wide row of the same meadow grass with the same flowers")}
HIDE_ = " Dense and friendly. No dark places, no holes, no animal, no face."
put("hide", v(*[job(f"hide-{n}-back", SKETCH + KIND[n][0].capitalize() + "." + HIDE_ + SIDE + CUT, 1024, 832 if n == 1 else 960, (3, 4), f"moss hide-{n}-back") for n in (1, 2)]))
put("hide-front", v(*[job(f"hide-{n}-front", SKETCH + KIND[n][1].capitalize() + f": {KIND[n][0]}; here only the low front part." + HIDE_ + SIDE + CUT, 1024, {1: 832, 2: 960, 3: 896}[n], (3, 4), f"moss hide-{n}-front") for n in KIND]))
put("hide-open", v(*[job(f"hide-{n}-open", SKETCH + KIND[n][1].capitalize() + f": {KIND[n][0]}; parted in the middle like a curtain: two separate low parts, the left one leaning to the left, the right one leaning to the right, between them wide empty space with only the plain wall." + HIDE_ + SIDE + CUT, 1024, {1: 832, 2: 960, 3: 896}[n], (3, 4), f"moss hide-{n}-open") for n in KIND]))

# ---- orders-3.md, part G: things of the second level
def ladder_sketch(n, W_, H_):
    def f(d):
        top, bot = 110, H_ - 130; p = (bot - top) / n; h = p * .74; lean = lambda y: (H_ / 2 - y) * .1; L, R_ = W_ / 2 - 175, W_ / 2 + 175
        for x in (L, R_): d.line([(x + lean(40), 40), (x + lean(H_ - 50), H_ - 50)], fill=(122, 92, 68), width=42)
        for i in range(n):
            y = top + i * p; c = W_ / 2 + lean(y + h / 2); d.rounded_rectangle((c - 232, y, c + 232, y + h), 22, fill=(232, 214, 180), outline=(122, 92, 68), width=4); d.rectangle((c - 214, y + 6, c + 214, y + 20), fill=(244, 232, 204)); [d.rectangle((c + o - 12, y - 6, c + o + 12, y + h + 6), fill=(150, 108, 68)) for o in (-186, 186)]
    return f
NUM = {4: "four", 5: "five"}
for n_, w_, h_ in ((4, 704, 1152), (5, 704, 1344)): draw(f"ladder-{n_}", (w_, h_), ladder_sketch(n_, w_, h_))
put("ladders", v(*[job(f"ladder-{n}", SKETCH + f"One flat squat rustic ladder of two thick parallel round branches with bark as side poles, leaning a little to the right, without any back legs, and exactly {NUM[n]} high, broad, flat, level wooden planks as steps; the front of every plank is one big smooth clean area of muted pale cream wood without lines, cracks or spots, its thin top edge a little lighter. Brown rope is tied around each plank and pole. {x}" + SIDE + CUT, w, h, (1, 2), f"moss ladder-{n}")
  for n, w, h, x in ((4, 704, 1152, "A little moss on the left pole, clover and short grasses at the foot."), (5, 704, 1344, "One small ivy with few leaves winds up the left pole, two tiny yellow flowers and a fern at the foot."))]))
BARK = (122, 94, 66)
def tree(d):
    L = curve([(300, 1310), (372, 1210), (388, 1000), (378, 700), (396, 400), (404, 180)]); R_ = curve([(498, 180), (506, 400), (526, 700), (520, 1000), (540, 1210), (620, 1310)]); d.polygon(L + R_, fill=BARK)
    for x0, y, x1 in ((470, 1040, 830), (430, 850, 70), (470, 660, 820), (430, 480, 90), (460, 310, 770)):
        d.line(curve([(x0, y + 70), (x0 * .7 + x1 * .3, y + 34), (x0 * .35 + x1 * .65, y + 26), (x1, y + 22)]), fill=BARK, width=50, joint="curve"); d.ellipse((x1 - 62, y - 40, x1 + 50, y + 26), fill=LEAF); d.line(curve([(x0 * .72 + x1 * .28, y + 8), ((x0 + x1) / 2, y + 2), (x0 * .2 + x1 * .8, y)]), fill=(140, 164, 84), width=14)
    for x, y, r in ((450, 130, 110), (330, 160, 80), (570, 160, 84), (450, 70, 56)): d.ellipse((x - r * 1.2, y - r, x + r * 1.2, y + r), fill=(128, 160, 86))
draw("climb-tree", (896, 1344), tree)
put("climb-tree", job("climb-tree", SKETCH + "One single friendly old climbing tree: a thick straight trunk with soft brown bark and a broad rooted foot, a small round leafy crown at the very top, and exactly five thick, strong, level side branches like steps, by turns at the right and at the left; the upper side of each branch is flat with a soft carpet of moss, good to stand on, a small tuft of leaves at its end. No hollow, no holes in the bark, no dark places." + SIDE + CUT, 896, 1344, (1, 2), "moss climb-tree"))
GREY = (168, 164, 156)
def cliff5(d):
    d.polygon([(190, 1300), (210, 900), (200, 500), (240, 130), (660, 120), (700, 480), (690, 900), (720, 1300)], fill=GREY); d.rounded_rectangle((225, 96, 675, 150), 24, fill=LEAF)
    for x0, x1, y in ((90, 440, 1110), (470, 820, 930), (80, 430, 740), (470, 810, 540), (100, 430, 340)): d.rounded_rectangle((x0, y, x1, y + 84), 34, fill=(190, 184, 172)); d.rounded_rectangle((x0 + 4, y - 8, x1 - 4, y + 22), 14, fill=LEAF)
draw("rock-wall", (896, 1344), cliff5)
put("rock-wall", job("rock-wall", SKETCH + "One friendly rock like a broad stone pillar, built of big smooth rounded blocks of warm grey-beige stone with soft watercolour spots, its top level with soft moss, and exactly five broad flat stone ledges like steps, by turns at the left and at the right; each ledge is a thick rounded slab that stands out from the rock, its upper side level and covered with moss, good to stand on. A few tiny ferns and flowers in the joints. No holes, no caves, no dark places, no face." + SIDE + CUT, 896, 1344, (3, 4), "moss rock-wall"))
put("bank-deep", job("bank-deep", "The inside of a high earth bank, cut open, as in image 1, filling the whole picture from edge to edge: warm brown earth in soft watercolour washes, some winding old tree roots with thin root hairs, rounded grey stones of different size, small pebbles. In the upper part lively and lighter like image 1, downwards calmer and darker, the lowest quarter only quiet very dark warm brown earth. No grass, no sky, no moss, no straight lines, no layers, no holes, no caves, no bones, no animals, no text.", 1536, 768, (1, 2), "earth", tile="x", steps=5))
SIZE = lambda i: Image.open(f"{R}/{i}.png").size
second = lambda n, t: [j for k, i in PICK.items() if k.startswith(n) for j in edit(k + ("-awake" if n == "turtle" else "-lit"), i, t, *SIZE(i))]
put("a5-turtles-awake", second("turtle", AW)); put("a7-stars-lit", second("star", LITSTAR)); put("t2-crystals-lit", second("crystal", GLOW))
put("lanterns-lit", second("lantern", "The paper lantern is now lit: soft warm golden light shines through the paper from inside, brightest in the large smooth middle, which stays clean and empty. Still watercolour, no rays, no sparks."))
put("t8-flower-lit", second("big-flower", "The blossom now glows softly from inside like a paper lantern in warm golden light, brightest in the broad middle, which stays clean and empty; a little golden light falls on the petals and the stem. Still watercolour, no rays, no sparks."))
put("a0-7-burrow-back", [j for k, i in PICK.items() if k == "burrow-1" for j in edit("burrow-1-back", i, "Behind the opening between the roots one now sees the cosy inside of a small earth burrow: soft warm light honey brown earth walls with a few fine roots and two small round stones, lit by gentle daylight, no darkness at all. It fills the opening completely.", *SIZE(i), (1, 2))])

put("lamps-lit", second("lamps", "All the paper lanterns are now lit: soft warm golden light shines through the paper of each lantern from inside, brightest in its middle, the painted pattern still faintly visible. The ropes, rings and tassels do not change. Still watercolour, no rays, no sparks."))
put("bells-2", [j for k, i in PICK.items() if k.startswith("bells") for st, t in (("lit", "Every bell flower now glows softly from inside like a little lamp: warm golden yellow light fills the opening of each bell and shines through the petals, brightest at the lower rim. The petals keep their rose colour at the top. Still watercolour, no rays, no sparks."),)
  for j in edit(f"{k}-{st}", i, t + " Stem and leaves do not change.", *SIZE(i), (1, 2) if st != "lit" else (1,))])
# closed and half open bells: words alone do not close a flower, so the new shape is drawn over the finished painting and painted again
BELLS = {"bells-1": ([(470, 220, 1.2)], [((300, 975), (285, 700), (280, 400), (310, 210), (380, 130), (450, 150), (470, 210))]),
  "bells-2": ([(205, 210, 1.05), (625, 430, 1.05)], [((410, 975), (420, 700), (410, 420), (350, 190), (270, 120), (215, 150), (205, 200)), ((415, 560), (480, 400), (560, 340), (615, 370), (625, 420))]),
  "bells-3": ([(600, 100, .92), (210, 340, .98), (830, 540, .98)], [((512, 975), (512, 700), (512, 380), (520, 90), (560, 50), (600, 90)), ((512, 480), (400, 300), (290, 250), (215, 290), (210, 330)), ((512, 620), (640, 500), (750, 450), (825, 490), (830, 530))])}
def shut(src, name, half):
    p = f"{R}/{src}.png"
    if not os.path.exists(p): return
    bells, stems = BELLS[name]; g = Image.open(p).convert("RGB"); w = np.array(g); col = tuple(int(c) for c in np.median(w[-60:].reshape(-1, 3), 0)); S = Image.new("RGB", g.size, col); d = ImageDraw.Draw(S); [stem(d, *t) for t in stems]
    M = Image.new("L", g.size, 0); m = ImageDraw.Draw(M); [m.rounded_rectangle((x - 168 * k, y - 4, x + 168 * k, y + 292 * k), 30, fill=255) for x, y, k in bells]; 
    PINK = (230, 146, 164); DEEP = tuple(int(c * .82) for c in PINK)
    for x, y, k in bells:
        P = lambda a: [(x + X * k, y + Y * k) for X, Y in a]; sym = lambda a: P(curve(a) + [(-X, Y) for X, Y in curve(a)][::-1])
        if half: d.polygon(sym([(20, 14), (64, 50), (80, 120), (84, 190), (92, 246)]), fill=PINK); d.polygon(P([(-92, 246), (-46, 222), (0, 258), (46, 222), (92, 246), (60, 180), (-60, 180)]), fill=PINK); [d.line(P(curve([(a * .5, 60), (a, 150), (a * 1.05, 224)])), fill=DEEP, width=5) for a in (-44, 44)]
        else: d.polygon(sym([(16, 14), (56, 54), (68, 110), (46, 176), (4, 236)]), fill=PINK); [d.line(P(curve(a)), fill=DEEP, width=5) for a in ([(-10, 50), (-26, 120), (0, 228)], [(26, 50), (34, 120), (4, 228)])]
        d.polygon(P([(-58, 46), (-30, 6), (0, -14), (30, 6), (58, 46), (30, 42), (16, 74), (0, 46), (-16, 74), (-30, 42)]), fill=(122, 156, 84))
    g.paste(S.filter(ImageFilter.GaussianBlur(1.2)), (0, 0), M.filter(ImageFilter.GaussianBlur(3))); g.save(f"{G}/{name}-{'half' if half else 'shut'}.png")
js = []
for n_ in BELLS:
    if n_ in PICK:
        for st, t in (("shut", "closed, sleeping buds: plump, drop-shaped, all petals folded together into one soft tip at the lower end, no opening"), ("half", "half open bells: slender, narrow, the petals still close together, only the tips at the lower end part a little")):
            shut(PICK[n_], n_, st == "half"); js += [dict(id=f"{n_}-{st}-{k}", w=SIZE(PICK[n_])[0], h=1024, seed=k, ref=[f"{G}/{n_}-{st}.png"], prompt=f"Edit this painting. The pink flowers are only a flat rough sketch: paint them as carefully as the leaves, with fine pencil lines, soft watercolour shading and light from the upper left, with exactly the same outline, size and place. They are {t}. The stems above them are painted green and round like the rest of the stem." + SAME) for k in (5, 6)]
put("bells-shut", js)
# flowers to stand on: two open ones from sketches; the closed and half open ones are drawn over the finished open flower and painted again
GREEN = (122, 156, 84)
def petal(d, x, y, tx, ty, w, col, belly=.5):
    """a plump petal from its foot (x, y) to its tip (tx, ty)"""
    a, b = np.array((x, y), float), np.array((tx, ty), float); v = b - a; n = np.array((-v[1], v[0])) / (np.hypot(*v) + 1e-6); side = lambda s: [tuple(a + v * t + n * s * w * k) for t, k in ((0, .12), (.18, .36), (belly, .5), (.8, .3), (1, .02))]
    d.polygon(curve(side(1)) + curve(side(-1))[::-1], fill=col, outline=tuple(int(c * .6) for c in col), width=4)
def bud(d, x, low, top, w, col, tip, half):
    """a flower whose petals still hold together; half: the tips part like a cup"""
    h = low - top; mix = lambda k: tuple(int(a * (1 - k) + b * k) for a, b in zip(col, tip)); o = .62 if half else .2
    if half: d.ellipse((x - w * .34, top + h * .1, x + w * .34, top + h * .5), fill=(250, 240, 200))
    for s, k in ((-1.25 * o, .25), (1.25 * o, .25), (-.7 * o, .6), (.7 * o, .6)): petal(d, x + s * w * .1, low, x + s * w, top + h * (.16 if half else .1) * (1 + abs(s) * .3), w * (.62 if half else .7), tuple(int(c * (1 - .1 * k)) for c in mix(k)))
    petal(d, x, low, x, top + h * (.3 if half else 0), w * (.66 if half else .8), mix(.1)); [petal(d, x, low + h * .05, x + s * w * .42, low - h * .2, w * .22, GREEN) for s in (-1, 0, 1)]
# the last two steps are high: a long stem, the calyx at 600, soles at 115, ground at 925
def tall(d, other=False):
    d.line(curve([(384, 925), (380, 780), (384, 600)]), fill=(104, 138, 84), width=34, joint="curve"); 
    if other: leaf(d, 384, 890, -240, -150, 50); leaf(d, 386, 905, 290, -40, 42); leaf(d, 386, 730, 170, -130, 36); return
    leaf(d, 384, 905, -280, -60, 46); leaf(d, 386, 905, 280, -70, 46); leaf(d, 382, 800, -200, -150, 40); leaf(d, 386, 770, 200, -140, 40)
def calyx(d, x=384, y=612): [petal(d, x, y, x + s * 92, y - 78, 74, GREEN) for s in (-1, 1, 0)]
def soft(d, x0, y0, x1, y1, w, col, line=(150, 86, 116)):
    """a petal with a broad round tip"""
    a, b = np.array((x0, y0), float), np.array((x1, y1), float); u = b - a; n = np.array((-u[1], u[0])) / np.hypot(*u); side = [(0, .1), (.3, .33), (.62, .5), (.86, .42), (.97, .2)]
    o = curve([tuple(a + u * t + n * w * k) for t, k in side] + [tuple(b + u * .005)] + [tuple(a + u * t - n * w * k) for t, k in side[::-1]]); d.polygon(o, fill=col, outline=line, width=4)
def upbell(d):
    tall(d); B = (134, 170, 216); ln = (74, 98, 136); [soft(d, 384, 300, x, y, 190, (164, 192, 226), ln) for x, y in ((220, 84), (548, 84), (384, 60))]; d.ellipse((170, 82, 598, 222), fill=(247, 239, 208), outline=(150, 130, 90), width=4)
    d.polygon(curve([(340, 612), (200, 560), (150, 430), (140, 300), (104, 196), (118, 150), (170, 150), (226, 196), (270, 178), (330, 176), (384, 216), (438, 176), (498, 178), (542, 196), (598, 150), (650, 150), (664, 196), (628, 300), (618, 430), (568, 560), (428, 612)]), fill=B, outline=ln, width=4)
    [d.line(curve(q), fill=(96, 128, 176), width=5) for q in ([(226, 200), (290, 400), (362, 600)], [(542, 200), (478, 400), (406, 600)])]; calyx(d)
def fan(d):
    tall(d, True); col = ((150, 122, 190), (170, 142, 206), (190, 164, 220)); col = ((206, 122, 154), (222, 142, 170), (234, 166, 188))
    row = lambda n, span, rx, ry, cy, w, c: [soft(d, 384, 604, 384 + rx * np.sin(u), cy - ry * np.cos(u), w, c) for u in sorted(np.radians(np.linspace(-span, span, n)), key=lambda u: -abs(u))]
    row(9, 88, 276, 300, 366, 150, col[0]); d.ellipse((200, 92, 568, 236), fill=(248, 240, 214), outline=(150, 120, 100), width=4); row(6, 80, 262, 190, 400, 150, col[1]); row(5, 62, 190, 130, 420, 140, col[2]); calyx(d)
draw("bloom-2", (768, 1088), upbell); draw("bloom-3", (768, 1088), fan)
ONTOP = " Its middle on top is one broad soft level cushion, good to stand on, calm and clean without any pattern."
put("blooms", v(job("bloom-2-soft", SKETCH + "One single giant bellflower turned upwards like a high goblet of clear cornflower blue, with softly rolled round tips, a pale cream cushion inside on top, a small green calyx, on one long straight green stem with four leaves." + ONTOP + SIDE + CUT, 768, 1088, (3, 4), "moss bloom-2"),
  job("bloom-3-soft", SKETCH + "One single giant forest flower like a high open fan of many broad petals with round soft tips, clear rose pink, in three rows, a pale cream cushion on top, a small green calyx, on one long straight green stem with four leaves." + ONTOP + SIDE + CUT, 768, 1088, (3, 4), "moss bloom-3")))
BUDS = {"bloom-1": (490, 575, 190, 400, (238, 196, 184), (246, 220, 206), ("rect", 90, 50, 870, 604)), "bloom-4": (412, 612, 150, 350, (232, 132, 108), (240, 166, 140), ("rect", 120, 80, 710, 640)), "bloom-5": (543, 545, 110, 400, (246, 232, 204), (240, 180, 146), ("rect", 130, 30, 970, 500)),
  "bloom-6": (389, 600, 210, 330, (246, 222, 140), (250, 234, 176), ("ellipse", 92, 80, 678, 622)), "bloom-2": (384, 612, 130, 330, (134, 170, 216), (164, 192, 226), ("rect", 30, 30, 738, 600)), "bloom-3": (384, 612, 130, 320, (222, 140, 168), (234, 164, 186), ("rect", 30, 30, 738, 600))}
def bud2(d, col, tip, half, many):
    """the folded petals of the two high flowers, round like the open ones"""
    ln = tuple(int(c * .6) for c in col); mix = lambda k: tuple(int(a * (1 - k) + b * k) for a, b in zip(col, tip)); dark = tuple(int(c * .93) for c in col)
    if half:
        [soft(d, 384, 604, x, y, 170, dark, ln) for x, y in ((300, 130), (468, 130), (384, 112))]; d.ellipse((262, 138, 506, 236), fill=(248, 240, 214), outline=(150, 120, 100), width=4)
        for x, y, w, k in (((180, 190, 170, 0), (588, 190, 170, 0), (262, 214, 176, .4), (506, 214, 176, .4), (384, 244, 176, .8)) if not many else ((166, 250, 140, 0), (602, 250, 140, 0), (226, 184, 150, .2), (542, 184, 150, .2), (306, 214, 150, .4), (462, 214, 150, .4), (236, 320, 120, .7), (532, 320, 120, .7), (384, 290, 160, .9))): soft(d, 384, 606, x, y, w, mix(k), ln)
    else:
        for x, y, w, k in (((290, 190, 190, 0), (478, 190, 190, 0), (384, 130, 270, .5)) if not many else ((296, 220, 190, 0), (472, 220, 190, 0), (384, 140, 250, .2), (308, 320, 170, .5), (460, 320, 170, .5), (384, 300, 180, .9))): soft(d, 384, 606, x, y, w, mix(k), ln)
    calyx(d)
def fold(src, name, half):
    x, low, top, w, col, tip, (kind, *box) = BUDS[name]; g = Image.open(f"{R}/{src}.png").convert("RGB"); wall = tuple(int(c) for c in np.median(np.array(g)[:40].reshape(-1, 3), 0)); M = Image.new("L", g.size, 0); m = ImageDraw.Draw(M); (m.rectangle if kind == "rect" else m.ellipse)(box, fill=255)
    S = g.copy(); S.paste(Image.new("RGB", g.size, wall), (0, 0), M); d = ImageDraw.Draw(S)
    if name == "bloom-5": d.polygon([(425, 490), (520, 500), (540, 600), (430, 590)], fill=(96, 128, 92)); d.polygon([(560, 500), (725, 490), (716, 590), (560, 600)], fill=(96, 128, 92))
    d.line((x, low - 20, x, max(box[3], low) + 14), fill=(104, 138, 84), width=46 if name in ("bloom-1", "bloom-5") else 34); (bud2(d, col, tip, half, name == 'bloom-3') if name in ('bloom-2', 'bloom-3') else bud(d, x, low, top, w * (.9 if half else 1), col, tip, half)); name == 'bloom-3' and S.paste(g.crop((500, 575, 738, 601)), (500, 575)); S.save(f"{G}/{name}-{'half' if half else 'shut'}.png")
js = []
for n_ in BUDS:
    if n_ in PICK:
        for st, t in (("shut", "one big plump closed bud: all petals folded together upwards into one soft rounded tip, no opening"), ("half", "one half open flower like a cup: the petals still stand upwards, only their round tips part, a little of the pale cushion inside can be seen")):
            fold(PICK[n_], n_, st == "half"); js += [dict(id=f"{n_}-{st}-{k}", w=SIZE(PICK[n_])[0], h=SIZE(PICK[n_])[1], seed=k, ref=[f"{G}/{n_}-{st}.png"], prompt=f"Edit this painting. The blossom on top of the stem is only a flat rough sketch: paint it as carefully as the leaves, with fine brown pencil lines, soft watercolour shading and light from the upper left, with exactly the same outline, size, colours and place. It is {t}, with a small cup of green sepals below. The stem is green and round." + SAME) for k in (5,)]
put("blooms-lit", js)
# swings: the letter is on the thick front side of the board itself
def liana(d, x, y, col=(118, 132, 78), flowers=False):
    for k, c in ((0, col), (1, tuple(int(a * .8) for a in col))): d.line(curve([(x + 9 * np.sin(t * .05 + k * np.pi), t) for t in range(-20, int(y), 30)] + [(x, y)], 6), fill=c, width=15, joint="curve")
    d.ellipse((x - 24, y - 60, x + 24, y - 22), fill=(104, 112, 66)); [leaf(d, x, t, s * 62, -26, 20) for t, s in ((270, -1), (400, 1))]
    if flowers: [d.ellipse((x + s * 30 + a - 11, t + b - 11, x + s * 30 + a + 11, t + b + 11), fill=(246, 244, 236)) for t, s in ((290, 1), (400, -1), (500, 1)) for a, b in ((0, -12), (12, 0), (0, 12), (-12, 0))]
TOPF = (196, 152, 104); FACE = (240, 226, 190); EDGE = (112, 76, 50)
def swing1(d): d.rounded_rectangle((96, 610, 736, 700), 30, fill=TOPF, outline=EDGE, width=4); d.rounded_rectangle((96, 650, 736, 870), 34, fill=FACE, outline=EDGE, width=4); liana(d, 180, 655); liana(d, 652, 655)
def swing2(d):
    d.polygon(curve([(80, 660), (100, 800), (210, 890), (416, 912), (622, 890), (732, 800), (752, 660)]), fill=(122, 86, 62), outline=EDGE, width=4); d.ellipse((80, 610, 752, 712), fill=TOPF, outline=EDGE, width=4); d.ellipse((236, 708, 596, 886), fill=FACE, outline=EDGE, width=3); liana(d, 170, 662, (132, 116, 76)); liana(d, 662, 662, (132, 116, 76))
def swing3(d):
    up = curve([(70, 560), (190, 660), (416, 700), (642, 660), (762, 560)]); d.polygon(up + curve([(770, 640), (660, 830), (416, 900), (172, 830), (62, 640)]), fill=FACE, outline=EDGE, width=4); d.polygon(up + [(x, y + 34 - abs(x - 416) * .05) for x, y in up[::-1]], fill=TOPF, outline=EDGE, width=3); liana(d, 150, 640, (110, 128, 84), True); liana(d, 682, 640, (110, 128, 84), True)
for n_, f_ in ((1, swing1), (2, swing2), (3, swing3)): draw(f"swing-{n_}", (832, 1024), f_)
SWING = " It hangs level from two long thick twisted green lianas that leave the picture at its upper edge. The broad front side of the seat is calm, clean, pale bare wood without knots, cracks and pattern. No paper, no card, no board standing on the seat: above the seat there is only the plain wall. Seen from the front and a little from above."
put("seats", v(job("swing-1", SKETCH + "One swing: its seat is one thick straight wooden board with rounded corners." + SWING + SIDE + E2, 832, 1024, (3, 4), "moss swing-1"), job("swing-2", SKETCH + "One swing: its seat is half a thick log, flat side up, with brown bark on its round front; in the middle of the front the bark is off in one big oval of pale wood." + SWING + SIDE + E2, 832, 1024, (3, 4), "moss swing-2"),
  job("swing-3", SKETCH + "One swing: its seat is carved of pale wood like a shallow smile with both ends up, small white flowers grow on the lianas." + SWING + SIDE + E2, 832, 1024, (3, 4), "moss swing-3")))
# small stars for a present, and a ring drawn with a pencil
def star(d, turn, long, waist, squash=1.):
    """five soft thick rays"""
    p = [(256 + (long if k % 2 == 0 else waist) * np.sin(np.radians(36 * k + turn)), 262 - (long if k % 2 == 0 else waist) * np.cos(np.radians(36 * k + turn)) * squash) for k in range(10)]; q = np.array(p); soft = []
    for i in range(10): a, b, c = q[i - 1], q[i], q[(i + 1) % 10]; k_ = .3 if i % 2 == 0 else .3; soft += [tuple(b + (a - b) * k_ + (b - (256, 262)) * (.03 if i % 2 == 0 else 0)), tuple(b + (a + c - 2 * b) * (.055 if i % 2 == 0 else .04)), tuple(b + (c - b) * k_ + (b - (256, 262)) * (.03 if i % 2 == 0 else 0))]
    o = curve(soft + soft[:4])[14 * 2:-14]; d.polygon(o, fill=(226, 168, 74), outline=(140, 88, 40), width=3); m = [tuple((np.array(c) - (256, 262)) * .62 + (256, 262)) for c in o]; d.polygon(m, fill=(244, 206, 120)); d.ellipse((206, 212, 306, 312), fill=(252, 232, 168))
draw("star-1", (512, 512), lambda d: star(d, 0, 208, 128)); draw("star-2", (512, 512), lambda d: star(d, 9, 214, 112, 1.03)); draw("star-3", (512, 512), lambda d: star(d, -10, 200, 142, .96))
STAR = "One single small plump star with five soft thick rounded rays, {}, like carved and polished out of warm golden honey amber, smooth and rounded like a cushion, clear to its edge; a gentle light inside makes its middle a little brighter. Calm watercolour with a fine brown pencil outline. No face, no eyes, no mouth, no rays of light, no glow on the background, no sparks."
put("g8", v(*[job(f"star-{n}-sk", SKETCH + STAR.format(t) + CUT, 512, 512, (3, 4), f"moss star-{n}") for n, t in ((1, "quite even"), (2, "slender, leaning a little to the right"), (3, "broad and round, leaning a little to the left"))]) +
  [dict(id=f"pencil-ring-{k}", w=512, h=512, seed=k, ref=[], prompt="A single hand-drawn ring on plain white drawing paper: one simple uneven circle drawn by a child with a soft violet coloured pencil, going round about two and a half times, the lines lie close beside each other and cross here and there, visible waxy pencil grain, the thick soft line is uneven in pressure. The ring is big and centred, the middle of the ring is completely empty white paper. No other marks, no letters, no numbers, no shadow, no pencil.") for k in (1, 2, 3)])
