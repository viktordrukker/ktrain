"""Every shot of the films as a function of time: SHOTS["house/walls"](t) -> picture at second t. Layers and geometry only, nothing is invented by a model here:
the order of building, the light and the direction of turning are exact. Pictures: v2/media/film/<film>/parts (painted by film_paint.py)."""
import functools, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import globe
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(f"{HERE}/../../media/film"); W, H = 1280, 720; INK = (52, 44, 42, 255)
once = functools.lru_cache(None)
ease = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., (t - a) / (b - a))))
part = once(lambda n: Image.open(f"{P}/{n}.webp").convert("RGBA"))

def camera(im, z=1.03, x=.5, y=.5):
    """a crop of the picture: z is the zoom, x and y the middle. Sub-pixel, so slow moves do not tremble"""
    w, h = im.width / z, im.height / z; cx, cy = min(max(x * im.width, w / 2), im.width - w / 2), min(max(y * im.height, h / 2), im.height - h / 2)
    return im.convert("RGB").resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

def drift(im, t, sec=5.5, z=(1.03, 1.09), a=(.5, .5), b=(.5, .5)):
    k = .5 - .5 * math.cos(math.pi * min(1, t / sec)); return camera(im, z[0] + (z[1] - z[0]) * k, a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

@once
def sprite(n, holes=()):
    """a figure from a white sheet: the white that touches the border goes away, and the closed white spots listed in holes too"""
    im = Image.open(f"{P}/{n}.webp").convert("RGB"); b = Image.new("RGB", (im.width + 4, im.height + 4), "white"); b.paste(im, (2, 2))
    [ImageDraw.floodfill(b, q, (255, 0, 255), thresh=60) for q in ((0, 0), *holes)]; a = np.asarray(b); m = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    m = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)); o = Image.new("RGBA", b.size); o.paste(im, (2, 2)); o.putalpha(m); return o.crop(m.getbbox())

def fit(im, h): return im.resize((round(im.width * h / im.height), round(h)), Image.LANCZOS)

@once
def wash(w, h, color, seed, amp=34):
    c = np.array(color, float); n = globe.noise(max(w, 256) // 64 * 64 + 64, h + 64, 64, seed) * .6 + globe.noise(max(w, 256) // 64 * 64 + 64, h + 64, 16, seed + 1) * .4
    return Image.fromarray(np.clip(c + (n[:h, :w, None] - .5) * amp, 0, 255).astype("uint8")).convert("RGBA")

def slab_of(w, h, color, seed, dots=0):
    im = wash(w, h, color, seed).copy(); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(dots): x, y = r.integers(8, w - 10), r.integers(6, max(7, h - 8)); s = int(r.integers(1, 4)); d.ellipse((x, y, x + s, y + s), fill=tuple(int(c * .78) for c in color) + (255,))
    d.rectangle((0, 0, w - 1, h - 1), outline=INK, width=2); return im

# ---------- the house: all parts come from one painted front view, so it is the same house in every shot
S = .68; X0 = 640 - round(783 * S / 2); TOP = 528                                                          # left edge of the wall, top of the foundation
ww, wh = round(783 * S), round(298 * S); SL = 20; WY = TOP - wh; SY = WY - SL                                # wall, slab
FX, FW, FB = X0 - 22, ww + 44, 664                                                                          # foundation: wider than the wall
PX, PW, PB = FX - 26, FW + 52, FB + 6                                                                       # pit
HOLES = [(103, 46, 236, 181), (311, 44, 454, 298), (531, 46, 668, 181)]                                      # window, door, window in the painted wall
crop = lambda box: sprite_front().crop(box).resize((round((box[2] - box[0]) * S), round((box[3] - box[1]) * S)), Image.LANCZOS)
@once
def sprite_front(): return Image.open(f"{P}/house/parts/front.webp").convert("RGBA")
@once
def wall_full(): return crop((248, 350, 1031, 648))
@once
def wall_open():
    im = wall_full().copy(); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in HOLES:
        b = [round(v * S) for v in (x0, y0, x1, y1)]; im.paste(wash(b[2] - b[0], b[3] - b[1], (74, 58, 50), 5, 20), b[:2]); d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), outline=INK, width=2)
    return im
