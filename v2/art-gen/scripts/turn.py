"""The turn round of the duck, chick, bunny, goose and dove: first the head, then the body, then the feet.
python turn.py jobs <work dir> <bunny sit.webp>     -> turn.json for gen.py: every animal from its own resting picture, in three new views"""
import json, os, sys
from PIL import Image
from birds import LOOK, WALL, LINE, CUT
LOOK = dict(LOOK, bunny="a young brown hare, soft light-brown fur, white breast and belly, white round tail, two long upright ears with dark tips and pink inside, big round shiny dark eye with a white glint, soft pink cheek, small pink nose")
WHO = {"duck": "duck", "chick": "chick", "bunny": "hare", "goose": "goose", "dove": "dove"}
BILL = {"duck": "the short yellow bill", "chick": "the tiny beak", "bunny": "the small pink nose", "goose": "the short orange bill", "dove": "the tiny beak"}
SAME = "Image 1 shows {}. Draw the same young animal again, in the same hand-painted style, with the same colours, the same size of the body and of the head, the same soft proportions, the same thin ink lines and the same watercolour: "
def view(b, v):
    w, k = WHO[b], BILL[b]; hop = b == "bunny"
    return {"a": f"the body stays exactly as it is, in side view facing right, at the same place, standing in the same pose. Only the head is turned towards the viewer: the face is seen from the front, both eyes are visible, {k} points to the viewer. The {w} has noticed something behind it. ",
            "b": f"now the {w} is seen exactly from the front, the body faces the viewer, the breast and the belly in the middle, symmetric, " + ("it is in a little hop, low in the air, both front paws lifted to the breast, the hind feet hanging just above the ground, both ears up. " if hop else "it is turning round on the spot: one foot stands on the ground, the other foot is lifted a little to step. ") + "The head is turned a little to the left side of the picture. Both eyes are visible. ",
            "c": f"now the {w} is seen in three-quarter view from the front, turned to the LEFT side of the picture: the breast points to the lower left, the tail is behind at the right, the head looks to the left, {k} points to the left. " + ("It is landing after a little hop: the front paws touch the ground, the hind legs bent. " if hop else "It is stepping round: one foot in front, the other foot just lifted. ")}[v]
def jobs(W, bunny):
    G = os.path.join(W, "turn-in"); os.makedirs(G, exist_ok=True); J = []
    for b in WHO:
        o = Image.new("RGB", (768, 768), WALL)
        if b == "bunny": p = Image.open(bunny).convert("RGBA"); o.paste(p, (53, 170), p)
        else: o = Image.open(f"{W}/raw/{b}-sit-41.png").convert("RGB")
        o.save(f"{G}/{b}.png")
        for v in "abc": J.append(dict(id=f"turn-{b}-{v}-1", w=768, h=768, seed=1, ref=[f"{G}/{b}.png"], prompt=LINE + SAME.format(LOOK[b]) + view(b, v) + "Gentle calm friendly face, kind and a little shy, mouth closed. No claws." + CUT.replace("whole bird", f"whole {WHO[b]}")))
    json.dump(J, open(f"{W}/turn.json", "w"), indent=1)
if __name__ == "__main__": {"jobs": jobs}[sys.argv[1]](*sys.argv[2:])
