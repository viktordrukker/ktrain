"""Any pictures side by side, for looking. python beastsheet.py <out.png> <columns> <cell width> <files...>"""
import sys
from PIL import Image
o, n, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; I = []
for f in fs: im = Image.open(f).convert("RGBA"); I.append(im.resize((w, round(im.height * w / im.width)), 3))
h = max(i.height for i in I); c = Image.new("RGB", (w * n, h * -(-len(I) // n)), (243, 240, 230))
for k, im in enumerate(I): c.paste(im, (k % n * w, k // n * h + h - im.height), im)
c.save(o)
