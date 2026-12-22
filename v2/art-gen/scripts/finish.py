"""From raw PNG to the files of the game.
python finish.py hero  <raw.png> <out.webp> [--like base.png]  cut out, 900 px high, under 120 KB (all moods of a hero share one crop: --box)
python finish.py world <raw.png> <out.webp>   exact size, calm middle and lower third, under 250 KB
python finish.py primer <raw.png> <out.webp>  640x640, under 60 KB
python finish.py word  <raw.png> <out.webp>   512x512 on #fcfaf2"""
import io, os, sys
import numpy as np, cv2
from PIL import Image

_s = None
def mask(im):
    """BiRefNet lite, MIT licence, through rembg."""
    global _s
    from rembg import remove, new_session
    _s = _s or new_session("birefnet-general-lite")
    return np.array(remove(im, session=_s, only_mask=True).convert("L"))

def cutout(im):
    im = im.convert("RGB"); a = mask(im).astype(np.float32) / 255; f = np.array(im).astype(np.float32)
    bg = np.median(np.concatenate([f[:6].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)]), 0)
    a = np.clip((a - 0.06) / 0.88, 0, 1)
    # take the grey of the studio wall out of the half-transparent edge
    rgb = np.where(a[..., None] > 0.02, (f - bg * (1 - a[..., None])) / np.maximum(a[..., None], 0.35), f)
    rgb = np.where(a[..., None] > 0.98, f, rgb)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")

def box(im, pad=6):
    a = np.array(im)[..., 3] > 40; n, l, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))
    keep = [s for s in st[1:] if s[4] > 150]
    return (max(0, min(s[0] for s in keep) - pad), max(0, min(s[1] for s in keep) - pad),
            min(im.width, max(s[0] + s[2] for s in keep) + pad), min(im.height, max(s[1] + s[3] for s in keep) + pad))

def save(im, path, kb, q=90):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    while True:
        b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6, alpha_quality=90)
        if b.tell() <= kb * 1000 or q <= 30: break
        q -= 4
    open(path, "wb").write(b.getvalue()); print(f"{path} {im.size} q{q} {b.tell()//1000} KB", flush=True)

def world(im):
    w, h = (1920, 1080) if im.width > im.height else (1080, 1920)
    s = max(w / im.width, h / im.height)
    if s > 1.001: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; f = np.array(im.convert("RGB").crop((x, y, x + w, y + h))).astype(np.float32)
    # cards and buttons lie in the middle and below: there the contrast goes down softly, the hue stays
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w - .5, yy / h
    m = np.maximum(np.clip((v - .5) / .3, 0, 1), np.exp(-((u / .3) ** 2 + ((v - .55) / .24) ** 2)))[..., None] * 0.34
    soft = cv2.GaussianBlur(f, (0, 0), 38)
    return Image.fromarray(np.clip(f * (1 - m) + soft * m, 0, 255).astype(np.uint8))

def word(im):
    a = cutout(im); b = box(a, 2); a = a.crop(b); s = min(460 / a.width, 460 / a.height); a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
    o = Image.new("RGBA", (512, 512), "#fcfaf2"); o.alpha_composite(a, ((512 - a.width) // 2, (512 - a.height) // 2)); return o.convert("RGB")

if __name__ == "__main__":
    kind, src, out = sys.argv[1:4]
    # folders are allowed for everything but heroes
    pairs = [(src, out)] if src.endswith(".png") else [(os.path.join(src, f), os.path.join(out, f[:-4] + ".webp")) for f in sorted(os.listdir(src)) if f.endswith(".png")]
    for s, o in pairs:
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(s): continue
        im = Image.open(s)
        if kind == "hero": a = cutout(im); a = a.crop(box(a)); save(a.resize((round(a.width * 900 / a.height), 900), Image.LANCZOS), o, 119)
        if kind == "world": save(world(im), o, 249, 88)
        if kind == "primer": save(im.convert("RGB"), o, 59)
        if kind == "word": save(word(im), o, 59)
