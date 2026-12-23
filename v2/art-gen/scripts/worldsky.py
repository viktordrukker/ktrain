"""The world of the sky girl in layers that the game can move apart: sky, far clouds, houses, road, front haze; sails and propellers alone.
python worldsky.py jobs <raw> <art-gen>  > jobs.json     guides go to <raw>/ws-in"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
STYLE = " Hand-painted background of a 2D anime feature film: fine dark-brown pencil lines, gouache and watercolour, soft warm morning light from the left. No people, no animals, no writing, no numbers."
FLAT = " The whole background is one plain even flat light blue-grey colour without any clouds, sky, texture or shadow."
SIZE = {"land": (1920, 1088), "port": (1088, 1920)}
# the seven places of the road, centre and width in shares of the picture; the last one is the porch
STOPS = {"land": [(.105, .86, .125), (.243, .915, .125), (.38, .84, .12), (.512, .91, .13), (.64, .83, .12), (.768, .90, .13), (.895, .80, .13)],
         "port": [(.20, .935, .25), (.50, .955, .25), (.79, .915, .25), (.80, .825, .235), (.52, .79, .235), (.24, .80, .225), (.47, .705, .24)]}
EMPTY = "Edit this painting: take away every house, sail, mast, propeller and bird. Only the wide morning sky and the sea of soft clouds stay; where the houses were there are now the same sky and the same clouds. All colours, light and the clouds in the middle stay exactly the same." + STYLE
HOUSES = "Edit this painting: only the wooden houses of the flying library stay, exactly where they are, same size, same shape, same colours and lines, complete with their rounded wooden bottoms. Take away all sails, masts, ropes, propellers and birds; behind them the roofs and walls are complete." + FLAT + STYLE
SAIL = "Only one thing in the picture: a big patched cream-coloured cloth sail of a small flying house, hanging from one slanted wooden yard at the top, held by two thin ropes at the lower corners, a little filled by the wind, soft folds, a few sewn patches. The whole sail is visible with free space round it." + FLAT + STYLE
PROP = "Only one thing in the picture, in the middle, seen exactly from the front: a small old wooden propeller of a flying house with four equal broad rounded blades of pale worn wood and a round brass hub in the very centre. All of it is visible with free space round it." + FLAT + STYLE
VANE = "Only one thing in the picture: an old iron weather vane with a thin upright rod and a small simple paper-bird shape made of copper on top, and under it a short crossbar without letters. All of it is visible with free space round it." + FLAT + STYLE
LAMP = "Only one thing in the picture: an old brass lantern with warm lit glass, hanging from a short iron chain with a ring at the top. All of it is visible with free space round it." + FLAT + STYLE
ROAD = "Turn this rough colour sketch into a finished painting. It shows a walkway in the clouds, on a plain ground: seven broad flat old grey stones with soft moss and short grass at their edges, joined by narrow wooden plank walks with thin rope between them; small soft white clouds lie against the lower sides of the stones. Every stone stays exactly where it is in the sketch, same size, same flat calm even top in the light, seen from above at a low angle. The last stone at the upper right carries a small wooden porch: two posts, a little red tiled roof and a warm lantern, open to the front, no door leaf. Nothing lies on the stones." + FLAT + STYLE
ROADP = ROAD.replace("The last stone at the upper right carries", "The highest stone, in the middle of the picture, carries")
FRONT = "A few soft white and cream morning clouds, hand-painted with gouache, lie only along the lowest quarter of the picture and a little higher at the left and right edge, round, light and airy with torn soft edges. Everything above them is one plain even dark navy-blue colour without stars, sky or texture. No people, no animals, no writing."

def guide(shape):
    w, h = SIZE[shape]; im = Image.new("RGB", (w, h), (205, 213, 222)); d = ImageDraw.Draw(im); P = [(x * w, y * h, s * w) for x, y, s in STOPS[shape]]
    for (x, y, s), (u, v, t) in zip(P, P[1:]):
        n = 9; k = s * .16
        for i in range(n):
            a, b = i / n, (i + .82) / n; q = [(x + (u - x) * a, y + (v - y) * a - k * .6), (x + (u - x) * b, y + (v - y) * b - k * .6), (x + (u - x) * b, y + (v - y) * b + k * .6), (x + (u - x) * a, y + (v - y) * a + k * .6)]
            if abs(v - y) > abs(u - x): q = [(x + (u - x) * a - k, y + (v - y) * a), (x + (u - x) * b - k, y + (v - y) * b), (x + (u - x) * b + k, y + (v - y) * b), (x + (u - x) * a + k, y + (v - y) * a)]
            d.polygon(q, fill=(186, 146, 96), outline=(74, 50, 34))
    for i, (x, y, s) in sorted(enumerate(P), key=lambda t: t[1][1]):
        a, b, th = s / 2, s * .185, s * .15
        d.ellipse((x - a, y - b + th, x + a, y + b + th), fill=(120, 116, 118), outline=(60, 50, 48), width=3); d.rectangle((x - a, y, x + a, y + th), fill=(120, 116, 118)); d.ellipse((x - a, y - b, x + a, y + b), fill=(122, 146, 92), outline=(60, 62, 44), width=3); d.ellipse((x - a * .9, y - b * .84, x + a * .9, y + b * .84), fill=(214, 206, 192))
        for j in range(5): q = x - a * .95 + j * a * .475; r = s * .1; d.ellipse((q - r, y + th + b * .55 * (1 - abs(j - 2) / 3) - r * .4, q + r, y + th + b * .55 * (1 - abs(j - 2) / 3) + r), fill=(246, 244, 246))
        if i == 6:
            H = s * .72
            for t in (-.72, .72): d.rectangle((x + a * t - s * .025, y - H, x + a * t + s * .025, y - b * .3), fill=(130, 92, 60), outline=(60, 40, 30), width=2)
            d.polygon([(x - a * 1.0, y - H), (x, y - H - s * .3), (x + a * 1.0, y - H), (x + a * .95, y - H + s * .07), (x - a * .95, y - H + s * .07)], fill=(172, 84, 62), outline=(70, 36, 28))
    return im

if __name__ == "__main__":
    raw, art = sys.argv[2:4]; os.makedirs(f"{raw}/ws-in", exist_ok=True); q = lambda n: os.path.abspath(f"{raw}/ws-in/{n}.png"); J = []; add = lambda i, p, w, h, ref=(), s=81: J.append(dict(id=i, prompt=p, w=w, h=h, seed=s, ref=[q(r) for r in ref]))
    for k, (w, h) in SIZE.items():
        Image.open(f"{art}/worlds/sky-{k}.webp").convert("RGB").resize((w, h), Image.LANCZOS).save(q(k)); guide(k).save(q(f"road-{k}"))
    Image.open(q("land")).crop((0, 0, 560, 640)).save(q("style"))
    for k, (w, h) in SIZE.items(): add(f"houses-{k}", HOUSES, w, h, [k]); add(f"road-{k}", ROAD if k == "land" else ROADP, w, h, [f"road-{k}", "style"]); add(f"empty-{k}", EMPTY, w, h, [k]); add(f"front-{k}", FRONT, w, h)
    for i, p in (("sail", SAIL), ("prop", PROP), ("vane", VANE), ("lamp", LAMP)): add(i, p, 832, 832, ["style"])
    print(json.dumps(J, indent=1))
