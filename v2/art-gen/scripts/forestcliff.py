"""The two ends of the ground: a piece of the finished strip with a rough bite taken out of it, for the painter to finish. python forestcliff.py <work dir> <strip painting>"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
W, SRC = sys.argv[1:3]; G = os.path.abspath(os.path.join(W, "forest-guides")); f = np.array(Image.open(SRC).convert("RGB")); N = 768
def bite(p):  # ground stays on the left, falls away on the right: rounded turf, hollow under it, bulge lower down
    ed = np.interp(np.arange(512), [0, 80, 96, 130, 200, 260, 330, 420, 512], [520, 540, 560, 600, 604, 575, 562, 578, 540]) + 5 * np.sin(np.arange(512) / 17.) + 3 * np.sin(np.arange(512) / 7.); x = np.arange(N)[None]; e = ed[:, None]
    a = np.clip((x - e) / 2, 0, 1)[..., None]; sh = np.clip(1 - (e - x) / 70., 0, 1)[..., None] * (np.arange(512)[:, None, None] > 250) * .45
    return ((p * (1 - sh) + np.array((62, 46, 40)) * sh) * (1 - a) + np.array((191, 176, 232)) * a).astype(np.uint8)
Image.fromarray(bite(f[:, :N])).save(f"{G}/cliff-right.png"); Image.fromarray(bite(f[:, -N:][:, ::-1])[:, ::-1]).save(f"{G}/cliff-left.png")
T = ("Edit this painting of a forest ground strip. On the {0} the ground ends: finish this end as a natural cliff edge in the same style, thin pencil lines and soft watercolour. Grass and moss curl softly over the corner and hang down a little, "
     "below them bare earth with a cool shadow, broken root ends sticking out into the air, thin root hairs, one or two small stones. Everything on the {1} half stays exactly as it is. {0} of the cliff and above the grass only the flat plain even lilac background. No text.")
json.dump([dict(id=f"cliff-{a}-{s}", prompt=T.format(a, b), w=N, h=512, seed=s, ref=[f"{G}/cliff-{a}.png"]) for s in (1, 2) for a, b in (("right", "left"), ("left", "right"))], open(f"{W}/forest-cliff.json", "w"), indent=1)
