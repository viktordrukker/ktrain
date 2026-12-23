"""Ступени игры «Буквы в облаках»: content.json -> levels.json (схема описана в README.md).
    python3 -I build_levels.py            пишет levels.json рядом с собой
    python3 -I check_levels.py            проверяет его отдельно, своим кодом
Всё берётся из src/data/content.json. То, чего там нет, добавлено здесь руками и помечено в levels.json как "new":
разбивка английских слов (EN_CHUNKS), порядок клавиш (KEYS), несколько предложений (NEW_SENTENCES)."""
import json, os, random, re
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, "../../src/data/content.json"), encoding="utf-8"))
PER_LEVEL, LEVELS = 8, 3
LANGS = ("ru", "en", "uz")

# Клавиши трёх кругов. Поровну на левую и правую руку; выбраны перебором: какие четыре + четыре дают больше всего слов с картинкой.
# В каждом круге три ступени: что нового на первой, второй и третьей.
KEYS = {
    "ru": [["АМОЛ", "СД", "КШ"], ["ИНР", "ВТ", "ЕПГ"], ["УБЯЗЧ", "ЫЖЦЬЙ", "ЁХФЮЭЩ"]],
    "en": [["ATNO", "MI", "RC"], ["ESPH", "UD", "WL"], ["BGKF", "YVJ", "XZQ"]],
    "uz": [["OTAN", "IR", "EK"], ["LMSU", "BY", "QV"], ["HPDG", "ZXʻ", "FJC"]],
}
VOW = {"ru": "АОУИЫЕЁЮЯЭ", "en": "AEIOU", "uz": "AOUIE"}
LEFT = set("Backquote KeyQ KeyW KeyE KeyR KeyT KeyA KeyS KeyD KeyF KeyG KeyZ KeyX KeyC KeyV KeyB".split())

# В английском слогов нет в content.json, и по слогам его читать не учат: звук складывают с окончанием (C + AT).
# Поэтому место слога занимает «кусочек»: гласная с тем, что после неё, или две буквы с одним звуком (SH, CH, EE).
EN_CHUNKS = {w.replace(" ", ""): w.split() for w in """
C AT|C AR|M OM|C ORN|M OON|T R AIN|C AR R OT|TO MA TO
S UN|D AD|C OW|OW L|S T AR|LI ON|P EAR|SH IP|T R EE|AP P LE|H OR SE|P AN DA|M EL ON|L EM ON|H OU SE|CH EE SE|T EA P OT|WH ALE|R OO S T ER|S N OW M AN|T UR T LE|D OL PH IN|AIR P L ANE|EL E PH AN T|CH ERR IES|WA T ER M EL ON|HE LI C OP T ER
D OG|P IG|F R OG|B US|B EE|B EAR|B ALL|F OX|C AKE|F ISH|D UCK|M ILK|K ITE|R OCK ET|CH ICK|B UN N Y|T I G ER|R AIN B OW|F L OW ER|BA NA NA|M ON K EY|B R EAD|E GG|KO A LA|Z E B RA|B ALL OON|G R APES|LA DY B UG|P EN G UIN|H EDGE H OG|GI R AFFE|BI CY C LE|UM B R EL LA|B UT T ER F LY|S T R AW B ERR Y
""".replace("\n", "|").split("|") if w.strip()}
# Маленькие настоящие слова и окончания, которые тоже выигрываются, хотя картинки у них нет.
EN_EXTRA = [["IN", "ON", "AN", "IT", "AM", "NO", "OR"], ["UP", "US", "HE", "WE"], ["BY", "GO"]]

