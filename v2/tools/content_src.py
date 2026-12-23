"""Single source of truth for game content. Run: python content_src.py > ../src/data/content.json

Each language has:
  units   – things the child "finds": letters (or Uzbek digraphs). keys = physical KeyboardEvent.code list
            (pressed in order), name = what the voice says for the letter, word/emoji = picture word.
  order   – curriculum order (letters unlocked progressively in "find" mode).
  digits  – number words 0..9.
  words   – short words for "build a word" mode (unit labels, in order) + emoji.
  phrases – voice lines; {L} = letter name, {W} = word, {N} = number word.
Emoji codepoints refer to Noto 3D emoji images (assets/img/<cp>.webp).
"""
import json, sys
import curriculum as cur
from topics import TOPICS
from comics import COMICS

RU_CODES = {
 "Ё":"Backquote","Й":"KeyQ","Ц":"KeyW","У":"KeyE","К":"KeyR","Е":"KeyT","Н":"KeyY","Г":"KeyU","Ш":"KeyI","Щ":"KeyO",
 "З":"KeyP","Х":"BracketLeft","Ъ":"BracketRight","Ф":"KeyA","Ы":"KeyS","В":"KeyD","А":"KeyF","П":"KeyG","Р":"KeyH",
 "О":"KeyJ","Л":"KeyK","Д":"KeyL","Ж":"Semicolon","Э":"Quote","Я":"KeyZ","Ч":"KeyX","С":"KeyC","М":"KeyV","И":"KeyB",
 "Т":"KeyN","Ь":"KeyM","Б":"Comma","Ю":"Period"}

def lat(c): return "Key" + c.upper()

