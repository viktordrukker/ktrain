"""The physics of the world: one law for the games and the films. Everything is computed, nothing is guessed twice.
  python tools/world_physics.py            -> src/data/physics.json and the tables of WORLD-PHYSICS.md (between the marks)
Aya is a girl of eight. The world is a little lighter than ours: that is what makes a drawn jump feel like a jump and not like a fall.
Every surface is a damped spring, every loose thing a damped pendulum, the wind is one gust that travels through the picture."""
import json, math, os, re, sys

H, M, G = 1.26, 25.0, 9.81          # height m, mass kg, real gravity
LIGHT = 0.62                        # gravity of the drawn world, share of the real one
g = G * LIGHT
FOOT = 0.20                         # length of the sole, m
MS = lambda s: int(round(s * 1000))

# surface: how much it gives under a standing girl (m), damping (1 = no swing), share of the step that is given back, what flies up, how loud
SURF = {
 "cloud":  dict(ru="облако",            sag=.075, zeta=.34, back=.55, bits="клочки облака", n=5, sound="мягкий выдох", loud=.35, trace=900),
 "wood":   dict(ru="деревянная ступень", sag=.0025, zeta=.20, back=.10, bits="пылинки", n=2, sound="глухой стук", loud=.7, trace=0),
 "plank":  dict(ru="доска, мостик",      sag=.022, zeta=.16, back=.35, bits="пылинки", n=2, sound="скрип и стук", loud=.7, trace=0),
 "stone":  dict(ru="камень",             sag=.0004, zeta=.60, back=.0,  bits="ничего", n=0, sound="короткий стук каблука", loud=.8, trace=0),
 "grass":  dict(ru="трава",              sag=.012, zeta=.80, back=.05, bits="травинки", n=3, sound="шорох", loud=.4, trace=1400),
 "snow":   dict(ru="снег",               sag=.055, zeta=1.4, back=.0,  bits="снежная пыль", n=6, sound="хруст", loud=.5, trace=6000),
 "ice":    dict(ru="лёд",                sag=.0006, zeta=.45, back=.0,  bits="искорка", n=1, sound="тонкий звон", loud=.6, trace=0),
 "water":  dict(ru="мелкая вода",        sag=.030, zeta=.95, back=.0,  bits="капли", n=8, sound="плеск", loud=.6, trace=1800),
 "roof":   dict(ru="черепица",           sag=.0012, zeta=.25, back=.05, bits="крошка", n=1, sound="звонкий стук", loud=.7, trace=0),
 "sand":   dict(ru="песок, земля",       sag=.018, zeta=1.2, back=.0,  bits="пыль", n=4, sound="мягкий шорох", loud=.45, trace=4000),
}
# loose thing: length m, damping, how much of the wind it catches (0..1), mass share: heavy things start later
LOOSE = {
 "scarf":  dict(ru="шарф, свободный конец", L=.46, zeta=.16, catch=.95),
 "hair":   dict(ru="волосы",               L=.15, zeta=.30, catch=.75),
 "fringe": dict(ru="чёлка",                L=.06, zeta=.42, catch=.60),
 "hem":    dict(ru="край куртки",          L=.11, zeta=.50, catch=.35),
 "legs":   dict(ru="штанины",              L=.17, zeta=.55, catch=.25),
 "bag":    dict(ru="сумка на ремне",       L=.42, zeta=.28, catch=.08),
 "sleeve": dict(ru="рукав",                L=.08, zeta=.60, catch=.20),
 "grass":  dict(ru="трава",                L=.18, zeta=.35, catch=.90),
 "leaf":   dict(ru="листва",               L=.10, zeta=.30, catch=.85),
 "sail":   dict(ru="парус",                L=2.2, zeta=.38, catch=1.0),
 "lamp":   dict(ru="фонарь на цепи",       L=.60, zeta=.07, catch=.18),
 "smoke":  dict(ru="дым",                  L=1.0, zeta=1.0, catch=1.0),
}
WIND = dict(calm=.6, gust=5.0, rise=.45, hold=.7, fall=1.6, every=[7, 13], width=14.0)   # m/s, s, s, s, s, metres of the world in the picture


def spring(sag, zeta, v):
    """The surface under a landing foot: how deep, when it is deepest, when it is quiet (within 5 % of the depth)."""
    k = M * g / sag; w = math.sqrt(k / M); dt = 1e-5 if sag < .003 else 1e-4
    x, u, t, deep, td = 0.0, v, 0.0, 0.0, 0.0; quiet = 0.0
    while t < 4:
        a = g - w * w * x - 2 * zeta * w * u; u += a * dt; x += u * dt; t += dt
        if x > deep and td == t - dt: deep, td = x, t
        elif x > deep: deep, td = x, t
        if abs(x - sag) > .05 * max(deep, 1e-6): quiet = t
        if t > td + .2 and t > quiet + .5: break
    return deep, td, quiet


