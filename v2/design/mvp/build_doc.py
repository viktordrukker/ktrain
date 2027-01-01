"""GDD.md + mockups -> concept.html, concept.pdf (run in the Playwright image)"""
import re,base64,io,os,html
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); N=sorted(os.listdir(D+'/mockups'))
def img(n,cap):
    f=next(x for x in N if x.startswith(f'{n}-')); im=Image.open(f'{D}/mockups/{f}').convert('RGB'); b=io.BytesIO(); im.save(b,'JPEG',quality=84)
    return f'<figure><img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"><figcaption>{n}. {cap}</figcaption></figure>'
C={10:'Клавиатура: К-О-Т, грибы загораются, Айя прыгает',11:'Перо: нарисованная дуга стала мостом',12:'Мышь: светлячок в темноте соединяет звёзды',1:'Вход: три инструмента, текста нет',2:'Тропа, компьютер: Айя прыгает на нажатую букву',3:'Тропа, стрелки: дорога к Руне',4:'Тропа, планшет: крупные клавиши',5:'Перо: буква загорается на вывеске',6:'Перо: стрелка становится ветром',7:'Светлячок: звёзды по порядку',8:'Светлячок: буквы на вывеску',9:'Большие часы: ключ, знак, шестерня'}
P={'### Умение 1':[2,3,4],'### Умение 2':[11,5,6],'### Умение 3':[12,7,8],'### Большой момент':[9]}
il=lambda t:re.sub(r'`(.+?)`',r'<code>\1</code>',re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(t,quote=False)))
out=[];L=open(D+'/GDD.md').read().split('\n');i=0
while i<len(L):
    l=L[i]
    if l.startswith('#'):
        n=len(l)-len(l.lstrip('#')); out.append(f'<h{n}>{il(l[n+1:])}</h{n}>')
        if l.startswith('## 1.'): out.append(img(10,C[10]))
        for k,v in P.items():
            if l.startswith(k): out.append('<div class="g">'+''.join(img(x,C[x]) for x in v)+'</div>')
    elif l.startswith('|'):
        r=[]
        while i<len(L) and L[i].startswith('|'): r.append([c.strip() for c in L[i].strip('|').split('|')]); i+=1
        h=''.join(f'<th>{il(c)}</th>' for c in r[0]); out.append('<table>'+(f'<tr>{h}</tr>' if any(r[0]) else '')+''.join('<tr>'+''.join(f'<td>{il(c)}</td>' for c in x)+'</tr>' for x in r[2:])+'</table>'); continue
    elif re.match(r'(\d+\.|-) ',l):
        o='ol' if l[0].isdigit() else 'ul'; b=[]
        while i<len(L) and re.match(r'\s*(\d+\.|-) ',L[i]): b.append('<li>'+il(re.sub(r'^\s*(\d+\.|-) ','',L[i]))+'</li>'); i+=1
        out.append(f'<{o}>'+''.join(b)+f'</{o}>'); continue
    elif l.strip(): out.append(f'<p>{il(l)}</p>')
    i+=1
css='body{font:16px/1.5 system-ui,"DejaVu Sans",sans-serif;color:#3b3040;background:#fffaf2;max-width:900px;margin:0 auto;padding:24px}h1{font-size:32px}h2{margin-top:40px;color:#6d3f86;border-bottom:2px solid #ecd9bd}h3{color:#a4553f;margin-top:30px}table{border-collapse:collapse;width:100%;margin:12px 0}td,th{border:1px solid #e6d5bd;padding:7px 10px;text-align:left;vertical-align:top}th{background:#f6ead6}td:first-child{min-width:110px}img{width:100%;border-radius:12px;display:block}figure{margin:12px 0;break-inside:avoid}figcaption{font-size:14px;color:#7c6b78;margin-top:4px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}code{background:#f4e8d5;padding:1px 4px}tr,li{break-inside:avoid}h2,h3{break-after:avoid}'
open(D+'/concept.html','w').write(f'<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Айя и знаки</title><style>{css}</style><body>'+'\n'.join(out))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':900,'height':1200}); g.goto('file://'+D+'/concept.html'); g.pdf(path=D+'/concept.pdf',format='A4',print_background=True,margin={k:'10mm' for k in('top','bottom','left','right')}); g.screenshot(path='/tmp/kt/doc.png',full_page=True); print(g.evaluate('document.body.scrollHeight'))
