"""Forest animals (forest/bunny, hedgehog, squirrel, snail, frog, butterfly): how each one looks, and its first calm picture.
python beasts.py <work dir> <forest dir> <old pictures dir>  writes beasts-base.json; the poses follow in beastpose.py"""
import json, os, sys
from PIL import Image, ImageOps
WALL = " It is alone on one completely flat, even, plain lilac background of colour #C8A8F0, no floor, no ground, no shadow, no gradient, nothing else. The whole animal is inside the picture with free space around it. No text."
DRAW = "Hand-painted storybook art: thin delicate dark-brown ink lines, soft transparent watercolour washes with gentle paper light, muted warm natural colours, gentle daylight from the upper left. "
SOFT = " Gentle and friendly, soft rounded forms, a small closed smiling mouth, no teeth, no claws, no clothes."
LOOK = dict(
 bunny="a very young baby hare with baby proportions: a big round soft head, short muzzle, tiny pink nose, two long upright soft ears with dark-brown tips and pale pink insides, a small plump fluffy body, short front legs, big strong hind thighs with long flat hind feet, a small round white fluffy tail. Warm light-brown fur, cream-white chin, chest, belly and tail. Big round dark-brown eyes with a soft light in them",
 hedgehog="a very young baby hedgehog with baby proportions: a small round plump body like a bun, a soft cream-coloured face with a short pointed muzzle and a small round black nose, small round brown ears, short little brown legs with round paws. The back is covered with a thick even coat of short soft rounded straw-brown spines lying backwards, like a soft brush. Big round dark eyes with a soft light in them",
 squirrel="a very young baby red squirrel with baby proportions: a big round soft head, short muzzle, tiny dark nose, two upright ears with soft little tufts, a small slender fluffy body, short arms, strong hind thighs, and one big bushy tail standing up behind the back in a soft S-curve. Warm rust-orange fur, cream-white cheeks, chest and belly. Big round dark-brown eyes with a soft light in them",
 snail="a young little garden snail: one round honey-brown shell with one clear spiral and soft warm stripes, and a smooth soft pale grey-green body with a rounded face. Two long upper feelers with small round ends and two tiny lower feelers, a round dark friendly eye on the side of the face with a soft light in it, a round cheek",
 frog="a very young little frog with baby proportions: a big wide round head joined to a small plump body, two big round eyes on top of the head, golden-brown with round dark pupils and a soft light in them, a wide calm closed smile. Smooth matt soft leaf-green skin, cream-white throat and belly, folded strong hind legs, short front legs, rounded toes with small round tips",
 butterfly="a small butterfly: two pairs of large softly rounded wings in warm apricot-orange with thin dark-brown veins, a calm dark-brown border with a few small cream dots, a slim soft brown furry body, a small round head with a big friendly dark eye and two thin feelers with round ends")
POSE = dict(
 bunny="It sits calmly in exact side view, facing right, seen at its own height: back round, front legs straight and together on the ground, thighs folded, the long hind feet flat on the ground, ears upright, looking ahead to the right, face a little turned to us.",
 hedgehog="It stands quietly in exact side view, facing right, seen at its own height, on all four short feet, belly low over the ground, the nose pointing right and a little up, face a little turned to us.",
 squirrel="It sits upright on its hind feet in exact side view, facing right, seen at its own height, both small front paws held together on its chest, empty, the tail standing high behind its back, looking ahead to the right, face a little turned to us.",
 snail="It crawls in exact side view, facing right, seen at its own height, the long flat foot of its body lying straight on the ground, the head raised at the right, the shell on its back.",
 frog="It sits in exact side view, facing right, seen at its own height: the body slants up, front legs straight under the chest, the big hind leg folded, its long foot flat on the ground, looking ahead to the right, face a little turned to us.",
 butterfly="It flies in side view, facing right: the slim body is almost level with the head at the right, all wings are raised up over its back, spread open so that the big near wing is fully seen and the far wing shows behind it.")
SIZE = dict(bunny=(640, 704), hedgehog=(704, 576), squirrel=(704, 704), snail=(704, 576), frog=(640, 576), butterfly=(640, 640))
OLD = dict(bunny="1f430", hedgehog="1f994", squirrel="1f43f", snail="1f40c", frog="1f438", butterfly="1f98b")
def wall(im, size, box):
    c = Image.new("RGB", size, (200, 168, 240)); im = ImageOps.contain(im, box); c.paste(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2), im); return c
if __name__ == "__main__":
    W, F, O = (os.path.abspath(p) for p in sys.argv[1:4]); os.makedirs(f"{W}/in", exist_ok=True); J = []
    s = Image.new("RGB", (512, 512), (200, 168, 240))
    for n, y in (("mushroom-1", 6), ("turtle-awake", 262)): im = ImageOps.contain(Image.open(f"{F}/{n}.webp").convert("RGBA"), (430, 240)); s.paste(im, ((512 - im.width) // 2, y), im)
    s.save(f"{W}/in/style.png")
    for k in LOOK:
        im = Image.open(f"{O}/{OLD[k]}.webp").convert("RGBA"); im = im if k == "snail" else ImageOps.mirror(im); wall(im, (512, 512), (440, 440)).save(f"{W}/in/old-{k}.png")
        for seed in (1, 2): J.append(dict(id=f"{k}-base-{seed}", w=SIZE[k][0], h=SIZE[k][1], seed=seed, ref=[f"{W}/in/style.png", f"{W}/in/old-{k}.png"],
            prompt=DRAW + "Image 1 shows only the drawing technique, the ink line and the soft colours to use; do not draw its mushroom or its turtle. Image 2 shows the kind of animal and its colouring; draw it much younger, rounder and softer. One animal: " + LOOK[k] + ". " + POSE[k] + SOFT + WALL))
    json.dump(sorted(J, key=lambda j: j["seed"]), open(f"{W}/beasts-base.json", "w"), indent=1)