def knees(v):
    """The legs take the landing: the body goes on down for a while after the sole has stopped. Soft knees: the way is about v²/2a."""
    a = 2.4 * g; s = min(.24, v * v / (2 * a)); t = 2 * s / v if v else 0
    return s, t


def jump(dist, up):
    """From rest on one place to another: dist and up in metres. The top is a hand's breadth over the higher end, more for a long way."""
    top = max(up, 0) + .10 + .10 * dist
    v0 = math.sqrt(2 * g * top); t_up = v0 / g; t_dn = math.sqrt(2 * (top - up) / g); fly = t_up + t_dn; v1 = g * t_dn
    crouch = min(.30, .16 + .10 * math.sqrt(top)); push = .10 + .05 * top
    return dict(dist=dist, up=up, top=top, look=.12, crouch=crouch, push=push, rise=t_up, fall=t_dn, fly=fly, v0=v0, v1=v1)


def loose(L, zeta):
    w = math.sqrt(g / L); T = 2 * math.pi / w / math.sqrt(max(.05, 1 - min(.95, zeta) ** 2))
    return dict(period=T, lag=T * .25, quiet=3 / (zeta * w))


out = dict(world=dict(height=H, mass=M, gravity=round(g, 3), foot=FOOT, wind=WIND), surfaces={}, loose={}, jumps={}, events={})
JUMPS = {"step": ("шаг на соседнюю ступень вверх", .45, .18), "near": ("прыжок на соседнее облако", .8, .15), "far": ("дальний прыжок", 1.5, .25), "down": ("прыжок вниз", .8, -.30), "place": ("прыжок на месте от радости", 0, 0)}
tj = {}
for k, (ru, d, up) in JUMPS.items():
    j = jump(d, up); tj[k] = j; out["jumps"][k] = {a: (MS(b) if a in ("look", "crouch", "push", "rise", "fall", "fly") else round(b, 3)) for a, b in j.items()}; out["jumps"][k]["ru"] = ru
for k, s in SURF.items():
    v = tj["near"]["v1"]; deep, td, q = spring(s["sag"], s["zeta"], v); ks, kt = knees(v)
    out["surfaces"][k] = dict(ru=s["ru"], sag=round(s["sag"] * 1000, 1), zeta=s["zeta"], omega=round(math.sqrt(g / s["sag"]), 2), deep=round(deep * 1000, 1), deepAt=MS(td), quiet=MS(max(q, td)), knee=round(ks * 1000), kneeAt=MS(kt), back=s["back"], bits=s["bits"], n=s["n"], sound=s["sound"], loud=s["loud"], trace=s["trace"])
for k, s in LOOSE.items():
    l = loose(s["L"], s["zeta"]); out["loose"][k] = dict(ru=s["ru"], period=MS(l["period"]), lag=MS(l["lag"]), quiet=MS(l["quiet"]), zeta=s["zeta"], omega=round(math.sqrt(g / s["L"]), 2), catch=s["catch"])