ru_units = [
 # label, spoken name, word, picture. Words worth knowing, not a nursery: volcano, telescope, anchor
 ("А","а","астронавт","1f9d1-200d-1f680"),("Б","бэ","барабан","1f941"),("В","вэ","вулкан","1f30b"),("Г","гэ","гитара","1f3b8"),
 ("Д","дэ","дракон","1f409"),("Е","е","енот","1f99d"),("Ё","ё","ёлка","1f384"),("Ж","жэ","журавль","crane-bird"),
 ("З","зэ","замок","1f3f0"),("И","и","иглу","igloo"),("Й","и краткое","йогурт","yogurt"),("К","ка","корабль","1f6a2"),
 ("Л","эль","луна","1f319"),("М","эм","маяк","lighthouse"),("Н","эн","ноты","1f3b6"),("О","о","орёл","1f985"),
 ("П","пэ","поезд","1f682"),("Р","эр","ракета","1f680"),("С","эс","самолёт","2708"),("Т","тэ","телескоп","1f52d"),
 ("У","у","улитка","1f40c"),("Ф","эф","фонарь","1f3ee"),("Х","ха","хлеб","1f35e"),("Ц","цэ","цветок","1f337"),
 ("Ч","чэ","часы","23f0"),("Ш","ша","шар","1f388"),("Щ","ща","щит","1f6e1"),("Ъ","твёрдый знак","подъезд","staircase-entrance"),
 ("Ы","ы","рысь","lynx"),("Ь","мягкий знак","конь","1f434"),("Э","э","экскаватор","excavator"),("Ю","ю","юла","spinning-top"),
 ("Я","я","якорь","2693"),
]
en_units = [
 ("A","ay","astronaut","1f9d1-200d-1f680"),("B","bee","boat","26f5"),("C","see","castle","1f3f0"),("D","dee","dragon","1f409"),
 ("E","ee","eagle","1f985"),("F","ef","fox","1f98a"),("G","jee","guitar","1f3b8"),("H","aitch","horse","1f434"),
 ("I","eye","igloo","igloo"),("J","jay","jellyfish","1fabc"),("K","kay","kite","1fa81"),("L","el","lighthouse","lighthouse"),
 ("M","em","moon","1f319"),("N","en","night","night"),("O","oh","owl","1f989"),("P","pee","piano","1f3b9"),
 ("Q","cue","queen","1f478"),("R","ar","rocket","1f680"),("S","ess","star","2b50"),("T","tee","telescope","1f52d"),
 ("U","you","umbrella","2602"),("V","vee","volcano","1f30b"),("W","double you","whale","1f433"),("X","ex","box","1f4e6"),
 ("Y","why","yacht","yacht"),("Z","zee","zebra","1f993"),
]
# Uzbek Latin (2019 alphabet). Oʻ/Gʻ are typed with O/G (the ʻ key is optional for a 4-year-old).
# Sh/Ch/Ng are two keys pressed one after another.
uz_units = [
 ("A","a","astronavt","1f9d1-200d-1f680",["KeyA"]),("B","be","burgut","1f985",["KeyB"]),("D","de","daraxt","1f333",["KeyD"]),
 ("E","e","ekskavator","excavator",["KeyE"]),("F","fe","fonar","1f3ee",["KeyF"]),("G","ge","gitara","1f3b8",["KeyG"]),
 ("H","he","handalak","1f348",["KeyH"]),("I","i","ilon","1f40d",["KeyI"]),("J","je","jirafa","1f992",["KeyJ"]),
 ("K","ke","kema","1f6a2",["KeyK"]),("L","le","lampa","lamp",["KeyL"]),("M","me","mayoq","lighthouse",["KeyM"]),
 ("N","ne","non","1fad3",["KeyN"]),("O","o","oy","1f319",["KeyO"]),("P","pe","poyezd","1f682",["KeyP"]),
 ("Q","qe","qasr","1f3f0",["KeyQ"]),("R","re","raketa","1f680",["KeyR"]),("S","se","soat","23f0",["KeyS"]),
 ("T","te","teleskop","1f52d",["KeyT"]),("U","u","uy","1f3e0",["KeyU"]),("V","ve","vulqon","1f30b",["KeyV"]),
 ("X","xe","xoʻroz","1f413",["KeyX"]),("Y","ye","yulduz","2b50",["KeyY"]),("Z","ze","zebra","1f993",["KeyZ"]),
 ("Oʻ","oʻ","oʻrmon","forest",["KeyO"]),("Gʻ","gʻe","gʻoz","1fabf",["KeyG"]),
 ("Sh","she","sher","1f981",["KeyS","KeyH"]),("Ch","che","chaqmoq","26a1",["KeyC","KeyH"]),
 ("Ng","nge","dengiz","1f30a",["KeyN","KeyG"]),
]

def mk(units, codefn):
    out = []
    for u in units:
        label, name, word, emoji = u[:4]
        keys = u[4] if len(u) > 4 else [codefn(label)]
        out.append({"id": label, "label": label, "keys": keys, "name": name, "word": word, "emoji": emoji})
    return out

def rows_ru():
    return [list("ЁЙЦУКЕНГШЩЗХЪ"), list("ФЫВАПРОЛДЖЭ"), list("ЯЧСМИТЬБЮ")]

