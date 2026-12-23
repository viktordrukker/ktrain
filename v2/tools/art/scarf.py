"""The free end of the scarf becomes a picture of its own, and what it covered (jacket, trousers) is painted in under it.
  python tools/art/scarf.py   (Pillow, numpy, opencv; run from anywhere)
Writes public/assets/wind/<hero>-scarf.webp (the end alone), <hero>-<mood>.webp maps get red = "stays in front of the scarf",
and public/assets/heroes/<hero>-<mood>-bare[…].webp (the figure without it). A stretched picture tears; a layer bends."""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets")
S, OX, OY, BOX = 5, 130, 170, (130, 170, 310, 540)
# drawn over the enlarged cut-out (5x)
SCARF = [(352, 462), (420, 470), (500, 466), (584, 440), (612, 560), (642, 760), (658, 930), (672, 1100), (690, 1420), (706, 1642), (640, 1656), (600, 1674), (520, 1686), (470, 1684), (425, 1646), (380, 1580), (386, 1440), (380, 1280), (374, 1100), (374, 955), (392, 700), (372, 560)]
HAND = [(205, 985), (160, 960), (165, 850), (240, 790), (300, 715), (420, 700), (450, 735), (478, 790), (452, 832), (446, 900), (384, 958), (300, 985)]
ROLL = [(0, 60), (120, 40), (330, 215), (440, 220), (470, 90), (560, 160), (612, 215), (640, 300), (600, 420), (500, 464), (400, 470), (290, 450), (160, 380), (0, 270)]
HEM = [(384, 1511), (470, 1503), (570, 1488), (694, 1466)]     # where the jacket ends
BAND = [(356, 1401), (470, 1396), (590, 1380), (690, 1364)]    # its lower band
INK = (44, 34, 30)


def poly(size, pts, blur=0.0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m)


def line(im, pts, w, ink=INK):
    d = ImageDraw.Draw(im)
    d.line(pts, fill=ink, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=ink)


def cut(path):
    im = Image.open(path).convert("RGBA")
    c = im.crop(BOX)
    big = c.resize((c.width * S, c.height * S), Image.LANCZOS)
    return im, big


