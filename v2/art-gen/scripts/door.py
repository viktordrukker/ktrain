"""The door of the finished house, closed and open. Only the piece round the door is painted again, so the house never moves.
python door.py jobs <work dir> : in/d-*.png, door.json     python door.py join <work dir> <forest dir> : forest/home/home-1.webp, home-1-open.webp, points"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
BOX = (494, 444, 774, 804); Z = 2; S = 4   # piece of the picture, scale for painting, oversampling of the sketch
DOOR = (566, 492, 702, 770)   # the opening: left, top, right, threshold
def arch(d, k, c, ink=0):
    x0, y0, x1, y1 = [v * Z * S for v in (DOOR[0] - BOX[0] - k, DOOR[1] - BOX[1] - k, DOOR[2] - BOX[0] + k, DOOR[3] - BOX[1])]; r = (x1 - x0) / 2; t = np.linspace(np.pi, 2 * np.pi, 60); P = [(x0 + r + r * np.cos(a), y0 + r + r * np.sin(a)) for a in t] + [(x1, y1), (x0, y1)]; d.polygon(P, fill=c)
    if ink: d.line(P + P[:2], fill=(74, 54, 46), width=ink * S, joint="curve")
def sketch(im, o):
    c = im.crop(BOX).resize(((BOX[2] - BOX[0]) * Z * S, (BOX[3] - BOX[1]) * Z * S), 3); d = ImageDraw.Draw(c); arch(d, 12, (112, 82, 62), 4); q = lambda *p: [((x - BOX[0]) * Z * S, (y - BOX[1]) * Z * S) for x, y in p]
    if not o: arch(d, 0, (146, 112, 84), 3); [d.line(q((x, 500 + abs(x - 634) * .5), (x, 770)), fill=(92, 66, 50), width=3 * S) for x in (589, 612, 634, 656, 679)]; x, y = q((688, 636))[0]; d.ellipse((x - 13 * S, y - 13 * S, x + 13 * S, y + 13 * S), fill=(206, 164, 84), outline=(74, 54, 46), width=3 * S)
    else:
        arch(d, 0, (250, 214, 138), 3); d.polygon(q((566, 742), (702, 742), (702, 770), (566, 770)), fill=(190, 140, 92)); d.polygon(q((566, 556), (572, 528), (590, 508), (594, 742), (566, 770)), fill=(128, 94, 70), outline=(74, 54, 46)); d.ellipse([v for p in q((632, 560), (668, 596)) for v in p], fill=(255, 238, 186))
    return c.resize((c.width // S, c.height // S), 3)
T = ("This is an unfinished piece of a drawing of a small cosy old house: cream plaster wall, flowers, a flat grey stone step and a round-topped front door. The flat coloured door is still a rough sketch: paint it as a finished part of the same drawing, exactly at the same place with the same outline, in the same manner as the rest: thin delicate dark-brown ink lines, soft transparent watercolour. {} "
 "Its bottom edge is straight and stands flat on the stone step. Everything else stays exactly as it is. No people, no text.")
TEXT = dict(shut="It is a closed wooden door of brown boards in a wooden frame with a round top and a small brass knob.", open="The door stands open to the inside, its edge is seen at the left; through the round-topped doorway one sees only a warm golden cosy room, blurred and simple, softly lit by a round lamp, and a piece of a honey-brown wooden floor.")
def put(base, piece):
    """lays the painted piece into the picture: matched in tone, only inside the frame, with a soft seam"""
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]; o = np.array(base.crop(BOX)).astype(np.float32); n = np.array(piece.convert("RGB").resize((w, h), 3)).astype(np.float32); g = lambda i: cv2.cvtColor(i.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    im = Image.new("L", (w * Z * S, h * Z * S)); arch(ImageDraw.Draw(im), 22, 255); m = np.array(im.resize((w, h), 3)).astype(np.float32) / 255; ring = m < .02; n += np.median((o - n)[ring], 0); m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]; r = np.array(base); r[BOX[1]:BOX[3], BOX[0]:BOX[2]] = np.clip(o * (1 - m) + n * m, 0, 255); return r
if __name__ == "__main__":
    W = os.path.abspath(sys.argv[2]); base = Image.open(f"{W}/raw/f-home-1-5.png").convert("RGB")
    if sys.argv[1] == "jobs":
        J = []
        for n in TEXT: s = sketch(base, n == "open"); s.save(f"{W}/in/d-{n}.png"); J.append(dict(id=f"d-{n}", w=s.width, h=s.height, seed=5, ref=[f"{W}/in/d-{n}.png"], prompt=T.format(TEXT[n])))
        json.dump(J, open(f"{W}/door.json", "w"), indent=1)
