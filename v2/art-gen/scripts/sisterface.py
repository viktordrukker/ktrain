"""The big sister in the corner of the screen: talking, waiting, glad, drawing in her album, waving. She does not knit: she draws the adventures. The head comes from mama/1-calm.webp and never changes, only the named part is painted again.
python sisterface.py jobs <work dir> <1-calm.webp>  : in/s-*.png, faces.json      python sisterface.py join <work dir> <1-calm.webp> <out dir>"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
FACE = (230, 40, 646, 456); GREY = (232, 232, 232)
LIKE = "Edit this drawing. Keep the same young woman with exactly the same face, same black hair, same clothes, same size and place in the picture, same pencil lines and gouache colours, plain light-grey background. {} The head does not move."
MOUTH = "Change only the mouth: {}. Eyes, eyebrows, nose and cheeks stay exactly as they are."
# the voice is quiet and warm, so is the mouth: small movements, no wide grin, no teeth in any frame
SOFT = "Natural soft lips drawn with a light delicate line, the corners only slightly lifted, small and tender, no wide grin, no teeth, no big cartoon mouth."
EDIT = {"smile": "Change only the expression: a tender kind smile with closed lips, a little warmer than now, the corners of the mouth softly lifted, the lower eyelids gently raised so that the eyes smile too. " + SOFT, "talk-1": MOUTH.format("she is quietly talking, the lips are a little open, a small narrow soft rose gap between them. " + SOFT), "talk-2": MOUTH.format("she is talking and says a clear friendly 'ah', the mouth is open only a little in a small soft oval, muted rose inside. " + SOFT),
 "talk-3": MOUTH.format("she is talking and says 'oh', the lips are gently rounded into a very small soft o, muted rose inside. " + SOFT),
 "worry": "Change only the expression: tender patient waiting, the inner ends of the eyebrows lifted a little, soft attentive eyes, a tiny closed smile. Not sad, not afraid.",
 "down": "Change only the eyes: she looks down at something in her hands in front of her, the upper eyelids are lowered, the brown irises low, half hidden. The small calm closed smile stays."}
CHEER = "Change only the arms and the expression: she is glad and has put both palms together in front of her chest, fingers pointing up, empty hands, no knitting, no needles, no scarf; a tender glad smile with closed lips, eyes smiling softly. No wide grin, no teeth. Natural hands with five fingers."
WAVE = "Change only the arm on the left side of the picture: she has raised this hand beside her shoulder, open palm towards us, five fingers a little spread, waving hello. Her other hand holds the closed album against her front. The face stays exactly the same."
DRAW = "Change only what she holds: no knitting, no needles, no red scarf any more. She holds an open sketchbook with a moss-green linen cover, resting on her forearm in front of her, and in the other hand a short wooden pencil, its tip on the page, as if she is just drawing. The pages are seen only at a slant, plain cream paper without any writing. Natural hands with five fingers. The cardigan and the blouse stay as they are."
HINT = "Change only the arm on the left side of the picture: with this hand she points kindly to the left, the arm half stretched out to the left, open palm up, five fingers, like showing something to a child. Her other hand holds the album against her front. The face stays exactly the same."
def flat(f): p = Image.open(f).convert("RGBA"); im = Image.new("RGB", p.size, GREY); im.paste(p, (0, 0), p); return im
if __name__ == "__main__":
    c, W, src = sys.argv[1:4]; W = os.path.abspath(W)
    if c == "jobs":
        im = flat(src); im.save(f"{W}/in/s-bust.png"); im.crop(FACE).resize((640, 640), 3).save(f"{W}/in/s-face.png"); J = [dict(id=f"s-{n}", w=640, h=640, seed=71, ref=[f"{W}/in/s-face.png"], prompt=LIKE.format(t)) for n, t in EDIT.items()]
        J += [dict(id=f"s-{n}", w=832, h=1024, seed=71, ref=[f"{W}/in/s-bust.png"], prompt=LIKE.format(t)) for n, t in (("cheer", CHEER),)] + [dict(id=f"s-draw-{s}", w=832, h=1024, seed=s, ref=[f"{W}/in/s-bust.png"], prompt=LIKE.format(DRAW)) for s in (71, 72)]; json.dump(J, open(f"{W}/faces.json", "w"), indent=1)
        b = f"{W}/raw/s-draw.png"   # the chosen drawing pose: waving and showing are painted from it
        if os.path.exists(b): json.dump([dict(id=f"s-{n}", w=832, h=1024, seed=71, ref=[b], prompt=LIKE.format(t)) for n, t in (("wave", WAVE), ("hint", HINT))], open(f"{W}/faces2.json", "w"), indent=1)
