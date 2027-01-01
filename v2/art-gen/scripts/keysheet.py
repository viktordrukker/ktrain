"""How the buttons and keys work, as a small film: a key waits (honey), is pressed, is free again. python keysheet.py <forest dir> <out.webp>"""
import sys, json
from PIL import Image
F, O = sys.argv[1:3]; u = lambda n: Image.open(f"{F}/ui/{n}.webp").convert("RGBA"); g = Image.open(f"{F}/home/gate-1.webp").convert("RGBA")
half = lambda i, k=.5: i.resize((round(i.width * k), round(i.height * k)), 3); fr = []
for step in range(4):
    c = Image.new("RGB", (900, 620), (231, 234, 214)); p = lambda i, x, y: c.paste(i, (x, y), i)
    for k, n in enumerate(("left", "play", "home", "right")): i = half(u(n), .48); p(i, 24 + k * 220, 20 + (192 - i.height) // 2)
    st = lambda on: ["", "-wait", "-press", ""][step] if on else ""
    for k in range(3): p(half(u("key" + st(k == 1))), 20 + k * 190, 230)
    p(half(u("key-erase" + st(True))), 600, 234); p(half(u("key-long" + st(True))), 60, 440); p(half(g, .42), 540, 400); fr.append(c)
fr[0].save(O, save_all=True, append_images=fr[1:], duration=[700, 1100, 300, 500], loop=0, quality=82)
