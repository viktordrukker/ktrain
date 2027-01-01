"""Jobs for the forest level (folder forest/). Usage: python forest.py <work dir> <worlds/cubs-land.webp>: writes guides and forest-*.json.
Everything that needs an outline is painted on one flat lilac wall, a colour the forest does not have; haze and mist are added later by forestcut.py."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, SRC = sys.argv[1], sys.argv[2]; G = os.path.abspath(os.path.join(W, "forest-guides")); os.makedirs(G, exist_ok=True)
WALL = (200, 168, 240); HEXW = "#C8A8F0"
im = Image.open(SRC).convert("RGB"); im.crop((0, 500, 700, 1080)).resize((1008, 832), 3).save(f"{G}/style.png"); im.crop((640, 250, 1340, 760)).resize((1136, 832), 3).save(f"{G}/style-mist.png"); im.crop((1180, 0, 1920, 620)).resize((992, 832), 3).save(f"{G}/style-top.png")
STYLE = ("Hand-painted background art from a warm hand-drawn 2D anime feature film: very thin, delicate, slightly broken dark-brown pencil lines, rich soft watercolour and gouache shading with many close tones and painted light, muted natural forest greens and warm browns, "
         "gentle daylight from the upper left. Use only the drawing style, the line and the colours of image 1, not its composition. Not a flat cartoon, no thick black outlines. ")
CUT = f" It stands alone on one completely flat, even, plain lilac background of colour {HEXW}, no floor, no shadow on the background, no gradient, no border, nothing else in the picture. The whole object is inside the picture with free space on every side. No text, no letters."
def put(name, jobs): json.dump(jobs, open(os.path.join(W, name), "w"), indent=1, ensure_ascii=False); print(name, [j["id"] for j in jobs])
def job(id, prompt, w, h, seeds, ref="style.png", **k): return [dict(id=f"{id}-{s}", prompt=STYLE + prompt, w=w, h=h, seed=s, ref=[f"{G}/{r}" for r in ref.split()], **k) for s in seeds]

# ---- the ground: a coloured sketch says where the flat top is
g = Image.new("RGB", (2048, 512), WALL); d = ImageDraw.Draw(g); rs = np.random.RandomState(3)
d.rectangle((0, 110, 2048, 512), fill=(112, 82, 60)); d.rectangle((0, 330, 2048, 512), fill=(84, 60, 46)); d.rectangle((0, 90, 2048, 176), fill=(140, 168, 88))
for x in range(0, 2048, 64): r = rs.randint(10, 30); d.ellipse((x - 20, 150, x + 90, 172 + r), fill=(112, 146, 74))
g.filter(ImageFilter.GaussianBlur(3)).save(f"{G}/ground.png")
put("forest-ground.json", job("ground", "Image 2 is a rough colour sketch: paint it as a finished game ground strip seen exactly from the side, like a cut through the forest floor. On top a level, flat carpet of "
    "soft short grass and velvety bright moss, sunlit, its upper edge a straight horizontal line across the whole width with only tiny fine blades above it; at the front the grass and moss hang over the edge like a soft shaggy fringe of many fine "
    f"blades, small moss cushions and a few little ferns and clover leaves, no dripping shapes. In the cool shadow below it dark warm earth with many winding old tree roots, some covered with moss, a few small rounded stones and thin root hairs, all painted softly, calmer and darker towards the bottom edge. The strip goes on to the left and the right edges without an end. Above the grass only a flat plain lilac background of colour {HEXW}. No trees, no flowers, no path, no text.",
    2048, 512, (4, 5), "style.png ground.png", tile=True, steps=5))

# ---- things to jump on: side view, a clean pale place for a letter. style-moss.png is a piece of the finished ground
SIDE = (" It is big and fills almost the whole width of the picture. Seen from the side at eye level, the top only slightly visible. Painted with the same care as the mossy roots in image 1: many close tones, cool soft forest shade, "
        "warm reflected light, fine texture, thin broken pencil lines; subdued colours, no shine, no glow, no pure white. The object itself is clean and simple, not an icon, not clip art.")
def jump(id, text, w, h, seeds): return job(id, text + SIDE + CUT, w, h, seeds, "style-moss.png")
JUMP = (jump("mushroom-1", "One single old sturdy forest mushroom, like a step to jump on. A very wide, low cap like a round flat cushion, much wider than the mushroom is high, calm level top; the front of the cap is one big smooth clean area of muted pale cream without spots or pattern, towards the rim it turns into deep honey brown; soft green moss grows along one side of the cap. Fine gills in the shadow. A short thick stem with moss, small ferns and grass at its foot.", 1024, 768, (3, 4)) +
  jump("mushroom-2", "One single old forest mushroom, like a step to jump on. A wide, plump, rounded cap like a big bun; the front of the cap is one big smooth clean area of muted pale blue-green grey without spots or pattern, towards the rim it turns into deep slate teal; a small cushion of moss and a tiny fern on the left shoulder of the cap. Fine gills in the shadow. A thick pale stem with a soft torn ring, moss and clover leaves at its foot.", 1024, 832, (3, 4)) +
  jump("mushroom-3", "One single old forest mushroom, like a step to jump on. A very wide, flat-topped cap with a softly wavy rim; the front of the cap is one big smooth clean area of muted pale peach without spots or pattern, towards the rim it turns into deep rose brown; a little moss on the right side of the cap. Fine gills in the shadow. A thick, slightly bent stem, and two small mushrooms of the same kind at its mossy foot.", 1024, 832, (3, 4)) +
  jump("stump", "One single wide old tree stump, like a step to jump on. Flat level sawn top with year rings, seen as a narrow ellipse; on the front the bark has fallen off in one large rounded place, and the bare wood there is smooth, clean, muted pale cream without cracks or rings; around it dark warm furrowed bark with moss. Short strong mossy roots spread to both sides, small ferns at the foot.", 1024, 768, (3, 4)) +
  jump("turtle", "One single big friendly old forest tortoise, asleep. Exact side view, the head at the right, lying low on its front feet, eyes closed in calm curved lines, a small peaceful smile. A wide, gently rounded shell with a calm broad top; the whole middle of the shell is one large smooth clean muted pale cream plate without pattern, and only around it run plain brown plates and a rim with soft green moss and two tiny ferns. Natural animal with natural proportions, no clothes.", 1152, 768, (3, 4)))
put("forest-jump.json", [j for s in (0, 1) for j in JUMP[s::2]])   # one of each first

# ---- layers far behind the road
TREES = f" Behind and between everything only one completely flat, even, plain lilac background of colour {HEXW}, also low down between the trunks: no mist, no sky, no ground, no gradient. No people, no animals, no buildings, no ropes, no text."
put("forest-back.json",
  job("sky", "A wide calm morning sky over a distant valley: pale blue above, soft thin clouds, a warm cream glow towards the horizon; one big gentle blue mountain and lower blue-green hills far away, their feet lost in white mist; the lower third of the picture is only soft pale mist. Very quiet, lots of empty space. No trees near, no birds, no buildings, no text.", 1632, 1088, (1, 2), "style-top.png", tile=True, steps=6) +
  job("far", "A wide row of distant forest trees from the side, tall slender conifers and round leafy trees of different heights standing side by side, tree tops at very different heights with clear gaps between groups, trunks reaching down to the bottom edge. Muted blue-green, simple shapes, little detail." + TREES, 2176, 1088, (1, 2), "style-top.png", tile=True, steps=6) +
  job("mid", "A wide row of tall old straight tree trunks from the side at different distances, some thinner, some thicker, standing with wide uneven gaps, going up out of the picture; moss on the bark, a few thin side branches with small clusters of leaves near the top edge, roots and low ferns at the bottom edge." + TREES, 2176, 1088, (1, 2), "style-top.png", tile=True, steps=6))
TRUNK = " The trunk goes up out of the picture at the top edge and its roots stand at the bottom edge." + TREES
put("forest-near.json",
  job("trunk-1", "One huge old tree trunk close to us, straight, as wide as a third of the picture, deep warm brown bark with long furrows, thick soft green moss on its left side, strong roots spreading at the bottom." + TRUNK, 896, 1600, (1,), "style.png style-top.png") +
  job("trunk-2", "One big old tree trunk close to us, slightly leaning, forked into two stems high up, bark with a round knot hole, moss hanging from a thick side branch on the right with some oak-like leaves, roots spreading at the bottom." + TRUNK, 1088, 1600, (1,), "style.png style-top.png") +
  job("trunk-3", "One slim tall tree trunk close to us, gently curved like a long S, smooth grey-brown bark with patches of moss, one short leafy branch on the left near the top, small roots and a fern at the bottom." + TRUNK, 704, 1600, (1,), "style.png style-top.png") +
  job("crown", "A branch of an old oak-like tree hanging into the picture from the top edge, long and almost level, with many leaves in soft green clusters, sunlit at the tips, moss on the branch." + TREES, 1600, 704, (1, 2), "style-top.png"))

# the far forest is painted in mist on white: what is darker than the mist becomes the layer
MISTY = ("Hand-painted background from a warm hand-drawn 2D anime feature film, soft wet watercolour and gouache without any pencil lines or outlines. Use the painting manner and the misty blue-green colours of image 1, not its composition. "
  "A distant old forest in thick morning mist, seen exactly from the side as a long wall of trees: many tall slender firs and some high round leafy trees, standing close together in three soft rows, the front row deeper blue-green with delicate natural branches, the rows behind paler and paler. "
  "The tree tops are at very different heights, some reach almost to the top of the picture, between the groups there are open gaps. Downwards all trunks dissolve softly into white mist, the lowest third is plain white mist. The sky behind the trees is completely plain white and empty. "
  "No mountains, no ground, no path, no clouds, no sun, no rope, no buildings, no animals, no text.")
put("forest-far.json", [dict(id=f"farmist-{s}", prompt=MISTY, w=2176, h=1088, seed=s, ref=[f"{G}/style-mist.png"], tile=True, steps=6) for s in (1, 2)])

# ---- big leaves close to the camera; forestfinal.py turns them into dark soft shapes, so here only the outline matters
LEAF = f" Dark deep green, clear simple readable outline, few thin stems. Cut off only at the edge where it grows from. Everywhere else one completely flat, even, plain lilac background of colour {HEXW}, also between the leaves. No ground, no mist, no animals, no text."
def leaf(n, text, w=1024, h=768): return job(f"front-{n}", text + LEAF, w, h, (1,), "style.png")
put("forest-front.json", leaf(1, "One big fern bush close to us, six long arching feathery fronds spreading like a fan, growing up from the middle of the bottom edge.") + leaf(2, "A clump of very large broad smooth leaves with pointed tips on bending stalks, growing up from the bottom edge, leaning to the right.") +
  leaf(3, "A long curved branch with many oak-like leaves, reaching into the picture from the upper left corner and hanging down at its end.") + leaf(4, "Ivy and thin vines with small heart-shaped leaves hanging down from the top edge in five strands of different length.") +
  leaf(5, "Tall wild grasses and two slender plants with little round seed heads, growing up from the bottom edge, gently bent by the wind to the right.") + leaf(6, "Young fern shoots rolled up like spirals, tall and short, with two open fronds, growing up from the bottom edge."))

# ---- living things in colour
GREEN = " Painted with the same care as the mossy roots in image 1: many close tones of green, soft daylight from the upper left, thin broken pencil lines. It fills most of the picture."
def live(id, text, w, h, seeds=(1,)): return job(id, text + GREEN + CUT, w, h, seeds, "style-moss.png")
put("forest-life.json", live("bush-1", "One lush fern with long arching fronds, fresh green with lighter tips.", 1024, 768) + live("bush-2", "One round low forest bush with small leaves and a few little blue berries.", 896, 768) +
  live("bush-3", "One group of broad-leaved forest plants with big soft heart-shaped leaves and two tiny white bell flowers.", 896, 768) + live("bush-4", "One wild raspberry bush with jagged leaves and some small muted red berries, loose and airy, thin arching stems.", 896, 768) +
  live("bush-5", "One mossy round stone with small ferns, clover and a few thin grasses growing around it.", 896, 640) +
  live("flower-open", "One single tall forest flower, a big open blossom with six wide pointed petals, soft white with pale warm yellow towards the middle, on a slightly bent green stem with two long leaves at the foot.", 640, 896, (1, 2)) +
  live("lantern-lit", "One small old hollow tree stub, twice as high as wide, with a tiny lantern house in it: a little arched window with four glass panes and a small round-topped wooden door under a pointed mossy roof of bark; warm golden light shines behind the window panes. Small ferns at the foot. The background stays flat, without any glow.", 768, 1024, (1, 2)) +
  live("owl-open", "One small young forest owl, sitting upright on a short mossy branch stub, seen from the front, natural proportions, soft brown and cream feathers, round friendly face, big calm open amber eyes of natural owl size, small beak, both feet on the branch. Wild animal, no clothes, no accessories.", 768, 832, (1, 2)) +
  live("fire", "One small calm campfire on the ground: a ring of round grey stones, four crossed logs in it and a soft low warm orange and yellow flame with clear painted tongues. No smoke, no sparks, no glow on the background.", 832, 832, (1, 2)))

# ---- the way into the cave
CAVE = "forest-guides/style-moss.png"
put("forest-cave.json", job("cave", "One big natural archway made of thick old twisting tree roots and mossy rocks, the entrance to a cave, seen straight from the side of the road. The arch is wide and high, its inside is one calm, even, very dark blue-green darkness. Level ground: the flat floor of the opening lies at the same height as the foot of the arch. "
    "Moss cushions, hanging ivy and small ferns on the roots, three or four little pale blue crystals beside the entrance. Friendly and mysterious, not scary, no faces, no teeth." + GREEN + CUT, 1408, 1088, (1, 2), "style-moss.png style.png") +
  job("cave-back", "The inside of a wide calm cave as a background: far dark blue-green rock walls with soft shapes, rounded columns of stone, a few groups of softly shining pale blue and mint crystals at different heights, thin tree roots hanging from the ceiling, quiet mist near the floor. Large dark empty areas, low contrast, dreamy and friendly, not scary. The same kind of wall goes on everywhere, no exit, no sky. No people, no animals, no text.", 1632, 1088, (1, 2), "style-moss.png", tile=True, steps=6))
