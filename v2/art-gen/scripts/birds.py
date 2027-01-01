"""The four birds of the forest (folders forest/duck, chick, goose, dove): first one resting pose of each, then every pose from it.
python birds.py sit <work dir>     -> birds-sit.json for gen.py"""
import json, os, sys
from PIL import Image
from birdpose import draw
from birdframes import FIRST, FR, PAINT
from birdpuppet import puppet
HERE = os.path.dirname(os.path.abspath(__file__)); FOREST = os.path.join(HERE, "..", "forest")
WALL = (200, 168, 240); HEXW = "#C8A8F0"
LINE = ("Hand-painted picture-book style: thin dark-brown ink lines, warm soft watercolour with many close tones, gentle daylight from the upper left, muted natural forest colours. ")
CUT = (f" It stands alone on one completely flat, even, plain lilac background of colour {HEXW}, no floor, no ground, no shadow on the background, no gradient, no border, nothing else in the picture. The whole bird is inside the picture with free space on every side. No text.")
# how each bird looks: the same words in every picture
LOOK = {
 "duck": "a young mallard duckling-drake, small and plump, with big round head, soft emerald-green head, thin white neck ring, soft chestnut-brown breast, cream-white belly with light beige sides, warm grey-brown folded wing with one small blue patch, short upturned tail, short rounded golden-yellow bill, short orange webbed feet, big round shiny dark eye with a white glint",
 "chick": "a tiny fluffy newborn chick, round like a ball, pale warm butter-yellow down, very big round head without a visible neck, tiny fluffy wing, a small bump of a tail, tiny short orange-beige beak, short thin orange-beige legs with small toes, big round shiny dark eye with a white glint, soft pink cheek",
 "goose": "a young domestic goose, plump and soft, warm light-grey feathers with white belly, big round head on a rather short thick soft neck, rounded orange bill, folded grey wing with soft pale feather edges, short tail, short orange webbed feet, big round shiny dark eye with a white glint",
 "dove": "a young white dove, small and plump, creamy-white feathers with soft warm-grey shading, round head, small short rose-grey beak, folded wing with a few long feathers, short rounded tail, small rose-red feet, big round shiny dark eye with a white glint",
}
GENTLE = " Gentle calm friendly face, closed bill, kind and a little shy. Natural bird with young soft proportions, no clothes, no claws, not a cartoon icon."

Q = 768
POSE = ("Image 1 is a rough coloured mannequin sketch of a young bird. Paint it as a finished drawing: exactly the pose of the sketch, the head, bill, body, tail, every wing and every foot at the same place, with the same angle and the same size as in the sketch, the same big round head and the same big eye. ")

def on_wall(im, w, h, k=.8):
    im = im.convert("RGBA"); s = min(w * k / im.width, h * k / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    o = Image.new("RGB", (w, h), WALL); o.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im); return o
def sit(W):
    G = os.path.join(W, "birds-in"); os.makedirs(G, exist_ok=True); st = Image.new("RGB", (1024, 512), WALL); J = []
    for i, n in enumerate(("mushroom-1", "turtle-awake")): st.paste(on_wall(Image.open(f"{FOREST}/{n}.webp"), 512, 512, .92), (i * 512, 0))
    st.save(f"{G}/style.png")
    for b in LOOK: draw(b).resize((Q, Q), Image.LANCZOS).save(f"{G}/{b}-sit.png")
    for s in (11, 12):
        for b in LOOK: J.append(dict(id=f"{b}-sit-{s}", w=Q, h=Q, seed=s, ref=[f"{G}/{b}-sit.png", f"{G}/style.png"], prompt=LINE + POSE + f"The bird is {LOOK[b]}. Real soft feathers and fluff instead of the flat shapes of the sketch. The ink line, the watercolour and the quiet colours are exactly those of the mushroom and the tortoise in image 2. "
            "It rests, standing calmly on both feet, both wings folded close to the body, exact side view facing right." + GENTLE + CUT))
    json.dump(J, open(f"{W}/birds-sit.json", "w"), indent=1)
FIX = {"duck": "", "chick": "Its down is a warm sunny butter yellow, clearly yellow, not beige; the pink cheek is small and pale. ", "goose": "Its look is cheerful and friendly, no brow line above the eye, the corner of the bill turned up in a small smile, the cheek warm. ", "dove": "Its beak is shorter and smaller, soft rose-grey; the look is cheerful and friendly, no brow line above the eye. "}
def fix(W):
    """the chosen resting poses once more: no claws, no shadow on the wall"""
    json.dump([dict(id=f"{b}-sit-31", w=Q, h=Q, seed=31, ref=[f"{W}/raw/{b}-sit-11.png"], prompt="Keep this picture of a young bird exactly as it is: the same pose, size, place, feathers, ink lines and watercolour. Change only this: the toes are soft and rounded, without any claws or nails; the shadow under the feet is gone, the lilac background is one flat even colour everywhere, also around the feet. " + FIX[b]) for b in LOOK], open(f"{W}/birds-fix.json", "w"), indent=1)
PICK = {"duck": 41, "chick": 41, "goose": 41, "dove": 41}   # the seed of the chosen resting pose
def frames(W, seed=23):
    """image 1 the puppet of the pose, image 2 the resting bird; first the frames the game cannot do without"""
    G = os.path.join(W, "birds-in"); J = []
    for must in (True, False):
        for b in ("chick", "duck", "goose", "dove"):
            for k, (pose, words) in FR[b].items():
                if not PAINT(b, k) or (k in FIRST[b].split()) != must: continue
                puppet(W, b, **pose)[0].save(f"{G}/{b}-{k}.png"); eye = "the eye closed" if pose.get("eye", "open") != "open" else "the same big round dark eye with one white glint"; bill = "the bill open only a little, no teeth" if pose.get("open_") else "the bill closed"
                J.append(dict(id=f"{b}-{k}-{seed}", w=Q, h=Q, seed=int(seed), ref=[f"{G}/{b}-{k}.png", f"{G}/{b}-ref.png"], prompt=LINE + "Image 1 is an unfinished painting of a young bird: the head, the body, the legs and the feet are already painted and stay exactly as they are, at the same place and the same size, every foot where it is. "
                    "Only the open wings are still flat rough shapes, and some places on the neck and breast are empty flat colour. Finish the picture: paint the wings, neck and breast with real soft feathers, fine ink lines and watercolour like in image 2, at exactly the same place, with the same angle and the same length as the rough shapes. Smooth soft joins between head, neck and body. "
                    f"Image 2 shows the same bird finished, resting: {LOOK[b]}. Here the bird is {words}; {eye}, {bill}. Exactly two wings and two feet, soft rounded toes without claws. Side view facing right. Gentle calm friendly face. The background stays the same bright flat lilac, without any shadow." + CUT))
    json.dump(J, open(f"{W}/birds-frames.json", "w"), indent=1); print(len(J))
if __name__ == "__main__": {"sit": sit, "fix": fix, "frames": frames}[sys.argv[1]](*sys.argv[2:])
