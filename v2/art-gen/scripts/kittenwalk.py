"""The kitten walks: python kittenwalk.py <raw dir> <jobs dir>     the painted body of kitten-walk-1-1 stays, the four legs are a mannequin, every step told in words"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
RAW, J = sys.argv[1:3]; Z = 2; INK = (92, 62, 50); WHITE = (250, 243, 233); GREY = (226, 216, 212)
GROUND = 652; HIND, FRONT = np.array((312., 482.)), np.array((566., 486.))
def limb(d, p, q, a, b, c):
    n = np.array((-(q - p)[1], (q - p)[0])); n = n / (np.hypot(*n) + 1e-6)
    for g, col in ((3, INK), (0, c)):
        d.polygon([tuple(v * Z) for v in (p + n * (a + g), q + n * (b + g), q - n * (b + g), p - n * (a + g))], fill=col)
        for o, r in ((p, a + g), (q, b + g)): d.ellipse([(o[0] - r) * Z, (o[1] - r) * Z, (o[0] + r) * Z, (o[1] + r) * Z], fill=col)
def foot(t):
    """how far the paw is before the hip, its height; on the ground for three quarters of the time"""
    t %= 1
    if t < .7: return 62 - 124 * t / .7, 0
    k = (t - .7) / .3; return -62 + 124 * k * k * (3 - 2 * k), 46 * np.sin(np.pi * k)
def paw(d, p, c): limb(d, p + (-4, -20), p + (18, -18), 21, 19, c)
def leg(d, hip, t, c, hind):
    x, y = foot(t); p = hip + (x - 6, 0); p[1] = GROUND - y; up = y > 4
    if hind: knee = hip + (26 + x * .25, 62 - y * .4); hock = p + (-26 - (10 if up else 0), -58 + (8 if up else 0)); limb(d, hip + (0, 10), knee, 52, 38, c); limb(d, knee, hock, 35, 27, c); limb(d, hock, p + (-2, -20), 26, 24, c)
    else: elbow = hip + (x * .25 - 6, 66 - y * .3); wrist = p + (-8 if not up else -14, -44 + (0 if not up else 6)); limb(d, hip + (0, 10), elbow, 42, 34, c); limb(d, elbow, wrist, 33, 27, c); limb(d, wrist, p + (-2, -20), 26, 24, c)
    paw(d, p, c)
WORDS = ["The hind paw nearest to us has just stepped far forward under the belly; the front leg on the far side is lifted off the ground with a bent wrist; three paws stand.", "The hind leg on the far side is lifted off the ground; the front paw on the far side has just stepped far forward; three paws stand.", "The front leg nearest to us is lifted off the ground with a bent wrist; the hind leg nearest to us is stretched back; three paws stand.", "The hind leg nearest to us is lifted off the ground and comes forward; the front paw nearest to us has just stepped far forward; three paws stand."]
if __name__ == "__main__":
    f = np.array(Image.open(f"{RAW}/kitten-walk-1-1.png").convert("RGB")); body = Image.new("L", (f.shape[1], f.shape[0])); ImageDraw.Draw(body).polygon([(0, 0), (960, 0), (960, 470), (650, 470), (612, 505), (560, 522), (470, 538), (400, 536), (350, 522), (262, 470), (0, 470)], fill=255); wall = np.median(f[:30].reshape(-1, 3), 0); own = (np.abs(cv2.medianBlur(f, 3).astype(np.int16) - wall).max(2) > 26).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(own); own = (l == 1 + np.argmax(st[1:, 4])) & (np.array(body) > 0); m = cv2.GaussianBlur(own.astype(np.float32), (0, 0), .8)[..., None]; out = []
    for i in range(4):
        t = i / 4; im = Image.new("RGB", (f.shape[1] * Z, f.shape[0] * Z), tuple(int(v) for v in wall)); d = ImageDraw.Draw(im)
        for h, off, c, hind in ((FRONT + (24, -4), .25, GREY, 0), (HIND + (30, -4), .5, GREY, 1), (HIND, 0, WHITE, 1), (FRONT, .75, WHITE, 0)): leg(d, h, t + {.25: .75, .5: .5, 0: 0, .75: .25}[off], c, hind)
        a = np.array(im.resize((f.shape[1], f.shape[0]), Image.LANCZOS)); Image.fromarray((a * (1 - m) + f * m).round().astype(np.uint8)).save(f"{J}/ref/kitten-w-{i + 1}.png")
        out += [dict(id=f"kittenw-{i + 1}-{s}", w=960, h=768, steps=4, seed=s, ref=[f"ref/kitten-w-{i + 1}.png"], prompt="This picture shows a small ginger and white kitten walking calmly to the right, seen from the side. Its head, back, tail and the two orange patches are already finished: keep them exactly as they are, the same place, the same size. Only its four legs are a rough mannequin of simple shapes: paint them as real short soft kitten legs in the same drawing style, exactly where they are in the sketch. " + WORDS[i] + " All four legs are plain creamy white without any orange marks, the two on the far side a little greyer. Exactly four legs and four paws. Fine soft pencil lines, hand-painted gouache colours. Flat even lilac background, no shadow, no ground. No text.") for s in (1, 2)]
    json.dump(out, open(f"{J}/kitten-walk.json", "w"), indent=1)
