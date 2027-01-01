"""The second story of the album without crystals: Aya among glowing bellflowers under paper lanterns. The same paper, washes, fireflies, Aya and pencil as in storyalbum.py (same seed, same places), only the lights are new.
python album2.py <game assets dir> <forest dir> [bell.png ...]    a painted bell on lilac is cut once into ../jobs/album; without it the finished cut-outs are used"""
import os, sys
import numpy as np, cv2
from PIL import Image
G, F = sys.argv[1:3]; RAW = sys.argv[3:]; H = os.path.dirname(os.path.abspath(__file__)); J = f"{H}/../jobs/album"; sys.argv = ["", G, F, "", "", ""]; sys.path.insert(0, H)
import storyalbum as S
from forestcut import matte
def one(a):
    """the flower alone, without loose crumbs of the wall"""
    n, l, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8)); a[cv2.dilate((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0] = 0; return a
def lit(im):
    """warm light inside of the bells, strongest at the open rim: only the pink changes"""
    a = np.array(im).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; pink = ((r > g + 14) & (b > g - 6) & (a[..., 3] > 30)).astype(np.uint8); pink = cv2.morphologyEx(pink, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(pink); w = np.zeros(r.shape, np.float32); yy = np.mgrid[:r.shape[0], :r.shape[1]][0]
    for i in range(1, n):
        if st[i, 4] > .1 * st[1:, 4].max(): w = np.maximum(w, (l == i) * np.clip((yy - st[i, 1]) / st[i, 3] * 1.35 - .1, 0, 1))
    w = cv2.GaussianBlur(w, (0, 0), 5)[..., None] * .8 * np.clip((a[..., :3].mean(2, keepdims=True) - 80) / 90, 0, 1); a[..., :3] = a[..., :3] * (1 - w) + w * (np.array((255, 222, 128)) * .72 + a[..., :3] * .33); return Image.fromarray(a.clip(0, 255).astype(np.uint8))
for f in RAW:
    n = os.path.basename(f)[:7]; p = Image.fromarray(one(matte(np.array(Image.open(f).convert("RGB"))))); p = lit(p.crop(p.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox())); p.thumbnail((560, 560), 3); q = np.array(p); q[q[..., 3] < 3] = 0; Image.fromarray(q).save(f"{J}/{n}-lit.webp", quality=88, method=6)
old = S.load; S.load = lambda n: Image.open(f"{J}/{n}.webp").convert("RGBA") if os.path.exists(f"{J}/{n}.webp") else old(n); S.R = np.random.RandomState(5)
p = S.Pic(420, 540).wash(S.NIGHT, 210, 270, 196, 240, .55).wash((250, 228, 170), 215, 372, 150, 135, .85).wash(S.LEAF, 210, 486, 196, 46, .8)
for x, y in ((120, 180), (300, 128), (338, 236), (212, 100), (76, 268)): p.wash((255, 236, 160), x, y, 15, 15, .95)
p.put("lamps-3-lit", 212, 250, 124).put("bells-2-lit", 90, 500, 184).put("bells-1-lit", 340, 504, 178).put("hop/sky/01", 212, 500, 238)
for im, n, q in zip(p.done(), ("pic-2", "pic-2-pencil"), (84, 70)):
    a = np.array(im); a[a[..., 3] < 3] = 0; im = Image.fromarray(a); f = f"{F}/album/{n}.webp"
    for q, aq in [(q - 4 * i, v) for i in range(8) for v in (90, 60, 40, 25)]:      # the grain of the wash makes the alpha heavy, so it gives way first
        im.save(f, quality=q, method=6, alpha_quality=aq, exact=True)
        if os.path.getsize(f) < 60000: break
    print(n, im.size, im.getbbox(), q, aq, os.path.getsize(f), "bytes")
