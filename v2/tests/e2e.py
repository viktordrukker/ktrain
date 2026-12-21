"""End-to-end checks in headless Chromium.  Usage (inside a Playwright image):
    python tests/e2e.py <dist_dir | https://site> <screenshot_dir>
Walks the whole day in Russian, plays every activity, checks the time limit, the parent area,
English and Uzbek, tablet and phone, palm presses and offline mode. Exits non-zero on failure."""
import json, os, re, subprocess, sys, time
from collections import deque
from playwright.sync_api import sync_playwright

DIST, SHOTS = sys.argv[1], sys.argv[2]
os.makedirs(SHOTS, exist_ok=True)
CONTENT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/data/content.json"), encoding="utf-8"))
if DIST.startswith("http"):
    srv, URL = None, DIST.rstrip("/") + "/"
else:
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8080", "-d", DIST, "-b", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); URL = "http://127.0.0.1:8080/"
fails, errors = [], []

def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg, flush=True)
    if not cond: fails.append(msg)

def shot(page, name): page.screenshot(path=f"{SHOTS}/{name}.png")

def new_page(browser, lang="ru", progress=None, settings=None, **opts):
    ctx = browser.new_context(viewport=opts.pop("viewport", {"width": 1366, "height": 768}), **opts)
    st = json.dumps({"lang": lang, "place": "valley", **(settings or {})})
    ctx.add_init_script(f"if (!localStorage.getItem('ktrain2.settings')) localStorage.setItem('ktrain2.settings', {json.dumps(st)});"
                        f"if (!localStorage.getItem('ktrain2.progress')) localStorage.setItem('ktrain2.progress', {json.dumps(json.dumps(progress or {}))});")
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(f"{lang}: {e}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"{lang} console: {m.text}"))
    page.goto(URL); page.wait_for_selector(".play-btn")
    return ctx, page

def play(page): page.click(".play-btn", force=True); page.wait_for_selector(".walk, .evening")
def open_card(page, g):
    if page.query_selector(".walk"): page.click(".book-btn", force=True)
    page.wait_for_selector(".book"); page.click(f".card-{g}", force=True); page.wait_for_selector(f".game-{g}"); page.wait_for_timeout(900)
def back(page): page.click(".home-btn", force=True); page.wait_for_selector(".book, .walk")
def state(page): page.wait_for_timeout(450); return page.evaluate("JSON.parse(localStorage.getItem('ktrain2.progress'))")
def target(page): return page.evaluate("document.querySelector('.key.target, .key.target-soft')?.dataset.code ?? null")
def until(page, js, ms=15000):
    # plain polling: the site's CSP forbids the eval behind wait_for_function
    end = time.time() + ms / 1000
    while time.time() < end:
        if page.evaluate(f"!!({js})"): return True
        page.wait_for_timeout(80)
    return False

# ------------------------------------------------------------------ one round of each activity; returns True when solved
def solve_choice(page):
    # a new question: all cards fresh
    if not until(page, "document.querySelector('.choice-card') && !document.querySelector('.choice-card.right, .choice-card.fade')"): return False
    n = page.locator(".choice-card").count()
    for i in range(n):
        page.keyboard.press(f"Digit{i + 1}"); page.wait_for_timeout(260)
        if page.query_selector(".choice-card.right"): return True
    return False
def solve_find(page):
    until(page, "document.querySelector('.find-bubble') && !document.querySelector('.find-bubble.found')")
    for _ in range(14):
        c = target(page)
        if not c: page.keyboard.press("Digit1" if page.query_selector(".kbd-letters") else "KeyA"); page.wait_for_timeout(350); continue
        page.keyboard.press(c); page.wait_for_timeout(350)
        if page.query_selector(".find-bubble.found"): return True
    return False
def solve_words(page):
    until(page, "document.querySelector('.tile.current:not(.lit)') && !document.querySelector('.tiles.cheer')")
    for _ in range(40):
        c = target(page)
        page.keyboard.press(c or "Digit1"); page.wait_for_timeout(300)
        if not page.query_selector(".tile:not(.lit)"): return True
    return False
def solve_count(page):
    until(page, "document.querySelector('.count-pic') && !document.querySelector('.count-pic[data-old]')"); page.wait_for_timeout(300)
    page.evaluate("document.querySelector('.count-pic').dataset.old = 1")
    n = page.locator(".count-pic:not(.gone-pic)").count()
    page.keyboard.press(f"Digit{n}"); page.wait_for_timeout(300)
    return True
def solve_order(page):
    until(page, "document.querySelectorAll('.order-card').length === 3 && !document.querySelector('.order-card.used')")
    cps = page.eval_on_selector_all(".order-card", "e => e.map(x => x.dataset.cp)")
    pics = next(o["pics"] for o in CONTENT["order"] if set(o["pics"]) == set(cps))
    for cp in pics: page.click(f".order-card[data-cp='{cp}']", force=True); page.wait_for_timeout(200)
    return page.locator(".order-card.used").count() == 3
def solve_trace(page):
    if not until(page, "document.querySelector('.trace-card .dot')"): return False
    strokes = page.evaluate("""() => [...document.querySelectorAll('.trace-card .ink')].map(p => { const m = p.getScreenCTM(), L = p.getTotalLength(), n = Math.max(2, Math.ceil(L / 6));
        return Array.from({length: n + 1}, (_, i) => { const q = p.getPointAtLength(L * i / n).matrixTransform(m); return [q.x, q.y]; }); })""")
    for s in strokes:
        for x, y in s: page.mouse.move(x, y)
        page.wait_for_timeout(60)
    return until(page, "!document.querySelector('.trace-card .dot')", 1500)
def solve_memory(page):
    until(page, "document.querySelectorAll('.mem-card').length > 0"); page.wait_for_timeout(300)
    srcs = page.eval_on_selector_all(".mem-front img", "e => e.map(x => x.getAttribute('src'))")
    pairs = {}
    for i, s in enumerate(srcs): pairs.setdefault(s, []).append(i)
    for a, b in pairs.values():
        page.keyboard.press(f"Digit{a + 1}"); page.wait_for_timeout(200); page.keyboard.press(f"Digit{b + 1}"); page.wait_for_timeout(800)
    return page.locator(".mem-card.matched").count() == len(srcs)
def solve_robot(page):
    until(page, "document.querySelector('.robot-bot') && !document.querySelector('.robot-star.got')"); page.wait_for_timeout(300)
    st = page.evaluate("""() => { const b = document.querySelector('.robot-board'), v = (e, k) => +e.style.getPropertyValue(k), pos = e => [v(e, '--x'), v(e, '--y')];
        return { c: v(b, '--cols'), r: v(b, '--rows'), prog: b.classList.contains('program'), bot: pos(document.querySelector('.robot-bot')), stars: [...document.querySelectorAll('.robot-star')].map(pos),
                 rocks: [...document.querySelectorAll('.robot-cell')].filter(c => c.querySelector('.robot-rock')).map(c => c.dataset.p.split(',').map(Number)) }; }""")
    D = {"ArrowUp": (0, -1), "ArrowDown": (0, 1), "ArrowLeft": (-1, 0), "ArrowRight": (1, 0)}
    rocks, at, left, keys = {tuple(x) for x in st["rocks"]}, tuple(st["bot"]), [tuple(x) for x in st["stars"]], []
    while left:
        prev, q, hit = {at: None}, deque([at]), None
        while q and not hit:
            p = q.popleft()
            for k, (dx, dy) in D.items():
                n = (p[0] + dx, p[1] + dy)
                if not (0 <= n[0] < st["c"] and 0 <= n[1] < st["r"]) or n in rocks or n in prev: continue
                prev[n] = (p, k)
                if n in left: hit = n; break
                q.append(n)
        path, c = [], hit
        while prev[c]: path.insert(0, prev[c][1]); c = prev[c][0]
        keys += path; left.remove(hit); at = hit
    for k in keys: page.keyboard.press(k); page.wait_for_timeout(120 if st["prog"] else 420)
    if st["prog"]: page.keyboard.press("Enter"); page.wait_for_timeout(520 * len(keys) + 300)
    return page.locator(".robot-star.got").count() == len(st["stars"])
def solve_blueprint(page):
    until(page, "document.querySelector('.bp-board.build') && !document.querySelector('.bp-board.done')"); page.wait_for_timeout(200)
    info = page.evaluate("""() => { const c = e => e.style.getPropertyValue('--c'), b = document.querySelector('.bp-board.build');
        return { cols: +b.style.getPropertyValue('--cols'), plan: [...document.querySelectorAll('.bp-board.plan .bp-cell')].map(c), build: [...b.children].map(e => [c(e), e.classList.contains('locked')]), pal: [...document.querySelectorAll('.bp-color:not(.eraser)')].map(c) }; }""")
    n = info["cols"]; want = info["plan"] or [info["build"][(i // n) * n + (n - 1 - i % n)][0] for i in range(len(info["build"]))]
    for i, col in enumerate(want):
        if info["build"][i][1] or col in ("", "transparent"): continue
        page.keyboard.press(f"Digit{info['pal'].index(col) + 1}"); page.wait_for_timeout(230)
        page.click(f".bp-board.build .bp-cell[data-i='{i}']", force=True); page.wait_for_timeout(60)
    return page.query_selector(".bp-board.done") is not None
SOLVE = {"find": solve_find, "digits": solve_find, "words": solve_words, "count": solve_count, "order": solve_order, "trace": solve_trace, "memory": solve_memory,
         "robot": solve_robot, "blueprint": solve_blueprint, "sounds": solve_choice, "vocab": solve_choice, "logic": solve_choice, "feelings": solve_choice}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ------------------------------------------------------------ a whole day: six stops, planting, garden
    ctx, page = new_page(browser)
    page.wait_for_timeout(500); shot(page, "01-start")
    play(page); page.wait_for_timeout(700); shot(page, "02-walk")
    check(page.evaluate("!!document.fullscreenElement"), "fullscreen: entered on play")
    page.evaluate("document.exitFullscreen()"); page.wait_for_selector(".comeback", timeout=3000)
    page.keyboard.press("KeyK"); page.wait_for_timeout(600)
    check(page.evaluate("!!document.fullscreenElement") and not page.query_selector(".comeback"), "fullscreen: any key brings it back")
    steps = state(page)["days"]["ru"]["steps"]
    check(len(steps) == 6 and steps[:2] == ["sounds", "find"], f"walk: six areas a day ({', '.join(steps)})")
    page.click(".stop[data-i='3']", force=True); page.wait_for_timeout(300)
    check(page.query_selector(".game") is None, "walk: a later stone does not open yet")
    for i, g in enumerate(steps):
        page.click(f".stop[data-i='{i}']", force=True); page.wait_for_selector(f".game-{g}"); page.wait_for_timeout(500)
        shot(page, f"1{i}-{g}")
        rounds = page.locator(".steps i").count(); ok = True
        for r in range(rounds):
            solved = SOLVE[g](page)
            if not solved: print(f"     round {r + 1} of {g} not solved", flush=True); shot(page, f"fail-{g}-{r}")
            ok = solved and ok
            if not until(page, f"document.querySelectorAll('.steps i.on').length > {r} || !document.querySelector('.game')", 20000): ok = False; print(f"     no new round after {r + 1}", flush=True); shot(page, f"fail-{g}-{r}-stuck"); break
        check(ok and until(page, ".walk, .choose-plant".join(["!!document.querySelector('", "')"]), 20000), f"walk: stop {i + 1} '{g}', {rounds} rounds")
        page.wait_for_timeout(400)
    check(page.query_selector(".choose-plant") is not None, "garden: after the walk she chooses a plant"); shot(page, "20-plant")
    page.keyboard.press("Digit2"); page.wait_for_timeout(3000); shot(page, "21-garden")
    s = state(page)
    check(len(s["garden"]) == 1 and page.locator(".plant").count() == 1, "garden: the plant is there")
    check(len(s["log"]) == 6 and all(e["ok"] >= 1 for e in s["log"]) and s["srs"], "learning: results and repetition dates are written down")
    back(page); page.wait_for_timeout(500); shot(page, "22-walk-done")
    check(page.locator(".stop.past").count() == 6 and not page.query_selector(".stop.now"), "walk: done for today")

    # ------------------------------------------------------------ the device pauses audio: the game must go on
    c3, p3 = new_page(browser); p3.evaluate("AudioContext.prototype.resume = () => Promise.resolve(); window.__o = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function () {}")
    play(p3); open_card(p3, "vocab"); solve_choice(p3)
    check(until(p3, "document.querySelector('.choice-card') && !document.querySelector('.choice-card.right')", 9000), "sound: a silent device does not freeze the game"); c3.close()

    # ------------------------------------------------------------ first visit: no waiting for the network
    c2, p2 = new_page(browser, progress={"levels": {"vocab:ru": 0}}); play(p2); open_card(p2, "vocab")
    t = time.time(); solve_choice(p2); until(p2, "document.querySelector('.choice-card') && !document.querySelector('.choice-card.right')", 20000)
    dt = time.time() - t; check(dt < 7, f"speed: next question {dt:.1f} s after the first one was asked, on a cold start"); c2.close()

    # ------------------------------------------------------------ every activity from the book
    for g in ("sounds", "find", "trace", "words", "count", "digits", "logic", "memory", "robot", "blueprint", "order", "feelings", "vocab"):
        open_card(page, g); shot(page, f"30-{g}")
        ok = SOLVE[g](page); page.wait_for_timeout(500)
        check(ok, f"book: {g}")
        back(page)
    open_card(page, "free"); page.keyboard.press("KeyF"); page.wait_for_timeout(600)
    check(page.inner_text(".big-letter") == "А", "free: KeyF shows А in Russian"); shot(page, "31-free")
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.down(k)
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.up(k)
    page.wait_for_timeout(400)
    check(page.inner_text(".big-letter") == "А", "palm: banging on the keys changes nothing")
    check(page.evaluate("""() => { const e = new KeyboardEvent('keydown', {code:'KeyW', key:'w', ctrlKey:true, bubbles:true, cancelable:true}); window.dispatchEvent(e); return e.defaultPrevented; }"""), "guard: Ctrl+W is held")

    # ------------------------------------------------------------ parents
    page.click(".gear", force=True); page.wait_for_timeout(300)
    check(page.query_selector(".parent-check") is None, "parent: a short tap does not open")
    def parents():
        b = page.query_selector(".gear").bounding_box(); page.mouse.move(b["x"] + 10, b["y"] + 10); page.mouse.down(); page.wait_for_timeout(2700); page.mouse.up()
        page.wait_for_selector(".parent-check"); a, c = map(int, re.findall(r"(\d+) \+ (\d+)", page.inner_text(".parent-check"))[0])
        page.click(f".parent-check .answers button:text-is('{a + c}')", force=True); page.wait_for_selector(".overlay.parent")
    parents(); shot(page, "40-parent")
    page.eval_on_selector(".panel", "e => e.scrollTop = 560"); page.wait_for_timeout(200); shot(page, "41-parent-skills")
    check(page.locator(".skill").count() == 13 and "Прогулка" in page.inner_text(".panel"), "parent: skills and time are shown")
    page.click(".seg-btn:text-is('Зима')", force=True); page.click(".panel-top .btn", force=True); page.wait_for_timeout(600)
    check("snow" in page.evaluate("document.querySelector('.bg').style.backgroundImage"), "parent: the place changed"); shot(page, "42-snow")
    ctx.close()

    # ------------------------------------------------------------ evening: the day's time is over
    day = time.strftime("%Y-%m-%d")
    ctx, page = new_page(browser, progress={"time": {day: 3000}})
    play(page); page.wait_for_timeout(700); shot(page, "50-evening")
    check(page.query_selector(".evening") is not None and not page.query_selector(".stop"), "evening: comes when the time is over")
    page.keyboard.press("Enter"); page.wait_for_timeout(200)
    check(page.query_selector(".evening") is not None, "evening: keys do not open anything")
    parents(); page.click("button:text-is('Разрешить ещё 10 минут')", force=True); page.click(".panel-top .btn", force=True); page.wait_for_timeout(500)
    check(page.query_selector(".walk") is not None, "evening: a parent can allow ten more minutes")
    ctx.close()

    # ------------------------------------------------------------ harder levels: sums, taking away, 2x2 table, spelling by ear, clapping, mirror
    ids = [w["id"] for w in CONTENT["languages"]["ru"]["words"]]
    lv = {"count:ru": 40, "logic:ru": 60, "words:ru": 3, "sounds:ru": 30, "robot": 3, "blueprint": 2, "feelings:ru": 10}
    ctx, page = new_page(browser, progress={"levels": lv, "words": {f"ru:{i}": 1 for i in ids}}); play(page)
    def seek(g, sel, label, tries=30):
        open_card(page, g)
        for _ in range(tries):
            page.wait_for_timeout(500)
            if page.query_selector(sel): shot(page, f"60-{label}"); ok = SOLVE[g](page); check(ok, f"harder: {label}"); back(page); return
            back(page); open_card(page, g)
        check(False, f"harder: {label} did not appear"); back(page)
    seek("count", ".sum-group", "sum"); seek("count", ".gone-pic", "take-away"); seek("logic", ".matrix", "table"); seek("words", ".tile.blank", "spell-by-ear")
    seek("sounds", ".claps", "clap"); seek("blueprint", ".bp-board.mirror", "mirror"); seek("robot", ".robot-board.program", "program")
    ctx.close()

    # ------------------------------------------------------------ English and Uzbek
    for lang in ("en", "uz"):
        ctx, page = new_page(browser, lang, settings={"place": "forest" if lang == "en" else "sea"}); play(page); page.wait_for_timeout(500); shot(page, f"70-{lang}-walk")
        open_card(page, "free"); page.keyboard.press("KeyA"); page.wait_for_timeout(600)
        check(page.inner_text(".big-letter") == "A", f"{lang}: KeyA shows A")
        if lang == "uz":
            page.keyboard.press("KeyO"); page.wait_for_timeout(200); page.keyboard.press("Quote"); page.wait_for_timeout(700)
            check(page.inner_text(".letter-show:last-child .big-letter") == "Oʻ", "uz: O then ʻ shows Oʻ")
        back(page)
        for g in ("sounds", "trace", "words", "feelings", "order"):
            open_card(page, g); shot(page, f"71-{lang}-{g}"); check(SOLVE[g](page), f"{lang}: {g}"); back(page)
        ctx.close()

    # Uzbek digraph: two keys for one letter
    known = ["A","O","M","U","S","T","K","L","N","R","I","E","B","D","Q","Y","Z","G","H","J","P","V","X","F","Oʻ","Gʻ"]
    ctx, page = new_page(browser, "uz", progress={"finds": {f"uz:{k}": 60 for k in known}, "levels": {}}); play(page); open_card(page, "find")
    ok = False
    for _ in range(30):
        until(page, "document.querySelector('.find-bubble') && !document.querySelector('.find-bubble.found')")
        lab = page.inner_text(".find-bubble").replace("\n", "")
        if lab in ("Sh", "Ch", "Ng"):
            a = target(page); page.keyboard.press(a); page.wait_for_timeout(300); b = target(page)
            ok = bool(b) and a != b; shot(page, "72-uz-digraph"); break
        solve_find(page); page.wait_for_timeout(500)
    check(ok, "uz: a digraph asks for two keys"); ctx.close()

    # ------------------------------------------------------------ tablet and phone, by touch
    for tag, vp in (("tablet", {"width": 820, "height": 1180}), ("phone", {"width": 412, "height": 860})):
        ctx, page = new_page(browser, viewport=vp, has_touch=True, is_mobile=True)
        page.tap(".play-btn", force=True); page.wait_for_selector(".walk"); page.wait_for_timeout(500); shot(page, f"80-{tag}-walk")
        page.tap(".book-btn", force=True); page.wait_for_selector(".book"); shot(page, f"81-{tag}-book")
        page.tap(".card-find", force=True); page.wait_for_timeout(900); shot(page, f"82-{tag}-find")
        page.tap(f".key[data-code='{target(page)}']", force=True); check(until(page, "document.querySelector('.find-bubble.found')", 3000), f"{tag}: the on-screen key works")
        page.tap(".home-btn", force=True); page.wait_for_selector(".book")
        for g in ("trace", "robot", "blueprint", "logic", "order", "count", "words"):
            page.tap(f".card-{g}", force=True); page.wait_for_timeout(900); shot(page, f"83-{tag}-{g}")
            wide = page.evaluate("[...document.querySelectorAll('.stage *, .kbd')].some(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < -4 || r.right > innerWidth + 4); })")
            check(not wide, f"{tag}: {g} fits the screen")
            page.tap(".home-btn", force=True); page.wait_for_selector(".book")
        ctx.close()

    # ------------------------------------------------------------ offline
    ctx, page = new_page(browser, "en"); play(page)
    for _ in range(150):
        done = page.evaluate("async () => { const k = await caches.keys(); if (!k.length) return 0; const c = await caches.open(k[0]); return (await c.keys()).length; }")
        if done > 1500: break
        page.wait_for_timeout(1000)
    check(done > 1500, f"offline: {done} files are kept")
    page.evaluate("navigator.serviceWorker.ready.then(() => 1)"); page.wait_for_timeout(1500)
    ctx.set_offline(True); page.reload(); page.wait_for_selector(".play-btn", timeout=10000); play(page); open_card(page, "vocab"); shot(page, "90-offline")
    check(page.evaluate("fetch('./assets/voice/en/l_41.mp3').then(r => r.ok)"), "offline: the voice works"); ctx.close(); browser.close()

srv and srv.terminate()
uniq = sorted(set(errors))
for e in uniq: print("ERROR", e)
print(f"\n{len(fails)} failed checks, {len(uniq)} page errors")
sys.exit(1 if fails or uniq else 0)
