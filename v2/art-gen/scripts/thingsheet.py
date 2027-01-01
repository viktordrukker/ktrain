"""Nuts and rain things on one sheet, the slide line and the other points marked. python thingsheet.py <forest dir> <out.webp>"""
import json, sys
from PIL import Image, ImageDraw
F, O = sys.argv[1:3]; P = json.load(open(f"{F}/beasts.json")); c = Image.new("RGB", (1800, 1120), (226, 233, 222)); d = ImageDraw.Draw(c)
def put(s, n, x, y, k=.5):
    im = Image.open(f"{F}/{s}/{n}.webp").convert("RGBA"); im = im.resize((round(im.width * k), round(im.height * k)), 3); c.paste(im, (x, y), im); q = P[s][n]
    if "slide" in q: d.line([(x + a * k, y + b * k) for a, b in q["slide"]], fill=(210, 60, 50), width=3)
    for p in ("under", "hollow", "ledge"):
        if p in q: a, b = x + q[p][0] * k, y + q[p][1] * k; d.ellipse([a - 6, b - 6, a + 6, b + 6], outline=(210, 60, 50), width=3)
for i in (1, 2, 3, 4): put("nuts", f"nut-{i}", 30 + (i - 1) * 180, 30)
for i in (1, 2, 3): put("rain", f"drop-{i}", 60 + (i - 1) * 110, 230, .7)
put("nuts", "hollow-1", 760, 20, .9); put("rain", "leaf-slide", 30, 400, .75); put("rain", "mushroom-roof", 1340, 60); k = .6; w = round(P["nuts"]["brook"]["size"][0] * k)
for i in range(3): put("nuts", "brook", i * w, 920, k)
c.save(O, quality=86)