# ------------------------------------------------------------------ whole events, moment by moment
def landing(j, s, name):
    """times from the first look; the touch is what everything else is counted from"""
    S = out["surfaces"][s]; J = tj[j]; t = 0; ev = []; add = lambda ms, who, what: ev.append([ms, who, what])
    add(0, "глаза", "взгляд на следующее место, голова поворачивается первой")
    t = MS(J["look"]); add(t, "грудь", "короткий вдох, плечи поднимаются")
    add(t + 40, "колени", "приседает; пятки остаются на опоре, руки уходят назад")
    c = t + MS(J["crouch"]); add(c, "тело", "нижняя точка приседа; " + ("облако под стопами просело глубже" if s == "cloud" else "вес на носках"))
    add(c + 20, "руки", "мах вперёд и вверх, раньше ног"); p = c + MS(J["push"]); add(p - 30, "пятка", "отрывается; стопа перекатывается на носок")
    add(p, "носок", "последнее касание, нога прямая; звук толчка"); top = p + MS(J["rise"])
    if s == "cloud": add(p + 25, "облако", "тянется за носком и отпускает; край возвращается с покачиванием")
    add(p + out["loose"]["fringe"]["lag"] // 2, "чёлка", "прижимается ко лбу"); add(p + out["loose"]["hair"]["lag"] // 2, "волосы", "отстают и ложатся назад"); add(p + out["loose"]["scarf"]["lag"] // 3, "шарф", "свободный конец начинает подниматься за спиной")
    add(top - 60, "тело", "замедляется; колени подтянуты"); add(top, "тело", "высшая точка: здесь движение почти останавливается, взгляд уже на месте приземления")
    add(top + 60, "нога", "первая нога тянется вниз носком"); touch = top + MS(J["fall"]); add(touch - 40, "стопа", "носок в двух пальцах от опоры, тень сошлась с ногой")
    n = len(ev); add(touch, "носок", f"КАСАНИЕ; звук: {S['sound']}"); add(touch + 16, "опора", f"начинает проминаться точно под носком, не вся сразу" if S["deep"] > 5 else "почти не поддаётся: удар принимают колени")
    add(touch + 45, "стопа", "ложится целиком, от носка к пятке"); 
    if S["n"]: add(touch + 30, "из-под подошвы", f"{S['bits']}, {S['n']} шт., низко и в стороны")
    if S["deep"] > 5: add(touch + S["deepAt"], "опора", f"глубже всего: {S['deep']} мм")
    add(touch + S["kneeAt"], "колени", f"нижняя точка, тело опустилось на {S['knee']} мм"); add(touch + S["kneeAt"] + 20, "сумка", "догоняет и бьётся о бедро")
    add(touch + out["loose"]["hair"]["lag"], "волосы", "падают вперёд, потом назад"); add(touch + out["loose"]["scarf"]["lag"], "шарф", "опускается; конец ложится на плечо и соскальзывает")
    add(touch + S["kneeAt"] + 180, "тело", "выпрямляется, выдох"); add(touch + max(S["quiet"], S["kneeAt"] + 200), "опора", "успокоилась"); add(touch + out["loose"]["hair"]["quiet"], "волосы", "успокоились"); add(touch + out["loose"]["scarf"]["quiet"], "шарф", "успокоился")
    if S["trace"]: add(touch + S["trace"], "след", "след стопы исчез")
    ev.sort(key=lambda x: x[0]); return dict(ru=name, touch=touch, steps=ev)

E = out["events"]
E["hop-cloud"] = landing("near", "cloud", "Прыжок на соседнее облако"); E["hop-down"] = landing("down", "cloud", "Прыжок вниз на облако"); E["stair"] = landing("step", "wood", "Шаг бегом на деревянную ступень")
E["hop-snow"] = landing("near", "snow", "Прыжок в снег"); E["hop-plank"] = landing("near", "plank", "Прыжок на доску или мостик")


def gust(items):
    """a gust enters on the left; every thing has its place in the picture (0..1) and its own weight"""
    ev = []
    for who, x, k in items:
        L = out["loose"][k]; at = MS(x * WIND["width"] / WIND["gust"]); full = at + MS(WIND["rise"]) + L["lag"]; ev.append([at + L["lag"] // 3, who, "первое движение"]); ev.append([full, who, f"поднято ветром на {round(L['catch'] * 100)} % своей свободы"]); ev.append([at + MS(WIND["rise"] + WIND["hold"] + WIND["fall"] * .5) + L["quiet"], who, "успокоилось"])
    return sorted(ev, key=lambda x: x[0])
E["gust"] = dict(ru="Порыв ветра проходит через картину", touch=0, steps=gust([("парус слева", .08, "sail"), ("трава у первого дома", .18, "grass"), ("шарф Айи", .40, "scarf"), ("волосы Айи", .40, "hair"), ("край куртки", .41, "hem"), ("листва", .62, "leaf"), ("фонарь на цепи", .80, "lamp"), ("дым из трубы", .92, "smoke")]))
E["hand"] = dict(ru="Рука ложится на предмет", touch=420, steps=[[0, "глаза", "сначала взгляд"], [120, "плечо", "начинает движение, локоть за ним"], [260, "кисть", "раскрывается, пальцы чуть врозь"], [300, "рукав", "сползает к локтю"], [420, "кончики пальцев", "КАСАНИЕ: средний и указательный раньше остальных"], [450, "ладонь", "ложится"], [470, "предмет", "отвечает по своей упругости"], [560, "рукав", "возвращается"], [640, "глаза", "моргает"]])
E["crane"] = dict(ru="Журавлик садится на ладонь", touch=900, steps=[[0, "журавлик", "планирует, крылья раскрыты"], [500, "ладонь", "поднимается навстречу"], [760, "журавлик", "крылья вверх, гасит скорость"], [900, "ладонь", "КАСАНИЕ: опускается на 6 мм, бумага почти ничего не весит"], [980, "ладонь", "вернулась"], [1050, "крылья", "складываются"], [1200, "Айя", "улыбается, моргает"]])
E["carve"] = dict(ru="Цифра или буква проступает на облаке", touch=0, steps=[[0, "клавиша", "верный ответ, звук"], [40, "облако", "светлеет и поднимается"], [90, "знак", "проступает от середины к краям, как вода на бумаге"], [260, "знак", "полная чёткость: читается раньше, чем Айя прыгнула"], [300, "Айя", "взгляд на это облако"]])
E["wrong"] = dict(ru="Неверный ответ", touch=0, steps=[[0, "звук", "две мягкие низкие ноты"], [60, "Айя", "начинает движение и останавливается, руки качнулись"], [220, "глаза", "вопросительный взгляд на облака"], [420, "шарф", "догоняет и успокаивается"], [700, "Айя", "снова спокойно ждёт"]])
E["idle"] = dict(ru="Айя ждёт, пока ребёнок думает", touch=0, steps=[[0, "грудь", "вдох, 1600 мс"], [1600, "грудь", "выдох, 1900 мс"], [2700, "глаза", "моргнула, 240 мс"], [5200, "голова", "взгляд на следующее облако и обратно"], [7000, "вес", "перенесла на другую ногу, край куртки качнулся"]])

HERE = os.path.dirname(os.path.abspath(__file__)); json.dump(out, open(f"{HERE}/../src/data/physics.json", "w"), ensure_ascii=False, indent=1)
# ------------------------------------------------------------------ tables for people
T = ["## Поверхности: что происходит под ногой", "", "Приземление после прыжка на соседнее место. Время считается от касания носком.", "", "| Поверхность | Проседает, мм | Глубже всего, мс | Успокоилась, мс | Что летит | Звук | След, мс |", "|---|---|---|---|---|---|---|"]
for s in out["surfaces"].values(): T.append(f"| {s['ru']} | {s['deep']} | {s['deepAt']} | {s['quiet']} | {s['bits']}{' × ' + str(s['n']) if s['n'] else ''} | {s['sound']} | {s['trace'] or 'нет'} |")
s0 = out["surfaces"]["stone"]; T += ["", f"Колени принимают удар на любой поверхности: тело опускается ещё на {s0['knee']} мм, нижняя точка через {s0['kneeAt']} мс.", "", "## Прыжки", "", "| Прыжок | Присед, мс | Толчок, мс | Взлёт, мс | Падение, мс | В воздухе, мс | Высота, см |", "|---|---|---|---|---|---|---|"]
for j in out["jumps"].values(): T.append(f"| {j['ru']} | {j['crouch']} | {j['push']} | {j['rise']} | {j['fall']} | {j['fly']} | {round(j['top'] * 100)} |")
T += ["", "## Ткань, волосы, трава: кто как качается", "", "| Что | Отстаёт на, мс | Качание, мс | Успокаивается за, мс | Ловит ветер |", "|---|---|---|---|---|"]
for l in out["loose"].values(): T.append(f"| {l['ru']} | {l['lag']} | {l['period']} | {l['quiet']} | {round(l['catch'] * 100)} % |")
T += ["", "## События по миллисекундам", ""]
for e in E.values():
    T += [f"### {e['ru']}", "", "| мс | Что | Движение |", "|---|---|---|"] + [f"| {ms}{' (' + format(ms - e['touch'], '+d') + ')' if e['touch'] else ''} | {who} | {what} |" for ms, who, what in e["steps"]] + [""]
p = f"{HERE}/../WORLD-PHYSICS.md"; old = open(p).read() if os.path.exists(p) else "<!-- tables -->\n<!-- /tables -->\n"
open(p, "w").write(re.sub(r"<!-- tables -->.*<!-- /tables -->", lambda m: "<!-- tables -->\n" + "\n".join(T) + "\n<!-- /tables -->", old, flags=re.S))
# the law must hold
for k, s in out["surfaces"].items(): assert s["deep"] >= s["sag"] * .95 and s["quiet"] >= s["deepAt"], (k, s)
assert out["surfaces"]["cloud"]["deep"] > out["surfaces"]["plank"]["deep"] > out["surfaces"]["stone"]["deep"] and out["loose"]["scarf"]["lag"] > out["loose"]["hair"]["lag"] > out["loose"]["fringe"]["lag"]
for e in E.values(): assert e["steps"] == sorted(e["steps"], key=lambda x: x[0]) and all(x[0] >= 0 for x in e["steps"]), e["ru"]
print("surfaces", len(SURF), "loose", len(LOOSE), "events", len(E))
