"""End-to-end checks in headless Chromium.  Usage (inside a Playwright image):
    python tests/e2e.py <dist_dir> <screenshot_dir>
Serves dist on localhost, drives every game in all three languages, the parent lock,
palm smashing, tablet taps and offline mode. Exits non-zero on failure."""
import json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

DIST, SHOTS = sys.argv[1], sys.argv[2]
os.makedirs(SHOTS, exist_ok=True)
if DIST.startswith("http"):  # test a deployed site instead of a local build
    srv, URL = None, DIST.rstrip("/") + "/"
else:
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8080", "-d", DIST, "-b", "127.0.0.1"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    URL = "http://127.0.0.1:8080/"
fails, errors = [], []

def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg, flush=True)
    if not cond: fails.append(msg)

def shot(page, name):
    page.screenshot(path=f"{SHOTS}/{name}.png")

def new_page(browser, lang="ru", theme="meadow", **ctx_opts):
    ctx = browser.new_context(viewport=ctx_opts.pop("viewport", {"width": 1366, "height": 768}), **ctx_opts)
    ctx.add_init_script(f"localStorage.setItem('ktrain2.settings', JSON.stringify({{lang:'{lang}', theme:'{theme}'}}))")
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(f"{lang}: {e}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"{lang} console: {m.text}"))
    page.goto(URL)
    page.wait_for_selector(".play-btn")
    return ctx, page

def play(page):
    page.click(".play-btn", force=True)
    page.wait_for_selector(".cards")

def open_card(page, card):
    page.click(f".card-{card}", force=True)
    page.wait_for_selector(".game")
    page.wait_for_timeout(700)

def go_home(page):
    page.click(".home-btn", force=True)
    page.wait_for_selector(".cards")

def target_code(page):
    return page.evaluate("document.querySelector('.key.target, .key.target-soft')?.dataset.code ?? null")

def stars(page):
    return page.evaluate("document.querySelectorAll('.star-slot.on').length")

def answer_choice(page):
    """Click cards until the right one; returns number of tries."""
    for i in range(4):
        cards = page.query_selector_all(".choice-card:not(.fade)")
        if not cards: return i
        n = len(page.query_selector_all(".choice-card"))
        if i >= n: break
        page.keyboard.press(f"Digit{i+1}")
        page.wait_for_timeout(250)
        if page.query_selector(".choice-card.right"): return i + 1
    return -1

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ------------------------------------------------------------ Russian, full tour
    ctx, page = new_page(browser, "ru")
    shot(page, "01-start")
    play(page)
    page.wait_for_timeout(600)
    shot(page, "02-home")
    check(page.evaluate("!!document.fullscreenElement"), "fullscreen: entered on play")
    page.evaluate("document.exitFullscreen()")
    page.wait_for_selector(".comeback", timeout=3000)
    shot(page, "02b-comeback")
    page.keyboard.press("KeyK")
    page.wait_for_timeout(600)
    check(page.evaluate("!!document.fullscreenElement") and not page.query_selector(".comeback"), "fullscreen: any key brings it back")

    titles = []
    page.on("request", lambda r: "/voice/ru/t_" in r.url and titles.append(r.url.rsplit("/", 1)[1]))
    page.hover(".card-words", force=True)
    page.wait_for_timeout(900)
    check("t_words.mp3" in titles, f"home: hovering a card speaks its name ({titles})")

    open_card(page, "free")
    page.keyboard.press("KeyF")  # А on ЙЦУКЕН
    page.wait_for_timeout(700)
    check(page.inner_text(".big-letter") == "А", "free: KeyF shows А in Russian")
    shot(page, "03-free-letter")
    page.keyboard.press("Digit3")
    page.wait_for_timeout(900)
    check(len(page.query_selector_all(".digit-show .count-pic")) == 3, "free: digit 3 shows 3 pictures")
    shot(page, "04-free-digit")
    # palm smash: 6 keys at once
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.down(k)
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.up(k)
    page.wait_for_timeout(300)
    shot(page, "05-free-smash")
    check(page.inner_text(".big-letter") in ("3",), "free: smash did not produce letters")
    # browser shortcuts are swallowed
    prevented = page.evaluate("""() => { const e = new KeyboardEvent('keydown', {code:'KeyW', key:'w', ctrlKey:true, bubbles:true, cancelable:true});
                                 window.dispatchEvent(e); return e.defaultPrevented; }""")
    check(prevented, "guard: Ctrl+W keydown default prevented")
    go_home(page)

    open_card(page, "find")
    shot(page, "06-find")
    s0 = stars(page)
    code = target_code(page)
    check(code is not None, f"find: a target key is highlighted ({code})")
    page.keyboard.press("KeyZ" if code != "KeyZ" else "KeyX")  # a wrong key first: no penalty
    page.wait_for_timeout(400)
    page.keyboard.press(code)
    page.wait_for_timeout(500)
    shot(page, "07-find-success")
    page.wait_for_timeout(3500)
    check(stars(page) == s0 + 1, "find: correct key gives a star")
    go_home(page)

    open_card(page, "words")
    shot(page, "08-words")
    for _ in range(12):
        c = target_code(page)
        if not c: break
        page.keyboard.press(c)
        page.wait_for_timeout(350)
    page.wait_for_timeout(400)
    shot(page, "09-words-done")
    check(page.query_selector_all(".tile.lit") != [] and not page.query_selector(".tile.current:not(.lit)"), "words: whole word typed")
    page.wait_for_timeout(3500)
    go_home(page)

    open_card(page, "count")
    n = int(page.get_attribute(".count-big", "data-n"))
    shot(page, "10-count")
    page.keyboard.press(f"Digit{(n % 9) + 1}")  # wrong: counting together
    for _ in range(30):
        if target_code(page) == f"Digit{n}": break
        page.wait_for_timeout(500)
    check(target_code(page) == f"Digit{n}", "count: after a miss the right digit is shown")
    page.keyboard.press(f"Digit{n}")
    page.wait_for_timeout(2500)
    go_home(page)

    for card in ("vocab", "logic"):
        open_card(page, card)
        shot(page, f"11-{card}")
        tries = answer_choice(page)
        check(tries > 0, f"{card}: answer found after {tries} tries")
        page.wait_for_timeout(500)
        shot(page, f"12-{card}-right")
        page.wait_for_timeout(3000)
        go_home(page)

    open_card(page, "memory")
    page.wait_for_timeout(600)
    shot(page, "12m-memory")
    srcs = page.eval_on_selector_all(".mem-front img", "els => els.map(e => e.getAttribute('src'))")
    check(len(srcs) == 6 and len(set(srcs)) == 3, f"memory: 3 pairs dealt ({len(srcs)} cards)")
    first = {}
    page.keyboard.press("Digit1"); page.keyboard.press("Digit2"); page.wait_for_timeout(1300)  # maybe a mismatch: flips back
    for i, sname in enumerate(srcs):
        first.setdefault(sname, []).append(i)
    for sname, (a, b) in first.items():
        if page.evaluate(f"document.querySelectorAll('.mem-card')[{a}].classList.contains('matched')"): continue
        page.keyboard.press(f"Digit{a+1}"); page.wait_for_timeout(150); page.keyboard.press(f"Digit{b+1}"); page.wait_for_timeout(700)
    page.wait_for_timeout(300)
    shot(page, "12n-memory-done")
    check(len(page.query_selector_all(".mem-card.matched")) == 6, "memory: all pairs matched")
    page.wait_for_timeout(2500)
    go_home(page)

    open_card(page, "digits")
    c = target_code(page)
    check(c and c.startswith("Digit"), f"digits: target {c}")
    go_home(page)

    # stickers: force 4 stars then earn one more
    page.evaluate("const p=JSON.parse(localStorage.getItem('ktrain2.progress'));p.stars=4;localStorage.setItem('ktrain2.progress',JSON.stringify(p))")
    page.reload(); play(page)
    page.evaluate("1")
    open_card(page, "find")
    # progress object in memory was reloaded with 4 stars
    page.keyboard.press(target_code(page))
    page.wait_for_selector(".sticker-show", timeout=15000)
    page.wait_for_timeout(700)
    shot(page, "13-sticker")
    page.wait_for_timeout(4000)
    go_home(page)
    page.click(".album-btn", force=True)
    page.wait_for_timeout(500)
    check(len(page.query_selector_all(".sticker-cell.has")) >= 1, "album: sticker collected")
    shot(page, "14-album")
    go_home(page)

    # parent lock: short tap does nothing, a 2.5 s hold + sum opens settings
    page.click(".gear", force=True)
    page.wait_for_timeout(300)
    check(page.query_selector(".parent-check") is None, "parent: short tap does not open")
    box = page.query_selector(".gear").bounding_box()
    page.mouse.move(box["x"] + 10, box["y"] + 10)
    page.mouse.down(); page.wait_for_timeout(2700); page.mouse.up()
    page.wait_for_selector(".parent-check")
    shot(page, "15-parent-check")
    a, b = map(int, re.findall(r"(\d+) \+ (\d+)", page.inner_text(".parent-check"))[0])
    page.click(f".parent-check .answers button:text-is('{a+b}')", force=True)
    page.wait_for_selector(".overlay.parent")
    shot(page, "16-parent-panel")
    page.click(".seg-btn:text('Ледяное королевство')", force=True)
    page.click(".panel-top .btn", force=True)
    page.wait_for_timeout(800)
    check(page.evaluate("document.body.dataset.theme") == "ice", "parent: theme switched to ice")
    shot(page, "17-home-ice")
    ctx.close()

    # ------------------------------------------------------------ English + Uzbek, worlds
    for lang, theme in (("en", "stage"), ("uz", "heroes")):
        ctx, page = new_page(browser, lang, theme)
        play(page)
        page.wait_for_timeout(500)
        shot(page, f"20-{lang}-home")
        open_card(page, "free")
        page.keyboard.press("KeyA")
        page.wait_for_timeout(700)
        check(page.inner_text(".big-letter") == "A", f"{lang}: KeyA shows A")
        if lang == "uz":
            page.keyboard.press("KeyO"); page.wait_for_timeout(200); page.keyboard.press("Quote"); page.wait_for_timeout(700)
            check(page.inner_text(".letter-show:last-child .big-letter") == "Oʻ", "uz: O then ʻ shows Oʻ")
        shot(page, f"21-{lang}-free")
        go_home(page)
        open_card(page, "words")
        for _ in range(14):
            c = target_code(page)
            if not c: break
            page.keyboard.press(c); page.wait_for_timeout(300)
        page.wait_for_timeout(300)
        shot(page, f"22-{lang}-words")
        go_home(page)
        open_card(page, "vocab")
        shot(page, f"23-{lang}-vocab")
        ctx.close()

    # Uzbek digraph in find mode: force a progressed level so Sh can appear
    ctx, page = new_page(browser, "uz")
    page.evaluate("""() => { const f={}; ['A','O','M','U','S','T','K','L','N','R','I','E','B','D','Q','Y','Z','G','H','J','P','V','X','F','Oʻ','Gʻ'].forEach(k=>f['uz:'+k]=60);
        localStorage.setItem('ktrain2.progress', JSON.stringify({finds:f, words:{}, stars:0, stickers:[], presses:0, seen:{}, levels:{}})); }""")
    page.reload(); play(page); open_card(page, "find")
    seen_digraph = False
    for _ in range(45):
        label = page.inner_text(".find-bubble")
        c = target_code(page)
        if not c and page.query_selector(".find-bubble.by-picture"):
            page.keyboard.press("Digit1"); page.wait_for_timeout(300); c = target_code(page)  # a miss reveals the key
        if not c: page.wait_for_timeout(500); continue
        if label.replace("\n", "") in ("Sh", "Ch", "Ng"):
            page.keyboard.press(c); page.wait_for_timeout(300)
            c2 = target_code(page)
            check(c2 is not None and c2 != c, f"uz: digraph {label} asks for a second key ({c} then {c2})")
            shot(page, "24-uz-digraph")
            page.keyboard.press(c2)
            seen_digraph = True
            break
        page.keyboard.press(c); page.wait_for_timeout(4200)
    check(seen_digraph, "uz: a digraph appeared in find mode")
    ctx.close()

    # ------------------------------------------------------------ tablet (touch, no keyboard), portrait
    ctx, page = new_page(browser, "ru", viewport={"width": 820, "height": 1180}, has_touch=True, is_mobile=True)
    page.tap(".play-btn", force=True); page.wait_for_selector(".cards")
    page.wait_for_timeout(500)
    shot(page, "30-tablet-home")
    page.tap(".card-find", force=True); page.wait_for_selector(".game"); page.wait_for_timeout(800)
    s0 = stars(page)
    page.tap(f".key[data-code='{target_code(page)}']", force=True)
    page.wait_for_timeout(4500)
    check(stars(page) == s0 + 1, "tablet: tapping the on-screen key works")
    shot(page, "31-tablet-find")
    page.tap(".home-btn", force=True); page.wait_for_selector(".cards")
    page.tap(".card-vocab", force=True); page.wait_for_timeout(900)
    shot(page, "32-tablet-vocab")
    ctx.close()

    # ------------------------------------------------------------ offline
    ctx, page = new_page(browser, "en")
    page.evaluate("navigator.serviceWorker.ready")
    for _ in range(60):
        done = page.evaluate("""async () => { const k = await caches.keys(); if (!k.length) return 0;
                                const c = await caches.open(k[0]); return (await c.keys()).length; }""")
        if done > 1000: break
        page.wait_for_timeout(1000)
    check(done > 1000, f"offline: service worker cached {done} files")
    ctx.set_offline(True)
    page.reload()
    page.wait_for_selector(".play-btn", timeout=10000)
    play(page); open_card(page, "free")
    ok = page.evaluate("fetch('./assets/voice/en/l_41.mp3').then(r => r.ok)")
    check(ok, "offline: voice clip served from cache")
    page.keyboard.press("KeyB"); page.wait_for_timeout(600)
    shot(page, "40-offline")
    ctx.close()
    browser.close()

srv and srv.terminate()
uniq = sorted(set(errors))
for e in uniq: print("ERROR", e)
print(f"\n{len(fails)} failed checks, {len(uniq)} page errors")
sys.exit(1 if fails or uniq else 0)
