"""Aya from behind: python ayaback.py <painted back view> <jobs dir>
Head, scarf, back of the jacket and bag are the painted ones and stand still in every frame; only arms and legs are mannequin. Writes jobs/ref/aya-b-*.png and jobs/aya-moves.json."""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from runpose import limb, rot, SKIN, Z, INK, GREEN, GREEN2, OCHRE, OCHRE2, BOOT, BOOT2
W, H, UP = 832, 1216, 130; WALL = (212, 215, 220)
SHO = {-1: np.array((340., 334 + UP)), 1: np.array((490., 334 + UP))}; HIP = {-1: np.array((372., 592 + UP)), 1: np.array((464., 592 + UP))}
def still(path):
    """(torso with bag, head with scarf) cut out of the painting, body mirrored so that the bag hangs on her right hip as in all other pictures"""
    a = Image.open(path).convert("RGB"); f = np.array(a); m = np.zeros(f.shape[:2], np.uint8)
    def part(f, poly, soft=.8):
        m = Image.new("L", (W * 2, 2048)); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in poly], fill=255); m = np.array(m.resize((W, 1024), Image.LANCZOS)).astype(np.float32); s = cv2.GaussianBlur(f, (0, 0), 1).astype(np.int16); bg = (np.abs(s - np.median(s[:30].reshape(-1, 3), 0)).max(2) < 15).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(bg, connectivity=4); w = np.isin(l, [i for i in range(1, n) if st[i, 4] > 3000]); m *= 1 - cv2.GaussianBlur(w.astype(np.float32), (0, 0), .7)
        o = Image.new("RGBA", (W, H)); o.paste(Image.fromarray(np.dstack([f, m.astype(np.uint8)])), (0, UP)); return o
    return part(f[:, ::-1], BODY), part(f, HEAD)
HEAD = [(300, 40), (530, 40), (530, 250), (512, 262), (512, 300), (488, 309), (430, 311), (380, 306), (330, 302), (322, 250), (300, 246)]
BODY = [(341, 290), (490, 290), (488, 340), (488, 420), (490, 462), (502, 470), (520, 474), (531, 484), (533, 530), (534, 592), (524, 602), (462, 604), (446, 596), (442, 556), (332, 556), (332, 470), (341, 400)]
def two(p, q, a, b, side, flat):
    """elbow or knee between p and q, bent outwards; flat < 1: partly turned away from us"""
    v = q - p; d = min(np.hypot(*v), a + b - 1); u = v / max(np.hypot(*v), 1); h = np.sqrt(max(a * a - (d / 2) ** 2, 0)) * flat; n = np.array((-u[1], u[0])); n = n if n[0] * side > 0 else -n; return (p + q) / 2 + n * h
def arm(d, s, hand):
    sh = SHO[s]; e = two(sh, hand, 140, 138, s, .8); w = hand + (e - hand) / np.hypot(*(e - hand)) * 26; limb(d, w, hand, 38, 46, SKIN); limb(d, hand + (-9, -2), hand + (9, -2), 40, 40, SKIN); limb(d, sh, e, 80, 72, OCHRE); limb(d, e, w, 70, 54, OCHRE)
def leg(d, s, foot, turn=0, flat=.62):
    k = two(HIP[s], foot, 158, 158, s, flat); limb(d, HIP[s], k, 112, 96, GREEN); limb(d, k, foot, 96, 84, GREEN); limb(d, foot + (0, 24), foot + (s * 4 + turn, 52), 66, 62, BOOT)
def wave(t):
    """holds and sinks evenly for one half of the time, goes up for the other; 1 high, -1 low"""
    t = t % 1; x = 1 - 4 * t if t < .5 else 4 * t - 3; return .8 * x + .2 * np.sin(np.pi * x / 2)
def figure(hands, feet, body, head, turn=0, flat=.62):
    im = Image.new("RGB", (W * Z, H * Z), WALL); d = ImageDraw.Draw(im)
    for s in (-1, 1): leg(d, s, np.array(feet[s], float), turn, flat)
    for s in (-1, 1): arm(d, s, np.array(hands[s], float))
    im = im.resize((W, H), Image.LANCZOS).convert("RGBA"); im.alpha_composite(body); im.alpha_composite(head); return im.convert("RGB")
def climb(i):
    t = i / 8; h = {s: (416 + s * 122, 138 + UP - 76 * wave(t + (0 if s < 0 else .5))) for s in (-1, 1)}; f = {s: (416 + s * 70, 838 + UP - 66 * wave(t - .125 + (.5 if s < 0 else 0))) for s in (-1, 1)}; return h, f
def hang(i):
    x = (i - 1) * 74; return {s: (416 + s * 104, 42 + UP) for s in (-1, 1)}, {s: (416 + s * 42 + x + s * x * .1, 884 + UP - abs(x) * .22 - (14 if s > 0 else 0)) for s in (-1, 1)}
P = {f"climb-{i + 1}": (climb, i) for i in range(8)} | {f"hang-{i + 1}": (hang, i) for i in range(3)}
SAME = ("Her head, hair, scarf, the back of her jacket, the strap and the bag are already finished: keep them exactly as they are, same place, same size. Her arms, hands, legs and boots are only a rough mannequin of simple shapes: paint them as real ones in the same drawing style, exactly where they are in the sketch, every elbow, hand, knee and boot at the same place. Ochre jacket sleeves with soft folds and ribbed cuffs, joined naturally to the shoulders; dark-green trousers with soft folds gathered at the ankles; brown boots seen from behind. "
        "Her face is not visible. Exactly two arms and two legs. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground, no ladder, no tree, no bar. No text.")
DO = {"climb": "climbs straight up, seen exactly from behind. Her small hands are closed fists, as if they held rungs which are not drawn; we see the backs of her hands and her knuckles", "hang": "hangs by both straight arms, seen exactly from behind. Her small hands are closed fists, as if they held a bar which is not drawn; we see the backs of her hands and her knuckles. Her legs hang loosely, toes pointing down"}
if __name__ == "__main__":
    src, J = sys.argv[1:3]; body, head = still(src); R = f"{J}/ref"; out = []
    for k, (f, i) in P.items():
        figure(*f(i), body, head, flat=.2 if f is hang else .62).save(f"{R}/aya-b-{k}.png"); out += [dict(id=f"ayab-{k}-{s}", w=W, h=H, steps=4, seed=s, ref=[f"ref/aya-b-{k}.png"], prompt=f"This picture is a sketch of a girl who {DO[k.split('-')[0]]}. " + SAME) for s in (1, 2, 3)]
    json.dump(out, open(f"{J}/aya-moves.json", "w"), indent=1)