@once
def roof():
    im = sprite_front().crop((168, 92, 1118, 351)); r = im.convert("RGB"); ImageDraw.floodfill(r, (0, 0), (255, 0, 255), thresh=40)
    for q in ((im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)): ImageDraw.floodfill(r, q, (255, 0, 255), thresh=40)
    a = np.asarray(r); m = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)); im.putalpha(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.7)))
    return im.resize((round(im.width * S), round(im.height * S)), Image.LANCZOS)
RX = X0 - round(80 * S)
@once
def base_block(): return slab_of(FW, FB - TOP, (176, 176, 172), 11, 90)
@once
def slab(): return slab_of(ww + 30, SL, (186, 186, 182), 12, 24)
@once
def pit_im():
    im = wash(PW, PB - 534, (104, 74, 56), 21, 26).copy(); d = ImageDraw.Draw(im); w, h = im.size
    d.rectangle((0, 0, 14, h), fill=(88, 61, 47, 255)); d.rectangle((w - 15, 0, w, h), fill=(88, 61, 47, 255)); d.rectangle((0, h - 10, w, h), fill=(82, 57, 44, 255))
    r = np.random.default_rng(4)
    for _ in range(26): x, y = r.integers(24, w - 40), r.integers(10, h - 20); d.line((x, y, x + int(r.integers(6, 18)), y + int(r.integers(-2, 3))), fill=(70, 48, 38, 255), width=1)
    d.line([(1, 0), (1, h - 2), (w - 2, h - 2), (w - 2, 0)], fill=INK, width=3); return im
@once
def plate():
    """the torn edge of the watercolour on the left and on the right is covered with its own mirror"""
    a = np.array(part("house/parts/plate")); n = 18; a[:, :n] = a[:, n:2 * n][:, ::-1]; a[:, -n:] = a[:, -2 * n:-n][:, ::-1]; return Image.fromarray(a)

def dig(im, k=1.):
    """the pit gets deeper: k from 0 to 1"""
    p = pit_im(); h = round(p.height * k)
    if h > 4:
        q = p.crop((0, 0, p.width, h)); q.paste(p.crop((0, p.height - 12, p.width, p.height)), (0, h - 12)) if h > 12 else None; im.paste(q, (PX, 534))

def build(base=0., wall=0., slab_dy=None, roof_dy=None, windows=0., light=0., pit=1.):
    im = plate().copy()
    if pit > 0: dig(im, pit)
    if base > 0:
        h = round((FB - TOP) * base); b = base_block(); q = b.crop((0, b.height - h, b.width, b.height)); ImageDraw.Draw(q).line((0, 0, q.width, 0), fill=INK, width=2); im.paste(q, (FX, FB - h))
        if base >= 1:                                                                                       # the gap beside the ready foundation is filled with soil
            for x, w in ((PX, FX - PX), (FX + FW, PX + PW - FX - FW)):
                s = plate().crop((PX - 40, 534, PX - 40 + w, PB + 2)); im.paste(s, (x, 534))
    if wall > 0:                                                                                            # bricks: row after row, 19 rows
        rows = 19; full = wall * rows; r = int(full); rh = wh / rows; w = wall_open(); y = wh - round(r * rh); im.paste(w.crop((0, y, ww, wh)), (X0, TOP - (wh - y)))
        if r < rows and full > r:
            y2 = wh - round((r + 1) * rh); im.paste(w.crop((0, y2, round(ww * (full - r)), y)), (X0, TOP - (wh - y2)))
        if wall < 1: ImageDraw.Draw(im).line((X0, TOP - (wh - y), X0 + ww - 1, TOP - (wh - y)), fill=INK, width=1)
    if windows > 0:
        f, o = wall_full(), wall_open(); q = Image.blend(o, f, windows) if windows < 1 else f; im.paste(q, (X0, WY))
    if light > 0:
        g = Image.new("RGBA", (W, H), (255, 206, 110, 0)); m = Image.new("L", (W, H)); d = ImageDraw.Draw(m)
        for x0, y0, x1, y1 in (HOLES[0], HOLES[2]):
            for i in (0, 1):
                for j in (0, 1):                                                                            # four panes
                    a = X0 + (x0 + 23 + i * 51) * S, WY + (y0 + 20 + j * 51) * S; d.rectangle((*a, a[0] + 42 * S, a[1] + 42 * S), fill=round(205 * light))
        im.paste(g.convert("RGB"), (0, 0), m); m = m.filter(ImageFilter.GaussianBlur(26)); im.paste((255, 214, 130), (0, 0), m.point(lambda v: v * .8))
    if slab_dy is not None:
        sx, sy = X0 - 15, SY - round(slab_dy); im.paste(slab(), (sx, sy))
    if roof_dy is not None: r = roof(); im.alpha_composite(r, (RX, max(0, SY - r.height + 5 - round(roof_dy)))) if SY - r.height + 5 - roof_dy >= 0 else im.alpha_composite(r.crop((0, round(roof_dy) - (SY - r.height + 5), r.width, r.height)), (RX, 0))
    return im

