"""Second pass for the walk on the log: python ayabeamlegs.py <raw dir> <jobs dir> <base/hop.png>     after ayarun.py and its painted ayar-beam-*-1
The painter gave every frame the same stride, so the painted upper body stays and only the legs become a mannequin again, each step told in words."""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
import ayarun as R, ayamoves as M
RAW, J = sys.argv[1:3]; sys.argv = [sys.argv[0], RAW, f"{J}/ref", sys.argv[3], "/tmp"]
import ayaclimb as C; Z = R.Z
def foot(t):
    t %= 1
    if t < .625: k = t / .625; return M.STEP - 2 * M.STEP * k, 0, 0
    k = (t - .625) / .375; e = k * k * (3 - 2 * k); return -M.STEP + 2.1 * M.STEP * e, 105 * np.sin(np.pi * k) ** .8, 16 * (1 - k) - 8 * k
WORDS = ["Both boots stand flat on the floor in one line, the heel of one right before the toes of the other, both legs nearly straight, both soles level.", "One boot stands flat on the floor in front; close behind its heel the other boot just lifts its heel and still touches the floor with the toes, both legs nearly straight.", "She stands on one straight leg, its boot flat on the floor; the other knee is bent forward and lifted, its boot hangs in the air beside the standing calf.", "She stands on one straight leg, its boot flat on the floor; the other knee is bent and lifted in front of her, its boot hangs level in the air a little above the floor, one step ahead."]
def legs(i):
    t = i / 8; w = np.sin(2 * np.pi * t); hip = np.array((415. + 3 * w, M.FLOOR - 385 + 3 * np.cos(4 * np.pi * t))); out = []
    for off, p in ((np.array((-10, 0)), t), (np.array((26, -4)), t + .5)): x, y, f = foot(p); u = np.deg2rad(f); out += [(*M.ik(hip + off, np.array((423 + x, M.FLOOR - y)) - np.array((-np.sin(u), np.cos(u))) * 66), f)]
    return out, np.array((425., R.FLOOR - (M.FLOOR - hip[1])))
def upper(i):
    """jacket, arms, head and bag, without the trousers"""
    f = np.array(Image.open(f"{RAW}/ayar-beam-{i + 1}-1.png").convert("RGB")); q = C.cut(f, 0, 1060).clip(0, 255).round().astype(np.uint8); m = cv2.medianBlur(f, 5).astype(np.int16); yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]
    green = (m[..., 1] >= m[..., 0] - 3) & (m[..., 1] > m[..., 2] + 3) & (yy > 540); own = (yy < 556) | (yy < 640) & ~green & (xx >= 392) & ((m[..., 0] - m[..., 2] > 40) | (m.mean(2) < 80)) | (xx < 392) & (yy < 668) & ~green; own &= q[..., 3] > 30; own = cv2.morphologyEx(own.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); own = cv2.morphologyEx(own, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(own); own = cv2.dilate((l == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; q[..., 3] = np.where(own, q[..., 3], 0); return Image.fromarray(q)
if __name__ == "__main__":
    out = []
    for i in range(8):
        (near, far), hip = legs(i); im = Image.new("RGB", (832 * Z, 1024 * Z), (212, 215, 220)); d = ImageDraw.Draw(im); R.leg(d, hip + (22, -2), *far, R.GREEN2, R.BOOT2); R.leg(d, hip + (-10, 0), *near, R.GREEN, R.BOOT); im = im.resize((832, 1024), Image.LANCZOS).convert("RGBA"); im.alpha_composite(upper(i)); im.convert("RGB").save(f"{J}/ref/aya-r-legs-{i + 1}.png")
        if WORDS[i % 4]: out += [dict(id=f"ayal-beam-{i + 1}-{s}", w=832, h=1024, steps=4, seed=s, ref=[f"ref/aya-r-legs-{i + 1}.png"], prompt="This picture shows a girl who keeps her balance. Her head, scarf, jacket, arms, hands and bag are already finished: keep them exactly as they are, the same place, the same size. Only her two legs and boots are a rough mannequin of simple shapes: paint them as real ones in the same drawing style, exactly where they are in the sketch. " + WORDS[i % 4] + " Dark-green trousers with soft folds, both trouser legs gathered above the boots by a narrow dark-green knitted band; brown laced boots. Exactly two legs and two boots. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background, no shadow, no ground. No text.") for s in (1, 2)]
    json.dump(out, open(f"{J}/aya-beam.json", "w"), indent=1)
