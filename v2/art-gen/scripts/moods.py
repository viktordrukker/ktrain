"""Chosen designs and their moods. The body never changes: only the part with the face is repainted and laid back.
python moods.py bases            > jobs.json   corrected base pictures (needs drafts in raw/hd)
python moods.py faces <raw dir>  > jobs.json   cuts the face parts out of <raw>/base/<id>.png and lists the repaint jobs
python moods.py join  <raw dir>                lays the new faces back: <raw>/mood/<id>-<mood>.png"""
import json, os, sys
import numpy as np, cv2
from PIL import Image

SAME = "Edit this drawing. Keep the same characters, faces, hair, clothes, poses, colours, pencil lines and paint style, plain light-grey background. "
ROBOTS = ("Character art from a hand-drawn 2D anime feature film for the whole family. Fine dark-brown pencil lines, soft hand-painted gouache shading, muted natural colours, warm daylight. "
          "Two tiny old repair robots standing side by side, clearly machines, not people: no nose, no lips, no shoes, no clothes, no hair. ")
RBACK = " Both robots whole from top to feet with free space around them, turned slightly to the right, calm friendly look. Plain even light-grey studio background, no ground shadow, no writing."
# (reference drafts, prompt, w, h, seed)
BASES = {
 "sound1": (["sound-a"], SAME + "Change only two instruments: the girl on the left now holds a flat round wooden frame drum with a cream skin, like a big tambourine without metal, in both hands. The girl on the right now holds a small pear-shaped wooden folk lute with a very long thin neck and only two strings, no sound hole.", 1024, 1024, 5),
 "steppe1": (["steppe-c"], SAME + "Change only this: the tall boy wears a cream-coloured felt coat with blue curling folk ornaments along the edges and a leather belt instead of the white cloak, and he has a round wooden shield on his back. The small boy smiles calmly with a closed mouth.", 1152, 1024, 5),
 "sound2": (["../newbase/sound1"], SAME + "Change only the two instruments. The girl on the right holds a dutar, a slim Central Asian folk lute: a small narrow pear-shaped body of striped wood half the size of a guitar, no hole, and a very long thin stick-like neck with two strings. The girl on the left holds a doira, a thin flat round frame drum, only a narrow wooden ring with cream skin, held upright in front of her with both hands.", 1024, 1024, 6),
 "spark4": (["../newbase/spark2"], SAME + "Change only the red robot on the left: take away the teapot spout, and on the front of its red round body put two big round glass lens eyes in brass rims, exactly like the eyes of the blue robot, above the small speaker grille.", 896, 832, 6),
 "spark5": (["../newbase/spark4"], SAME + "Change only this: the red robot on the left wears a narrow brown leather tool belt around the lower half of its round body with a small spanner and a screwdriver in it. Every glass eye of both robots gets a small curved brass shutter on top like a slightly lowered eyelid, which makes the robots look kind and calm.", 896, 832, 6),
 "spark6": (["../newbase/spark5"], SAME + "Change only the eyes of both robots: the brass shutters are fully open and gone up, so all four eyes are complete round glass lenses in thin brass rims, glowing softly warm amber, each with a big round dark pupil and a small white highlight. The robots look wide awake, friendly and curious.", 896, 832, 6),
 "steppe2": ([], "", 1152, 1024, 7),
 "spark1": ([], ROBOTS + "The left robot is a brass ball the size of an apple with a cream enamel belly plate, two round amber glass lenses as eyes with brass shutter lids, short thick jointed arms with three-finger grippers and two stubby metal feet. The right robot is a tall thin column of dark-green enamel with brass rings, a small brass dome head with two round amber glass lenses with shutter lids, long thin jointed arms with grippers and flat metal feet. Each wears a small brown leather belt with a tiny screwdriver, pliers and spanner. Rivets, screws, scratches." + RBACK, 896, 832, 41),
 "spark2": ([], ROBOTS + "The left robot is round and low like a brass teapot without a spout, with dark-red enamel panels, two big round glass lens eyes in brass rims, a small speaker grille below them, short jointed arms with pincers, three short metal legs. The right robot is tall and narrow like a brass thermos flask with sky-blue enamel panels, two big round glass lens eyes in brass rims, a small speaker grille below them, long jointed arms with pincers, two thin metal legs with round pads. Leather tool belts with tiny screwdrivers and spanners." + RBACK, 896, 832, 42),
 "spark3": (["spark-b"], SAME + "Change only this: both robots have plain round metal pads instead of shoes and metal pincers instead of gloves. The blue robot has no nose and no lips, its eyes are two round glass lenses in brass rims like the red robot's eyes. The red robot also has two short jointed metal arms and a brown leather tool belt.", 832, 832, 5),
}
from heroes_draft import STYLE, GROUP
BASES["steppe2"] = ([], STYLE + "Three twelve-year-old friends stand in a row in front of one calm sand-coloured steppe horse with a dark mane, seen from the side behind them. On the left a black-haired boy in a long cream felt coat with blue curling ornaments and a leather belt. In the middle a girl with a long ash-blond braid in a dark-red wool dress over trousers, her hand on the horse's neck. On the right a black-haired boy in a brown leather coat with a fur collar. Each of the three carries a round wooden shield on the back. Boots, no other weapons." + GROUP, 1152, 1024, 7)

