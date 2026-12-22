"""Contact sheet with file names. python sheet.py out.webp <columns> <cell width> <pictures...>"""
import os, sys
from PIL import Image, ImageDraw
out, cols, w, *files = sys.argv[1:]; cols, w = int(cols), int(w)
ims = [Image.open(f).convert("RGBA") for f in files]; ims = [i.resize((w - 8, round(i.height * (w - 8) / i.width)), Image.LANCZOS) for i in ims]
rows = [list(zip(files, ims))[i:i + cols] for i in range(0, len(ims), cols)]; hs = [max(i.height for _, i in r) + 20 for r in rows]
s = Image.new("RGB", (cols * w, sum(hs)), "#fcfaf2"); d = ImageDraw.Draw(s); y = 0
for r, h in zip(rows, hs):
    for n, (f, i) in enumerate(r): s.paste(i, (n * w + 4, y), i); d.text((n * w + 8, y + h - 16), os.path.basename(f).rsplit(".", 1)[0], fill="#3f4a4c")
    y += h
s.save(out, quality=84)