content = {
 "languages": {
  "ru": {
   "name": "Русский", "flag": "ru", "voice": "ru-RU-SvetlanaNeural", "rate": "+0%",
   "script": "cyrillic",
   "keyboard": {"rows": [["Backquote:Ё","KeyQ:Й","KeyW:Ц","KeyE:У","KeyR:К","KeyT:Е","KeyY:Н","KeyU:Г","KeyI:Ш","KeyO:Щ","KeyP:З","BracketLeft:Х","BracketRight:Ъ"],
                         ["KeyA:Ф","KeyS:Ы","KeyD:В","KeyF:А","KeyG:П","KeyH:Р","KeyJ:О","KeyK:Л","KeyL:Д","Semicolon:Ж","Quote:Э"],
                         ["KeyZ:Я","KeyX:Ч","KeyC:С","KeyV:М","KeyB:И","KeyN:Т","KeyM:Ь","Comma:Б","Period:Ю"]]},
   "units": mk(ru_units, lambda l: RU_CODES[l]),
   "order": list("АОМУСКТЛНРИЫПДЕВБГЗЯЖШХФЧЦЩЮЭЁЙЬЪ"),
      "words": [["ЁЖ","1f994"],["КОТ","1f431"],["ДОМ","1f3e0"],["СОК","1f9c3"],["ЛЕВ","1f981"],["КИТ","1f433"],["СЫР","1f9c0"],
             ["МЯЧ","26bd"],["ЖУК","1fab2"],["МАМА","1f469"],["ПАПА","1f468"],["СОВА","1f989"],["РЫБА","1f41f"],["ЛИСА","1f98a"],
             ["ЛУНА","1f319"],["УТКА","1f986"],["СЛОН","1f418"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "Найди букву {L}!", 
     "hello": "Привет! Я рада тебя видеть.",
     "praise": ["Верно.","Получилось!","Ты внимательно смотрела.","Да, это так.","Хорошо подумала.","Ты старалась."],
     "tryAgain": "Попробуй ещё раз."
   }
  },
  "en": {
   "name": "English", "flag": "gb", "voice": "en-US-AnaNeural", "rate": "+0%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(en_units, lat),
   "order": list("ASTPINMDGOCKEURHBFLJVWXYZQ"),
      "words": [["CAT","1f431"],["DOG","1f436"],["SUN","1f31e"],["BUS","1f68c"],["PIG","1f437"],["COW","1f42e"],["BEE","1f41d"],
             ["FOX","1f98a"],["EGG","1f95a"],["CAR","1f697"],["OWL","1f989"],["MOM","1f469"],["DAD","1f468"],["DUCK","1f986"],
             ["FISH","1f41f"],["CAKE","1f370"],["STAR","2b50"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "Find the letter {L}!", 
     "hello": "Hello! I am glad to see you.",
     "praise": ["That is right.","You did it!","You looked carefully.","Yes, that is it.","Good thinking.","You worked hard."],
     "tryAgain": "Try once more."
   }
  },
  "uz": {
   "name": "Oʻzbekcha", "flag": "uz", "voice": "uz-UZ-MadinaNeural", "rate": "-4%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"]+["Quote:ʻ"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(uz_units, lat),
   "order": ["A","O","M","U","S","T","K","L","N","R","I","E","B","D","Q","Y","Z","G","H","J","P","V","X","F","Oʻ","Gʻ","Sh","Ch","Ng"],
      "words": [["OT","1f434"],["IT","1f436"],["UY","1f3e0"],["OY","1f319"],["NON","1fad3"],["ARI","1f41d"],["GUL","1f337"],
             ["SUT","1f95b"],["ONA","1f469"],["OTA","1f468"],["OLMA","1f34e"],["KEMA","1f6a2"],["SHER","1f981"],["BALIQ","1f41f"],
             ["QUYON","1f430"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "{L} harfini top!", 
     "hello": "Salom! Seni koʻrganimdan xursandman.",
     "praise": ["Toʻgʻri.","Uddalading!","Diqqat bilan qarading.","Ha, xuddi shunday.","Yaxshi oʻylading.","Harakat qilding."],
     "tryAgain": "Yana bir bor urinib koʻr."
   }
  }
 },
 # Picture used to show "how many" for digits, and sticker rewards (codepoints).
 "ui": {"home":"1f3e0","point":"1f447"}
}


# ---------------------------------------------------------------- vocabulary & thinking games
# (emoji, category, ru, en, uz)
VOCAB = [
 ("1f431","animals","кошка","cat","mushuk"),("1f436","animals","собака","dog","it"),("1f42e","animals","корова","cow","sigir"),
 ("1f434","animals","лошадка","horse","ot"),("1f430","animals","зайчик","bunny","quyon"),("1f43b","animals","медведь","bear","ayiq"),
 ("1f981","animals","лев","lion","sher"),("1f42f","animals","тигр","tiger","yoʻlbars"),("1f418","animals","слон","elephant","fil"),
 ("1f992","animals","жираф","giraffe","jirafa"),("1f993","animals","зебра","zebra","zebra"),("1f435","animals","обезьянка","monkey","maymun"),
 ("1f98a","animals","лиса","fox","tulki"),("1f994","animals","ёжик","hedgehog","tipratikan"),("1f427","animals","пингвин","penguin","pingvin"),
 ("1f989","animals","сова","owl","boyqush"),("1f986","animals","утка","duck","oʻrdak"),("1f425","animals","цыплёнок","chick","joʻja"),
 ("1f413","animals","петух","rooster","xoʻroz"),("1f41f","animals","рыбка","fish","baliq"),("1f433","animals","кит","whale","kit"),
 ("1f42c","animals","дельфин","dolphin","delfin"),("1f422","animals","черепаха","turtle","toshbaqa"),("1f98b","animals","бабочка","butterfly","kapalak"),
 ("1f41d","animals","пчела","bee","ari"),("1f41e","animals","божья коровка","ladybug","xonqizi"),("1f438","animals","лягушка","frog","qurbaqa"),
 ("1f43c","animals","панда","panda","panda"),("1f428","animals","коала","koala","koala"),
 ("1f34e","food","яблоко","apple","olma"),("1f34c","food","банан","banana","banan"),("1f347","food","виноград","grapes","uzum"),
 ("1f349","food","арбуз","watermelon","tarvuz"),("1f348","food","дыня","melon","qovun"),("1f352","food","вишня","cherries","gilos"),
 ("1f34b","food","лимон","lemon","limon"),("1f350","food","груша","pear","nok"),("1f955","food","морковка","carrot","sabzi"),
 ("1f353","food","клубника","strawberry","qulupnay"),("1f345","food","помидор","tomato","pomidor"),("1f33d","food","кукуруза","corn","makkajoʻxori"),
 ("1fad3","food","хлеб","bread","non"),("1f9c0","food","сыр","cheese","pishloq"),("1f95b","food","молоко","milk","sut"),
 ("1f95a","food","яйцо","egg","tuxum"),("1f370","food","торт","cake","tort"),
 ("1f697","transport","машина","car","mashina"),("1f68c","transport","автобус","bus","avtobus"),("1f682","transport","поезд","train","poyezd"),
 ("2708","transport","самолёт","airplane","samolyot"),("1f6a2","transport","корабль","ship","kema"),("1f680","transport","ракета","rocket","raketa"),
 ("1f681","transport","вертолёт","helicopter","vertolyot"),("1f6b2","transport","велосипед","bicycle","velosiped"),
 ("26bd","things","мяч","ball","toʻp"),("1f3e0","things","дом","house","uy"),("1f333","things","дерево","tree","daraxt"),
 ("1f337","things","цветок","flower","gul"),("1f31e","things","солнце","sun","quyosh"),("1f319","things","луна","moon","oy"),
 ("2b50","things","звезда","star","yulduz"),("2602","things","зонтик","umbrella","soyabon"),("1fa81","things","воздушный змей","kite","varrak"),
 ("1fad6","things","чайник","teapot","choynak"),("1f388","things","шарик","balloon","shar"),("26c4","things","снеговик","snowman","qor odam"),
]
COLORS = [("red","#c9503f","красный","red","qizil"),("blue","#4a7fb0","синий","blue","koʻk"),("yellow","#e6bb3f","жёлтый","yellow","sariq"),
          ("green","#6a9b4f","зелёный","green","yashil"),("orange","#dd8440","оранжевый","orange","toʻq sariq"),
          ("purple","#8a68a8","фиолетовый","purple","binafsha"),("pink","#dd93ab","розовый","pink","pushti")]
SHAPES = [("circle","круг","circle","doira"),("square","квадрат","square","kvadrat"),("triangle","треугольник","triangle","uchburchak"),
          ("star","звезда","star","yulduz"),("heart","сердечко","heart","yurak")]
LONG_WORDS = {  # level 3 of "build a word" (from the old ktrain banks, picture words only)
 "ru": [["ЗАЯЦ","1f430"],["МАШИНА","1f697"],["ЯБЛОКО","1f34e"],["РАКЕТА","1f680"],["ЦВЕТОК","1f337"],["ДЕРЕВО","1f333"],["РАДУГА","1f308"],["ЖИРАФ","1f992"]],
 "en": [["APPLE","1f34e"],["ROCKET","1f680"],["TURTLE","1f422"],["MONKEY","1f435"],["FLOWER","1f337"],["RAINBOW","1f308"],["BANANA","1f34c"],["ZEBRA","1f993"]],
 "uz": [["QUYOSH","1f31e"],["RAKETA","1f680"],["MUSHUK","1f431"],["KAPALAK","1f98b"],["TARVUZ","1f349"],["DARAXT","1f333"],["SABZI","1f955"],["ZEBRA","1f993"]],
}

# ---------------------------------------------------------------- the calm-learning update
# A small thing to do away from the screen, said when the day's walk is over.
MISSIONS = {
 "ru": ["Найди дома три круглых предмета.","Помоги накрыть на стол и посчитай ложки.","Построй башню и посчитай кубики.","Расскажи маме или папе, что ты сегодня узнала.",
        "Нарисуй домик и дерево.","Попрыгай десять раз и посчитай вслух.","Найди на улице пять разных листиков или камешков.","Вспомни слова, которые начинаются так же, как твоё имя."],
 "en": ["Find three round things at home.","Help set the table and count the spoons.","Build a tower and count the blocks.","Tell mum or dad what you learned today.",
        "Draw a house and a tree.","Jump ten times and count out loud.","Find five different leaves or stones outside.","Think of words that start like your name."],
 "uz": ["Uydan uchta dumaloq narsa top.","Dasturxon tuzashga yordam ber va qoshiqlarni sana.","Minora qur va kubiklarni sana.","Onangga yoki otangga bugun nimani oʻrganganingni aytib ber.",
        "Uycha va daraxt rasmini chiz.","Oʻn marta sakra va ovoz chiqarib sana.","Koʻchadan beshta har xil barg yoki tosh top.","Isming kabi boshlanadigan soʻzlarni oʻyla."],
}
PLANTS = ["1f33b","1f337","1f33c","1f955","1f353","1f345","1f33d","1fabb","1f347","1f33f"]
EXTRA_IMAGES = ["1fa99","1f33f","1f331","1f916","1f9f1","1f4d6","270f","1faa8","1f50d"] + PLANTS
# things for the experiments
EXTRA_IMAGES += ["1f511","1f944","1f9e6","1f9ca","1fab5","1fa99","26bd","1f4a1","1f50b","1f388","1f6a2","1f34e"]
# pieces for the valley, see src/valley.ts
EXTRA_IMAGES += ["1f332", "1f333", "1f337", "1f339", "1f33b", "1f33c", "1f33e", "1f33f", "1f344", "1f388", "1f3a0", "1f3d5", "1f3e0", "1f3e1", "1f404", "1f407", "1f408", "1f40c", "1f40e", "1f411", "1f413", "1f415", "1f41e", "1f43f", "1f54a", "1f680", "1f682", "1f697", "1f69c", "1f6b2", "1f6d6", "1f6dd", "1f986", "1f989", "1f98b", "1f98c", "1f994", "1f9fa", "1fa81", "1fa91", "1fab5", "1fabb", "26bd", "26f2", "26f5", "26fa"]

def compile_words(lang):
    """Split word strings into the language's units (handles Uzbek digraphs)."""
    units = sorted((u["label"].upper() for u in content["languages"][lang]["units"]), key=len, reverse=True)
    out = []
    for w, emoji in content["languages"][lang]["words"]:
        parts, i = [], 0
        while i < len(w):
            for lab in units:
                if w[i:i+len(lab)] == lab:
                    parts.append(lab); i += len(lab); break
            else:
                raise SystemExit(f"cannot split {w} in {lang} at {i}")
        out.append({"id": w, "text": w, "parts": parts, "emoji": emoji})
    content["languages"][lang]["words"] = out

content["vocab"] = [{"emoji": e, "cat": c, "ru": r, "en": en, "uz": u} for e, c, r, en, u in VOCAB]
content["colors"] = [{"id": i, "hex": h, "ru": r, "en": en, "uz": u} for i, h, r, en, u in COLORS]
content["shapes"] = [{"id": i, "ru": r, "en": en, "uz": u} for i, r, en, u in SHAPES]
content["extraImages"] = EXTRA_IMAGES
content["plants"] = PLANTS
content["shop"] = cur.SHOP
content["scenes"] = [[x[0] for x in g] for g in cur.SENTENCES]
content["stories"] = [{"pic": p, "n": n, "ru": r, "en": e, "uz": u} for p, n, r, e, u in cur.STORIES]
content["topics"] = {t: {"parts": list(T["parts"]["ru"]), "chains": [c[0] for c in T["chains"]], "assemble": T.get("assemble", False), "fix": [f[0] for f in T["fix"]], "why": [w[0] for w in T["why"]]} for t, T in TOPICS.items()}
import pages as _pages, story as _story
content["pages"] = _pages.page_layout()
content["comics"] = [{"id": c["id"], "frames": [{"bg": f["bg"], "s": f["s"]} for f in c["frames"]], "options": [{"icon": o[0], "good": o[3], "s": o[4]} for o in c["options"]]} for c in COMICS]
for k, lang in enumerate(content["languages"]):
    L = content["languages"][lang]
    L["game"] = cur.SAY[lang]
    L["titles"] = {**cur.TITLES[lang], **_pages.TITLES[lang]}
    L["pages"] = _pages.page_text(lang)
    L["story"] = _story.text(lang)
    L["missions"] = MISSIONS[lang]
    L["cons"], L["vows"] = {"ru": ("МСТЛНРКПДБВ", "АОУИЫ"), "uz": ("MSTLNRKPDBQ", "AOUIE")}.get(lang, ("", "")); L["numbers"] = cur.NUMBERS[lang]; L["tens"] = cur.TENS[lang]
    L["sentences"] = [[x[k + 1] for x in g] for g in cur.SENTENCES]
    L["clock"] = cur.CLOCK[lang]
    L["ui"] = cur.UI[lang]; L["worlds"] = {w: dict(zip(("name", "hello"), t[lang])) for w, t in cur.WORLDS.items()}
    L["doIt"] = cur.DO_IT[lang]; L["typePhrases"] = cur.TYPE_PHRASES[lang]
    L["topics"] = {t: {"parts": {i: {"name": n, "label": l, "does": d, "ask": q} for i, (n, l, d, q) in T["parts"][lang].items()},
                       "chains": [{"ask": c[1][lang][0], "end": c[1][lang][1]} for c in T["chains"]], "why": [dict(zip(("q", "a", "b", "c", "hint", "because"), w[1][lang])) for w in T["why"]], "early": T.get("early", {}).get(lang, {}), "fix": [f[k + 1] for f in T["fix"]]} for t, T in TOPICS.items()}
    L["comics"] = [{"frames": [f["t"][k] for f in c["frames"]], "options": [{"do": o[1][k], "then": o[2][k]} for o in c["options"]]} for c in COMICS]
    L["words"] += LONG_WORDS[lang]
    # everything with a picture can be read
    seen, words = set(), []
    for w, e in L["words"] + [[v[lang].upper(), v["emoji"]] for v in content["vocab"]]:
        if w in seen or " " in w: continue
        seen.add(w); words.append({"w": w, "syl": cur.syllables(w, lang), "emoji": e})
    L["read"] = sorted(words, key=lambda x: (len(x["syl"]), len(x["w"])))
    # unit labels are matched case-insensitively against word parts
    compile_words(lang)
    ids = {u["id"] for u in L["units"]}
    assert set(L["order"]) == ids, (lang, set(L["order"]) ^ ids)

# painted heroes and places that are already here (tools/art-import.py puts them there)
import os
_pub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../public/assets")
_has = lambda d, tail: sorted(w for w in cur.WORLDS if os.path.exists(f"{_pub}/{d}/{w}-{tail}.webp"))
content["art"] = {"heroes": _has("heroes", "calm"), "worlds": _has("worlds", "land"), "primer": sorted(f[:-5] for f in os.listdir(f"{_pub}/primer")) if os.path.isdir(f"{_pub}/primer") else []}
_pts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "path-points.json")))
content["art"]["paths"] = {k: v for k, v in _pts.items() if os.path.exists(f"{_pub}/worlds/{k.replace('-', '-path-')}.webp")}
content["art"]["skins"] = [f"{w}-{k}" for w in cur.WORLDS for k in (1, 2, 3) if all(os.path.exists(f"{_pub}/skins/{w}-{k}-{m}.webp") for m in ("calm", "happy", "think", "cheer"))]
content["art"]["hop"] = [w for w in cur.WORLDS if all(os.path.exists(f"{_pub}/hop/{w}/{i:02d}.webp") for i in range(1, 13))]
content["art"]["run"] = [w for w in cur.WORLDS if all(os.path.exists(f"{_pub}/run/{w}/{d}-{i:02d}.webp") for d in ("up", "down") for i in range(1, 9))]
content["art"]["hopPoints"] = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hop-points.json"))).items() if k in content["art"]["hop"]}
for _k, _v in content["art"]["hopPoints"].items():
    _v["lids"] = all(os.path.exists(f"{_pub}/hop/{_k}/{x}-half.webp") for x in ("01", "03"))