# Форма слова, которую не узнать по началу; остальные формы находит функция base().
FORMS = {"ЦВЕТКУ": "ЦВЕТОК", "ЗОНТ": "ЗОНТИК", "ЗОНТА": "ЗОНТИК", "ЛЬВА": "ЛЕВ", "TUGS": "", "PLANE": "AIRPLANE"}
# Предложения, которых в content.json нет: только из выигранных слов, картинка складывается из уже имеющихся (как scenes).
NEW_SENTENCES = {
    "ru": [["КОТ СИДИТ НА МАШИНЕ", "КОТ СИДИТ ПОД ДЕРЕВОМ"], ["ЛЕВ СИДИТ НА ДЕРЕВЕ", "ЛЕВ СИДИТ ПОД ДЕРЕВОМ"], ["КОРОВА ЕДЕТ НА МАШИНЕ", "КОРОВА ЕДЕТ НА РАКЕТЕ"]],
    "en": [],
    "uz": [["BITTA AYIQ VA IKKITA TULKI", "IKKITA AYIQ VA BITTA TULKI"], ["BITTA KEMA VA IKKITA BALIQ", "IKKITA KEMA VA BITTA BALIQ"], ["BITTA OT VA IKKITA IT", "IKKITA OT VA BITTA IT"], ["BITTA BANAN VA IKKITA LIMON", "IKKITA BANAN VA BITTA LIMON"]],
}
AND = {"ru": "И", "en": "AND", "uz": "VA"}
FINAL = {"ru": ["АЙЯ ИДЁТ ДОМОЙ", "МАМА И ПАПА ЖДУТ"], "en": ["AYA IS GOING HOME", "MOM AND DAD ARE WAITING"], "uz": ["AYA UYGA KETYAPTI", "ONA VA OTA KUTYAPTI"]}

STAGES = [  # вид работы, круг, сезон, мир
    ("letters", 1, 2, "snow"), ("syllables", 1, 2, "snow"), ("letters", 2, 3, "sound"), ("syllables", 2, 3, "sound"), ("words", 2, 5, "cubs"),
    ("letters", 3, 5, "cubs"), ("syllables", 3, 5, "cubs"), ("words", 3, 6, "swift"), ("sentences", 3, 7, "steppe")]
# Чем задание отличается от предыдущего. Работа одна и та же, трудность каждый раз другая; объяснение каждого слова в README.md.
PLAN = {
    "letters": [["meet", "up", "meet", "down", "fork", "other", "hands", "call"], ["meet", "up", "fork", "other", "down", "fog", "hands", "call"], ["meet", "fog", "fork", "other", "up", "down", "hands", "call"]],
    "syllables": [["up", "fork", "other", "up", "fork", "other", "fog", "call"], ["up", "fork", "other", "blind", "lost", "fork", "other", "call"], ["blind", "fork", "other", "lost", "fog", "fork", "other", "call"]],
    "words": [["up", "fork", "other", "up", "fork", "other", "lost", "call"], ["up", "fork", "other", "fog", "fork", "other", "blind", "call"], ["fork", "other", "lost", "fork", "other", "blind", "fog", "call"]],
    "sentences": [["up", "fork", "other", "up", "fork", "other", "fog", "blind"], ["up", "fork", "other", "blind", "fork", "other", "fog", "lost"], ["blind", "fork", "other", "up", "lost", "fork", "other", "home"]],
}


