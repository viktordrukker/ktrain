"""Проверяет levels.json своим кодом, не пользуясь build_levels.py: всё ли набирается открытыми клавишами и из уже выигранного.
    python3 -I check_levels.py            печатает итог и таблицу; код выхода 1, если что-то не так"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); load = lambda p: json.load(open(os.path.join(HERE, p), encoding="utf-8"))
C, D = load("../../src/data/content.json"), load(sys.argv[1] if len(sys.argv) > 1 else "levels.json")
bad = []; KINDS = ("letters", "syllables", "words", "sentences")
def need(ok, *what):
    if not ok: bad.append(" ".join(map(str, what)))

for l, G in D["langs"].items():
    L = C["languages"][l]; code = {c.split(":")[1]: c.split(":")[0] for r in L["keyboard"]["rows"] for c in r}
    pics = {w["w"]: w for w in L["read"]}; units = [u["label"].upper() for u in L["units"]]
    won = {k: set() for k in KINDS}; keys, helpers, forms, onlyrun, table = set(), set(), {}, set(), []
    need(len(G["stages"]) == 9, l, "стадий не 9")
    for S in G["stages"]:
        kind, n = S["kind"], 0; below = won[KINDS[max(0, KINDS.index(kind) - 1)]]; used = set(); got = []; last = None
        for V in S["levels"]:
            for k in V["new"]:
                need(k["key"] not in keys, l, V["id"], "клавиша открыта второй раз", k["key"]); keys.add(k["key"]); need(code[k["key"]] == k["code"], l, k)
            need(set(V["opened"]) == keys, l, V["id"], "opened не совпадает с открытыми")
            for t in V["tasks"]:
                n += 1; at = (l, t["id"]); wins = [w["win"] for w in t["ways"]]
                need(last is None or last["twist"] != t["twist"], *at, "две одинаковые трудности подряд")
                need(last is None or t.get("other") or not set(wins) <= {w["win"] for w in last["ways"]}, *at, "тот же выигрыш, что в прошлом задании", wins)
                need(bool(t.get("other")) == bool(last and last["twist"] == "fork" and t["twist"] == "other"), *at, "other не после fork")
                if t.get("other"): need([w["win"] for w in last["ways"]] == wins, *at, "вторая ветка не та")
                last = t
                need(all(a != b for a, b in zip(t["run"], t["run"][1:])), *at, "два одинаковых облака подряд", t["run"])
                for w in t["ways"]: need(not t["run"] or t["run"][-1] != w["steps"][0], *at, "ветвь начинается с того же облака, где стоим", w["win"])
                everything = t["run"] + t.get("aside", []) + [x for w in t["ways"] for x in w["steps"]]
                for x in everything: need({c for c in x if c != " "} <= keys, *at, "нет клавиши для", x)
                for x in t["run"] + t.get("aside", []):
                    if kind == "letters": need(x in units, *at, "нет такой буквы", x)
                    else: need(x in below, *at, "ещё не выиграно", x)
                if len(t["ways"]) == 2:
                    a, b = ("".join(w["steps"]) for w in t["ways"]); k = os.path.commonprefix([a, b]); need(len(k) < min(len(a), len(b)), *at, "развилку не выбрать клавишей", a, b)
                for x in t.get("aside", []): need(all(x[0] != y[0] for y in t["ways"][0]["steps"]) , *at, "боковое облако начинается как нужное", x, t["ways"][0]["steps"])
                for w in t["ways"]:
                    st, win = w["steps"], w["win"]; used |= set(st)
                    if kind == "letters":
                        need("".join(st) == win and all(x in units or x[-1] in "ЬЪ" for x in st), *at, "слог не из букв", w)
                    if kind == "syllables":
                        need(win in pics, *at, "слова нет среди слов с картинкой", win); need("".join(st) == win, *at, "слово не складывается", w)
                        for x in st: need(x in below or x in units or x[0] in units and x[-1] == "Ь", *at, "слог не выигран", x)
                        if l != "en":                     # граница слога никогда не проходит внутри облака
                            cut = lambda p: {sum(map(len, p[:i])) for i in range(len(p) + 1)}; need(cut(pics[win]["syl"]) <= cut(st), *at, "облако поперёк слога", win, st)
                    if kind == "words":
                        need(" ".join(st) == win, *at, w)
                        for x in st:
                            b = w["words"].get(x)
                            if b: need(b in below, *at, "слово не выиграно", x, b); forms.update({x: b} if x != b else {})
                            else: need(x in w["helpers"] and x not in pics, *at, "слово ниоткуда", x); helpers.add(x)
                        if w["scene"] != "new": g, i = map(int, w["scene"].split(".")); need(re.sub("[,.]", "", L["sentences"][g][i]).upper() == win, *at, "не то предложение", win)
                    if kind == "sentences" and t["twist"] != "home":
                        for x in st: need(x in below, *at, "предложение не выиграно", x)
                got += wins
        need(20 <= n <= 30, l, S["stage"], "заданий", n)
        if kind == "syllables": onlyrun = {x for x in won["letters"] if x not in used} & onlyrun if onlyrun else {x for x in won["letters"] if x not in used}
        nxt = {"letters": "letters", "syllables": "syllables", "words": "words", "sentences": "sentences"}[kind]; new = [x for x in dict.fromkeys(got) if x not in won[nxt]]; won[nxt] |= set(new)
        table.append((S["stage"], kind, S["season"], n, "".join(k["key"] for V in S["levels"] for k in V["new"]), len(new), sum(V["presses"] for V in S["levels"]), new))
    for i in (0, 2):
        h = [k["hand"] for V in G["stages"][i]["levels"] for k in V["new"]]; need(h.count("L") == h.count("R"), l, "руки не поровну", h)
    print(f"\n== {l}: клавиш {len(keys)}, слогов {len(won['letters'])}, слов {len(won['syllables'])}, предложений {len(won['words'])}, историй {len(won['sentences'])}")
    for r in table: print("  стадия {} {:<10} сезон {} заданий {} новые клавиши [{}] новых выигрышей {}, нажатий {}{}".format(*r[:7], ": " + " ".join(r[7]) if "-v" in sys.argv or r[0] < 5 else ""))
    print("  не открыты клавиши:", " ".join(sorted(set(code) - keys)) or "нет"); print("  слова-помощники без картинки:", " ".join(sorted(helpers))); print("  слогов, которые есть только в разбеге:", len(onlyrun), " ".join(sorted(onlyrun)))
    print("  измененённые формы:", " ".join(f"{a}<{b}" for a, b in sorted(forms.items())))
print("\nОШИБОК:", len(bad)); print("\n".join(bad[:40])); sys.exit(bool(bad))
