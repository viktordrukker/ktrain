"""Take finished pictures from the art branch into the game.
Usage (from v2/): git archive origin/v2-art v2/art-gen | tar -x -C <dir>;  python tools/art-import.py <dir>/v2/art-gen
A hero is taken only with all four moods, a place only in both formats. Then run content_src.py again: it notes who is here."""
import json, os, sys
from PIL import Image
src = sys.argv[1]; pub = "public/assets"
MOODS = ("calm", "happy", "think", "cheer")
# picture id in the game -> name in the primer folder
PRIMER = {"1f9d1-200d-1f680": "astronaut", "1f941": "drum", "1f30b": "volcano", "1f3b8": "guitar", "1f409": "dragon", "1f99d": "raccoon", "1f384": "fir", "1f992": "giraffe", "1f3f0": "castle",
 "1f6a2": "ship", "1f319": "moon", "26a1": "lightning", "1f3b6": "notes", "1f985": "eagle", "1f682": "train", "1f680": "rocket", "2708": "plane", "1f52d": "telescope", "1f40c": "snail", "1f3ee": "streetlamp",
 "1f35e": "bread", "1f337": "flower", "23f0": "clock", "1f388": "hotair-balloon", "1f6e1": "shield", "1f434": "horse", "2693": "anchor", "1f98a": "fox", "1fabc": "jellyfish", "1fa81": "kite", "1f989": "owl",
 "1f3b9": "piano", "1f478": "queen", "2602": "umbrella", "1f433": "whale", "1f4e6": "box", "1f993": "zebra", "1f30a": "sea", "1f40d": "snake", "1f3e0": "house", "1f413": "rooster", "2b50": "star", "1fabf": "goose", "1f981": "lion", "26f5": "boat"}
# the face for the round badge: centre x, top, side; in shares of the picture's height
FACE = {"sky": (0.2, 0.0, 0.27), "snow": (0.245, 0.0, 0.27), "sound": (0.42, 0.0, 0.74), "spark": (0.52, 0.0, 1.0), "cubs": (0.63, 0.0, 0.92), "swift": (0.355, 0.0, 0.27), "steppe": (0.6, 0.0, 0.8)}
def face(w):
    im = Image.open(f"{src}/heroes/{w}-calm.webp").convert("RGBA"); H = im.height; x, y, s = (v * H for v in FACE[w])
    bg = Image.new("RGBA", (int(s), int(s)), "#fcfaf2"); bg.alpha_composite(im.crop((int(x - s / 2), int(y), int(x + s / 2), int(y + s))).resize((int(s), int(s)))); bg.convert("RGB").resize((256, 256), Image.LANCZOS).save(f"{pub}/heroes/{w}-face.webp", "WEBP", quality=86)
def put(a, b, size, q=84):
    os.makedirs(os.path.dirname(b), exist_ok=True); im = Image.open(a); im.thumbnail(size, Image.LANCZOS); im.save(b, "WEBP", quality=q, method=6)
for w in ("sky", "snow", "sound", "spark", "cubs", "swift", "steppe"):
    h = [f"{src}/heroes/{w}-{m}.webp" for m in MOODS]
    if all(map(os.path.exists, h)): [put(f, f"{pub}/heroes/{os.path.basename(f)}", (900, 900)) for f in h]; face(w); print("hero", w)
    b = [f"{src}/worlds/{w}-{x}.webp" for x in ("land", "port")]
    if all(map(os.path.exists, b)): [put(f, f"{pub}/worlds/{os.path.basename(f)}", (1920, 1920), 80) for f in b]; print("place", w)
n = 0
for cp, name in PRIMER.items():
    f = f"{src}/primer/{name}.webp"
    if os.path.exists(f): put(f, f"{pub}/primer/{cp}.webp", (512, 512)); n += 1
print("primer pictures:", n)
