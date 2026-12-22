"""Download Noto 3D emoji PNGs for every codepoint used in content.json, convert to WebP,
and write contact sheets for manual review.  Usage: python build_images.py <content.json> <outdir> <sheetdir>
Images: https://github.com/googlefonts/noto-emoji (3D/png/512), Apache License 2.0."""
import json, sys, os, io, urllib.request
from PIL import Image, ImageDraw

content = json.load(open(sys.argv[1])); out = sys.argv[2]; sheets = sys.argv[3]
os.makedirs(out, exist_ok=True); os.makedirs(sheets, exist_ok=True)
cps = set()
for L in content["languages"].values():
    cps |= {u["emoji"] for u in L["units"] if u["emoji"]}
    cps |= {w["emoji"] for w in L["words"]}
cps |= {v["emoji"] for v in content.get("vocab", [])}
for g in content["scenes"]:
    for sc in g: cps |= {x[0] for x in sc}
cps |= {x["pic"] for x in content["stories"]} | {x[0] for x in content["shop"]}
for c in content["comics"]:
    for part in c["frames"] + c["options"]: cps |= {x[0] for x in part["s"] if "-" not in x[0]}
    cps |= {o["icon"][0] for o in c["options"] if "-" not in o["icon"][0]}
cps |= set(content.get("extraImages", []))
cps |= set(content["ui"].values())
BASE = "https://raw.githubusercontent.com/googlefonts/noto-emoji/main/3D/png/512/emoji_u{}.png"
missing = []
cps = {c for c in cps if c[0].isdigit()}  # names such as "igloo" are our own pictures (art-import.py)
for cp in sorted(cps):
    dst = os.path.join(out, cp + ".webp")
    if os.path.exists(dst): continue
    data = None
    for cand in (cp.replace("-", "_"), cp.replace("-", "_") + "_fe0f"):
        try:
            data = urllib.request.urlopen(BASE.format(cand), timeout=30).read(); break
        except Exception:
            pass
    if not data:
        missing.append(cp); continue
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    im.thumbnail((448, 448), Image.LANCZOS)
    im.save(dst, "WEBP", quality=82, method=6)
for f in os.listdir(out):  # drop pictures no longer used
    if f.endswith(".webp") and f[0].isdigit() and f[:-5] not in cps: os.remove(os.path.join(out, f))
print("missing:", missing)
files = sorted(f for f in os.listdir(out) if f.endswith(".webp"))
per = 30
for s in range(0, len(files), per):
    chunk = files[s:s+per]; cols = 6; cell = 200
    sheet = Image.new("RGB", (cols*cell, ((len(chunk)+cols-1)//cols)*(cell+24)), "white")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        im = Image.open(os.path.join(out, f)).convert("RGBA"); im.thumbnail((cell-10, cell-10))
        x, y = (i % cols)*cell, (i//cols)*(cell+24)
        sheet.paste(im, (x+5, y+5), im); d.text((x+8, y+cell), f[:-5], fill="black")
    sheet.save(os.path.join(sheets, f"sheet{s//per+1}.png"))
print(len(files), "images")
