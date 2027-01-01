from playwright.sync_api import sync_playwright
import http.server,threading,os
os.chdir('/');s=http.server.ThreadingHTTPServer(('127.0.0.1',8099),type('H',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1366,'height':768});g.goto('http://127.0.0.1:8099/v2/design/mvp/mockups/mock.html')
    for i,n in enumerate(g.evaluate('names')):
        g.evaluate('n=>show(n)',n);g.wait_for_load_state('networkidle');g.evaluate('document.fonts.ready');g.wait_for_timeout(500);g.screenshot(path=f'/v2/design/mvp/mockups/{i+1}-{n}.png')