def ropes(im, y, on=1.):
    """hook and ropes of the crane that is above the picture"""
    if on <= 0: return im
    o = Image.new("RGBA", im.size); d = ImageDraw.Draw(o); a = round(255 * on); c = (60, 52, 48, a); top = y - 96
    d.line((640, -5, 640, top), fill=c, width=3); d.line((640, top + 22, X0 + 30, y), fill=c, width=2); d.line((640, top + 22, X0 + ww - 30, y), fill=c, width=2)
    d.rounded_rectangle((626, top - 14, 654, top + 12), 5, fill=(217, 164, 52, a), outline=c, width=2); d.arc((631, top + 8, 649, top + 28), -60, 200, fill=c, width=4); im.alpha_composite(o); return im

def shift(im, sky):
    """time of day: multiply by a colour"""
    return ImageChops.multiply(im.convert("RGB"), Image.new("RGB", im.size, sky)).convert("RGBA")

@once
def drops(): r = np.random.default_rng(7); return [(r.random(), r.random(), .8 + .4 * r.random()) for _ in range(150)]
def rain(im, t, k):
    """soft slanted rain; it does not fall under the roof"""
    if k <= 0: return im
    o = Image.new("RGBA", im.size); d = ImageDraw.Draw(o); rt = SY - roof().height + 5
    for x, y, v in drops():
        yy = (y + t * .55 * v) % 1.05 * 560 - 30; xx = x * 1330 - yy * .06 - 10
        if X0 - 40 < xx < X0 + ww + 40 and yy > rt + 40: continue
        d.line((xx, yy, xx - 1.6, yy + 17), fill=(92, 122, 150, round(150 * k)), width=2)
    im.alpha_composite(o); return im

def over(im, s, x, y):
    """lays the sprite with its left top corner in x, y; parts of a pixel count, so slow figures do not tremble"""
    fx, fy = x - math.floor(x), y - math.floor(y); x, y = math.floor(x), math.floor(y)
    if .04 < fx < .96 or .04 < fy < .96:
        q = Image.new("RGBA", (s.width + 2, s.height + 2)); q.paste(s, (1, 1)); a = np.asarray(q, "float32").copy(); a[..., :3] *= a[..., 3:] / 255
        a = a * (1 - fx) + np.roll(a, 1, 1) * fx; a = a * (1 - fy) + np.roll(a, 1, 0) * fy; a[..., :3] /= np.maximum(a[..., 3:], 1e-3) / 255; s = Image.fromarray(a.clip(0, 255).round().astype("uint8")); x, y = x - 1, y - 1
    else: x, y = round(x + fx), round(y + fy)
    cx, cy = max(0, -x), max(0, -y)
    if cx < s.width and cy < s.height and x < im.width and y < im.height: im.alpha_composite(s.crop((cx, cy, s.width, s.height)), (max(0, x), max(0, y)))
    return im

def place(im, s, x, foot, shade=.22):
    """a figure standing on the grass"""
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).ellipse((x - s.width * .42, foot - 9, x + s.width * .5, foot + 9), fill=(40, 60, 30, round(255 * shade))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5))); return over(im, s, x - s.width / 2, foot - s.height)

