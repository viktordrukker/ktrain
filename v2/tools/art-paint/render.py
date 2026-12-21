"""Paint the landscapes: python render.py <outdir> [scene ...]  (needs playwright + chromium; Pillow for WebP)"""
import base64, io, os, sys
from playwright.sync_api import sync_playwright
from PIL import Image
out = sys.argv[1]; only = sys.argv[2:]
os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.on("pageerror", lambda e: print("ERR", e)); pg.set_content("<html></html>"); pg.add_script_tag(path=os.path.join(here, "paint.js"))
    for s in only or pg.evaluate("window.scenes"):
        for o, (w, h) in {"land": (1920, 1080), "port": (1080, 1920)}.items():
            d = pg.evaluate("([s,w,h]) => window.paint(s,w,h,7)", [s, w, h])
            im = Image.open(io.BytesIO(base64.b64decode(d.split(",", 1)[1]))).convert("RGB")
            im.save(os.path.join(out, f"{s}-{o}.webp"), "WEBP", quality=80, method=6)
            print(s, o, os.path.getsize(os.path.join(out, f"{s}-{o}.webp")) // 1024, "KB", flush=True)
