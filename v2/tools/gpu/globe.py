"""A painted ball that really turns: the Earth and Aya's blue ball. North is up, the light comes from the left,
so the surface moves left to right (west to east): a place leaves the light on the right edge of the day side.
Coastlines: Natural Earth (public domain)."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 4096, 2048

def noise(w, h, cell, seed, wrap=True):
    r = np.random.default_rng(seed); n = r.random((h // cell + 3, w // cell)); n = np.hstack([n, n[:, :3]])
    im = Image.fromarray((n * 255).astype("uint8")).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im)[:h, :w] / 255.

def wash(seed): return sum(noise(W, H, c, seed + c) * a for c, a in ((512, .4), (128, .35), (32, .25))) - .5

def earth(geojson):
    m = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(m); P = lambda c: [((x + 180) / 360 * W * 2, (90 - y) / 180 * H * 2) for x, y, *_ in c]
    for f in json.load(open(geojson))["features"]:
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            d.polygon(P(poly[0]), fill=255)
            for hole in poly[1:]: d.polygon(P(hole), fill=0)
    land = np.asarray(m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))) / 255.
    land = np.clip((land - .5) * 3 + .5, 0, 1)[..., None]
    lat = np.abs(np.linspace(90, -90, H))[:, None]; lon = np.linspace(-180, 180, W)[None]; la = np.linspace(90, -90, H)[:, None]
    n = (wash(3) * np.clip((84 - lat) / 10, 0, 1))[..., None]; col = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    sea = col("#5f97b4") + n * 46; green = col("#86a765") + n * 60; sand = col("#d9bf86") + n * 40; ice = col("#f3f1ea") + n * 14
    b = lambda lo, la_, ro, ra, k=1.: np.exp(-(((lon - lo) / ro) ** 2 + ((la - la_) / ra) ** 2) ** 2) * k
    dry = np.clip(b(12, 23, 34, 11) + b(47, 25, 16, 12) + b(65, 40, 16, 8) + b(100, 42, 18, 6) + b(134, -25, 16, 9) + b(-109, 33, 9, 8) + b(20, -24, 7, 7), 0, 1)
    dry = np.clip(dry + (wash(9) * .5) * (dry > .05), 0, 1)[..., None]
    cold = np.clip((lat + wash(5) * 14 - 66) / 8, 0, 1)[..., None]
    ground = green * (1 - dry) + sand * dry; ground = ground * (1 - cold) + ice * cold
    t = sea * (1 - land) + ground * land
    pole = np.clip((lat + wash(6) * 8 - 80) / 4, 0, 1)[..., None]; t = t * (1 - pole) + ice * pole
    ink = np.asarray(Image.fromarray((land[..., 0] * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.6))) / 255.
    line = np.clip(1 - np.abs(ink - .5) * 3.2, 0, 1)[..., None] * .55; t = t * (1 - line) + col("#4f4a44") * line
    cl = np.clip((wash(21) * 1.2 + noise(W, H, 64, 77) * .5 - .43) * 3.2, 0, 1)[..., None] * .5; cl = cl * np.clip((76 - lat) / 14, 0, 1)[..., None]
    return np.clip(t * (1 - cl) + 250 * cl, 0, 255).astype("float32")

def ball(color="#a9c7d8"):
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float); return np.clip(np.ones((H, W, 1)) * c + wash(31)[..., None] * 26, 0, 255).astype("float32")

def dot(tex, lon, lat, r=4.5, color="#c4452f"):
    """a round spot on the ball: she follows it with her eyes"""
    la, lo = np.radians(np.linspace(90, -90, H))[:, None], np.radians(np.linspace(-180, 180, W))[None]; a, o = np.radians(lat), np.radians(lon)
    ang = np.degrees(np.arccos(np.clip(np.sin(la) * np.sin(a) + np.cos(la) * np.cos(a) * np.cos(lo - o), -1, 1)))
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float); m = np.clip((r - ang) / .4, 0, 1)[..., None]; ring = np.clip(1 - np.abs(ang - r) / .5, 0, 1)[..., None] * .7
    t = tex * (1 - m) + c * m; return (t * (1 - ring) + np.array([80, 40, 34.]) * ring).astype("float32")

def place(lon, lat, lon0, tilt=0.):
    """where a place is on the ball: x right, y up, z to us (unit radius)"""
    a, o = np.radians(lat), np.radians(lon - lon0); x, y, z = np.cos(a) * np.sin(o), np.sin(a), np.cos(a) * np.cos(o); t = np.radians(tilt)
    return x, y * np.cos(t) - z * np.sin(t), y * np.sin(t) + z * np.cos(t)

def render(tex, D, lon0, light=(-1, .10, .16), tilt=0., night=.34, warm=(255, 243, 214), cold=(70, 88, 140)):
    """RGBA picture of the ball, D pixels wide, longitude lon0 in the middle. Smaller lon0 later = the surface moves to the right."""
    n = D * 2; v = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(v, -v); R2 = X * X + Y * Y; Z = np.sqrt(np.clip(1 - R2, 0, 1)); t = np.radians(tilt)
    y, z = Y * np.cos(t) + Z * np.sin(t), -Y * np.sin(t) + Z * np.cos(t)
    lon = (np.degrees(np.arctan2(X, z)) + lon0 + 180) % 360; lat = np.degrees(np.arcsin(np.clip(y, -1, 1)))
    c = tex[np.clip(((90 - lat) / 180 * H).astype(int), 0, H - 1), (lon / 360 * W).astype(int) % W]
    L = np.array(light, float); L /= np.linalg.norm(L); d = X * L[0] + Y * L[1] + Z * L[2]
    k = np.clip(d / .34 + .5, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; form = (.80 + .20 * np.clip(d, 0, 1))[..., None]
    o = c * np.array(warm) / 255 * form * k + c * np.array(cold) / 255 * (night / .30) * .62 * (1 - k) + np.array(cold) * .16 * (1 - k)
    edge = np.clip((R2 - .955) / .045, 0, 1)[..., None] * .5; o = o * (1 - edge) + np.array([46, 50, 62.]) * edge
    a = np.clip((1 - np.sqrt(R2)) * n / 2, 0, 1) * 255
    return Image.fromarray(np.dstack([np.clip(o, 0, 255), a]).astype("uint8"), "RGBA").resize((D, D), Image.LANCZOS)