def bare(path, out):
    im, big = cut(path)
    size = big.size
    rgb = np.asarray(big.convert("RGB")).copy()
    hole = cv2.dilate(poly(size, SCARF), np.ones((13, 13), np.uint8))
    hand, roll = poly(size, HAND), poly(size, ROLL)
    hole[(hand > 0) | (roll > 0)] = 0
    small = lambda a: cv2.resize(a, (size[0] // S, size[1] // S), interpolation=cv2.INTER_AREA)
    below = poly(size, HEM + [(size[0], 1450), (size[0], size[1]), (0, size[1]), (0, 1520)])
    rng = np.random.default_rng(3)
    # cloth carries on from the middle of the painted cloth on both sides, not from its dark outlines
    yy = np.arange(size[1])
    jacket = np.zeros_like(rgb, float)
    left = np.array([rgb[max(0, y - 14):y + 14, 300:352].reshape(-1, 3).mean(0) if y > 1160 else (189, 146, 62) for y in yy])
    left = cv2.GaussianBlur(left.reshape(-1, 1, 3), (1, 181), 40).reshape(-1, 3)
    xs = np.linspace(0, 1, size[0])[None, :, None]
    fold = 1 - 0.16 * np.exp(-((xs - 0.56) / 0.03) ** 2) - 0.10 * np.exp(-((xs - 0.68) / 0.05) ** 2)
    jacket[:] = left[:, None, :] * fold * (1.03 - 0.2 * np.clip((xs - 0.4) / 0.4, 0, 1))
    green = np.asarray(big.convert("RGB"))[1700:1800, 480:640].reshape(-1, 3).mean(0)
    pants = np.ones_like(jacket) * green * (0.72 + 0.28 * np.clip((yy - 1480) / 200, 0, 1))[:, None, None]
    fill = np.where(below[..., None] > 0, pants, jacket)
    grain = cv2.resize(rng.normal(0, 1, (size[1] // S, size[0] // S)).astype(np.float32), size, interpolation=cv2.INTER_CUBIC)
    fill = np.clip(fill * (1 + np.where(below[..., None] > 0, 0.13, 0.06) * grain[..., None]), 0, 255)
    soft = cv2.GaussianBlur(hole, (0, 0), 2.2)[..., None] / 255.0
    pic = Image.fromarray((rgb * (1 - soft) + fill * soft).astype(np.uint8))
    inside = Image.new("RGB", size)
    inside.paste(pic)
    line(inside, HEM, 7)
    line(inside, BAND, 4, (92, 66, 30))
    line(inside, [(372, 470), (380, 700), (384, 960), (380, 1200), (384, 1508)], 5, (92, 66, 30))    # the edge of the opened jacket
    line(inside, [(694, 1466), (700, 1560), (707, 1660)], 7)                                             # the side of the trousers
    line(inside, [(446, 1512), (436, 1570), (418, 1640)], 5, (30, 48, 46))
    keep = Image.fromarray(cv2.GaussianBlur(cv2.dilate(hole, np.ones((5, 5), np.uint8)), (0, 0), 1.2))
    guard = Image.fromarray(np.maximum(hand, roll)).filter(ImageFilter.GaussianBlur(1.2))
    res = big.convert("RGB")
    res = Image.composite(inside, res, keep)
    res = Image.composite(big.convert("RGB"), res, guard)
    res.putalpha(big.getchannel("A"))    # the scarf was opaque, so the figure under it is whole
    im.paste(res.resize((size[0] // S, size[1] // S), Image.LANCZOS), BOX[:2])
    im.save(out, quality=92, method=6)
    return im


def scarf(path, out):
    im, big = cut(path)
    size = big.size
    rgb = np.asarray(big.convert("RGB")).astype(float)
    m = poly(size, SCARF)
    red = cv2.GaussianBlur((((rgb[..., 0] - rgb[..., 1]) > 14) * 255).astype(np.uint8), (0, 0), 2.5)
    red = cv2.dilate(red, np.ones((7, 7), np.uint8))
    a = m.astype(float)
    a[1452:] = a[1452:] * np.clip((red[1452:].astype(float) - 60) / 120, 0, 1)
    # what the hand hid is knitted on
    hid = ((poly(size, HAND) > 0) & (m > 0)).astype(np.uint8)
    hid = cv2.dilate(hid, np.ones((9, 9), np.uint8))
    moved = np.roll(rgb, -330, axis=0)   # the same rows of stitches a little lower
    k = cv2.GaussianBlur(hid * 255, (0, 0), 2)[..., None] / 255.0
    rgb = rgb * (1 - k) + moved * k
    a = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.8)))
    pic = Image.fromarray(rgb.astype(np.uint8)).convert("RGB")
    pic.putalpha(Image.fromarray(a))
    full = Image.new("RGBA", im.size, (150, 70, 50, 0))
    full.paste(pic.resize((size[0] // S, size[1] // S), Image.LANCZOS), BOX[:2])
    full.save(out, quality=92, method=6)
    return full


def front(path):
    """red of the wind map: the hand and the roll round the neck stay in front of the hanging end"""
    im = Image.open(path).convert("RGB")
    W, H = im.size
    r = Image.new("L", (438 * S, 900 * S), 0)
    d = ImageDraw.Draw(r)
    for p in (HAND, ROLL):
        d.polygon([(x + OX * S, y + OY * S) for x, y in p], fill=255)
    r = r.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.LANCZOS)
    _, g, b = im.split()
    # the cloth that lay under the scarf hangs still
    Image.merge("RGB", (r, g, b)).save(path, lossless=True)


if __name__ == "__main__":
    h = "sky"
    scarf(f"{PUB}/heroes/{h}-calm.webp", f"{PUB}/wind/{h}-scarf.webp")
    for mood in ("calm", "happy", "cheer", "think", "calm-half", "calm-shut"):
        bare(f"{PUB}/heroes/{h}-{mood}.webp", f"{PUB}/heroes/{h}-{mood}-bare.webp")
    for mood in ("calm", "happy", "cheer", "think"):
        if os.path.exists(f"{PUB}/wind/{h}-{mood}.webp"):
            front(f"{PUB}/wind/{h}-{mood}.webp")
