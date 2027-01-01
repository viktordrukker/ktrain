"""Jobs for the forest level (folder forest/). Usage: python forest.py <work dir> <worlds/cubs-land.webp>: writes guides and forest-*.json.
Everything that needs an outline is painted on one flat lilac wall, a colour the forest does not have; haze and mist are added later by forestcut.py."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, SRC = sys.argv[1], sys.argv[2]; G = os.path.abspath(os.path.join(W, "forest-guides")); os.makedirs(G, exist_ok=True)
WALL = (200, 168, 240); HEXW = "#C8A8F0"
im = Image.open(SRC).convert("RGB"); im.crop((0, 500, 700, 1080)).resize((1008, 832), 3).save(f"{G}/style.png"); im.crop((1180, 0, 1920, 620)).resize((992, 832), 3).save(f"{G}/style-top.png")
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

# ---- things to jump on: side view, a clean pale place for a letter
SIDE = " Seen from the side at eye level, the top only slightly visible."
put("forest-jump.json",
  job("mushroom-1", "One single big sturdy forest mushroom, a friendly step to jump on. A very wide, low, gently domed cap like a round cushion, twice as wide as the stem is high; the whole front of the cap is smooth, clean and pale cream, without any spots or pattern, its rim warm honey brown. A short thick pale stem with a little moss and two small fern leaves at its foot." + SIDE + CUT, 896, 832, (1, 2)) +
  job("mushroom-2", "One single big forest mushroom, a friendly step to jump on. A high round bell-shaped cap, wide and plump; the front of the cap is a large smooth clean area of pale blue-grey and cream, without any spots or pattern, its rim muted slate blue, fine gills under the rim. A thick pale stem with a soft ring, moss at its foot." + SIDE + CUT, 896, 832, (1, 2)) +
  job("mushroom-3", "One single big forest mushroom, a friendly step to jump on. A wide, flat-topped cap with a softly wavy rim; the front of the cap is a large smooth clean area of pale peach and cream, without any spots or pattern, its rim muted rose brown. A thick, slightly bent pale stem, and two tiny mushrooms of the same kind growing at its mossy foot." + SIDE + CUT, 896, 832, (1, 2)) +
  job("stump", "One single wide old tree stump, a friendly step to jump on. Flat level sawn top with year rings, seen as a narrow ellipse; on the front the bark has fallen off in one large rounded place, and the bare wood there is smooth, clean and pale cream, without cracks; around it dark warm bark with moss. Short strong roots spread to both sides, a few small fern leaves at the foot." + SIDE + CUT, 1024, 832, (1, 2)) +
  job("turtle", "One single big friendly old forest tortoise, sleeping. Side view, the head at the right, resting low on its front feet, eyes closed in two calm curved lines, a small peaceful smile. A high, wide, rounded shell; the whole middle of the shell is one large smooth clean pale cream plate without pattern, and only around it run a few plain brown plates and a rim with soft green moss and two tiny ferns. Natural animal, no clothes." + SIDE + CUT, 1088, 832, (1, 2)))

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
