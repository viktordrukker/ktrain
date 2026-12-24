"""The layered world of a hero -> public/assets/living/<world>-<shape>/ and tools/living.json.
  python tools/art/living.py <folder with land/ and port/ from art-gen/world-*> <world>   (Pillow, numpy, opencv)
Houses, clouds and mist are cut to what is painted on them. The way with its bridges is taken out of the picture of the way:
it is everything that differs from the picture of the world."""
import json
import os
import shutil
import sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PUB, OUT = f"{HERE}/../../public/assets", f"{HERE}/../living.json"
src, world = sys.argv[1], sys.argv[2]
book = json.load(open(OUT)) if os.path.exists(OUT) else {}
for shape in ("land", "port"):
    D, P = f"{PUB}/living/{world}-{shape}", json.load(open(f"{src}/{shape}/points.json"))
    os.makedirs(D, exist_ok=True)
    W, H = P["size"]
    pieces = []
    for f in sorted(x[:-5] for x in os.listdir(f"{src}/{shape}") if x[0].isdigit() and x.endswith(".webp")):
        im = Image.open(f"{src}/{shape}/{f}.webp").convert("RGBA")
        box = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
        box = (max(0, box[0] - 2), max(0, box[1] - 2), min(W, box[2] + 2), min(H, box[3] + 2))
        c = im.crop(box)
        (c.convert("RGB") if f.startswith("1") else c).save(f"{D}/{f}.webp", quality=88, method=6)
        wind = f"{src}/{shape}/{f}-wind.png"
        if os.path.exists(wind):
            g = Image.open(wind).convert("RGB").getchannel("G").crop(box)
            g.resize((max(1, g.width // 2), max(1, g.height // 2)), Image.LANCZOS).save(f"{D}/{f}-wind.webp", quality=90, method=6)
        pieces.append({**({"free": 1} if os.path.exists(wind) else {}), "id": f, "x": box[0] / W, "y": box[1] / H, "w": (box[2] - box[0]) / W, "h": (box[3] - box[1]) / H})
    a = np.asarray(Image.open(f"{PUB}/worlds/{world}-{shape}.webp").convert("RGB")).astype(int)
    way = Image.open(f"{PUB}/worlds/{world}-path-{shape}.webp").convert("RGB")
    d = cv2.GaussianBlur(np.abs(a - np.asarray(way).astype(int)).max(2).astype(np.float32), (0, 0), 2.2)
    d[: int(H * ({"snow": 0.63}.get(world, 0.72) if shape == "land" else {"snow": 0.6}.get(world, 0.655)))] = 0    # above it there is only the grain of two different files
    m = cv2.morphologyEx((d > 9).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    # inside a cloud is as pale as the sky behind it: the heart of every stop is filled by hand of its known place
    pts = json.load(open(f"{HERE}/../path-points.json")).get(f"{world}-{shape}", [])
    rx, ry = (0.037 * W, 0.042 * H) if shape == "land" else (0.115 * W, 0.033 * H)
    for x, y in pts:
        cv2.ellipse(m, (int(x * W / 100), int(y * H / 100)), (int(rx), int(ry)), 0, 0, 360, 1, -1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    out = np.zeros_like(m)
    big = [c for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > W * H * 0.004]
    big = sorted(big, key=cv2.contourArea)[-1:]    # the way is one piece
    cv2.drawContours(out, big, -1, 1, -1)
    al = cv2.GaussianBlur((out * 255).astype(np.uint8), (0, 0), 4)
    w = way.convert("RGBA")
    w.putalpha(Image.fromarray(al))
    box = w.getchannel("A").getbbox()
    w.crop(box).save(f"{D}/way.webp", quality=90, method=6)
    print(shape, [p["id"] for p in pieces], "way", box, len(big))
    for k in ("sails", "props", "birds"):
        for q in P[k]:
            shutil.copy(f"{src}/{shape}/{q['id']}.webp", f"{D}/{q['id']}.webp")
    book.setdefault(world, {})[shape] = {"size": [W, H], "pieces": pieces, "way": {"id": "way", "x": box[0] / W, "y": box[1] / H, "w": (box[2] - box[0]) / W, "h": (box[3] - box[1]) / H}, "sails": P["sails"], "props": P["props"], "birds": P["birds"], "lights": P.get("lights", []), **({} if P["sails"] else {"still": 1}), **({"snow": 1} if world == "snow" else {})}
r = lambda v: round(v, 5) if isinstance(v, float) else [r(x) for x in v] if isinstance(v, list) else {k: r(x) for k, x in v.items()} if isinstance(v, dict) else v
json.dump(r(book), open(OUT, "w"), indent=1)