@once
def digger(): return fit(sprite("house/parts/digger"), 150)
def heap(im, k):
    """the soil from the pit"""
    if k <= 0: return
    w, h = 230, 74 * k; x, y = 176, 538; bump = lambda i: 1 + .07 * math.sin(i * 1.7) + .05 * math.sin(i * .9 + 1)
    pts = [(x - w / 2 + w * i / 60, y - h * math.sin(math.pi * i / 60) ** 1.3 * bump(i / 3)) for i in range(61)]
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(pts, fill=255); im.paste(wash(W, H, (128, 92, 66), 33, 50), (0, 0), m); ImageDraw.Draw(im).line(pts, fill=INK, width=2, joint="curve")

def h_pit(t):
    k = ease(t, .5, 3.6); im = build(pit=k); heap(im, k); d = digger(); place(im, d, 176 + 150 + 3 * math.sin(t * 1.6), 540); return drift(im, t, z=(1.05, 1.08), a=(.47, .55), b=(.5, .55))
def h_base(t): return drift(build(base=ease(t, .5, 3.4)), t, z=(1.10, 1.06), a=(.5, .7), b=(.5, .6))
def h_walls(t): return drift(build(base=1, wall=min(1, max(0, (t - .5) / 3.2))), t, z=(1.06, 1.04), a=(.5, .6), b=(.5, .55))
def h_slab(t):
    dy = 230 * (1 - ease(t, .4, 3.3)); im = build(base=1, wall=1, slab_dy=dy); return drift(ropes(im, SY - dy, 1 - ease(t, 3.7, 4.5)), t, z=(1.04, 1.04))
def h_roof(t):
    dy = 210 * (1 - ease(t, .3, 2.0)); g = ease(t, 1.9, 2.9); im = build(base=1, wall=1, slab_dy=0, roof_dy=dy); c = tuple(round(255 - (255 - v) * g) for v in (206, 214, 222)); return drift(rain(shift(im, c), t, g), t, z=(1.04, 1.04))
def h_windows(t): return drift(build(base=1, wall=1, slab_dy=0, roof_dy=0, windows=ease(t, .7, 2.6)), t, z=(1.04, 1.10), b=(.5, .52))
@once
def h_ready(): im = shift(build(base=1, wall=1, slab_dy=0, roof_dy=0, windows=1), (255, 236, 208)); return im
def h_done(t):
    k = ease(t, .8, 2.4); im = shift(build(base=1, wall=1, slab_dy=0, roof_dy=0, windows=1, light=k), (255, 238, 212)); place(im, fit(sprite("house/parts/aya"), 262), 236, 546); return drift(im, t, z=(1.08, 1.03), a=(.46, .55), b=(.5, .5))
def h_tilt(t): return drift(part("house/parts/tilt"), t, z=(1.09, 1.03), a=(.5, .3), b=(.5, .4))


# ---------- day and night. The lamp and the Sun are on the left; everything turns from left to right, as the Earth does when north is up
HOME = (69, 41)                                                                                             # a little house on the Earth
@once
def tex(n): return globe.earth(f"{HERE}/ne_50m_land.geojson") if n == "earth" else globe.dot(globe.ball(), 0, 12, 9)
@once
def tiny(): return fit(sprite("house/parts/front"), 46)
def picture(n): return part("daynight/parts/" + n).copy()

def ball_on(im, name, D, cx, cy, lon0, tilt, home=False, light=(-1, .10, .16)):
    im.alpha_composite(globe.render(tex(name), D, lon0, light=light, tilt=tilt, **({} if name == "earth" else dict(cold=(96, 84, 92)))), (round(cx - D / 2), round(cy - D / 2)))
    if home:
        x, y, z = globe.place(*HOME, lon0, tilt)
        if z > 0:
            L = np.array(light, float); L /= np.linalg.norm(L); k = min(1, max(0, (x * L[0] + y * L[1] + z * L[2]) / .34 + .5)); q = tiny(); c = tuple(round(v * k + n * (1 - k)) for v, n in ((255, 120), (255, 130), (255, 175)))
            a = q.getchannel("A").point(lambda v: v * min(1, z * 4)); q = ImageChops.multiply(q.convert("RGB"), Image.new("RGB", q.size, c)).convert("RGBA")
            if k < .5:                                                                                      # at night there is light in the windows
                d = ImageDraw.Draw(q); f = q.width / sprite("house/parts/front").width
                for wx in (205, 632): d.rectangle(((wx - 14) * f, 312 * f, (wx + 88) * f, 408 * f), fill=(255, 214, 120, 255))
            q.putalpha(a); over(im, q, cx + x * D / 2 - q.width / 2, cy - y * D / 2 - q.height + 4)
    return im

