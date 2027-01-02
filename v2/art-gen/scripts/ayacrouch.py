"""Second pass for the low walk in the burrow: python ayacrouch.py <raw dir> <jobs dir> <base/hop.png>     after ayaposes.py and its painted ayap-crouch-2-1
One painted upper body for all four frames, only the legs are a mannequin, each step told in words."""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
import ayarun as R, ayamoves as M
RAW, J = sys.argv[1:3]; sys.argv = [sys.argv[0], RAW, f"{J}/ref", sys.argv[3], "/tmp"]
import ayaclimb as C; Z = R.Z; STEP = 62      # a longer step made the painter lift her back and her bag
HIP = np.array((425., R.FLOOR - R.low((62, -38, 0))))
def foot(t):
    t %= 1
    if t < .55: k = t / .55; return STEP - 2 * STEP * k, 0, 0 if k < .8 else 30 * (k - .8) / .2
    k = (t - .55) / .45; e = k * k * (3 - 2 * k); return -STEP + 2 * STEP * e, 62 * np.sin(np.pi * k) ** .8, 34 * (1 - k) - 6 * k
WORDS = ["The leg nearest to us is one small step ahead, its knee deeply bent, its boot flat on the floor; the leg on the far side is one small step behind, its knee deeply bent and low, its boot on the toes.", "She stands on the leg nearest to us, its boot flat on the floor right under her, the knee deeply bent; the leg on the far side is lifted, its boot hangs in the air behind the calf.", "The leg nearest to us is one small step behind, its knee deeply bent and low, its boot on the toes; the leg on the far side is one small step ahead, its knee deeply bent, its boot flat on the floor.", "She stands on the leg on the far side, its boot flat on the floor right under her, the knee deeply bent; the leg nearest to us is lifted, its boot hangs in the air, its heel behind her."]
def legs(i):
    out = []
    for off, p in ((np.array((-10, 0)), i / 4), (np.array((22, -2)), i / 4 + .5)): x, y, f = foot(p); u = np.deg2rad(f); out.append((*M.ik(HIP + off, np.array((450 + x, R.FLOOR - y - 6)) - np.array((-np.sin(u), np.cos(u))) * 40), f))
    return out
def upper():
    f = np.array(Image.open(f"{RAW}/ayap-crouch-2-1.png").convert("RGB")); q = C.cut(f, 0, 1060).clip(0, 255).round().astype(np.uint8); m = cv2.medianBlur(f, 5).astype(np.int16); yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]; green = (m[..., 1] >= m[..., 0] - 3) & (m[..., 1] > m[..., 2] + 3) & (yy > HIP[1] - 90); own = (q[..., 3] > 30) & ~green & ((yy < HIP[1] - 90) | (m[..., 0] - m[..., 2] > 40) | (xx > 560)) & ((yy < HIP[1] + 60) | (xx > 560) & (yy < HIP[1] + 130)); own = cv2.morphologyEx(own.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); own = cv2.morphologyEx(own, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(own); own = cv2.dilate((l == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; q[..., 3] = np.where(own, q[..., 3], 0); return Image.fromarray(q)
if __name__ == "__main__":
    out = []; up = upper()
    for i in range(4):
        near, far = legs(i); im = Image.new("RGB", (832 * Z, 1024 * Z), (212, 215, 220)); d = ImageDraw.Draw(im); R.leg(d, HIP + (22, -2), *far, R.GREEN2, R.BOOT2); R.leg(d, HIP + (-10, 0), *near, R.GREEN, R.BOOT); im = im.resize((832, 1024), Image.LANCZOS).convert("RGBA"); im.alpha_composite(up); im.convert("RGB").save(f"{J}/ref/aya-r-crouch-{i + 1}.png")
        out += [dict(id=f"ayal-crouch-{i + 1}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-crouch-{i + 1}.png"], prompt="This picture shows a girl who walks bent low. Her head, scarf, jacket, arms, hands and bag are already finished: keep them exactly as they are, the same place, the same size. Only her two legs and boots are a rough mannequin of simple shapes: paint them as real ones in the same drawing style, exactly where they are in the sketch. " + WORDS[i] + " Her seat stays low, her bag hangs low beside her hip. Dark-green trousers with soft folds, both trouser legs gathered above the boots by a narrow dark-green knitted band; brown laced boots. Exactly two legs and two boots. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground. No text.") for s in (1, 2)]
    json.dump(out, open(f"{J}/aya-crouch.json", "w"), indent=1)
