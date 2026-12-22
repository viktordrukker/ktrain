"""Listening page: the same phrases in every candidate voice, side by side. python page.py <samples dir> <out dir>
Not part of the game; served on dev as /voice-test/ so that parents can choose a voice from their phone."""
import html, json, os, shutil, sys
src, out = sys.argv[1], sys.argv[2]
idx = json.load(open(os.path.join(src, "index.json"), encoding="utf-8")); os.makedirs(out, exist_ok=True)
LANG = {"ru": "Русский", "en": "English", "uz": "Oʻzbekcha"}
text = {}
for v in idx:
    for c in v["clips"]: text.setdefault((c["lang"], c["name"]), c["text"])
have = lambda v, l, n: os.path.exists(os.path.join(src, v["id"], l, n + ".mp3"))
body = ""
for l in LANG:
    names = [n for (a, n) in text if a == l]; vs = [v for v in idx if any(have(v, l, n) for n in names)]
    if not vs: continue
    body += f"<h2>{LANG[l]}</h2>"
    body += "<p class=all>" + "".join(f"<button data-seq='{html.escape(json.dumps([f'{v['id']}/{l}/{n}.mp3' for n in names if have(v, l, n)]))}'>▶ {v['no']}: все подряд</button>" for v in vs) + "</p>"
    for n in names:
        body += f"<section><p>{html.escape(text[(l, n)])}</p><div>" + "".join(f"<button data-src='{v['id']}/{l}/{n}.mp3'>{v['no']}</button>" for v in vs if have(v, l, n)) + "</div></section>"
legend = "".join(f"<li><b>{v['no']}</b> {html.escape(v.get('title') or v['id'])}{'. ' + html.escape(v['hint']) if v.get('hint') else ''}</li>" for v in idx)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html><html lang=ru><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex><title>Выбор голоса</title><link rel=stylesheet href=page.css>
<main><h1>Какой голос теплее?</h1><p>Нажимайте номера: одна и та же фраза разными голосами. Потом напишите номер в чат.</p><ol>{legend}</ol>{body}</main><script src=page.js></script></html>""")
open(os.path.join(out, "page.css"), "w").write("""body{font:18px/1.5 system-ui,sans-serif;margin:0;background:#eef0e2;color:#3f4a4c}main{max-width:720px;margin:auto;padding:20px 16px 80px}h1{font-size:26px;margin:.4em 0}h2{margin:1.6em 0 .4em}ol{list-style:none;padding:0;font-size:16px}li b{display:inline-block;min-width:1.6em}
section{background:#fcfaf2;border-radius:14px;padding:10px 14px;margin:10px 0}section p{margin:0 0 8px}section div,.all{display:flex;flex-wrap:wrap;gap:10px}button{font:inherit;min-width:56px;min-height:48px;padding:0 14px;border:0;border-radius:12px;background:#3b6b88;color:#fff}.all button{background:#5f8f4e}button.on{background:#e0a93f;color:#3f4a4c}""")
open(os.path.join(out, "page.js"), "w").write("""const a=new Audio();let on,q=[];const next=()=>{const s=q.shift();if(!s){on&&on.classList.remove('on');on=null;return}a.src=s;a.play()};
a.onended=()=>setTimeout(next,350);document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const same=b===on;a.pause();q=[];on&&on.classList.remove('on');on=null;if(same)return;on=b;b.classList.add('on');q=b.dataset.seq?JSON.parse(b.dataset.seq):[b.dataset.src];next()});""")
for v in idx:
    d = os.path.join(src, v["id"])
    if os.path.isdir(d): shutil.copytree(d, os.path.join(out, v["id"]), dirs_exist_ok=True)
print(len(idx), "voices")
