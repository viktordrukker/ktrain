"""Turn the glossy 3D emoji pictures into gouache-like ones that belong to the painted world.
Usage: python repaint.py <src dir> <out dir> [codepoint ...]
Steps: flatten the plastic shine (Kuwahara brush filter), calm the colours, add paper grain and a soft ink edge."""
import os, sys
import numpy as np, cv2
from PIL import Image

def kuwahara(img, r):
    """Oil/gouache brush look: every pixel takes the mean of its calmest neighbouring quadrant."""
    f = img.astype(np.float32); g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
    k = r + 1; best = None; out = None
    for ax, ay in ((r, r), (0, r), (r, 0), (0, 0)):
        kw = dict(ksize=(k, k), anchor=(ax, ay), borderType=cv2.BORDER_REFLECT)
        m = cv2.boxFilter(f, -1, **kw); mg = cv2.boxFilter(g, -1, **kw); v = cv2.boxFilter(g * g, -1, **kw) - mg * mg
        if best is None: best, out = v, m
        else:
            t = v < best; best = np.where(t, v, best); out = np.where(t[..., None], m, out)
    return np.clip(out, 0, 255).astype(np.uint8)

def noise(h, w, scale, rng):
    n = rng.standard_normal((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)

SKIN = {"1f467", "1f468", "1f469", "1f475", "1f476", "1f478", "1f44f", "1f447", "1f91d", "1f442"}  # emoji yellow -> natural skin

def repaint(im, seed, skin=False):
    rng = np.random.default_rng(seed)
    a = np.array(im.convert("RGBA")); al = a[..., 3].astype(np.float32) / 255; rgb = a[..., :3].copy()
    # extend colour under the transparent area so filters do not pull in black
    mask = (al < 0.5).astype(np.uint8)
    rgb = cv2.inpaint(rgb, mask, 6, cv2.INPAINT_TELEA) if mask.any() else rgb
    h, w = rgb.shape[:2]
    # wobble the drawing a little: a hand never draws a perfect curve
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = noise(h, w, 42, rng) * 2.2, noise(h, w, 42, rng) * 2.2
    rgb = cv2.remap(rgb, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); al = cv2.remap(al, xx + dx, yy + dy, cv2.INTER_LINEAR)
    rgb = kuwahara(kuwahara(rgb, 7), 4)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    if skin:
        y = np.clip((hsv[..., 1] - 70) / 60, 0, 1) * np.clip(1 - np.abs(hsv[..., 0] - 22) / 13, 0, 1) ** 0.5 * (hsv[..., 2] > 110)
        hsv[..., 0] = hsv[..., 0] * (1 - y) + 12 * y; hsv[..., 1] *= 1 - 0.46 * y
    hsv[..., 1] *= 0.74; v = hsv[..., 2] / 255; hsv[..., 2] = 255 * (0.13 + 0.83 * v)  # softer colour, no pure black or white
    f = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    f = f * np.array([1.0, 0.985, 0.94]) + np.array([4, 3, 0])  # warm daylight
    f *= (1 + 0.024 * noise(h, w, 26, rng) + 0.02 * noise(h, w, 9, rng))[..., None]  # uneven pigment
    f += (rng.standard_normal((h, w)) * 3.2)[..., None]
    # soft brown-ink contour, broken here and there
    e = cv2.morphologyEx((al * 255).astype(np.uint8), cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(np.float32) / 255
    lum = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (0, 0), 1.2).astype(np.float32)
    inner = np.clip((np.abs(cv2.Sobel(lum, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(lum, cv2.CV_32F, 0, 1)) - 70) / 260, 0, 1) * (al > 0.9)
    ink = np.clip(e * 0.62 + inner * 0.34, 0, 0.7) * np.clip(0.8 + 0.3 * noise(h, w, 30, rng), 0.35, 1)
    f = f * (1 - ink[..., None]) + np.array([84, 62, 58]) * ink[..., None]
    return Image.fromarray(np.dstack([np.clip(f, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8), "RGBA")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    names = [c + ".webp" for c in sys.argv[3:]] or sorted(f for f in os.listdir(src) if f.endswith(".webp"))
    for i, n in enumerate(names):
        repaint(Image.open(os.path.join(src, n)), sum(map(ord, n)), n[:-5] in SKIN).save(os.path.join(out, n), "WEBP", quality=84, method=6)
    print(len(names), "pictures repainted")
