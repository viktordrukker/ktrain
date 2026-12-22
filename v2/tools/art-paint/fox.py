"""The guide of the game: our own fox cub in a blue scarf, with honest feelings. SVG -> PNG -> repaint.
Usage: python fox.py <art dir> [<img dir>]   (the second folder also gets our own robot)"""
import io, os, sys
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repaint import repaint

KIND = {  # fur, dark fur, light fur, pale, paws and ear tips, scarf light, scarf dark, inner ear
    "fox":  ("#dd8a4a", "#b9653a", "#eeaa66", "#fbf0dc", "#5f4238", "#6f9fb5", "#5e8fa7", "#f2d9b8"),
    "wolf": ("#8d99a3", "#6b7681", "#aab5bc", "#eef0ea", "#4c545c", "#7f9d5c", "#6a884a", "#d9cfc6"),
    "hare": ("#d8cdbd", "#b5a794", "#ece4d6", "#fbf7ee", "#a08f7c", "#d8a94a", "#bf9038", "#eebfb0"),
    "bear": ("#a07a58", "#7d5c40", "#b99370", "#e6d3b6", "#5a4030", "#a85a48", "#8e4839", "#d9b594"),
}
O, OD, OL, CR, BR, S1, S2, IN = KIND["fox"]
def eye(x, kind, s):
    y = 292
    if kind == "smile": return f'<path d="M{x-24} {y+8} Q{x} {y-24} {x+24} {y+8}" stroke="#3c2b2a" stroke-width="9" fill="none" stroke-linecap="round"/>'
    if kind == "sleep": return f'<path d="M{x-24} {y} Q{x} {y+22} {x+24} {y}" stroke="#3c2b2a" stroke-width="9" fill="none" stroke-linecap="round"/>'
    rx, ry = {"open": (19, 25), "wide": (25, 33), "small": (15, 18), "sad": (19, 23), "up": (19, 25)}[kind]
    px, py = {"up": (5, -7), "sad": (0, 5)}.get(kind, (0, 0))
    e = f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#3c2b2a"/><ellipse cx="{x-6+px}" cy="{y-9+py*0.6}" rx="{rx*0.4}" ry="{ry*0.34}" fill="#fffdf4"/><ellipse cx="{x+6+px*0.4}" cy="{y+10}" rx="{rx*0.24}" ry="{ry*0.16}" fill="#a98573"/>'
    if kind == "wide": e = f'<ellipse cx="{x}" cy="{y}" rx="{rx+9}" ry="{ry+9}" fill="#fffaf0"/>' + e
    return e
