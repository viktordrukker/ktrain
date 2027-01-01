"""The big sister draws in an album that she holds up in front of her, its cover to us; above its edge the pencil moves. In the game the portrait is cut at the shoulders, so the album stands high.
python sisteralbum.py <work dir>   (raw/s-cheer.png: the same bust, both hands before the chest; the album covers them)"""
import json, os, sys
from PIL import Image, ImageDraw
W = os.path.abspath(sys.argv[1]); S = 3; im = Image.open(f"{W}/raw/s-cheer.png").convert("RGB"); w, h = im.size; im = im.resize((w * S, h * S), 3); d = ImageDraw.Draw(im); q = lambda P: [(x * S, y * S) for x, y in P]; INK = (62, 48, 42); SK = (250, 216, 190)
def limb(P, r, c):
    for k, col in ((r + 2, INK), (r, c)):
        for a, b in zip(P, P[1:]): d.line(q([a, b]), fill=col, width=int(2 * k * S))
        for a, b in P: d.ellipse([(a - k) * S, (b - k) * S, (a + k) * S, (b + k) * S], fill=col)
d.line(q([(352, 452), (316, 560)]), fill=INK, width=17 * S); d.line(q([(351, 455), (316, 560)]), fill=(206, 156, 84), width=12 * S)   # pencil, fingers behind the edge
for a in ([(372, 548), (356, 512), (334, 506)], [(390, 556), (376, 530), (352, 524)], [(404, 560), (396, 544), (372, 540)]): limb(a, 11, SK)
d.polygon(q([(112, 594), (398, 530), (404, 540), (120, 606)]), fill=(250, 243, 224), outline=INK, width=2 * S)   # pages
d.polygon(q([(108, 606), (408, 540), (492, 838), (190, 912)]), fill=(104, 132, 72), outline=INK, width=4 * S); d.polygon(q([(108, 606), (136, 600), (220, 905), (190, 912)]), fill=(86, 110, 62), outline=INK, width=2 * S)
for k in range(4): x, y = 142 + 9 * k, 742 + 31 * k; limb([(x - 16, y + 2), (x + 34, y - 8)], 13, SK)
im.resize((w, h), 3).save(f"{W}/in/s-album.png")
T = ("This is an unfinished portrait of a kind young woman who holds an open drawing album up in front of her and draws in it. We see the back of the album: a plain moss-green linen cover, and behind its upper edge a thin line of cream pages. Her head, hair, neck and clothes are finished and stay exactly as they are. The flat coloured parts are still a rough sketch: paint them as finished parts of the same drawing, exactly in place, with the same thin dark pencil lines and gouache colours: the linen album cover with a darker spine, "
 "the fingers of the hand at the left that hold the album at its edge, and above the upper edge the fingers of the other hand with a short wooden pencil, that is drawing on the page turned towards her. Natural fingers. No knitting. Nothing is written on the cover. Plain light-grey background. No text.")
json.dump([dict(id=f"s-album-{n}", w=w, h=h, seed=n, ref=[f"{W}/in/s-album.png"], prompt=T) for n in (5, 6)], open(f"{W}/queue/011-album.json", "w"), indent=1)
