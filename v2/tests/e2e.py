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
    srv = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "serve.py"), "8080", DIST], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); URL = "http://127.0.0.1:8080/"
fails, errors = [], []

def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg, flush=True)
    if not cond: fails.append(msg)

def shot(page, name): page.screenshot(path=f"{SHOTS}/{name}.png")

L0 = CONTENT["languages"]["ru"]
GAMES = "count digit order farm forest sea africa food keys abc read type math mul eqn phys car space body house money clock comic tale sudoku trace robot blueprint logic memory numword pen film".split()
GAMES = [g for g in GAMES if g != "film" or CONTENT["films"]]
SEASON = {"open": {}}  # only what the season opens; otherwise the tests open everything, as a parent could

def new_page(browser, lang="ru", progress=None, settings=None, story=False, **opts):
    progress = dict(progress or {})
    if not story: progress["shown"] = {f"ep:{g}:{p}": 1 for g in L0["story"] for p in ("start", "end")} | {f"film:{f}": 1 for f in CONTENT["films"] if f.startswith("story-")}
    ctx = browser.new_context(viewport=opts.pop("viewport", {"width": 1366, "height": 768}), **opts)
    st = json.dumps({"lang": lang, "place": "valley", "open": {g: True for g in GAMES}, **(settings or {})})
    ctx.add_init_script(f"if (!localStorage.getItem('ktrain2.settings')) localStorage.setItem('ktrain2.settings', {json.dumps(st)});"
                        f"if (!localStorage.getItem('ktrain2.progress')) localStorage.setItem('ktrain2.progress', {json.dumps(json.dumps(progress or {}))});")
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(f"{lang}: {e}"))
    page.on("response", lambda r: r.status >= 400 and errors.append(f"{r.status} {r.url[-60:]}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"{lang} console: {m.text}"))
    page.goto(URL); page.wait_for_selector(".walk, .evening")
    return ctx, page

def play(page):
    # the day opens on the path; the first touch anywhere wakes the sound and the full screen
    v = page.viewport_size; page.wait_for_selector(".walk, .evening"); page.mouse.click(v["width"] * 0.5, v["height"] * 0.3); page.wait_for_timeout(120)
def finger(page): v = page.viewport_size; page.wait_for_selector(".walk"); page.touchscreen.tap(v["width"] * 0.5, v["height"] * 0.3); page.wait_for_timeout(200)
def enter(page):
    # a skill whose turn has come opens its map of levels first
    page.wait_for_selector(".lv, .game")
    if page.query_selector(".lv"): page.wait_for_timeout(150); page.locator(".lv-spot.now, .lv-spot.past").last.click(force=True)
def open_card(page, g):
    if page.query_selector(".walk"): page.click(".book-btn", force=True)
    page.wait_for_selector(".book"); page.click(f".card-{g}", force=True); enter(page); page.wait_for_selector(f".game-{g}"); page.wait_for_timeout(900)
def back(page):
    page.click(".home-btn", force=True); page.wait_for_selector(".book, .walk, .valley, .lv")
    if page.query_selector(".lv"): page.click(".home-btn", force=True); page.wait_for_selector(".book")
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
LANG = {"v": "ru"}
def L(): return CONTENT["languages"][LANG["v"]]
def fresh(page, sel): return until(page, f"document.querySelector('{sel}') && !document.querySelector('.right, .fade, .result.good')")

def solve_choice(page):
    if not fresh(page, ".choice-card"): return False
    n = page.locator(".choice-card").count()
    for i in range(n):
        page.keyboard.press(f"Digit{i + 1}"); page.wait_for_timeout(260)
        if page.query_selector(".choice-card.right"): return True
    return False
def code(ch):
    if ch == " ": return "Space"
    for r in L()["keyboard"]["rows"]:
        for c in r:
            k, lab = c.split(":")
            if lab == ch: return k
def solve_do(page):
    t = page.inner_text(".read-line"); n = page.locator(".do-dots i").count(); D = L()["doIt"]
    nums = [int(x) for x in re.findall(r"\d+", t)]
    pat = lambda k, v: re.fullmatch(re.escape(D[k]).replace(re.escape("{" + v + "}"), "(.+)"), t)
    if len(nums) == 2: keys = [f"Digit{sum(nums)}"]
    elif pat("space", "N"): keys = ["Space"] * nums[0]
    elif pat("digit", "N"): keys = [f"Digit{nums[0]}"]
    elif pat("word", "W"): keys = [code(c) for c in pat("word", "W")[1] if c != "ʻ"]
    else: keys = next(u["keys"] for u in L()["units"] if u["label"] == pat("letter", "L")[1])
    for k in keys: page.keyboard.press(k); page.wait_for_timeout(160)
    return page.locator(".do-dots i.on").count() == n
def solve_read(page):
    until(page, "!document.querySelector('.right, .fade') && document.querySelector('.choice-card, .do-dots i:not(.on)')")
    return solve_do(page) if page.query_selector(".do-dots") else solve_choice(page)
def solve_numword(page):
    if not until(page, "!document.querySelector('.right, .fade') && document.querySelector('.choice-card, .numword-line .ch.now')"): return False
    if not page.query_selector(".numword-line"): return solve_choice(page)
    for _ in range(14):
        ch = page.evaluate("document.querySelector('.numword-line .ch.now')?.textContent ?? null")
        if ch is None: break
        page.keyboard.press(code(ch)); page.wait_for_timeout(90)
    return until(page, "document.querySelector('.numword-head.right')", 2000)
def solve_pen(page):
    # a pencil goes along the pattern with a little shake; first a scribble, which simply fades
    PEN = """async ([pts, bad]) => { const c = document.querySelector('.sheet'), ev = (t, x, y) => c.dispatchEvent(new PointerEvent(t, {bubbles: true, cancelable: true, pointerId: 7, pointerType: 'pen', pressure: t === 'pointerup' ? 0 : 0.35 + Math.random() * 0.4, clientX: x, clientY: y}));
        for (const s of pts) { ev('pointerdown', ...s[0]); for (const [x, y] of s.slice(1)) { ev('pointermove', x + Math.random() * 4 - 2, y + Math.random() * 4 - 2); } ev('pointerup', ...s[s.length - 1]); await new Promise(r => setTimeout(r, 30)); } }"""
    CELL = """() => [...document.querySelectorAll('.pen-cell.now path')].map(p => { const m = p.getScreenCTM(), L = p.getTotalLength(), n = Math.max(3, Math.ceil(L / 4)); return Array.from({length: n + 1}, (_, i) => { const q = p.getPointAtLength(L * i / n).matrixTransform(m); return [q.x, q.y]; }); })"""
    if not until(page, "document.querySelector('.pen-dot') && document.querySelector('.pen-cell.now') && !document.querySelector('.pen-paper.right')"): return False
    page.wait_for_timeout(300); n = page.locator(".pen-cell").count(); b = page.locator(".sheet").bounding_box()
    page.evaluate(PEN, [[[[b["x"] + 8, b["y"] + 8], [b["x"] + 60, b["y"] + 10], [b["x"] + 120, b["y"] + 14]]], 1]); page.wait_for_timeout(2300)
    if page.locator(".pen-cell.past").count(): print("     pen: a scribble was taken for a sign", flush=True); return False
    for i in range(n):
        page.evaluate(PEN, [page.evaluate(CELL), 0]); page.wait_for_timeout(650)
    return until(page, "document.querySelector('.pen-paper.right')", 2500)
def solve_type(page):
    if not until(page, "document.querySelector('.ch.now')"): return False
    ear = page.query_selector(".ch:empty:not(.gap)") is not None
    if ear:
        src = page.get_attribute(".type-pic img", "src"); cp = re.search(r"([0-9a-f]+)\.webp", src)[1]; n = page.locator(".ch").count()
        text = next(w["w"] for w in L()["read"] if w["emoji"] == cp and len(w["w"]) == n)
    else: text = page.evaluate("[...document.querySelectorAll('.ch')].map(c => c.classList.contains('gap') ? ' ' : c.textContent).join('')")
    for ch in text:
        if ch != "ʻ": page.keyboard.press(code(ch)); page.wait_for_timeout(75)
    page.wait_for_timeout(150)
    return page.query_selector(".ch.now") is None
def solve_math(page):
    if not until(page, "document.querySelector('.math-play.m-seq, .math-play.m-eq, .math-play > *') && !document.querySelector('.right')"): return False
    page.wait_for_timeout(250)
    m = re.search(r"m-(\w+)", page.get_attribute(".math-play", "class"))[1]
    toks = page.evaluate("[...document.querySelectorAll('.eq > *')].map(e => e.classList.contains('box') ? '?' : e.textContent)")
    type_ = lambda n: [(page.keyboard.press(f"Digit{d}"), page.wait_for_timeout(90)) for d in str(n)]
    val = lambda: int(toks[0]) + int(toks[2]) if toks[1] == "+" else int(toks[0]) - int(toks[2])
    if m == "line":
        a, r = int(toks[0]), val()
        for _ in range(abs(r - a)): page.keyboard.press("ArrowRight" if r > a else "ArrowLeft"); page.wait_for_timeout(90)
        page.keyboard.press("Enter")
    elif m == "ten": type_(10 - int(toks[0]))
    elif m == "scale":
        nums = [int(x) for x in toks if x.isdigit()]; i = next(k for k, x in enumerate(toks) if x in "<>="); left = sum(int(x) for x in toks[:i] if x.isdigit()); need = left - (sum(nums) - left)
        top = page.locator(".tray .weight").count()
        while need > 0: w = min(need, top); page.keyboard.press(f"Digit{w}"); need -= w; page.wait_for_timeout(150)
        page.wait_for_timeout(700)
    elif m == "build":
        n = int(toks[0])
        for _ in range(n // 10): page.keyboard.press("Digit0"); page.wait_for_timeout(70)
        for _ in range(n % 10): page.keyboard.press("Digit1"); page.wait_for_timeout(70)
        page.keyboard.press("Enter")
    elif m == "which": type_(10 * page.locator(".tens-box .stick").count() + page.locator(".tens-box .cube").count())
    elif m == "seq": type_(2 * int(toks[3]) - int(toks[2]))
    elif m == "cmp":
        a, b = [int(re.search(r"\d+", x)[0]) for x in page.locator(".cmp-card").all_inner_texts()]; page.keyboard.press("ArrowLeft" if a > b else "ArrowRight")
    elif m == "eq": type_(val() if toks[-1] == "?" else abs(int(toks[-1]) - int(toks[0])))
    elif m == "story": t = page.inner_text(".eq .read-line"); type_(next(x["n"] for x in CONTENT["stories"] if x[LANG["v"]] == t))
    ok = until(page, "document.querySelector('.right')", 2500)
    if not ok: print("     math", m, toks, flush=True)
    return ok
def press_num(page, n):
    for d in str(n): page.keyboard.press(f"Digit{d}"); page.wait_for_timeout(90)
def eq_text(page): return page.evaluate("[...document.querySelectorAll('.eq > *')].map(e => e.classList.contains('box') ? '?' : e.textContent)")
def solve_money(page):
    if not until(page, "document.querySelector('.math-play.money > *') && !document.querySelector('.right')"): return False
    page.wait_for_timeout(250); m = re.search(r"m-(\w+)", page.get_attribute(".math-play", "class"))[1]
    plate = lambda: sum(int(re.match(r"\d+", x)[0]) for x in page.locator(".plate .coin").all_inner_texts())
    if m == "pay":
        left = int(page.inner_text(".price"))
        for c, k in ((10, 0), (5, 5), (2, 2), (1, 1)):
            while left >= c: page.keyboard.press(f"Digit{k}"); left -= c; page.wait_for_timeout(80)
        page.keyboard.press("Enter")
    elif m == "coins": press_num(page, plate())
    elif m == "enough": page.keyboard.press("Digit1" if plate() >= int(page.inner_text(".price")) else "Digit2")
    else: t = eq_text(page); press_num(page, int(t[0]) + int(t[2]) if m == "both" else int(t[0]) - int(t[2]))
    ok = until(page, "document.querySelector('.right')", 2500)
    if not ok: print("     money", m, eq_text(page), flush=True)
    return ok
def solve_clock(page):
    if not until(page, "document.querySelector('.math-play.clock svg') && !document.querySelector('.right')"): return False
    page.wait_for_timeout(400); m = re.search(r"m-(\w+)", page.get_attribute(".math-play", "class"))[1]
    now = lambda: round(float(re.search(r"rotate\((-?[\d.]+)deg", page.evaluate("document.querySelector('.hand.hour').style.transform"))[1]) * 2) % 720
    if m == "read": press_num(page, now() // 60 or 12)
    elif m == "later": t = eq_text(page); press_num(page, (int(t[0].split(":")[0]) + int(t[2]) - 1) % 12 + 1)
    else:
        w = page.inner_text(".eq .read-line") + "."; C = L()["clock"]; half = w in C["half"]
        want = ((C["half"] if half else C["hour"]).index(w) + 1) % 12 * 60 + (30 if half else 0)
        for _ in range(60):
            if now() == want: break
            page.keyboard.press("ArrowRight"); page.wait_for_timeout(110)
        page.keyboard.press("Enter")
    ok = until(page, "document.querySelector('.right')", 2500)
    if not ok: print("     clock", m, eq_text(page), flush=True)
    return ok
def solve_know(page):
    # nothing to solve: open something new, read about it, ask why
    if not until(page, "document.querySelector('.enc-dot')"): return False
    g = re.search(r"enc-(\w+)", page.get_attribute(".enc", "class"))[1]; ids = page.evaluate("[...document.querySelectorAll('.enc-dot')].map(d => d.dataset.id)")
    seen = page.evaluate("window.__opened ??= []"); i = next((x for x in ids if f"{g}:{x}" not in seen), ids[0]); page.evaluate("x => window.__opened.push(x)", f"{g}:{i}")
    poke(page, f".enc-dot[data-id='{i}']"); page.wait_for_timeout(300)
    T = L()["pages"][g][i]["name"] if g in L()["pages"] else L()["topics"][g]["parts"][i]["name"]
    if page.inner_text(".enc-name") != T: return False
    if page.query_selector(".enc-why"):
        poke(page, ".enc-why"); page.wait_for_timeout(120)
        if not page.query_selector(".enc-why.open em"): return False
    if page.query_selector(".enc-next"): page.wait_for_timeout(200); page.keyboard.press("Enter")
    return True
def solve_film(page):
    # watch the first one: its words change with the shots, a tap stops it, the last shot ends it
    if not until(page, "document.querySelector('.film-card')"): return False
    f = page.get_attribute(".film-card", "data-film"); T = L()["films"][f]["shots"]; poke(page, ".film-card"); page.wait_for_timeout(700)
    if page.inner_text(".cinema-line") != T[0]: return False
    page.keyboard.press("ArrowRight"); page.wait_for_timeout(600)
    if page.inner_text(".cinema-line") != T[1]: print("     film: the second shot has other words", flush=True); return False
    poke(page, ".cinema-stage"); page.wait_for_timeout(300)
    if not page.query_selector(".cinema.still"): return False
    poke(page, ".cinema-dot", len(T) - 1); page.wait_for_timeout(600); poke(page, ".cinema-btn.on"); page.wait_for_timeout(300)
    return page.query_selector(".cinema") is None and page.query_selector(".film-card.known") is not None
def solve_comic(page):
    for _ in range(12):
        if page.query_selector(".opt"): break
        page.keyboard.press("Enter"); page.wait_for_timeout(250)
    first = page.inner_text(".frame .caption"); k = next(i for i, c in enumerate(L()["comics"]) if c["frames"][0] == first)
    good = next(i for i, o in enumerate(CONTENT["comics"][k]["options"]) if o["good"])
    for want in ("bad", "good"):
        until(page, "document.querySelector('.opt')")
        texts = [x.strip() for x in page.locator(".opt .caption").all_inner_texts()]; g = texts.index(L()["comics"][k]["options"][good]["do"])
        page.keyboard.press(f"Digit{(g + 1) % 3 + 1 if want == 'bad' else g + 1}"); page.wait_for_timeout(300)
        if not page.query_selector(".result"): return False
    return page.query_selector(".result.good") is not None
def poke(page, sel, n=0): page.evaluate("([s, n]) => document.querySelectorAll(s)[n].dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true}))", [sel, n])
def solve_keys(page):
    if not until(page, "document.querySelector('.keys-line .ch.now') && !document.querySelector('.keys-line.right')"): return False
    n = page.locator(".keys-line .ch").count(); on = lambda: page.locator(".keys-line .ch.on").count()
    for _ in range(n * 6):
        k = on()
        if k >= n: break
        ch = page.evaluate("document.querySelector('.keys-line .ch.now')?.textContent ?? ''"); c = target(page) or (code(ch) if ch else None)
        page.keyboard.press(c or ("KeyG" if k % 2 else "KeyF")); page.wait_for_timeout(130)
        if on() == k: page.wait_for_timeout(350)
    return on() == n
def solve_abc(page):
    if not until(page, "document.querySelector('.abc-letter') && !document.querySelector('.abc-page.right')"): return False
    lab = page.inner_text(".abc-letter").replace("\n", ""); u = next(x for x in L()["units"] if x["label"] == lab)
    for _ in range(90):
        if page.query_selector(".abc-page.right"): return True
        if page.query_selector(".abc-card.right"): page.wait_for_timeout(120)
        elif page.query_selector(".abc-card"): poke(page, ".abc-card[data-ok='1']"); page.wait_for_timeout(300)
        elif page.query_selector(".abc-tile"):
            for i, t in enumerate(page.evaluate("[...document.querySelectorAll('.abc-tile')].map(b => b.firstChild.textContent)")):
                if t == lab.upper(): poke(page, ".abc-tile", i); page.wait_for_timeout(80)
            page.wait_for_timeout(400)
            if page.query_selector(".abc-page.right"): return True
        elif page.query_selector(".abc-page:not(.small)"):
            for k in u["keys"]: page.keyboard.press(k); page.wait_for_timeout(120)
            page.wait_for_timeout(300)
        else: page.wait_for_timeout(300)
    return False
def solve_mul(page):
    if not until(page, "document.querySelector('.math-play.mul') && !document.querySelector('.right')"): return False
    page.wait_for_timeout(250); m = re.search(r"m-(\w+)", page.get_attribute(".math-play", "class"))[1]; t = eq_text(page)
    if m == "rect":
        for _ in range(int(t[0])): page.keyboard.press("ArrowDown"); page.wait_for_timeout(130)
        for _ in range(int(t[2]) - 1): page.keyboard.press("ArrowRight"); page.wait_for_timeout(130)
        page.keyboard.press("Enter")
    elif m == "skip": press_num(page, 2 * int(t[3]) - int(t[2]))
    elif m == "hole": press_num(page, int(t[4]) // int(t[0]))
    else: press_num(page, int(t[0]) * int(t[2]))
    ok = until(page, "document.querySelector('.right')", 2500)
    if not ok: print("     mul", m, t, flush=True)
    return ok
def solve_eqn(page):
    if not until(page, "document.querySelector('.math-play.eqn') && !document.querySelector('.right')"): return False
    page.wait_for_timeout(250); m = re.search(r"m-(\w+)", page.get_attribute(".math-play", "class"))[1]; t = eq_text(page)
    if m == "shapes":
        a = page.evaluate("[...document.querySelectorAll('.eqn-row')].map(r => [r.querySelectorAll('.shape').length, +r.querySelector('.num-t').textContent])"); x = a[1][1] - a[0][1] // a[0][0]
    else:
        if m == "bag": page.keyboard.press("Space"); page.wait_for_timeout(450); t = eq_text(page)  # take one from both sides
        e = t.index("="); left, right = t[:e], int(t[e + 1]); num = [int(q) for q in left if q.isdigit()]
        x = right + num[0] if "−" in left else (right - sum(num)) // left.count("x")
    press_num(page, x); ok = until(page, "document.querySelector('.right')", 2500)
    if not ok: print("     eqn", m, t, x, flush=True)
    return ok
def solve_phys(page):
    if until(page, "document.querySelector('.cinema')", 700): page.keyboard.press("Enter"); page.wait_for_timeout(300)  # the film before the first try
    if not until(page, "document.querySelector('.phys-lab > *') && !document.querySelector('.phys-lab.right')"): return False
    page.wait_for_timeout(300); until(page, "!document.querySelector('.phys-lab.lesson') && !document.querySelector('.phys-lab.right')", 25000); page.wait_for_timeout(200)
    k = re.search(r"l-(\w+)", page.get_attribute(".phys-lab", "class"))[1]
    if k == "lever":
        w, d, v = page.evaluate("(() => { const f = document.querySelector('.fix'); return [+f.querySelector('text').textContent, -parseFloat(f.getAttribute('transform').slice(10)) / 78, +document.querySelector('.mine text').textContent]; })()")
        page.keyboard.press(f"Digit{round(w * d / v)}")
    elif k == "light":
        n = page.locator(".mirror").count()
        for g in range(1, 2 ** n):
            page.keyboard.press(f"Digit{(g & -g).bit_length()}"); page.wait_for_timeout(650)
            if page.query_selector(".phys-lab.right"): break
    else: poke(page, ".phys-btn[data-ok='1']")
    ok = until(page, "document.querySelector('.phys-lab.right')", 5000)
    if not ok: print("     phys", k, flush=True)
    return ok
def solve_sudoku(page):
    if not until(page, "document.querySelector('.sud-cell.now') && !document.querySelector('.sud.done')"): return False
    J = "[...document.querySelectorAll('%s')].map(e => e.querySelector('svg')?.innerHTML ?? '')"; pal = page.evaluate(J % ".sud-pick"); b = [pal.index(x) if x else -1 for x in page.evaluate(J % ".sud-cell")]
    def fits(i, v): return all(b[j] != v or not (i // 4 == j // 4 or i % 4 == j % 4 or (i // 8 == j // 8 and i % 4 // 2 == j % 4 // 2)) for j in range(16) if j != i)
    free = [i for i in range(16) if b[i] < 0]
    def go(k):
        if k == len(free): return True
        for v in range(4):
            if fits(free[k], v):
                b[free[k]] = v
                if go(k + 1): return True
                b[free[k]] = -1
        return False
    go(0)
    for i in free: poke(page, ".sud-cell", i); page.wait_for_timeout(90); page.keyboard.press(f"Digit{b[i] + 1}"); page.wait_for_timeout(90)
    return page.query_selector(".sud.done") is not None
def solve_count(page):
    until(page, "!document.querySelector('.level-up')", 9000)
    if not until(page, "document.querySelector('.many-wrap[data-want] .num-key, .many-wrap[data-want] .find-card') && !document.querySelector('.many-wrap .right')", 30000): return False
    page.wait_for_timeout(300); k = re.search(r"c-(\w+)", page.get_attribute(".many-wrap", "class"))[1]
    if k == "climb":
        # one press beside it: only a sound. Then in order, up or down; a cloud with its number carries her by itself
        first = int(page.get_attribute(".many-wrap", "data-want")); on = page.locator(".cloud.on").count(); w = page.evaluate("n => [...document.querySelectorAll('.stair-keys .num-key')].map(e => +e.dataset.n).find(x => x !== n)", first)
        if page.locator(".cloud.on").count() == on and w is not None: poke(page, f".stair-keys [data-n='{w}']"); page.wait_for_timeout(120)
        seen = []
        for _ in range(90):
            n = page.get_attribute(".many-wrap", "data-want")
            if n is None: break
            if not seen or seen[-1] != int(n): poke(page, f".stair-keys [data-n='{n}']"); seen.append(int(n))
            page.wait_for_timeout(120)
        ok = n is None and len(seen) > 1 and all(abs(a - b) == 1 for a, b in zip(seen, seen[1:]))
        if not ok: print("     climb", seen, flush=True)
        return ok
    n = int(page.get_attribute(".many-wrap", "data-want")); sel = ".find-card" if k == "find" else ".num-key"
    if page.locator(".many-card .thing" if k == "many" else f".find-card[data-n='{n}'] .thing").count() != n: return False
    wrong = page.evaluate("([s, n]) => [...document.querySelectorAll(s)].map(e => +e.dataset.n).find(x => x != n)", [sel, n]); poke(page, f"{sel}[data-n='{wrong}']"); page.wait_for_timeout(200)
    if page.query_selector(".many-wrap .right"): print("     a wrong answer was taken", flush=True); return False
    if k == "find": poke(page, f"{sel}[data-n='{n}']")
    else: page.keyboard.press(f"Digit{n % 10}")
    return until(page, f"document.querySelector('{sel}.right')?.dataset.n == '{n}'", 2500)
def draw_ink(page):
    strokes = page.evaluate("""() => [...document.querySelectorAll('.trace-card .ink')].map(p => { const m = p.getScreenCTM(), L = p.getTotalLength(), n = Math.max(2, Math.ceil(L / 6));
        return Array.from({length: n + 1}, (_, i) => { const q = p.getPointAtLength(L * i / n).matrixTransform(m); return [q.x, q.y]; }); })""")
    for q in strokes:
        for x, y in q: page.mouse.move(x, y)
        page.wait_for_timeout(60)
def solve_digit(page):
    if not until(page, "document.querySelector('.digit-wrap > *') && !document.querySelector('.digit-wrap .right')"): return False
    page.wait_for_timeout(300); k = re.search(r"d-(\w+)", page.get_attribute(".digit-wrap", "class"))[1]
    if k == "draw": draw_ink(page)
    else: poke(page, f".num-key[data-n='{page.get_attribute('.digit-wrap', 'data-want')}']")
    ok = until(page, "document.querySelector('.digit-wrap .right')", 2500)
    if not ok: print("     digit", k, flush=True)
    return ok
def place(page):
    for k in range(4):
        for _ in range(60):
            if page.locator(".order-slot.on").count() > k: break
            if page.query_selector(f".order-card[data-k='{k}']"): poke(page, f".order-card[data-k='{k}']")
            page.wait_for_timeout(200)
    return page.locator(".order-slot.on").count() == 4
def solve_order(page):
    if not until(page, "document.querySelector('.order-card:not(.gone)') && !document.querySelector('.flipbook')", 30000): return False
    return place(page)
def solve_tale(page):
    if not until(page, "document.querySelector('.tale-film, .order-card:not(.gone)')", 15000): return False
    for _ in range(60):
        if page.query_selector(".order-card"): break
        page.keyboard.press("Enter"); page.wait_for_timeout(350)
    ok = place(page)
    until(page, "document.querySelector('.tale-talk')", 5000)
    for _ in range(20):
        if not page.query_selector(".tale-talk"): break
        page.keyboard.press("Enter"); page.wait_for_timeout(250)
    return ok
def solve_trace(page):
    if not until(page, "document.querySelector('.trace-card .dot')"): return False
    draw_ink(page)
    return until(page, "!document.querySelector('.trace-card .dot')", 1500)
def solve_memory(page):
    until(page, "document.querySelectorAll('.mem-card').length > 0 && !document.querySelector('.mem-card.matched')"); page.wait_for_timeout(400)
    faces = page.evaluate("[...document.querySelectorAll('.mem-front')].map(f => f.querySelector('.group') ? '#' + f.querySelectorAll('.thing').length : f.querySelector('.mem-num') ? '#' + f.textContent : f.querySelector('img') ? f.querySelector('img').getAttribute('src').match(/([0-9a-f]+)\\.webp/)[1] : f.textContent)")
    by = {}
    for i, f in enumerate(faces):
        key = f if re.fullmatch(r"#\d+|[0-9a-f]+", f) else next(w["emoji"] for w in L()["read"] if w["w"] == f)
        by.setdefault(key, []).append(i)
    for pair in by.values():
        for i in pair: page.locator(".mem-card").nth(i).dispatch_event("pointerdown"); page.wait_for_timeout(200)
        page.wait_for_timeout(700)
    return page.locator(".mem-card.matched").count() == len(faces)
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
SOLVE = {"count": solve_count, "digit": solve_digit, "order": solve_order, "read": solve_read, "type": solve_type, "math": solve_math, "car": solve_know, "space": solve_know, "body": solve_know, "house": solve_know, "money": solve_money, "clock": solve_clock, "farm": solve_know, "forest": solve_know, "sea": solve_know, "africa": solve_know, "food": solve_know, "comic": solve_comic, "keys": solve_keys, "abc": solve_abc, "mul": solve_mul, "eqn": solve_eqn, "phys": solve_phys, "sudoku": solve_sudoku, "tale": solve_tale, "trace": solve_trace,
         "memory": solve_memory, "robot": solve_robot, "blueprint": solve_blueprint, "logic": solve_choice, "numword": solve_numword, "pen": solve_pen, **({"film": solve_film} if CONTENT["films"] else {})}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ------------------------------------------------------------ the day opens on the path, and the hand shows where to begin
    c0, p0 = new_page(browser, settings={"name": "Ева"}); check(p0.query_selector(".walk .stop.now") is not None and not p0.query_selector(".play-btn"), "start: the path is the first thing she sees")
    check(until(p0, "document.querySelector('.show-hand.in')", 4000), "start: a hand shows the first stone"); shot(p0, "00-path"); play(p0); open_card(p0, "keys")
    check(p0.evaluate("[...document.querySelectorAll('.keys-line .ch')].map(c => c.textContent).join('')") == "ЕВА", "keyboard: the lesson begins with her name")
    check(until(p0, "document.querySelector('.bubble.show')", 2000), "silent: the instruction is written in a bubble"); check(solve_keys(p0), "keyboard: her name can be typed"); c0.close()

    # ------------------------------------------------------------ a whole day: six stops, then the valley
    ctx, page = new_page(browser, settings=SEASON)
    page.wait_for_timeout(500); shot(page, "01-start")
    play(page); page.wait_for_timeout(700); shot(page, "02-walk")
    check(page.evaluate("!!document.fullscreenElement"), "fullscreen: entered on play")
    page.evaluate("document.exitFullscreen()"); page.wait_for_selector(".comeback", timeout=3000)
    page.keyboard.press("KeyK"); page.wait_for_timeout(600)
    check(page.evaluate("!!document.fullscreenElement") and not page.query_selector(".comeback"), "fullscreen: any key brings it back")
    steps = state(page)["days"]["ru"]["steps"]
    check(steps == ["count", "farm", "count", "count", "film", "count"], f"walk: counting to ten comes first, alone ({', '.join(steps)})")
    page.click(".stop[data-i='3']", force=True); page.wait_for_timeout(300)
    check(page.query_selector(".game") is None, "walk: a later stone does not open yet")
    for i, g in enumerate(steps):
        page.click(f".stop[data-i='{i}']", force=True); page.wait_for_selector(f".game-{g}"); page.wait_for_timeout(500)
        shot(page, f"1{i}-{g}")
        rounds = page.locator(".steps .slot").count(); ok = True
        for r in range(rounds):
            solved = SOLVE[g](page)
            if not solved: print(f"     round {r + 1} of {g} not solved", flush=True); shot(page, f"fail-{g}-{r}")
            ok = solved and ok
            if not until(page, f"document.querySelectorAll('.steps .slot.on').length > {r} || !document.querySelector('.game') || document.querySelector('.level-card')", 60000): ok = False; print(f"     no new round after {r + 1}", flush=True); shot(page, f"fail-{g}-{r}-stuck"); break
        found = until(page, "document.querySelector('.found-card img, .level-card') || document.querySelector('.walk, .valley')", 60000); i == 0 and (page.wait_for_timeout(900), shot(page, "19-find"))
        for _ in range(12):  # a new level and a find may come one after the other
            if page.query_selector(".walk, .valley"): break
            if page.query_selector(".overlay"): page.keyboard.press("Enter")
            page.wait_for_timeout(500)
        check(ok and found and until(page, ".walk, .valley".join(["!!document.querySelector('", "')"]), 20000), f"walk: stop {i + 1} '{g}', {rounds} rounds, a find at the end")
        page.wait_for_timeout(400)
    check(page.query_selector(".valley") is not None and page.locator(".tray-piece").count() == 6, "valley: after the walk she builds with the day's six finds"); shot(page, "20-valley")
    b = page.query_selector(".tray-piece").bounding_box(); page.mouse.move(b["x"] + 20, b["y"] + 20); page.mouse.down(); page.mouse.move(400, 600, steps=8); page.mouse.up(); page.wait_for_timeout(300)
    v = state(page)["valley"]; check(len(v) == 1 and abs(v[0]["x"] - 29) < 3, "valley: a piece stands where the finger left it")
    for _ in range(5): page.keyboard.press("Digit1"); page.wait_for_timeout(250)
    b = page.query_selector(".piece").bounding_box(); page.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2); page.mouse.down(); page.mouse.move(b["x"] + b["width"] / 2 + 150, b["y"] + b["height"] / 2, steps=6); page.mouse.up()
    page.wait_for_timeout(1800); shot(page, "21-valley-built"); s = state(page)
    check(len(s["valley"]) == 6 and not s["bag"] and s["walks"] == 1 and s["valley"][0]["x"] > v[0]["x"] + 5, "valley: everything is placed and can be moved")
    check(len(s["log"]) == 6 and all(e["ok"] >= 1 for e in s["log"]) and s["srs"], "learning: results and repetition dates are written down")
    back(page); page.wait_for_timeout(500); shot(page, "22-walk-done")
    check(page.locator(".stop.past").count() == 6 and not page.query_selector(".stop.now"), "walk: done for today")

    # ------------------------------------------------------------ the book of discoveries
    page.click(".album-btn", force=True); page.wait_for_selector(".album-item"); known = []
    check(page.locator(".album-tab").count() == 2, "album: only what is open is in it")
    for t in range(2): known.append(page.locator(".album-item.known").count()); shot(page, f"23-album-{t}"); page.keyboard.press("ArrowRight"); page.wait_for_timeout(250)
    check(known[0] > 3, f"album: today's discoveries are there {known}")
    page.locator(".album-item:not(.known)").first.click(); check(until(page, "document.querySelector('.game')", 3000), "album: a shadow leads to where it can be found"); back(page); page.click(".home-btn", force=True)

    # ------------------------------------------------------------ the way to school: a season is learned, the next one opens
    ready = {"v": 8, "steps": 6, "levels": {"digit:ru": 10}, "course": {"lesson": 11, "at": 9, "ok": 9, "total": 149, "weak": {}}, "seen": {f"order:{k}": 1 for k in "abcd"}, "srs": {f"num:{n}": {"b": 3, "d": 1} for n in range(1, 11)}}
    for auto in (True, False):
        cw, pw = new_page(browser, progress=ready, settings={**SEASON, "auto": auto}); play(pw); pw.click(".stop[data-i='0']", force=True); pw.wait_for_selector(".game-count")
        pw.evaluate("new MutationObserver(() => document.querySelector('.new-world') && (window.__world = 1)).observe(document.body, {childList: true})")
        for r in range(20):
            if pw.query_selector(".level-up"): break
            solve_count(pw); until(pw, "document.querySelector('.level-up, .found-card') || document.querySelector('.many-wrap[data-want]') && !document.querySelector('.many-wrap .right')", 20000)
        check(until(pw, "document.querySelector('.level-card')", 9000), "levels: the last level of counting is passed"); pw.wait_for_timeout(700); shot(pw, "24-level"); pw.keyboard.press("Enter")
        for r in range(40):  # the stop goes on to its end: tasks, a find, then the next season or the walk
            if pw.query_selector(".new-world") or pw.query_selector(".walk"): break
            if pw.query_selector(".found-card"): pw.wait_for_timeout(300); pw.keyboard.press("Enter"); pw.wait_for_timeout(500)
            elif pw.query_selector(".many-wrap") and not pw.query_selector(".overlay"): solve_count(pw); pw.wait_for_timeout(500)
            else: pw.wait_for_timeout(250)
        ok = pw.evaluate("!!window.__world")
        if not auto: check(not ok and state(pw)["chapter"] == 0, "season: with the switch off the next one waits for a parent"); cw.close(); continue
        shot(pw, "24-new-world"); pw.query_selector(".new-world") and pw.keyboard.press("Enter"); pw.wait_for_selector(".walk"); st = state(pw)
        check(ok and st["chapter"] == 1 and st["world"] == "snow" and st["course"]["lesson"] == 12, "season: what is learned opens the next hero and place")
        check(st["days"]["ru"]["steps"][0] == "keys" and "count" in st["days"]["ru"]["steps"], f"season: the keyboard comes, the numbers stay ({', '.join(st['days']['ru']['steps'])})")
        pw.click(".hero-btn", force=True); pw.wait_for_selector(".world-card"); pw.wait_for_timeout(400); shot(pw, "25-worlds")
        check(pw.locator(".world-card.shut").count() == 5 and pw.locator(".goal").count() == 3, "season: two worlds open, five ahead")
        pw.locator(".world-card").nth(0).click(); pw.wait_for_timeout(300); check(state(pw)["world"] == "sky", "season: she chooses who goes with her"); cw.close()

    # ------------------------------------------------------------ the season ends with its film, then the next hero comes
    if "story-1-end" in CONTENT["films"]:
        cw, pw = new_page(browser, progress={**ready, "shown": {**{f"ep:{g}:{q}": 1 for g in L0["story"] for q in ("start", "end")}, "film:story-1-open": 1}}, settings={**SEASON, "auto": True}, story=True); play(pw); pw.click(".stop[data-i='0']", force=True); pw.wait_for_selector(".game-count")
        for r in range(160):
            if pw.query_selector(".cinema") or pw.query_selector(".new-world"): break
            if pw.query_selector(".level-card"): pw.wait_for_timeout(500); pw.keyboard.press("Enter"); pw.wait_for_timeout(600)
            elif pw.query_selector(".found-card"): pw.wait_for_timeout(300); pw.keyboard.press("Enter"); pw.wait_for_timeout(500)
            elif pw.query_selector(".many-wrap[data-want]"): solve_count(pw); pw.wait_for_timeout(400)
            else: pw.wait_for_timeout(250)
        check(pw.query_selector(".cinema.story") is not None and not pw.query_selector(".new-world"), "story: the season ends with its film"); pw.keyboard.press("Enter"); check(until(pw, "document.querySelector('.new-world')", 5000), "story: then the next hero comes"); cw.close()

    # ------------------------------------------------------------ the story: every skill opens with its episode
    ce, pe = new_page(browser, settings={**SEASON, "place": "auto"}, story=True); play(pe); pe.wait_for_timeout(600); pe.click(".stop.now", force=True); check(until(pe, "document.querySelector('.cinema')", 4000) and until(pe, "document.querySelector('.cinema-pic').currentTime > 0.4", 9000) and pe.inner_text(".cinema-line") == L0["films"]["story-1-open"]["shots"][0], "story: it begins with the film about the library in the clouds"); pe.wait_for_timeout(1500); shot(pe, "27-film")
    [(poke(pe, ".cinema-btn.on"), pe.wait_for_timeout(350)) for _ in L0["films"]["story-1-open"]["shots"][1:]]; pe.wait_for_timeout(500); check(pe.inner_text(".cinema-line") == L0["films"]["story-1-open"]["shots"][-1], "story: the last words call her to count"); poke(pe, ".cinema-btn.on")
    check(until(pe, "document.querySelector('.game-count')", 3000), "story: after the last line the game begins"); pe.click(".home-btn", force=True); pe.wait_for_selector(".walk"); pe.click(".stop.now", force=True); pe.wait_for_timeout(500); check(not pe.query_selector(".episode") and pe.query_selector(".game-count") is not None, "story: it is told once"); ce.close()
    for l in ("ru", "en", "uz"): check(set(CONTENT["languages"][l]["story"]) >= {"count", "digit", "order", "keys", "memory", "abc", "trace", "math", "logic", "robot", "blueprint", "read", "numword", "pen", "type", "money", "clock", "mul", "eqn", "sudoku"}, f"story: every skill has its episode ({l})")

    # ------------------------------------------------------------ sounds and the hint
    cn, pn = new_page(browser, progress={"v": 8, "course": {"lesson": 9, "at": 0, "ok": 0, "total": 0, "weak": {}}}, settings=SEASON); pn.evaluate("(() => { window.__plays = window.__tones = 0; const s = AudioBufferSourceNode.prototype.start, o = OscillatorNode.prototype.start; AudioBufferSourceNode.prototype.start = function (...a) { window.__plays++; return s.apply(this, a); }; OscillatorNode.prototype.start = function (...a) { window.__tones++; return o.apply(this, a); }; })()")
    play(pn); open_card(pn, "count"); until(pn, "document.querySelector('.many-wrap[data-want]')", 20000); pn.wait_for_timeout(700); n0 = pn.evaluate("window.__plays"); pn.hover(".num-key[data-n='7']"); pn.wait_for_timeout(900)
    check(pn.evaluate("window.__plays") == n0, "sound: nothing talks under the mouse"); t0 = pn.evaluate("window.__tones"); want = int(pn.get_attribute(".many-wrap", "data-want")); bad = 9 if want != 9 else 8
    poke(pn, f".num-key[data-n='{bad}']"); pn.wait_for_timeout(150); check(pn.evaluate("window.__tones") > t0 and not pn.query_selector(".helper"), "sound: a wrong answer has its own")
    for _ in range(2): poke(pn, f".num-key[data-n='{bad}']"); pn.wait_for_timeout(250)
    check(until(pn, "document.querySelector('.helper')", 2000), "hint: after three mistakes somebody comes"); pn.wait_for_timeout(900); shot(pn, "26-hint"); check(until(pn, "document.querySelector('.num-key.glow')", 15000), "hint: it counts together and shows the way"); poke(pn, f".num-key[data-n='{want}']"); check(until(pn, "!document.querySelector('.helper')", 9000), "hint: it goes when the task is done")
    check(all(os.path.exists(f"{DIST}/assets/voice/{l}/n_{k}.mp3") for l in ("ru", "en", "uz") for k in range(1, 11)) if srv else True, "names: every number has a name in three languages")
    back(pn); check(pn.locator(".book .card").count() == 5 + bool(CONTENT["films"]), "season: the book shows only what is open"); cn.close()

    # ------------------------------------------------------------ the device pauses audio: the game must go on
    c3, p3 = new_page(browser, settings={"speech": True}); p3.evaluate("AudioContext.prototype.resume = () => Promise.resolve(); AudioBufferSourceNode.prototype.start = function () {}")
    play(p3); open_card(p3, "read"); solve_read(p3)
    check(until(p3, "document.querySelector('.choice-card') && !document.querySelector('.choice-card.right')", 9000), "sound: a silent device does not freeze the game"); c3.close()

    # ------------------------------------------------------------ first visit: no waiting for the network
    c2, p2 = new_page(browser, settings={"speech": True}); play(p2); open_card(p2, "read")
    t = time.time(); solve_read(p2); until(p2, "document.querySelector('.choice-card') && !document.querySelector('.choice-card.right')", 20000)
    dt = time.time() - t; check(dt < 7, f"speed: next question {dt:.1f} s after the first one was asked, on a cold start"); c2.close()

    # ------------------------------------------------------------ every activity from the book
    ctx.close(); ctx, page = new_page(browser, settings={"limit": 0}); play(page)
    for g in SOLVE:
        open_card(page, g); shot(page, f"30-{g}")
        ok = SOLVE[g](page); page.wait_for_timeout(400)
        check(ok, f"book: {g}"); back(page)
    open_card(page, "type"); before = page.evaluate("document.querySelectorAll('.ch.on').length")
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.down(k)
    for k in ["KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY"]: page.keyboard.up(k)
    page.wait_for_timeout(400)
    check(page.evaluate("document.querySelectorAll('.ch.on').length") == before, "palm: banging on the keys types nothing")
    check(page.evaluate("""() => { const e = new KeyboardEvent('keydown', {code:'KeyW', key:'w', ctrlKey:true, bubbles:true, cancelable:true}); window.dispatchEvent(e); return e.defaultPrevented; }"""), "guard: Ctrl+W is held")

    # ------------------------------------------------------------ parents
    page.click(".gear", force=True); page.wait_for_timeout(300)
    check(page.query_selector(".parent-check") is None, "parent: a short tap does not open")
    def parents():
        b = page.query_selector(".gear").bounding_box(); page.mouse.move(b["x"] + 10, b["y"] + 10); page.mouse.down(); page.wait_for_timeout(2700); page.mouse.up()
        page.wait_for_selector(".parent-check"); a, c = map(int, re.findall(r"(\d+) \+ (\d+)", page.inner_text(".parent-check"))[0])
        page.click(f".parent-check .answers button:text-is('{a + c}')", force=True); page.wait_for_selector(".overlay.parent")
    parents(); shot(page, "40-parent")
    page.eval_on_selector(".panel", "e => e.scrollTop = 420"); page.wait_for_timeout(200); shot(page, "41-parent-skills")
    check(page.locator(".skill").count() == len(GAMES) and page.locator(".way-ch").count() == 7 and "Прогулка" in page.inner_text(".panel"), "parent: skills and time are shown")
    page.evaluate("document.querySelectorAll('.way-ch')[1].open = true"); page.click(".way-games [data-g='sea']", force=True); page.evaluate("document.querySelectorAll('.way-ch')[4].open = true"); page.locator(".way-ch").nth(4).locator(".go").click(); shot(page, "41-parent-seasons")
    page.click(".levels .level-row:has(b:text-is('Сложение')) .seg-btn:text-is('до 100')", force=True); page.fill(".name-row input", "Ева")
    check(state(page)["levels"]["math:ru"] == 34, "parent: the starting level can be chosen")
    page.click(".seg-btn:text-is('Зима')", force=True); page.click(".panel-top .btn", force=True); page.wait_for_timeout(600)
    check("snow" in page.evaluate("document.querySelector('.bg').style.backgroundImage"), "parent: the place changed"); shot(page, "42-snow")
    page.click(".book-btn", force=True); page.wait_for_selector(".book"); check(not page.query_selector(".card-sea") and page.query_selector(".card-farm") is not None, "parent: a closed game is gone from the book")
    st = state(page); check(st["chapter"] == 4 and "read" in st["days"]["ru"]["steps"], f"parent: another season can be chosen ({', '.join(st['days']['ru']['steps'])})")
    ctx.close()

    # ------------------------------------------------------------ evening: the day's time is over
    day = time.strftime("%Y-%m-%d")
    ctx, page = new_page(browser, progress={"v": 8, "time": {day: 3000}})
    play(page); page.wait_for_timeout(700); shot(page, "50-evening")
    check(page.query_selector(".evening") is not None and not page.query_selector(".stop"), "evening: comes when the time is over")
    page.keyboard.press("Enter"); page.wait_for_timeout(200)
    check(page.query_selector(".evening") is not None, "evening: keys do not open anything")
    parents(); page.click("button:text-is('Разрешить ещё 10 минут')", force=True); page.click(".panel-top .btn", force=True); page.wait_for_timeout(500)
    check(page.query_selector(".walk") is not None, "evening: a parent can allow ten more minutes")
    ctx.close()

    # ------------------------------------------------------------ all levels: every kind of task appears and can be solved
    def run(lang, g, lv, n, extra=None):
        LANG["v"] = lang; key = g if g in ("robot", "blueprint", "memory", "sudoku") else f"{g}:{lang}"
        c, pg = new_page(browser, lang, progress={"v": 8, "chapter": 6, "levels": {key: lv}, "course": {"lesson": lv if g in ("count",) else 12, "at": 0, "ok": 0, "total": 0, "weak": {}}}, settings={"limit": 0, **(extra or {})}); play(pg); open_card(pg, g); kinds, bad = set(), 0
        for r in range(n):
            until(pg, "document.querySelector('.stage > *') && !document.querySelector('.right, .fade, .result.good')", 25000); pg.wait_for_timeout(250)
            m = pg.query_selector(".math-play"); ph = pg.query_selector(".phys-lab, .keys-card, .digit-wrap"); kinds.add((re.search(r"m-(\w+)", m.get_attribute("class")) or ["", "-"])[1] if m else re.search(r"\b[lkcd]-(\w+)", ph.get_attribute("class"))[1] if ph and re.search(r"\b[lkcd]-(\w+)", ph.get_attribute("class")) else "do" if pg.query_selector(".do-dots") else "sent" if pg.query_selector(".scene") else "word" if pg.query_selector(".rows") else "ear" if pg.query_selector(".ch:empty:not(.gap)") else "line" if pg.query_selector(".ch.gap") else "pic" if pg.query_selector(".read-card") else "-")
            if not SOLVE[g](pg): bad += 1; shot(pg, f"bad-{lang}-{g}-{lv}-{r}")
            if g == "type": until(pg, "!document.querySelector('.ch.now')", 500); until(pg, "document.querySelector('.ch.now')", 12000)
        shot(pg, f"60-{lang}-{g}-{lv}"); c.close(); check(bad == 0, f"{lang} {g} level {lv}: {n} rounds, kinds: {', '.join(sorted(kinds))}")
    for lv, n in ((5, 9), (14, 9), (26, 9), (40, 9)): run("ru", "math", lv, n)
    for lv, n in ((0, 3), (10, 4), (20, 4), (30, 5), (60, 8)): run("ru", "read", lv, n)
    for lv, n in ((2, 2), (12, 4), (24, 3), (40, 3)): run("ru", "type", lv, n, {"name": "Ева"})
    for g in ("car", "space", "body"): run("ru", g, 10, 7)
    run("ru", "house", 0, 5)
    for g in ("farm", "forest", "sea", "africa", "food"): run("ru", g, 0, 7)
    c, pg = new_page(browser, "ru"); play(pg); open_card(pg, "house")
    for _ in range(14): poke(pg, ".enc-play"); pg.wait_for_timeout(260); pg.query_selector(".enc-scene svg.run") or None
    check(until(pg, "document.querySelector('.enc-scene svg.run') || document.querySelector('.enc-scene svg.assemble')", 2000), "encyclopedia: the house builds itself"); shot(pg, "61-house"); c.close()
    for lv, n in ((0, 6), (12, 8), (30, 4)): run("ru", "money", lv, n)
    for lv, n in ((0, 3), (9, 6), (20, 4)): run("ru", "clock", lv, n)
    for lv, n in ((0, 10), (1, 10), (2, 10), (6, 5), (7, 4), (8, 4), (9, 6), (10, 6), (11, 10)): run("ru", "count", lv, n)
    for lv, n in ((0, 6), (14, 8)): run("ru", "digit", lv, n)
    for lv, n in ((0, 2), (5, 2), (8, 2), (11, 3), (19, 2)): run("ru", "pen", lv, n)
    run("ru", "memory", 0, 2, {"open": {"memory": True, "read": False}})
    run("ru", "order", 0, 3); run("ru", "keys", 14, 6, {"speech": True}); run("ru", "read", 0, 3, {"speech": True})
    for lv, n in ((0, 5), (10, 8), (30, 8)): run("ru", "keys", lv, n)
    run("ru", "abc", 0, 3)
    for lv, n in ((0, 6), (12, 7), (32, 7)): run("ru", "mul", lv, n)
    for lv, n in ((0, 5), (10, 7), (20, 7)): run("ru", "eqn", lv, n)
    for lv, n in ((0, 5), (6, 5), (12, 5)): run("ru", "phys", lv, n)
    run("ru", "sudoku", 0, 2); run("ru", "sudoku", 6, 2); run("ru", "tale", 0, 1); run("ru", "logic", 12, 7)
    # the way is walked in order: before its turn a skill is only a game
    c, pg = new_page(browser, "ru", settings=SEASON); play(pg); pg.click(".book-btn", force=True); pg.wait_for_selector(".book"); check(pg.query_selector(".card-digit.ahead") is not None and pg.query_selector(".card-count.main") is not None, "order: counting glows, the digits are ahead")
    was = state(pg); pg.click(".card-digit", force=True); pg.wait_for_selector(".game-digit")
    for _ in range(5): solve_digit(pg); pg.wait_for_timeout(1500)
    back(pg); now = state(pg); check(now["levels"] == was["levels"] and now["seen"] == was["seen"] and now["bag"] == was["bag"] and now["srs"] == was["srs"] and not now["log"], "order: digits played before their turn leave no trace")
    pg.click(".card-count", force=True); pg.wait_for_selector(".lv"); pg.wait_for_timeout(300); check(pg.locator(".lv-spot").count() == 12 and pg.locator(".lv-spot.later").count() == 11, "levels: twelve on the map, the first one is open"); pg.locator(".lv-spot.later").first.click(force=True); pg.wait_for_timeout(300); check(pg.query_selector(".lv") is not None, "levels: a closed one stays closed"); c.close()
    # a passed level can be played again, and that does not move the course
    c, pg = new_page(browser, "ru", progress={"v": 8, "course": {"lesson": 3, "at": 2, "ok": 2, "total": 32, "weak": {}}}, settings=SEASON); play(pg); pg.click(".book-btn", force=True); pg.wait_for_selector(".book"); pg.click(".card-count", force=True); pg.wait_for_selector(".lv"); pg.wait_for_timeout(300); pg.locator(".lv-spot.past").first.click(force=True); pg.wait_for_selector(".many-wrap"); ok = all(solve_count(pg) for _ in range(3)); st = state(pg)["course"]
    check(ok and st["lesson"] == 3 and st["at"] == 2, "levels: a passed one can be played again"); c.close()
    # even steps: ten right sums are one step, not a jump
    c, pg = new_page(browser, "ru", progress={"v": 8, "chapter": 6}); play(pg); open_card(pg, "math")
    for _ in range(10): solve_math(pg); until(pg, "!document.querySelector('.right') || document.querySelector('.level-up')", 9000)
    check(until(pg, "document.querySelector('.level-card')", 6000), "levels: a new one is shown with its prize"); st = state(pg); check(st["levels"]["math:ru"] == 1, f"steps: ten right sums lead from 0 to {st['levels']['math:ru']}"); c.close()
    # turn the hands with a finger
    c, pg = new_page(browser, "ru", progress={"v": 8, "chapter": 6, "levels": {"clock:ru": 0}}); play(pg); open_card(pg, "clock")
    for _ in range(12):
        if pg.query_selector(".dial.live"): break
        back(pg); open_card(pg, "clock")
    b = pg.query_selector(".dial svg").bounding_box(); cx, cy, r_ = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, b["width"] / 2
    pg.mouse.move(cx, cy - r_ * 0.4); pg.mouse.down(); pg.mouse.move(cx + r_ * 0.4, cy, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    check("rotate(90deg)" in pg.evaluate("document.querySelector('.hand.hour').style.transform").replace("450", "90"), "clock: the hour hand follows the finger to three"); c.close()
    run("ru", "comic", 0, 4); run("ru", "logic", 30, 4); run("ru", "robot", 4, 1); run("ru", "blueprint", 4, 1); run("ru", "memory", 9, 1)
    for lang in ("en", "uz"):
        for g, lv, n in (("count", 0, 2), ("digit", 0, 3), ("pen", 12, 2), ("numword", 7, 3), ("farm", 0, 9), ("forest", 0, 9), ("sea", 0, 7), ("africa", 0, 7), ("food", 0, 8), ("keys", 0, 3), ("keys", 14, 4), ("abc", 0, 2), ("mul", 8, 2), ("eqn", 8, 2), ("phys", 4, 5), ("tale", 0, 1), ("read", 4, 2), ("read", 32, 3), ("read", 60, 4), ("type", 12, 2), ("type", 40, 2), ("math", 12, 3), ("car", 10, 5), ("space", 10, 2), ("body", 10, 2), ("house", 0, 5), ("money", 12, 3), ("clock", 9, 3), ("comic", 0, 1), ("trace", 0, 1), ("memory", 0, 1)): run(lang, g, lv, n)
    # the letters that share a sign with another one, and the first six, each on its own page
    for lang, ids in (("en", ("S", "C", "T")), ("uz", ("s", "h", "n", "g", "c"))):
        LANG["v"] = lang; bad = []
        for u in [u for u in L()["units"] if u["label"].upper() in [i.upper() for i in ids]]:
            seen = {f"abc:{lang}:{x['id']}": 40 for x in L()["units"]}; seen[f"abc:{lang}:{u['id']}"] = 0
            c, pg = new_page(browser, lang, progress={"v": 8, "chapter": 6, "seen": seen}); play(pg); open_card(pg, "abc"); done = False
            for _ in range(5):
                until(pg, "document.querySelector('.abc-page:not(.right):not(.small)')", 20000); mine = pg.inner_text(".abc-letter").replace("\n", "") == u["label"]; ok = solve_abc(pg)
                if not ok or mine: done = ok; break
            if not done: bad.append(u["label"]); shot(pg, f"bad-letter-{lang}-{u['label']}")
            c.close()
        check(not bad, f"{lang}: every shared letter can be found in a word {bad}")
    LANG["v"] = "ru"

    # Uzbek digraph: two keys for one letter
    LANG["v"] = "uz"; seen = {f"abc:uz:{u['id']}": 40 for u in L()["units"] if len(u["keys"]) == 1}
    ctx, page = new_page(browser, "uz", progress={"v": 8, "chapter": 6, "seen": seen}); play(page); open_card(page, "abc"); ok = False
    for _ in range(12):
        until(page, "document.querySelector('.abc-page:not(.right):not(.small)')", 20000); lab = page.inner_text(".abc-letter").replace("\n", "")
        if lab in ("Sh", "Ch", "Ng"): shot(page, "72-uz-digraph"); ok = solve_abc(page); break
        solve_abc(page); page.wait_for_timeout(900)
    check(ok, f"uz: the digraph {lab} takes two keys"); ctx.close(); LANG["v"] = "ru"

    # ------------------------------------------------------------ tablet and phone, by touch
    for tag, vp in (("tablet", {"width": 820, "height": 1180}), ("phone", {"width": 412, "height": 860})):
        ctx, page = new_page(browser, viewport=vp, has_touch=True, is_mobile=True)
        finger(page); page.wait_for_timeout(500); shot(page, f"80-{tag}-walk")
        b = page.locator(".gear").bounding_box(); check(b["x"] >= 0 and b["x"] + b["width"] <= vp["width"], f"{tag}: the way to the parents' page is on the screen")
        page.tap(".book-btn", force=True); page.wait_for_selector(".book"); shot(page, f"81-{tag}-book")
        page.tap(".card-keys", force=True); page.wait_for_timeout(900); shot(page, f"82-{tag}-keys")
        page.tap(f".key[data-code='{target(page)}']", force=True); check(until(page, "document.querySelector('.keys-line .ch.on')", 3000), f"{tag}: the on-screen key works")
        page.tap(".home-btn", force=True); page.wait_for_selector(".book")
        for g in ("count", "digit", "order", "keys", "abc", "mul", "eqn", "phys", "sudoku", "tale", "read", "type", "math", "trace", "robot", "blueprint", "logic", "memory", "car", "space", "body", "house", "farm", "forest", "sea", "africa", "food", "money", "clock", "comic", *(["film"] if CONTENT["films"] else [])):
            page.tap(f".card-{g}", force=True); enter(page); page.wait_for_timeout(900); shot(page, f"83-{tag}-{g}")
            if page.query_selector(".cinema"):  # an experiment begins with its film
                check(page.evaluate("(() => { const r = document.querySelector('.cinema-btn.out').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; })()"), f"{tag}: the film before {g} can be closed"); page.tap(".cinema-btn.out", force=True); page.wait_for_timeout(300)
            wide = page.evaluate("[...document.querySelectorAll('.stage *, .kbd')].filter(e => !e.ownerSVGElement && !e.closest('.cinema-grid > *')).some(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < -4 || r.right > innerWidth + 4 || r.bottom > innerHeight + 4); })")
            if g == "film": check(page.evaluate("(() => { const g = document.querySelector('.cinema-grid'); g.scrollTop = 9999; const r = g.lastElementChild.getBoundingClientRect(), ok = r.bottom <= innerHeight + 4; g.scrollTop = 0; return ok && g.firstElementChild.getBoundingClientRect().top >= 0; })()"), f"{tag}: the last film on the shelf can be reached")
            check(not wide, f"{tag}: {g} fits the screen")
            page.tap(".home-btn", force=True); page.wait_for_selector(".book, .lv")
            if page.query_selector(".lv"): page.tap(".home-btn", force=True); page.wait_for_selector(".book")
        ctx.close()

    # ------------------------------------------------------------ swipes and "back" on a tablet
    ctx, page = new_page(browser, viewport={"width": 1180, "height": 820}, has_touch=True, is_mobile=True, settings={"limit": 0}); cdp = ctx.new_cdp_session(page)
    def swipe(x1, y1, x2, y2):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x1, "y": y1}]})
        for k in range(1, 9): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x1 + (x2 - x1) * k / 8, "y": y1 + (y2 - y1) * k / 8}]}); page.wait_for_timeout(15)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); page.wait_for_timeout(250)
    mid = lambda sel, n=0: (lambda b: (b["x"] + b["width"] / 2, b["y"] + b["height"] / 2))(page.locator(sel).nth(n).bounding_box())
    page.evaluate("(() => { Element.prototype.requestFullscreen = () => Promise.reject(new Error(1)); })()")  # headless full screen cannot scroll by touch
    finger(page); x, y = mid(".stop.now"); swipe(x, y, x + 300, y); check(page.query_selector(".walk") is not None, "swipe: sliding over a stone opens nothing")
    page.tap(".book-btn", force=True); page.wait_for_selector(".book"); x, y = mid(".card-read"); swipe(x, y, x, y + 250); check(page.query_selector(".book") is not None, "swipe: sliding over the book opens nothing")
    page.tap(".card-read", force=True); page.wait_for_selector(".choice-card"); page.wait_for_timeout(700); a_, b_ = mid(".choice-card", 0), mid(".choice-card", 1); swipe(*a_, *b_)
    check(not page.query_selector(".choice-card.right, .choice-card.shake"), "swipe: sliding over the answers chooses nothing"); swipe(4, 400, 700, 410); check(page.query_selector(".game-read") is not None, "swipe: from the edge nothing is left")
    for i in range(page.locator(".choice-card").count()):
        page.locator(".choice-card").nth(i).tap(force=True); page.wait_for_timeout(250)
        if page.query_selector(".choice-card.right"): break
    check(page.query_selector(".choice-card.right") is not None, "swipe: a tap still answers at once")
    page.evaluate("history.back()"); check(until(page, "document.querySelector('.book')", 3000), "back: from an activity to the book"); page.wait_for_timeout(300); page.evaluate("history.back()"); check(until(page, "document.querySelector('.walk')", 3000), "back: from the book to the walk")
    page.wait_for_timeout(300); page.evaluate("history.back()"); page.wait_for_timeout(600); check(page.query_selector(".walk") is not None, "back: on the walk it stays"); page.evaluate("document.exitFullscreen?.().catch(() => 0)"); page.wait_for_timeout(300)
    check(page.query_selector(".comeback") is None, "tablet: leaving full screen asks nothing"); page.tap(".album-btn", force=True); page.wait_for_selector(".album-sheet"); [(page.keyboard.press("ArrowRight"), page.wait_for_timeout(250)) for _ in range(5)]; page.wait_for_timeout(300)  # the page of words is the long one
    swipe(600, 700, 600, 300); page.wait_for_timeout(500); check(page.evaluate("document.querySelector('.album-sheet').scrollTop") > 50, "swipe: the book of discoveries scrolls"); ctx.close()

    # ------------------------------------------------------------ offline
    ctx, page = new_page(browser, "en"); play(page)
    for _ in range(150):
        done = page.evaluate("async () => { const k = await caches.keys(); if (!k.length) return 0; const c = await caches.open(k[0]); return (await c.keys()).length; }")
        if done > 1500: break
        page.wait_for_timeout(1000)
    check(done > 1500, f"offline: {done} files are kept")
    page.evaluate("navigator.serviceWorker.ready.then(() => 1)"); page.wait_for_timeout(1500)
    ctx.set_offline(True); page.reload(); play(page); open_card(page, "read"); shot(page, "90-offline")
    check(page.evaluate("fetch('./assets/voice/en/l_41.mp3').then(r => r.ok)"), "offline: the voice works"); ctx.close(); browser.close()

srv and srv.terminate()
uniq = sorted(set(errors))
for e in uniq: print("ERROR", e)
print(f"\n{len(fails)} failed checks, {len(uniq)} page errors")
sys.exit(1 if fails or uniq else 0)
