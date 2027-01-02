"""All frames of Aya and the kitten on two sheets: python forestsheet.py <art-gen>     -> sheets/forest-aya.webp, sheets/forest-kitten.webp; also checks every frame"""
import glob, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
A = sys.argv[1]; bad = 0
def sheet(files, cols, w, h, out):
    global bad
    o = Image.new("RGB", (cols * w, -(-len(files) // cols) * (h + 16)), (170, 205, 186)); d = ImageDraw.Draw(o)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGBA"); a = np.array(im); e = a[..., 3] > 60; t = []
        far = cv2.dilate((a[..., 3] > 0).astype(np.uint8), np.ones((49, 49), np.uint8)) == 0      # next to the drawing the lossy webp itself leaves a little colour under the transparent edge
        if (a[far][:, :3] > 8).any(): t.append("hidden colour")
        if e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any(): t.append("touches edge")
        if t: bad += 1; print(os.path.relpath(f, A), *t, sep=" | ")
        k = min(w / im.width, h / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); x, y = i % cols * w, i // cols * (h + 16); o.paste(im, (x + (w - im.width) // 2, y + h - im.height), im); d.text((x + 4, y + h + 2), os.path.basename(f)[:-5], fill=(30, 50, 40))
    o.save(out, quality=84, method=6); print(out, len(files), o.size)
def frames(p):
    """only the pictures named in points.json: previews are left out"""
    r = []
    for j in sorted(glob.glob(p, recursive=True)):
        for k in json.load(open(j)):
            f = f"{os.path.dirname(j)}/{k}.webp"
            if os.path.exists(f): r.append(f)
            else: print("named in points.json, no picture:", os.path.relpath(f, A))
    return r
sheet(frames(f"{A}/forest/aya/**/points.json"), 11, 170, 210, f"{A}/sheets/forest-aya.webp"); sheet(frames(f"{A}/forest/kitten/points.json"), 7, 260, 202, f"{A}/sheets/forest-kitten.webp"); print("to look at:", bad)
