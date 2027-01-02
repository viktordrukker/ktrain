"""Aya closes her eyes in any frame made by ayarunfinal.py: python ayablink.py <jobs/ref> <frames dir> names…     -> <name>-blink.webp, only the eyes change"""
import json, sys
import cv2, numpy as np
from PIL import Image
sys.argv = [sys.argv[0], "", *sys.argv[1:]]
J, OUT = sys.argv[2:4]
def lids():
    """the closed eyes as a small patch on the sheet of the head"""
    h = np.array(Image.open(f"{J}/aya-head.png").convert("RGBA")).astype(np.float32); s = np.array(Image.open(f"{J}/aya-eyes-shut.png").convert("RGB")).astype(np.float32); m = np.zeros(h.shape[:2], np.uint8); cv2.ellipse(m, (443, 173), (25, 26), 0, 0, 360, 255, -1); cv2.ellipse(m, (492, 171), (18, 28), 0, 0, 360, 255, -1); hair = h[..., :3].mean(2) < 90; m[:152] = 0; far = np.zeros_like(m); far[:, 503:] = 255; m[(far > 0)] = 0; m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6); ring = (m > .03) & (m < .3) & ~hair & (s.mean(2) > 150); s += np.median(h[ring][:, :3] - s[ring], 0); return Image.fromarray(np.dstack([s.clip(0, 255), m * 255]).round().astype(np.uint8))
if __name__ == "__main__":
    lids().save(f"{J}/aya-lids.png"); names = sys.argv[4:]; D = json.load(open(f"{OUT}/points.json")); sys.argv = [sys.argv[0], "", J, "x", "x"]
    import ayaposes as PO
    for k in names:
        P = PO.POSES[k]; neck = np.array(D[k]["knot"]) - (23, 26); h = lids().rotate(-P[4] * .35, Image.BICUBIC, center=(418, 304)); f = Image.open(f"{OUT}/{k}.webp").convert("RGBA"); w = Image.new("RGBA", f.size); w.paste(h, (int(neck[0] - 418), int(neck[1] - 304))); a = np.array(f); p = np.array(w).astype(np.float32); m = p[..., 3:] / 255; a[..., :3] = (a[..., :3] * (1 - m) + p[..., :3] * m).round().astype(np.uint8); a[a[..., 3] == 0] = 0; Image.fromarray(a).save(f"{OUT}/{k}-blink.webp", quality=90, method=6, exact=True); D[f"{k}-blink"] = D[k]
    json.dump(D, open(f"{OUT}/points.json", "w"), indent=1)