FACE = "Edit this drawing. Keep the same person, same head position and angle, same hair, clothes, colours, pencil lines and paint style. Change only the facial expression: "
FACES = FACE.replace("person", "three characters").replace("head position", "head positions").replace("the facial expression", "the facial expressions of all three")
MOOD = {"happy": "a warm glad smile with the mouth only a little open, soft raised cheeks, bright eyes looking at the viewer.",
        "think": "an interested look aside: the eyes glance to the right with attention, relaxed level eyebrows, small closed mouth with a soft half-smile, as if a good idea is just coming.",
        "cheer": "laughing with joy, mouth wide open in a cheerful laugh, eyes closed in happy upward curves."}
# id: (crop x, y, w, h in the base picture, size for repainting w, h, group?)
CROP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "crops.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "crops.json")) else {}
SEED = {"spark-happy": 8, "spark-think": 8}

def faces(raw):
    os.makedirs(f"{raw}/face-in", exist_ok=True); jobs = []
    for k, (x, y, w, h, W, H, prefix, words) in CROP.items():
        if not os.path.exists(f"{raw}/base/{k}.png"): continue
        p = f"{raw}/face-in/{k}.png"; Image.open(f"{raw}/base/{k}.png").convert("RGB").crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS).save(p)
        for m, t in MOOD.items():
            jobs.append(dict(id=f"{k}-{m}", prompt=("" if prefix == "own" else FACES if prefix else FACE) + (words or {}).get(m, t), w=W, h=H, seed=SEED.get(f"{k}-{m}", 3), ref=[os.path.abspath(p)]))
    print(json.dumps(jobs, indent=1))

EYES = [(543, 193, 34, 41), (629, 193, 40, 41), (246, 495, 49, 49), (361, 489, 47, 48)]  # robots: centre and radii of the lenses
def smile_lids(base):
    """Happy robots: a brass lower lid pushed up in a curve. Drawn by hand, the model could not do it."""
    z = 4; h, w = base.shape[:2]; big = cv2.resize(base, (w * z, h * z), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:h * z, 0:w * z].astype(np.float32) / z; rng = np.random.default_rng(3)
    grain = cv2.resize(rng.standard_normal((h, w)).astype(np.float32), (w * z, h * z)) * 7
    for cx, cy, rx, ry in EYES:
        u, v = (xx - cx) / rx, (yy - cy) / ry; inside = (u * u + v * v) < 0.80; edge = 0.16 + 0.42 * u * u
        lid = inside & (v > edge); t = np.clip((v - edge) / 0.75, 0, 1)[..., None]
        brass = np.array([214, 178, 104]) * (1 - t) + np.array([139, 103, 52]) * t + grain[..., None]
        big = np.where(lid[..., None], brass, big); line = inside & (np.abs(v - edge) * ry < 1.5); big = np.where(line[..., None], np.array([62, 42, 28]), big)
    return cv2.resize(big.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)

def join(raw):
    os.makedirs(f"{raw}/mood", exist_ok=True)
    for k, (x, y, w, h, W, H, *_ ) in CROP.items():
        if not os.path.exists(f"{raw}/base/{k}.png"): continue
        base = np.array(Image.open(f"{raw}/base/{k}.png").convert("RGB")).astype(np.float32); Image.fromarray(base.astype(np.uint8)).save(f"{raw}/mood/{k}-calm.png")
        for m in MOOD:
            if (k, m) == ("spark", "happy"): Image.fromarray(np.clip(smile_lids(base), 0, 255).astype(np.uint8)).save(f"{raw}/mood/{k}-{m}.png"); continue
            f = f"{raw}/face/{k}-{m}.png"
            if not os.path.exists(f): continue
            old = base[y:y + h, x:x + w]; new = np.array(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
            # shift by a pixel or two if the repaint moved, using the border where nothing should change
            g = lambda i: cv2.cvtColor(i.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
            (dx, dy), _ = cv2.phaseCorrelate(g(old), g(new), cv2.createHanningWindow((w, h), cv2.CV_32F))
            if abs(dx) < 6 and abs(dy) < 6: new = cv2.warpAffine(new, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
            new += np.median((old - new).reshape(-1, 3), 0)
            e = 10 if k == 'spark' else max(6, min(w, h) // 9)  # the eyes of the tall robot are near the edge
            a = np.zeros((h, w), np.float32); a[e:-e, e:-e] = 1; a = cv2.GaussianBlur(a, (0, 0), e / 2.5)[..., None]
            out = base.copy(); out[y:y + h, x:x + w] = old * (1 - a) + new * a
            Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{raw}/mood/{k}-{m}.png"); print(k, m, f"shift {dx:.1f} {dy:.1f}", file=sys.stderr)

if __name__ == "__main__":
    c = sys.argv[1]; raw = sys.argv[2] if len(sys.argv) > 2 else "raw"
    if c == "bases": print(json.dumps([dict(id=k, prompt=p, w=w, h=h, seed=s, ref=[os.path.abspath(f"{raw}/hd/{r}.png") for r in rs]) for k, (rs, p, w, h, s) in BASES.items()], indent=1))
    if c == "flute":  # sound2 has the right lute, sound1 the right flute: one picture out of two
        a, b = (np.array(Image.open(f"{raw}/newbase/sound{n}.png").convert("RGB")).astype(np.float32) for n in (1, 2))
        m = np.zeros(a.shape[:2], np.float32); cv2.fillPoly(m, [np.int32([[392, 555], [440, 590], [600, 330], [628, 215], [664, 170], [640, 140], [600, 150], [520, 270], [440, 380]])], 1)
        m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]; Image.fromarray((a * m + b * (1 - m)).astype(np.uint8)).save(f"{raw}/base/sound.png")
    if c == "faces": faces(raw)
    if c == "join": join(raw)
