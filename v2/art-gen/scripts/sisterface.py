"""The big sister in the corner of the screen: talking, waiting, glad, knitting, waving. Everything starts from mama/1-calm.webp, only the named part is painted again.
python sisterface.py jobs <work dir> <1-calm.webp>  : in/s-*.png, faces.json      python sisterface.py join <work dir> <1-calm.webp> <out dir>"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
FACE = (230, 40, 646, 456); GREY = (232, 232, 232)
LIKE = "Edit this drawing. Keep the same young woman with exactly the same face, same black hair, same clothes, same size and place in the picture, same pencil lines and gouache colours, plain light-grey background. {} The head does not move."
MOUTH = "Change only the mouth: {}. Eyes, eyebrows, nose and cheeks stay exactly as they are."
EDIT = {"talk-1": MOUTH.format("she is quietly talking, the lips are a little open, a small narrow dark-rose gap between them, no teeth"), "talk-2": MOUTH.format("she is talking and says a clear friendly 'ah', the mouth is open in a soft medium-sized oval, dark rose inside, a hint of the tongue, no teeth"),
 "talk-3": MOUTH.format("she is talking and says 'oh', the lips are rounded into a small round open o, dark rose inside, no teeth"),
 "worry": "Change only the expression: tender patient waiting, the inner ends of the eyebrows lifted a little, soft attentive eyes, a tiny closed smile. Not sad, not afraid.",
 "down": "Change only the eyes: she looks down at something in her hands in front of her, the upper eyelids are lowered, the brown irises low, half hidden. The small calm closed smile stays."}
CHEER = "Change only the arms and the expression: she is glad and has put both palms together in front of her chest, fingers pointing up, no knitting and no needles any more; a happy warm closed-mouth smile, raised cheeks. Natural hands with five fingers."
WAVE = "Change only the arm on the left side of the picture: she has raised this hand beside her shoulder, open palm towards us, five fingers a little spread, waving hello. Her other hand holds the rust-red knitting with the needles against her front. The face stays exactly the same."
def flat(f): p = Image.open(f).convert("RGBA"); im = Image.new("RGB", p.size, GREY); im.paste(p, (0, 0), p); return im
if __name__ == "__main__":
    c, W, src = sys.argv[1:4]; W = os.path.abspath(W)
    if c == "jobs":
        im = flat(src); im.save(f"{W}/in/s-bust.png"); im.crop(FACE).resize((640, 640), 3).save(f"{W}/in/s-face.png"); J = [dict(id=f"s-{n}", w=640, h=640, seed=71, ref=[f"{W}/in/s-face.png"], prompt=LIKE.format(t)) for n, t in EDIT.items()]
        J += [dict(id=f"s-{n}", w=832, h=1024, seed=71, ref=[f"{W}/in/s-bust.png"], prompt=LIKE.format(t)) for n, t in (("cheer", CHEER), ("wave", WAVE))]; json.dump(J, open(f"{W}/faces.json", "w"), indent=1)
