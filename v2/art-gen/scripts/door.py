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
def opened(shut, room):
    """the same door turned to the inside on its left hinge, behind it the warm room"""
    s, r = np.array(shut.convert("RGB")).astype(np.float32), np.array(room.convert("RGB")).astype(np.float32); h, w = s.shape[:2]
    x0, y0, x1, y1 = [(v - o) * Z for v, o in zip(DOOR, BOX[:2] * 2)]; im = Image.new("L", (w * S, h * S)); arch(ImageDraw.Draw(im), -1, 255); a = np.array(im.resize((w, h), 3)).astype(np.float32) / 255
    e = x0 + 84; r[:, :e] = r[:, e:2 * e][:, ::-1]   # the room goes on behind the leaf
    M = cv2.getPerspectiveTransform(np.float32([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), np.float32([(x0, y0 - 2), (e, y0 + 34), (e, y1 - 30), (x0, y1)])); leaf = cv2.warpPerspective(s, M, (w, h), flags=cv2.INTER_AREA); k = cv2.warpPerspective(a, M, (w, h))[..., None]
    xx = np.arange(w)[None, :, None]; leaf = leaf * (.62 + .30 * np.clip((xx - x0) / (e - x0), 0, 1)) * np.array((1.06, 1., .88)); edge = np.clip(1 - np.abs(xx - e + 3) / 3.5, 0, 1) * .55; leaf = leaf * (1 - edge) + np.array((255, 226, 160)) * edge; o = r * (1 - k) + leaf.clip(0, 255) * k
    yy = np.arange(h)[:, None, None]; o *= 1 - .22 * np.exp(-np.clip(x1 - xx, 0, None) / 12.) ; a = a[..., None]; return Image.fromarray((s * (1 - a) + o * a).clip(0, 255).astype(np.uint8))
def lit(f):
    """warm light in the three windows, a soft warm patch on the step and the path"""
    f = f.astype(np.float32); h, w = f.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; zone = ((xx > 408) & (xx < 496) | (xx > 782) & (xx < 870)) & (yy > 504) & (yy < 612) | ((xx - 635) ** 2 + (yy - 255) ** 2 < 48 ** 2)
    m = (zone & (f[..., 2] > f[..., 0] - 2)).astype(np.float32); m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3))), (0, 0), .9)[..., None]; l = f.mean(2, keepdims=True) / 255; gold = np.array((255, 206, 112)) * np.clip(.52 + .62 * l, 0, 1.0) + np.clip(l - .62, 0, 1) * np.array((0, 60, 130)); f = f * (1 - m) + gold.clip(0, 255) * m
    g = np.exp(-((xx - 636) / 95.) ** 2 - (np.clip(yy - 772, 0, None) / 90.) ** 2) * (yy >= 772); return (255 - (255 - f) * (1 - .34 * g[..., None] * np.array((1., .78, .3)))).clip(0, 255).astype(np.uint8)
if __name__ == "__main__" and sys.argv[1] == "join":
    from forestcut import matte, resize
    F = sys.argv[3]; D = lambda n: Image.open(f"{W}/raw/d-{n}.png"); shut = put(base, D("shut")); op = lit(put(base, opened(D("shut"), D("open")))); os.makedirs(f"{F}/home", exist_ok=True); cut = matte(shut); v = shut.astype(int); v = ((v[..., 2] > v[..., 1] + 16) & (v[..., 2] > v[..., 0] - 4)).astype(np.uint8); v[:800] = 0; cut[cv2.dilate(v, np.ones((3, 3), np.uint8)) > 0, 3] = 0   # the last of the wall under the grass
    n, l, st, _ = cv2.connectedComponentsWithStats((cut[..., 3] > 40).astype(np.uint8)); cut[cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0, 3] = 0; al = cut[..., 3]; J = f"{F}/beasts.json"; P = json.load(open(J)); P.setdefault("home", {}); ys, xs = np.where(al > 20); x0, y0, x1, y1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7
    for n, f in (("home-1", shut), ("home-1-open", op)):
        q = np.dstack([np.where(al[..., None] > 250, f, cut[..., :3]), al])[y0:y1, x0:x1].astype(np.uint8)
        for Q in (90, 84, 78, 70): Image.fromarray(q).save(f"{F}/home/{n}.webp", quality=Q, method=6, alpha_quality=95); \
            size = os.path.getsize(f"{F}/home/{n}.webp")
        P["home"][n] = dict(size=[int(x1 - x0), int(y1 - y0)], door=[int(DOOR[0] - x0), int(DOOR[1] - y0), int(DOOR[2] - x0), int(DOOR[3] - y0)], step=[int(636 - x0), int(786 - y0)], base=int(868 - y0)); print(n, P["home"][n], size // 1024, "KB")
    json.dump(P, open(J, "w"), indent=1)