_liv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "living.json")
content["art"]["living"] = json.load(open(_liv)) if os.path.exists(_liv) else {}
_dir = f"{_pub}/stages"
content["art"]["stages"] = {d: sorted(f[:-5] for f in os.listdir(f"{_dir}/{d}") if f.endswith(".webp")) for d in sorted(os.listdir(_dir))} if os.path.isdir(_dir) else {}
content["art"]["mama"] = [m for m in ("1-calm", "2-hint", "3-smile", "4-blink") if os.path.exists(f"{_pub}/mama/{m}.webp")]
content["art"]["wind"] = sorted(f[:-5] for f in os.listdir(f"{_pub}/wind")) if os.path.isdir(f"{_pub}/wind") else []
content["art"]["blink"] = [w for w in cur.WORLDS if all(os.path.exists(f"{_pub}/heroes/{w}-calm-{k}.webp") for k in ("half", "shut"))]
content["art"]["scarf"] = [w for w in cur.WORLDS if os.path.exists(f"{_pub}/wind/{w}-scarf.webp") and all(os.path.exists(f"{_pub}/heroes/{w}-{m}-bare.webp") for m in ("calm", "happy", "cheer", "think", "calm-half", "calm-shut"))]
content["art"]["music"] = sorted(f[:-4] for f in os.listdir(f"{_pub}/music") if f.endswith(".mp3")) if os.path.isdir(f"{_pub}/music") else []
# films that are finished (tools/gpu on the branch v2-media makes them): the words of every shot and where it begins
_film = os.path.join(_pub, "film"); content["films"] = {}
for L in content["languages"].values(): L["films"] = {}
for f in ("number", "house", "car", "lever", "gears", "lamp", "ship", "food", "daynight", "winter", *(f"story-{n}-{p}" for n in range(1, 8) for p in ("open", "end"))):
    if not os.path.exists(f"{_film}/{f}/film.webm"): continue
    b = json.load(open(f"{_film}/{f}/board.json")); t, at = 0, []
    for s in b["shots"]: at.append(round(s.get("at", t), 2)); t += s["sec"]
    content["films"][f] = at
    for lang, L in content["languages"].items(): L["films"][f] = {"title": b["title"][lang], "shots": [s[lang] for s in b["shots"]]}
json.dump(content, sys.stdout, ensure_ascii=False, indent=1)