BX, BY, BD = 720, 356, 380
def stand(im):
    sh = Image.new("RGBA", im.size); d = ImageDraw.Draw(sh); d.ellipse((BX - 60, BY + BD / 2 + 24, BX + 330, BY + BD / 2 + 60), fill=(12, 8, 10, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im); y = BY + BD / 2; d.polygon([(BX - 62, y - 22), (BX + 62, y - 22), (BX + 44, y + 40), (BX - 44, y + 40)], fill=(112, 74, 48, 255), outline=INK, width=3); d.polygon([(BX + 8, y - 22), (BX + 61, y - 22), (BX + 43, y + 39), (BX + 14, y + 39)], fill=(74, 48, 36, 255)); return im
def d_ball(lon0): return ball_on(stand(picture("room")), "ball", BD, BX, BY, lon0, 8)
def d_half(t): return drift(d_ball(52), t, z=(1.03, 1.08), a=(.5, .5), b=(.55, .5))
def d_turn(t): return camera(d_ball(52 - 112 * ease(t, .8, 4.8)), 1.08, .55, .5)
GX, GY, GD = 700, 360, 520
def d_earth(t): return drift(ball_on(picture("space"), "earth", GD, GX, GY, 150 - 7 * t, 18), t, z=(1.03, 1.05))
def d_spin(t): return camera(ball_on(picture("space"), "earth", GD, GX, GY, HOME[0] + 46 - 100 * ease(t, .6, 5.0), 18, home=True), 1.05)
def d_lamp(t): return drift(picture("lamp"), t, z=(1.03, 1.08))
def d_day(t): return drift(picture("day"), t, z=(1.04, 1.09))
def d_night(t): return drift(picture("night"), t, z=(1.09, 1.04))
def d_morning(t): return drift(picture("morning"), t, z=(1.04, 1.08))

SHOTS = {"house/tilt": h_tilt, "house/pit": h_pit, "house/base": h_base, "house/walls": h_walls, "house/slab": h_slab, "house/roof": h_roof, "house/windows": h_windows, "house/done": h_done,
         "daynight/lamp": d_lamp, "daynight/half": d_half, "daynight/turn": d_turn, "daynight/earth": d_earth, "daynight/day": d_day, "daynight/spin": d_spin, "daynight/night": d_night, "daynight/morning": d_morning}
POSTER = {"house": "done", "daynight": "earth"}
CALM = " Hand-drawn anime with ink outlines and watercolour. Locked camera, very slow gentle motion, everything keeps its shape."
AI = {
 "house/tilt": "The girl blinks and slowly tilts her head a little while looking at the leaning toy house. Her hair and the grass move slightly in a light wind. The toy house does not move." + CALM,
 "house/done": "The girl stands still, blinks and smiles. Her hair, her scarf and the grass move slightly in a light evening wind. The house does not move." + CALM,
 "daynight/lamp": "The girl blinks and looks from the lamp to the ball in her hands. She holds the ball still. The lamp shines steadily." + CALM,
 "daynight/day": "Clouds drift slowly to the right, the grass moves in a light wind. The house does not move." + CALM,
 "daynight/night": "The grass moves in a light night wind, the light in the windows is steady. The house and the stars do not move." + CALM,
 "daynight/morning": "The girl stands still and looks at the rising sun, her hair and scarf move slightly in the wind, the light slowly gets warmer. The house does not move." + CALM,
}

# other films live in shots_<film>.py and bring SHOTS, POSTER and AI of their own
import glob as _g, importlib, sys as _s
_s.modules.setdefault("scenes", _s.modules[__name__])
for _f in sorted(_g.glob(f"{HERE}/shots_*.py")):
    _m = importlib.import_module(os.path.basename(_f)[:-3]); SHOTS.update(_m.SHOTS); POSTER.update(_m.POSTER); AI.update({k: v + CALM for k, v in _m.AI.items()})
