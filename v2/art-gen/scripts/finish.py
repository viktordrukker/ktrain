"""From raw PNG to the files of the game.
python finish.py heroes <raw/mood> <out dir> <id,id>  cut out, 900 px high, under 120 KB; four moods share one outline and one frame
python finish.py world <raw.png> <out.webp>   exact size, calm middle and lower third, under 250 KB
python finish.py primer <raw.png> <out.webp>  640x640, under 60 KB
python finish.py word  <raw.png> <out.webp>   512x512 on #fcfaf2"""
import io, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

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

# tails that the animal does not have: outline of the part to paint over, in the finished 512 px picture
TAIL = {"1f428": [(394.8, 396.9), (393.2, 403.4), (391.1, 410.5), (385.9, 420.9), (376.7, 433.0), (366.0, 442.1), (356.0, 447.4), (353.1, 449.7), (359.7, 456.5), (362.3, 463.6), (362.3, 471.5), (358.1, 484.6), (467.5, 484.6), (467.5, 396.9)], "1f43c": [(419.1, 391.6), (417.8, 398.2), (416.8, 405.2), (413.6, 415.7), (409.7, 426.2), (404.5, 436.6), (399.5, 443.5), (397.4, 447.1), (404.7, 457.1), (467.5, 457.1), (467.5, 391.6)]}
SMOOTH = {"1f436": [(203, 393, 224, 422)], "1f40e": [(300, 205, 318, 228)], "1f69c": [(411, 299, 430, 316), (438, 297, 451, 316)]}  # a scribble in the fur
SOLID = ("1f411", "1f4d6", "26bd", "1f370")
FLOOD = ("1fa99", "1f3a0")  # the cutter spoils these: take away only what is joined to the plain edge of the picture
def flood(im, t=7):
    r = np.array(im.convert("RGB")); h, w = r.shape[:2]; g = cv2.GaussianBlur(r, (0, 0), 0.8); m = np.zeros((h + 2, w + 2), np.uint8)
    for x, y in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)): cv2.floodFill(g.copy(), m, (x, y), 0, (t,) * 3, (t,) * 3, cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 4)
    f = (m[1:-1, 1:-1] == 0).astype(np.uint8); f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, l, st, _ = cv2.connectedComponentsWithStats(f); f = np.isin(l, [i for i in range(1, n) if st[i, 4] > 300]).astype(np.uint8) * 255
    return Image.fromarray(np.dstack([r, cv2.GaussianBlur(cv2.erode(f, np.ones((3, 3), np.uint8)), (0, 0), 0.7)]))
# fake lettering, plates and badges: filled with the colour around them
PLAIN = {"1f415": [[(280, 288), (309, 266), (334, 266), (329, 276), (312, 306), (280, 309)]], "1f69c": [[(424.5, 209), (438.5, 208), (438, 223), (431, 225.5), (425, 222)]], "1f3e1": [[(204.5, 284.5), (214.5, 284.5), (214.5, 297), (204.5, 297)]], "1f681": [[(329, 263), (367, 261), (368, 272), (329, 276)]], '1f697': [[(59.9, 304.7), (93.2, 310.3), (92.7, 326.0), (59.4, 320.9)]], '1f68c': [[(82.6, 324.9), (106.4, 325.5), (105.9, 337.1), (82.6, 336.6)], [(89.7, 306.3), (91.2, 301.2), (95.3, 299.2), (99.8, 301.2), (101.8, 306.3), (99.8, 311.3), (95.3, 313.3), (91.2, 311.3)]], '1f682': [[(453.0, 250.0), (466.7, 250.0), (466.7, 263.1), (453.0, 263.1)], [(372.7, 251.0), (386.4, 251.0), (386.4, 261.1), (372.7, 261.1)]], '1f9c3': [[(300.6, 404.2), (350.1, 366.4), (350.1, 427.0), (300.6, 468.9)]], '1f6b2': [[(274.9, 273.9), (319.4, 231.5), (324.4, 236.6), (280.0, 280.0)], [(198.2, 206.8), (203.7, 206.8), (218.4, 254.2), (212.8, 255.3)]]}
NEAR = {"1f415": [(309, 326)], '1f9c3': [(322, 362)], '1f6b2': [(267, 290), (221, 266)], '1f681': [(322, 272)]}  # where to take the colour, when the spot itself is a bad sample
def word(im, name=""):
    a = flood(im) if name in FLOOD else cutout(im)
    if name in SOLID:  # white wool, pages or cream that the cutter took for background
        m = (np.array(a)[..., 3] > 128).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        f = cv2.drawContours(np.zeros_like(m), [max(c, key=cv2.contourArea)], -1, 255, -1); r = np.array(im.convert("RGB").resize(a.size)); a = Image.fromarray(np.dstack([r, np.maximum(cv2.erode(f, np.ones((5, 5), np.uint8)), np.array(a)[..., 3])]))
    b = box(a, 2); a = a.crop(b); s = min(460 / a.width, 460 / a.height); a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
    o = Image.new("RGBA", (512, 512), "#fcfaf2"); o.alpha_composite(a, ((512 - a.width) // 2, (512 - a.height) // 2)); o = o.convert("RGB")
    if name in TAIL:
        m = Image.new("L", (2048, 2048)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in TAIL[name]], fill=255); o.paste("#fcfaf2", (0, 0), m.resize((512, 512), Image.LANCZOS))
    for i, q in enumerate(PLAIN.get(name, [])):
        m = Image.new("L", (2048, 2048)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in q], fill=255); m = m.resize((512, 512), Image.LANCZOS)
        r = np.array(o)[np.array(m) > 200]; g = r.mean(1); r = r[(g >= np.percentile(g, 40)) & (g <= np.percentile(g, 75))]
        if name in NEAR: x, y = NEAR[name][i]; r = np.array(o)[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3)
        o.paste(tuple(int(v) for v in np.median(r, 0)), (0, 0), m)
    if name in SMOOTH:
        r = np.array(o); m = np.zeros((512, 512), np.uint8); c = cv2.cvtColor(r, cv2.COLOR_RGB2GRAY)
        for x0, y0, x1, y1 in SMOOTH[name]: m[y0:y1, x0:x1] = (cv2.morphologyEx(c, cv2.MORPH_BLACKHAT, np.ones((13, 13), np.uint8))[y0:y1, x0:x1] > 14) * 255
        o = Image.fromarray(cv2.inpaint(r, cv2.dilate(m, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA))
    return o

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
        if kind == "word": save(word(im, os.path.basename(o)[:-5]), o, 59)
