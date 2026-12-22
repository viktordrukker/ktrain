"""From raw PNG to the files of the game.
python finish.py heroes <raw/mood> <out dir> <id,id>  cut out, 900 px high, under 120 KB; four moods share one outline and one frame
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

def cutout(im, m=None):
    im = im.convert("RGB"); a = (mask(im) if m is None else m).astype(np.float32) / 255; f = np.array(im).astype(np.float32)
    bg = np.median(np.concatenate([f[:6].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)]), 0)
    a = np.clip((a - 0.06) / 0.88, 0, 1)
    # take the grey of the studio wall out of the half-transparent edge
    rgb = np.where(a[..., None] > 0.02, (f - bg * (1 - a[..., None])) / np.maximum(a[..., None], 0.35), f)
    rgb = np.where(a[..., None] > 0.98, f, rgb)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")

WHITE = {"sky": [(470, 260, 640, 420), (170, 310, 290, 470)]}  # paper crane with cuff, books (x0, y0, x1, y1 in the raw picture)
def keep_white(im, m, areas):
    """White paper on a light-grey wall fools the cutter: take back what is lighter than the wall and touches the figure."""
    f = np.array(im.convert("RGB")).astype(np.int16); bg = np.median(f[:6].reshape(-1, 3), 0)
    near = cv2.dilate((m > 128).astype(np.uint8), np.ones((31, 31), np.uint8)); keep = np.zeros_like(near)
    for x0, y0, x1, y1 in areas: keep[y0:y1, x0:x1] = 1
    t = (((f.min(2) - bg.max() > 9) & (near > 0)) | (m > 128)).astype(np.uint8); t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, l, st, _ = cv2.connectedComponentsWithStats(1 - t, connectivity=4)
    for i in range(1, n):
        if st[i][4] < 900: t[l == i] = 1  # small closed gaps are shaded paper
    n, l, st, _ = cv2.connectedComponentsWithStats(t); t = np.isin(l, [i for i in range(1, n) if st[i][4] > 400]).astype(np.uint8)
    t = cv2.erode(t, np.ones((2, 2), np.uint8)) * keep * 255
    return np.maximum(m, cv2.GaussianBlur(t, (0, 0), 0.7))

def box(im, pad=6):
    a = np.array(im)[..., 3] > 40; n, l, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))
    keep = [s for s in st[1:] if s[4] > 150]
    return (max(0, min(s[0] for s in keep) - pad), max(0, min(s[1] for s in keep) - pad),
            min(im.width, max(s[0] + s[2] for s in keep) + pad), min(im.height, max(s[1] + s[3] for s in keep) + pad))

def calm_grain(a):
    """Paper grain eats the file size of the wide pictures; lines and colours stay."""
    if a.width < 700: return a
    f = np.array(a); f[..., :3] = cv2.bilateralFilter(f[..., :3].copy(), 5, 26, 2); f[f[..., 3] == 0] = 0; return Image.fromarray(f, "RGBA")

def save(im, path, kb, q=90):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    while True:
        b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6, alpha_quality=90)
        if b.tell() <= kb * 1000 or q <= 30: break
        q -= 4
    open(path, "wb").write(b.getvalue()); print(f"{path} {im.size} q{q} {b.tell()//1000} KB", flush=True)

# places where the model scribbled something like a signature: x0, y0, x1, y1 in the finished picture
SCRIBBLE = {"snow-land": [(1820, 1035, 1912, 1078)]}
# the same for thin dark strokes on something that must stay (a sheet on the wall, a paving stone)
STROKES = {"sound-land": [(316, 525, 345, 621), (1886, 457, 1920, 546), (1842, 1042, 1894, 1074)], "spark-land": [(1838, 1040, 1906, 1072)]}
# paper margins left by the model: part of the raw picture to use
CUT = {"spark-port": (54, 90, 1036, 1836)}
CALM = {"swift-land": 0.62}  # how much contrast goes from the button area, where 0.34 is too little
def world(im, name=""):
    if name in CUT: im = im.crop(CUT[name])
    w, h = (1920, 1080) if im.width > im.height else (1080, 1920)
    s = max(w / im.width, h / im.height)
    if s > 1.001: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; f = np.array(im.convert("RGB").crop((x, y, x + w, y + h))).astype(np.float32)
    # cards and buttons lie in the middle and below: there the contrast goes down softly, the hue stays
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w - .5, yy / h
    m = np.maximum(np.clip((v - .5) / .3, 0, 1), np.exp(-((u / .3) ** 2 + ((v - .55) / .24) ** 2)))[..., None] * CALM.get(name, 0.34)
    soft = cv2.GaussianBlur(f, (0, 0), 38)
    r = np.clip(f * (1 - m) + soft * m, 0, 255).astype(np.uint8)
    for x0, y0, x1, y1 in SCRIBBLE.get(name, []):
        k = np.zeros((h, w), np.float32); k[y0:y1, x0:x1] = 1; k = cv2.GaussianBlur(k, (0, 0), 4)[..., None]
        r = (r * (1 - k) + cv2.GaussianBlur(cv2.medianBlur(r, 31), (0, 0), 6) * k).astype(np.uint8)
    for x0, y0, x1, y1 in STROKES.get(name, []):
        k = np.zeros((h, w), np.float32); k[y0:y1, x0:x1] = 1; k = cv2.GaussianBlur(k, (0, 0), 1.2)[..., None]
        c = r[y0:y1, x0:x1]; c = cv2.GaussianBlur(cv2.morphologyEx(cv2.copyMakeBorder(c, 12, 12, 12, 12, cv2.BORDER_REFLECT), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), (0, 0), 2)[12:-12, 12:-12]
        n = r.copy(); n[y0:y1, x0:x1] = c; r = (r * (1 - k) + n * k).astype(np.uint8)
    return Image.fromarray(r)

def full_bleed(im):
    """Cuts off a strip of bare paper if the model left one round the painting, and always a few uneven pixels."""
    f = np.array(im.convert("RGB")).astype(np.int16); bare = (f.min(2) > 226) & (f.max(2) - f.min(2) < 22); n = f.shape[0]; c = []
    for b in (bare.mean(1), bare.mean(1)[::-1], bare.mean(0), bare.mean(0)[::-1]):
        k = 0
        if b[:5].mean() > 0.6:
            while k < n // 12 and b[k] > 0.3: k += 1
            k += 5
        c.append(max(k, 6))
    m = max(c) if max(c) > 6 else 6  # the same on every side keeps the subject in the middle
    return im.convert("RGB").crop((m, m, n - m, n - m)).resize((640, 640), Image.LANCZOS)

def word(im):
    a = cutout(im); b = box(a, 2); a = a.crop(b); s = min(460 / a.width, 460 / a.height); a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
    o = Image.new("RGBA", (512, 512), "#fcfaf2"); o.alpha_composite(a, ((512 - a.width) // 2, (512 - a.height) // 2)); return o.convert("RGB")

if __name__ == "__main__":
    kind, src, out = sys.argv[1:4]
    if kind == "heroes":
        for k in sys.argv[4].split(","):
            ims = {n: Image.open(f"{src}/{k}-{n}.png") for n in ("calm", "happy", "think", "cheer")}; m = mask(ims["calm"])
            if k in WHITE: m = keep_white(ims["calm"], m, WHITE[k])
            b = box(cutout(ims["calm"], m))
            for n, im in ims.items():
                a = cutout(im, m).crop(b); save(calm_grain(a.resize((round(a.width * 900 / a.height), 900), Image.LANCZOS)), f"{out}/{k}-{n}.webp", 119)
        sys.exit()
    # a folder or one picture
    pairs = [(src, out)] if src.endswith(".png") else [(os.path.join(src, f), os.path.join(out, f[:-4] + ".webp")) for f in sorted(os.listdir(src)) if f.endswith(".png")]
    for s, o in pairs:
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(s): continue
        im = Image.open(s)
        if kind == "world": save(world(im, os.path.basename(o)[:-5]), o, 249, 88)
        if kind == "primer": save(full_bleed(im), o, 59)
        if kind == "word": save(word(im), o, 59)
