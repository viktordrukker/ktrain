"""Take finished clips from a branch made in the cloud into the game.
Usage (from v2/): python tools/voice-local/import_final.py <folder with voice-final/<lang>/> [lang ...]
Only clips whose text still matches the game are taken; the rest keep their present voice and are listed."""
import json, os, shutil, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import build_voice as bv
src, langs = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("-")] or ["ru", "en", "uz"]
skip = {a[1:] for a in sys.argv[2:] if a.startswith("-")}  # -<clip>: said wrongly, keep the present one
content = bv.content = json.load(open("src/data/content.json", encoding="utf-8"))
for l in langs:
    want = bv.clips(l, content["languages"][l]); d = f"public/assets/voice/{l}"; s = os.path.join(src, l)
    if not os.path.exists(f"{s}/index.json"): print(l, "nothing yet"); continue
    new = json.load(open(f"{s}/index.json", encoding="utf-8")); idx = json.load(open(f"{d}/index.json", encoding="utf-8")); n = 0
    for name, text in want.items():
        v = new.get(name, ""); f = f"{s}/{name}.mp3"
        if name not in skip and v.startswith("local:") and v.endswith("|" + text) and os.path.exists(f) and os.path.getsize(f) > 500:
            shutil.copyfile(f, f"{d}/{name}.mp3"); idx[name] = v; n += 1
    json.dump({k: v for k, v in idx.items() if k in want}, open(f"{d}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    left = [k for k in want if not idx.get(k, "").startswith("local:")]
    print(f"{l}: {n} of {len(want)} clips in the new voice; still old: {len(left)}", left[:15])