MOODS = {  # eyes, brows (inner dy, outer dy), mouth, ears tilt, extras, head tilt, paws
    "calm":  ("open", (0, 0), "M276 366 Q300 386 324 366", 0, "", 0, "down"),
    "happy": ("smile", (-6, 0), "M262 358 Q300 414 338 358 Z", 4, "", -4, "down"),
    "cheer": ("smile", (-8, 0), "M258 356 Q300 424 342 356 Z", 6, "", 0, "up"),
    "think": ("up", (-14, -4), "M286 372 Q304 366 318 374", 0, "", 8, "chin"),
    "oops":  ("open", (-10, 6), "M280 376 Q290 366 300 376 T320 376", -10, "", 7, "down"),
    "sad":   ("sad", (-18, 12), "M272 384 Q300 358 328 384", -26, '<path d="M222 322 q-13 26 0 34 q13 -8 0 -34" fill="#9cc7d8"/>', -7, "down"),
    "angry": ("small", (20, -12), "M274 380 Q300 362 326 380", -14, '<ellipse cx="190" cy="336" rx="30" ry="17" fill="#d5533f" opacity=".5"/><ellipse cx="410" cy="336" rx="30" ry="17" fill="#d5533f" opacity=".5"/>', 0, "hips"),
    "scared": ("wide", (-24, 4), "M270 380 q10 -15 20 0 t20 0 t20 0", -30, "", 0, "mouth"),
    "wow":   ("wide", (-26, -20), None, 10, "", 0, "down"),
    "sleep": ("sleep", (0, 4), "M284 368 Q300 380 316 368", -12, "", 9, "down"),
}
def svg(m, kind="fox"):
    global O, OD, OL, CR, BR, S1, S2, IN
    O, OD, OL, CR, BR, S1, S2, IN = KIND[kind]
    eyes, (bi, bo), mouth, ear, extra, tilt, paws = MOODS[m]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 720" width="600" height="720"><defs>'
         f'<linearGradient id="f" x1="0" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="{OL}"/><stop offset=".5" stop-color="{O}"/><stop offset="1" stop-color="{OD}"/></linearGradient>'
         '<linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff8e8"/><stop offset="1" stop-color="#e9d6b8"/></linearGradient></defs>']
    # tail, body
    if kind == "hare": s.append(f'<circle cx="436" cy="612" r="42" fill="{CR}"/>')
    elif kind != "bear":
        s.append('<path d="M392 640 C520 660 590 560 556 446 C546 404 516 396 508 430 C500 486 476 540 392 566 Z" fill="url(#f)"/><path d="M556 446 C546 404 516 396 508 430 C505 452 500 470 492 486 C520 496 548 490 564 480 C564 468 560 456 556 446 Z" fill="url(#c)"/>')
    s.append('<path d="M206 430 C168 520 164 620 190 664 C230 690 370 690 410 664 C436 620 432 520 394 430 Z" fill="url(#f)"/><path d="M246 462 C222 540 226 620 250 662 C284 674 316 674 350 662 C374 620 378 540 354 462 Z" fill="url(#c)"/>')
    s.append(f'<ellipse cx="214" cy="666" rx="54" ry="27" fill="{BR}"/><ellipse cx="386" cy="666" rx="54" ry="27" fill="{BR}"/>')
    arm = lambda d: f'<path d="{d}" stroke="{OD}" stroke-width="50" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{O}" stroke-width="42" fill="none" stroke-linecap="round"/>'
    paw = lambda x, y: f'<ellipse cx="{x}" cy="{y}" rx="29" ry="27" fill="{BR}"/>'
    front = ""
    if paws == "down": front = arm("M226 474 Q208 540 246 586") + paw(252, 598) + arm("M374 474 Q392 540 354 586") + paw(348, 598)
    if paws == "up": s.append(arm("M222 484 Q120 486 72 408") + paw(66, 394) + arm("M378 484 Q480 486 528 408") + paw(534, 394))
    if paws == "chin": front = arm("M226 474 Q208 540 246 586") + paw(252, 598) + arm("M374 490 Q420 470 372 424") + paw(364, 414)
    if paws == "hips": front = arm("M224 476 Q150 520 212 566") + paw(222, 572) + arm("M376 476 Q450 520 388 566") + paw(378, 572)
    if paws == "mouth": front = arm("M226 484 Q190 470 240 418") + paw(246, 408) + arm("M374 484 Q410 470 360 418") + paw(354, 408)
    # scarf
    s.append('<path d="M206 424 Q300 482 394 424 L402 462 Q300 524 198 462 Z" fill="' + S1 + '"/><path d="M336 478 L394 588 L346 604 L304 486 Z" fill="' + S2 + '"/><path d="M212 446 Q300 500 390 446" stroke="#a9cbd6" stroke-width="7" fill="none"/><path d="M350 566 L384 556 M342 546 L374 536" stroke="#cfe2e6" stroke-width="6"/>')
    # head
    h = [f'<g transform="rotate({tilt} 300 420)">']
    for sgn, x in ((-1, 186), (1, 414)):
        a = sgn * (6 - ear)
        if kind == "bear": h.append(f'<circle cx="{x}" cy="176" r="50" fill="url(#f)"/><circle cx="{x}" cy="178" r="27" fill="{IN}"/>'); continue
        if kind == "hare":
            h.append(f'<g transform="rotate({a * 1.6} {x} 220)"><path d="M{x-40} 220 C{x-52} 90 {x-26} 2 {x+sgn*6} 4 C{x+30} 2 {x+50} 90 {x+40} 220 Z" fill="url(#f)"/><path d="M{x-19} 206 C{x-26} 100 {x-12} 40 {x+sgn*4} 40 C{x+15} 40 {x+25} 100 {x+19} 206 Z" fill="{IN}"/></g>'); continue
        h.append(f'<g transform="rotate({a} {x} 210)"><path d="M{x-62} 226 Q{x-34+sgn*14} 84 {x+sgn*24} 62 Q{x+34+sgn*14} 90 {x+62} 226 Z" fill="url(#f)"/><path d="M{x-24+sgn*13} 122 Q{x+sgn*18} 60 {x+sgn*24} 62 Q{x+22+sgn*17} 80 {x+30+sgn*12} 122 Q{x+sgn*14} 140 {x-24+sgn*13} 122 Z" fill="{BR}"/><path d="M{x-32} 214 Q{x+sgn*6} 118 {x+sgn*14} 132 Q{x+28} 160 {x+30} 214 Z" fill="{IN}"/></g>')
    h.append('<path d="M300 150 C410 146 474 212 478 292 C480 330 520 344 512 362 C478 368 452 400 404 424 C360 446 240 446 196 424 C148 400 122 368 88 362 C80 344 120 330 122 292 C126 212 190 146 300 150 Z" fill="url(#f)"/>')
    h.append('<path d="M88 362 C80 344 126 338 150 322 C206 306 262 322 300 346 C338 322 394 306 450 322 C474 338 520 344 512 362 C478 368 452 400 404 424 C360 446 240 446 196 424 C148 400 122 368 88 362 Z" fill="url(#c)"/>')
    if m in ("happy", "cheer", "calm", "wow"): h.append('<ellipse cx="184" cy="340" rx="27" ry="15" fill="#e58d74" opacity=".55"/><ellipse cx="416" cy="340" rx="27" ry="15" fill="#e58d74" opacity=".55"/>')
    h.append(eye(226, eyes, -1) + eye(374, eyes, 1))
    if bi or bo: h.append(f'<path d="M196 {238+bo} Q222 {228+(bi+bo)/2} 250 {240+bi}" stroke="{BR}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M404 {238+bo} Q378 {228+(bi+bo)/2} 350 {240+bi}" stroke="{BR}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    h.append('<path d="M277 332 Q300 320 323 332 Q318 356 300 358 Q282 356 277 332 Z" fill="#3c2b2a"/><ellipse cx="293" cy="334" rx="8" ry="4" fill="#a08078"/>')
    if mouth: h.append(f'<path d="{mouth}" stroke="#4a302c" stroke-width="7" fill="{"#b75a4e" if mouth.endswith("Z") else "none"}" stroke-linecap="round" stroke-linejoin="round"/>')
    else: h.append('<ellipse cx="300" cy="388" rx="17" ry="21" fill="#8d443d" stroke="#4a302c" stroke-width="5"/>')
    h.append(extra + "</g>")
    return "".join(s) + "".join(h) + front + "</svg>"

ROBOT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><defs><linearGradient id="r" x1="0" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="#b5d0d3"/><stop offset="1" stop-color="#7fa3ab"/></linearGradient></defs>
<path d="M256 96 L256 52" stroke="#7a6a5c" stroke-width="12"/><circle cx="256" cy="42" r="22" fill="#e0a93f"/>
<path d="M110 356 Q58 366 62 424" stroke="#7a8f94" stroke-width="28" fill="none" stroke-linecap="round"/><path d="M402 356 Q454 366 450 424" stroke="#7a8f94" stroke-width="28" fill="none" stroke-linecap="round"/><circle cx="62" cy="428" r="24" fill="#c98a5a"/><circle cx="450" cy="428" r="24" fill="#c98a5a"/>
<rect x="148" y="316" width="216" height="142" rx="44" fill="url(#r)"/><circle cx="256" cy="386" r="30" fill="#f3e7cf"/><path d="M256 402 C236 388 240 368 256 378 C272 368 276 388 256 402 Z" fill="#c8624c"/>
<ellipse cx="200" cy="466" rx="44" ry="24" fill="#8a6a50"/><ellipse cx="312" cy="466" rx="44" ry="24" fill="#8a6a50"/>
<rect x="66" y="178" width="34" height="72" rx="15" fill="#c98a5a"/><rect x="412" y="178" width="34" height="72" rx="15" fill="#c98a5a"/>
<rect x="92" y="92" width="328" height="236" rx="86" fill="url(#r)"/><rect x="128" y="132" width="256" height="156" rx="62" fill="#fbf3de"/>
<ellipse cx="204" cy="200" rx="20" ry="26" fill="#3c2b2a"/><ellipse cx="308" cy="200" rx="20" ry="26" fill="#3c2b2a"/><ellipse cx="197" cy="190" rx="8" ry="9" fill="#fff"/><ellipse cx="301" cy="190" rx="8" ry="9" fill="#fff"/>
<ellipse cx="166" cy="238" rx="20" ry="11" fill="#e58d74" opacity=".55"/><ellipse cx="346" cy="238" rx="20" ry="11" fill="#e58d74" opacity=".55"/><path d="M226 240 Q256 268 286 240" stroke="#4a302c" stroke-width="9" fill="none" stroke-linecap="round"/></svg>"""

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 600, "height": 720}, device_scale_factor=2)
        cast = {"fox": MOODS, "wolf": ["calm", "happy", "cheer", "sad", "wow", "oops"], "hare": ["calm", "happy", "sad", "angry", "oops"], "bear": ["calm"]}
        for kind, moods in cast.items():
            for m in moods:
                pg.set_content(f"<style>body{{margin:0}}</style>{svg(m, kind)}")
                im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA")
                im = repaint(im, 7); im.thumbnail((640, 768) if kind == "fox" else (460, 552), Image.LANCZOS)
                im.save(os.path.join(out, f"{kind}-{m}.webp"), "WEBP", quality=86, method=6)
        if len(sys.argv) > 2:  # our own kind robot instead of the emoji with bared teeth
            pg.set_viewport_size({"width": 512, "height": 512}); pg.set_content(f"<style>body{{margin:0}}</style>{ROBOT}")
            im = repaint(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA"), 7); im.thumbnail((448, 448), Image.LANCZOS)
            im.save(os.path.join(sys.argv[2], "1f916.webp"), "WEBP", quality=86, method=6)
    print("fox:", ", ".join(MOODS))
