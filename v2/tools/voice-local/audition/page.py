"""Build v2/voice-samples/index.html (a listening board; works from disk) from index.json."""
import html, json
import common

idx = sorted(json.load(open(common.OUT / "index.json", encoding="utf-8")), key=lambda v: v["id"])
order = [(j["lang"], j["name"], j["text"]) for j in json.load(open(common.HERE / "jobs.json", encoding="utf-8"))]
NAMES = {"ru": "Русский", "en": "English", "uz": "Oʻzbekcha"}
e = html.escape
out = []
for lang, title in NAMES.items():
    voices = [v for v in idx if any(c["lang"] == lang for c in v["clips"])]
    out.append(f"<h2>{title}</h2>")
    for l, name, text in order:
        if l != lang: continue
        cards = []
        for v in voices:
            c = next((c for c in v["clips"] if c["lang"] == lang and c["name"] == name), None)
            if c: cards.append(f"<figure><figcaption>{e(v['id'])}</figcaption><audio controls preload=none src='{v['id']}/{lang}/{name}.mp3'></audio>"
                               f"<small>errors {c['cer']:.0%} · liveliness {c['f0_sd'] or 0:.1f}</small></figure>")
        out.append(f"<section><p>{e(text)}</p><div>{''.join(cards)}</div></section>")
css = """:root{color-scheme:light dark}body{font:17px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:24px}
h2{margin-top:2em}section{padding:14px 0;border-top:1px solid #8884}p{margin:0 0 10px;font-weight:600}
section>div{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
figure{margin:0;padding:10px;border:1px solid #8884;border-radius:12px}figcaption{font-size:14px}audio{width:100%}small{opacity:.7}"""
js = "document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>a!==e.target&&a.pause()),true)"
(common.OUT / "index.html").write_text(
    f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
    f"<title>ktrain voice audition</title><style>{css}</style><h1>Voice audition</h1><p>Same line, every voice. Starting one stops the others.</p>"
    f"{''.join(out)}<script>{js}</script></html>", encoding="utf-8")
print("ok", common.OUT / "index.html")