class Lang:
    def __init__(s, l):
        L = s.L = C["languages"][l]; s.l = l
        s.code = {c.split(":")[1]: c.split(":")[0] for r in L["keyboard"]["rows"] for c in r}
        s.pic = OrderedDict((w["w"], w["emoji"]) for w in L["read"]); s.syl = {w["w"]: w["syl"] for w in L["read"]}
        s.rnd = random.Random("cloud-keys-" + l)
        s.keys = [[list(x) for x in c] for c in KEYS[l]]
        s.wins = OrderedDict()                    # выигранное: что -> где
        s.words, s.sent = OrderedDict(), OrderedDict()

    def chars(s, t): return [c for c in t.upper() if c in s.code]
    def units(s, t): return re.findall(r"[OG]ʻ|SH|CH|.", t) if s.l == "uz" else re.findall(r".[ЬЪ]?", t) if s.l == "ru" else list(t)
    def opened(s, circle, level):
        o = [k for c in s.keys[:circle - 1] for x in c for k in x]
        return o + [k for x in s.keys[circle - 1][:level] for k in x]
    def alphabet(s, keys):
        """Буквы, которые можно показать на облаке. В узбекском C отдельно не бывает, зато есть Sh, Ch, Oʻ, Gʻ; мягкий знак один не звучит."""
        if s.l == "ru": return [k for k in keys if k not in "ЬЪ"]
        if s.l == "en": return list(keys)
        return [k for k in keys if k not in "ʻCW"] + [x for x in ("SH", "CH", "Oʻ", "Gʻ") if set(x) <= set(keys)]
    def typable(s, t, keys): return set(s.chars(t)) <= set(keys)

    def clouds(s, w):
        """Слово как цепочка облаков: КОШКА -> КО Ш КА. Слияние согласной с гласной, остальные согласные рядом, как в букварях."""
        if s.l == "en": return EN_CHUNKS[w]
        out = []
        for y in s.syl[w]:
            u = s.units(y); v = next(i for i, x in enumerate(u) if x[0] in VOW[s.l])
            if v: out += u[:v - 1] + [u[v - 1] + u[v]] + u[v + 1:]
            elif len(u) > 1: out += [u[0] + u[1]] + u[2:]
            else: out += u
        return out
    def is_letter(s, x): return len(s.units(x)) == 1 if s.l != "en" else len(x) == 1

    # ------------------------------------------------------------- какие слова и слоги входят в круг
    def choose(s, c):
        """Слова круга: сначала нужные предложениям, потом короткие; новых слогов не больше, чем заданий, где их можно выиграть."""
        used = " ".join([t for g in s.L["sentences"] for t in g] + [t for g in NEW_SENTENCES[s.l] for t in g]).upper().split()
        keys = s.opened(c, 3); cand = [w for w in s.pic if w not in s.words and s.typable(w, keys)]
        cand.sort(key=lambda w: (not any(s.base(x, [w]) for x in used), len(s.clouds(w)), len(w)))
        need, words = OrderedDict(), []
        for w in cand:
            new = [x for x in OrderedDict.fromkeys(s.clouds(w)) if not s.is_letter(x) and x not in s.wins and x not in need]
            if len(words) < PER_LEVEL * LEVELS and s.fits(list(need) + new, c): words.append(w); need.update((x, 1) for x in new)
        s.round[c] = (words, list(need))
    def level_of(s, t, c):
        for lv in (1, 2, 3):
            if s.typable(t, s.opened(c, lv)): return lv
    def slots(s, c): return [sum(1 for t in PLAN["letters"][i] if t != "call") for i in range(LEVELS)]
    def fits(s, wins, c):
        """Каждому слогу найдётся задание не раньше, чем открыты его буквы."""
        room = s.slots(c); n = [0, 0, 0]
        for w in wins: n[s.level_of(w, c) - 1] += 1
        return n[2] <= room[2] and n[1] + n[2] <= room[1] + room[2] and sum(n) <= sum(room)

    def base(s, form, words):
        """К какому выигранному слову относится форма: МАШИНЕ -> МАШИНА, APPLES -> APPLE."""
        if form in words: return form
        if form in FORMS: return FORMS[form] if FORMS[form] in words else None
        best = None
        for w in words:
            stem = w[:-1] if s.l == "ru" and w[-1] in VOW["ru"] + "Ь" else w
            if len(stem) >= 2 and form.startswith(stem) and len(form) - len(stem) <= (3 if s.l == "ru" else 2) and (best is None or len(w) > len(best)): best = w
        return best

    # ------------------------------------------------------------- задания
    def run(s, pool, n, first, fresh=(), alternate=False):
        """Разбег: облака до выигрыша. Нет двух одинаковых подряд, новое встречается чаще."""
        both = first if isinstance(first, tuple) else (first,); out = [both[0]]                             # собирается с конца: перед выигрышем не должно стоять то же самое
        while len(out) <= n:
            p = [x for x in pool if x != out[0] and not (len(out) == 1 and x in both)]
            if alternate and out[0]:
                q = [x for x in p if s.hand(x[-1]) != s.hand(out[0][0])]; p = q or p
            new = [x for x in p if x in fresh]
            out.insert(0, s.rnd.choice(new if new and s.rnd.random() < .5 else p))
        out.pop()
        return out
    def hand(s, k): return "L" if s.code.get(k) in LEFT else "R"

    def letters(s, c, n_stage):
        s.choose(c); words, need = s.round[c]; plan = PLAN["letters"]; levels = []
        room = s.slots(c); by = [[], [], []]
        for w in need: by[s.level_of(w, c) - 1].append(w)
        # что не поместилось, переходит на следующую ступень того же круга
        for i in (0, 1):
            while len(by[i]) > room[i]: by[i + 1].insert(0, by[i].pop())
        extra = s.extras(c, need)
        for lv in (1, 2, 3):
            keys = s.opened(c, lv); fresh = s.keys[c - 1][lv - 1]; mine = by[lv - 1]
            for x in extra:                       # свободные места: другие слоги из тех же букв
                if len(mine) >= room[lv - 1]: break
                if s.level_of(x, c) == lv and x not in mine: mine.append(x)
            back = [x for x in s.wins if x in s.level_wins] if lv > 1 else []
            mine.sort(key=len)                    # короткие раньше
            queue = mine[:]; tasks = []; repeat = []; reach = [keys]
            now = lambda: [w["win"] for t in tasks[-2:] for w in t["ways"]]
            def take(ok=lambda x: True):
                for x in queue:
                    if ok(x): queue.remove(x); return x
                if queue and s.typable(queue[0], reach[0]): return queue.pop(0)
                src = [x for x in list(s.wins)[::-1] + mine if ok(x) and x not in repeat[-6:] and x not in now()] or [x for x in list(s.wins) + mine if ok(x)]
                x = src[0] if src else None
                if x: repeat.append(x)
                return x
            vow_first = lambda x: s.units(x)[0] in VOW[s.l]
            met = set(); size = 2 + c + lv // 2
            letters_ = s.alphabet(keys); fresh = [x for x in letters_ if set(x) & set(s.keys[c - 1][lv - 1])]
            for i, tw in enumerate(plan[lv - 1]):
                n = size + i // 3; pool = letters_
                if c == 1 and lv == 1 and i < 4: pool = letters_[:2 + i // 2 + (i > 0)]; n = 2 + i // 2
                reach[0] = pool + ["ʻ", "Ь"]
                t = {"twist": tw}
                if tw == "fork":
                    a = take(); b = take(lambda x: x != a and s.differ([a], [x])) or take(lambda x: x != a)
                    t.update(run=s.run(pool, n, (s.units(a)[0], s.units(b)[0]), fresh), ways=[s.way(s.units(a), a), s.way(s.units(b), b)]); pair = (a, b)
                elif tw == "other": t.update(run=s.run(pool, n - 1, tuple(s.units(x)[0] for x in pair), fresh), other=True, ways=[s.way(s.units(x), x) for x in pair])
                else:
                    ok = {"meet": lambda x: s.typable(x, set(pool) | {"ʻ", "Ь"}), "down": vow_first}.get(tw, lambda x: True)
                    if c == 1 and lv == 1 and i < 4: w = take(lambda x: ok(x) and s.typable(x, pool)) or take(lambda x: s.typable(x, pool))
                    elif tw == "call": w = s.rnd.choice([x for x in mine if x not in now()] or mine)
                    elif tw == "hands": w = take(lambda x: s.hand(s.units(x)[0][0]) != s.hand(s.units(x)[-1][0])) or take()
                    else: w = take(ok) or take()
                    t.update(run=s.run(pool, n, s.units(w)[0], fresh, tw == "hands"), ways=[s.way(s.units(w), w)])
                    if tw == "call": t["aside"] = s.aside([w], [x for x in letters_], s.units(w))
                tasks.append(t)
                for w in t["ways"]: s.wins.setdefault(w["win"], f"{n_stage}.{lv}")
            left = [x for x in queue]
            assert not left, (s.l, c, lv, left)
            levels.append(s.level(n_stage, lv, s.keys[c - 1][lv - 1], keys, tasks)); s.level_wins = set(mine)
        return levels
    level_wins = set()

    def extras(s, c, need):
        keys = s.opened(c, 3); new = [k for x in s.keys[c - 1] for k in x]
        if s.l == "en": return [x for x in EN_EXTRA[c - 1] if s.typable(x, keys) and x not in need and x not in s.wins]
        cons = [k for k in keys if k not in VOW[s.l] + "ЬЪЙʻ"]; vows = [k for k in keys if k in VOW[s.l]]
        # открытые слоги, которых ещё не было, потом те же буквы наоборот: МА, АМ. Обратные только привычные
        op = [a + v for a in s.L["cons"] if a in cons for v in s.L["vows"] if v in vows]; op += [a + v for a in cons for v in vows if a + v not in op and a not in "ЦЩЧЖШХФЭXJCF"]
        cl = [v + a for v in s.L["vows"] if v in vows for a in s.L["cons"][:7] if a in cons]
        out = op + cl
        return [x for x in out if x not in need and x not in s.wins and (c == 1 or set(x) & set(new))]

    def way(s, steps, win): return {"steps": steps, "win": win}
    def differ(s, a, b):
        """На развилке путь выбирает клавиша: после общего начала у веток должны быть разные буквы."""
        x, y = "".join(a), "".join(b); k = os.path.commonprefix([x, y]); return len(k) < min(len(x), len(y))
    def aside(s, avoid, pool, steps):
        """Боковые облака у последнего шага: они ведут на лужайку, а оттуда назад к развилке."""
        first = {y[0] for y in steps}; p = [x for x in pool if x[0] not in first]
        s.rnd.shuffle(p); out = []
        for x in p:
            if all(x[0] != y[0] for y in out): out.append(x)
            if len(out) == 2: break
        return out
    def level(s, st, lv, new, keys, tasks):
        got = list(OrderedDict((w["win"], 1) for t in tasks for w in t["ways"]))
        for i, t in enumerate(tasks): t["id"] = f"{st}.{lv}.{i + 1}"
        press = sum(len(s.chars("".join(t["run"]))) + max(len(s.chars("".join(w["steps"]))) + (sum(1 for ch in " ".join(w["steps"]) if ch == " ") + 1 if " " in w["win"] else 0) for w in t["ways"]) for t in tasks)
        return {"id": f"{st}.{lv}", "presses": press, "new": [{"key": k, "code": s.code[k], "hand": s.hand(k)} for k in new], "opened": keys, "wins": got, "tasks": tasks}

    def syllables(s, c, n_stage):
        words = sorted(s.round[c][0], key=lambda w: (len(s.clouds(w)), len(w))); levels = []; keys = s.opened(c, 3)
        pool = [x for x in s.wins if s.typable(x, keys) and s.wins[x] and x not in s.words]
        recent = [x for x in pool if s.wins[x][0] == str(n_stage - 1)]
        order = words[:]; todo = words[:]; seen = []
        for lv in (1, 2, 3):
            tasks = []; share = s.portion(todo, lv)
            queue = share[:]; todo = [w for w in todo if w not in share]
            def take(ok=lambda x: True, fresh_only=False):
                for x in queue:
                    if ok(x): queue.remove(x); seen.append(x); return x
                if fresh_only: return None
                old = [x for x in order if x in seen and ok(x)]
                near = [w["win"] for t in tasks[-1:] for w in t["ways"]]; old = [x for x in old if x not in near] or old
                old.sort(key=lambda x: (seen.count(x), max(i for i, y in enumerate(seen) if y == x))); x = old[0] if old else None
                if x: seen.append(x)
                return x
            for i, tw in enumerate(PLAN["syllables"][lv - 1]):
                n = 1 + (lv > 1) + (i > 4); t = {"twist": tw}
                if tw == "fork":
                    a = take()
                    two = lambda x: x != a and s.differ(s.clouds(a), s.clouds(x)); one = lambda x: two(x) and s.clouds(x)[0] == s.clouds(a)[0]
                    b = take(one, True) or take(two, True) or (take(one) if seen.count(a) < 2 else None) or take(two)   # лучше всего общее начало: КО-ШКА и КО-АЛА
                    pair = (a, b); t.update(run=s.run(recent, n, (s.clouds(a)[0], s.clouds(b)[0])), ways=[s.way(s.clouds(x), x) for x in pair])
                elif tw == "other": t.update(run=s.run(recent, n, tuple(s.clouds(x)[0] for x in pair)), other=True, ways=[s.way(s.clouds(x), x) for x in pair])
                else:
                    w = take(); t.update(run=s.run(recent, n, s.clouds(w)[0]), ways=[s.way(s.clouds(w), w)])
                    if tw in ("call", "lost"): t["aside"] = s.aside([w], pool, s.clouds(w))
                tasks.append(t)
                for w in t["ways"]: s.words.setdefault(w["win"], f"{n_stage}.{lv}")
            assert not queue, (s.l, n_stage, lv, queue)
            levels.append(s.level(n_stage, lv, [], keys, tasks))
        return levels
    @staticmethod
    def portion(todo, lv, room=(8, 8, 8)):
        """Слова по трём ступеням: короткие раньше."""
        k = max(-(-len(todo) // (4 - lv)), min(4, len(todo)) if lv == 1 else 0); return todo[:min(k, room[lv - 1])]

    # ------------------------------------------------------------- слова -> предложения
    def sentences(s, keys):
        """Предложения из выигранных слов. helpers = слова без картинки (СИДИТ, НА, THE): их облака пишутся целиком, как остальные."""
        out = []
        for gi, g in enumerate(s.L["sentences"]):
            ok = []
            for i, t in enumerate(g):
                u = re.sub(r"[,.]", "", t).upper()
                if not s.typable(u, keys): continue
                parts = u.split(); bad = [w for w in parts if not s.base(w, s.words) and s.base(w, s.pic)]
                if not bad: ok.append((u, f"{gi}.{i}"))
            if ok: out.append(ok)
        return out
    def info(s, t):
        w = t.split(); return {"words": {x: s.base(x, s.words) for x in w if s.base(x, s.words)}, "helpers": [x for x in w if not s.base(x, s.words)]}

    def words_stage(s, c, n_stage):
        keys = s.opened(c, 3); groups = [g for g in s.sentences(keys) if not any(u in s.sent for u, _ in g)]
        if c == 2: groups += [[(t, "new") for t in g] for g in NEW_SENTENCES[s.l]]
        nouns = [w for w in s.words]; pairs = []
        if c == 2:                                 # первая ступень: два слова и союз; картинка: две картинки рядом
            short = [w for w in sorted(nouns, key=len) if len(w) <= 5]; s.rnd.shuffle(short)
            special = {"ru": "МАМА ПАПА", "en": "MOM DAD", "uz": "ONA OTA"}[s.l].split()
            short = special + [w for w in short if w not in special]
            for i in range(0, 12, 2): pairs.append([(f"{short[i]} {AND[s.l]} {short[i + 1]}", "new"), (f"{short[i]} {AND[s.l]} {short[(i + 3) % 12]}", "new")])
        levels = []; turn = 0; seen = []
        groups.sort(key=lambda g: (len(g) < 2, len(g[0][0])))
        for lv in (1, 2, 3):
            src = pairs if c == 2 and lv == 1 else groups if c == 2 else groups[lv - 1::3]
            flat = [x for g in src for x in g]; forks = [g for g in src if len(g) > 1]; tasks = []; fi = lv - 1 if c == 2 and lv > 1 else 0; last = None
            def one():
                order = sorted(flat, key=lambda x: (seen.count(x[0]), len(x[0]))); x = next(y for y in order if y[0] != last) if len(order) > 1 else order[0]; seen.append(x[0]); return x
            for i, tw in enumerate(PLAN["words"][lv - 1]):
                t = {"twist": tw}; n = 1 if i < 4 else 2
                if tw == "fork":
                    g = min(forks, key=lambda g: (sum(seen.count(x[0]) for x in g), forks.index(g))); pair = sorted(g, key=lambda x: seen.count(x[0]))[:2]
                    seen += [x[0] for x in pair]; ts = pair
                elif tw == "other": ts = pair; t["other"] = True
                else: ts = [one()]
                last = ts[-1][0]; pool = [w for w in nouns if len(w) <= 6 and all(w not in x[0].split() for x in ts)]
                t.update(run=s.run(pool, n, None), ways=[{**s.way(x[0].split(), x[0]), "scene": x[1], **s.info(x[0])} for x in ts])
                if tw in ("call", "lost"): t["aside"] = s.aside(None, pool, ts[0][0].split())
                tasks.append(t)
                for x in ts: s.sent.setdefault(x[0], f"{n_stage}.{lv}")
            levels.append(s.level(n_stage, lv, [], keys, tasks))
        return levels

    # ------------------------------------------------------------- предложения -> маленькие истории
    def stories(s, c, n_stage):
        """Два предложения, у которых есть общее слово: ЛИСА ЕДЕТ НА МАШИНЕ + КОШКА СИДИТ НА МАШИНЕ. Последнее задание: письмо домой."""
        keys = s.opened(c, 3); all_ = [x for x in s.sent if not (len(x.split()) == 3 and AND[s.l] in x.split())]   # пары «кот и кит» сюда не входят
        nouns = lambda t: {b for w in t.split() for b in [s.base(w, s.words)] if b}
        links = [(a, b) for a in all_ for b in all_ if a != b and nouns(a) & nouns(b) and len(a.split()) > 2 and a.split()[:2] != b.split()[:2] or (a != b and nouns(a) & nouns(b) and a.split()[0] == b.split()[0] and a.split()[1:2] != b.split()[1:2])]
        links = [(a, b) for a, b in links if len(a + b) <= (60 if s.l == "en" else 48)]; seen = []; levels = []
        for lv in (1, 2, 3):
            tasks = []
            for i, tw in enumerate(PLAN["sentences"][lv - 1]):
                t = {"twist": tw}
                if tw == "home": ways = [{**s.way(FINAL[s.l], "home"), "scene": "new"}]
                elif tw == "other": ways = pair; t["other"] = True
                else:
                    cost = lambda p: (seen.count(p[0]) + seen.count(p[1]), seen.count(p[0]) , len(p[0] + p[1]))
                    a, b = min(links, key=cost); seen += [a, b]; ways = [s.story(a, b)]
                    if tw == "fork":
                        alt = [p for p in links if p[0] == a and p[1] != b and s.differ([p[1]], [b])] or [p for p in links if p[0] != a and s.differ([p[0]], [a])]
                        p = min(alt, key=cost); seen += list(p); ways.append(s.story(*p)); pair = ways
                    if tw == "lost": t["aside"] = s.aside(None, all_, [a, b])
                t.update(run=[], ways=ways); tasks.append(t)
            levels.append(s.level(n_stage, lv, [], keys, tasks))
        return levels
    def story(s, a, b): return {**s.way([a, b], f"{a}. {b}."), "scene": [s.scene.get(a, "new"), s.scene.get(b, "new")]}

    def build(s):
        s.round = {}; out = []
        for i, (kind, c, season, world) in enumerate(STAGES, 1):
            f = {"letters": s.letters, "syllables": s.syllables, "words": s.words_stage, "sentences": s.stories}[kind]
            if kind == "sentences": s.scene = {w["win"]: w["scene"] for st in out for l in st["levels"] for t in l["tasks"] for w in t["ways"] if "scene" in w}
            out.append({"stage": i, "kind": kind, "circle": c, "season": season, "world": world, "levels": f(c, i)})
        return {"stages": out, "pictures": {w: s.pic[w] for w in s.words}, "syllables": {w: s.syl[w] for w in s.words} if s.l != "en" else None,
                "notInGame": [w for w in s.pic if w not in s.words], "voice": s.voice()}
    def voice(s):
        """Каких записей не хватает: слоги и кусочки, которых нет среди готовых."""
        d = os.path.join(HERE, "../../public/assets/voice", s.l); fid = lambda t: "-".join(format(ord(c), "x") for c in t)
        have = set(os.listdir(d)) if os.path.isdir(d) else set()
        return {"syllables": len(s.wins), "missing": [w for w in s.wins if f"sl_{fid(w)}.mp3" not in have and f"rw_{fid(w)}.mp3" not in have]}


def main():
    out = {"version": 1, "made": "build_levels.py", "perLevel": PER_LEVEL, "pass": 6, "nextStage": "клавиши стадии верны в другой день (srs box >= 2)", "langs": {l: Lang(l).build() for l in LANGS}}
    with open(os.path.join(HERE, "levels.json"), "w", encoding="utf-8") as f:
        t = json.dumps(out, ensure_ascii=False, indent=1)
        f.write(re.sub(r"\[\n\s+(\"[^\[\]{}]*?\")\n\s+\]", lambda m: "[" + re.sub(r"\n\s+", " ", m.group(1)) + "]", t) + "\n")   # списки слов в одну строку
if __name__ == "__main__": main()
