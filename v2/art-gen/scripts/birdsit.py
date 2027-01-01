"""The model bird of each kind, put together from two paintings of the same pose: <bird>-sit-41.png.   python birdsit.py <work dir>"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from birdcut import cut
CLAW = {"chick": [(404, 683), (406, 708), (461, 675)], "dove": [(499, 656), (465, 669)], "duck": [(424, 701), (409, 710), (444, 674)], "goose": [(430, 707), (411, 715), (444, 676)]}
W = sys.argv[1]; R = lambda b, s: np.asarray(Image.open(f"{W}/raw/{b}-sit-{s}.png").convert("RGB")).astype(np.float32); flat = np.array((200, 168, 240), np.float32)
for b, feet, k in (("duck", 540, .35), ("chick", 610, .5), ("goose", 590, 1), ("dove", 768, 1)):
    A, B = R(b, 11), R(b, 31); e = cv2.findTransformECC(cv2.cvtColor(A, cv2.COLOR_RGB2GRAY) / 255, cv2.cvtColor(B, cv2.COLOR_RGB2GRAY) / 255, np.eye(2, 3, dtype=np.float32), cv2.MOTION_TRANSLATION)
    B = cv2.warpAffine(B, e[1], (768, 768), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); print(b, e[0], e[1][:, 2])
    w = np.clip((feet + 8 - np.mgrid[:768, :768][0]) / 16, 0, 1)[..., None] * k; f = A * (1 - w) + B * w
    p = cut(f.round().astype(np.uint8)).astype(np.float32); a = p[..., 3:] / 255; o = Image.fromarray((p[..., :3] * a + flat * (1 - a)).round().astype(np.uint8)); d = ImageDraw.Draw(o)
    for x, y in CLAW[b]: d.ellipse((x - 2, y - 5, x + 8, y + 5), fill=(200, 168, 240))
    o.save(f"{W}/raw/{b}-sit-41.png"); ys, xs = np.where(a[..., 0] > .2); q = 24; o = o.crop((xs.min() - q, ys.min() - q, xs.max() + q, ys.max() + q)); s = 576 / max(o.size); o.resize((round(o.width * s / 16) * 16, round(o.height * s / 16) * 16), Image.LANCZOS).save(f"{W}/birds-in/{b}-ref.png")
