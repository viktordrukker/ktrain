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

RU_CODES = {
 "Ё":"Backquote","Й":"KeyQ","Ц":"KeyW","У":"KeyE","К":"KeyR","Е":"KeyT","Н":"KeyY","Г":"KeyU","Ш":"KeyI","Щ":"KeyO",
 "З":"KeyP","Х":"BracketLeft","Ъ":"BracketRight","Ф":"KeyA","Ы":"KeyS","В":"KeyD","А":"KeyF","П":"KeyG","Р":"KeyH",
 "О":"KeyJ","Л":"KeyK","Д":"KeyL","Ж":"Semicolon","Э":"Quote","Я":"KeyZ","Ч":"KeyX","С":"KeyC","М":"KeyV","И":"KeyB",
 "Т":"KeyN","Ь":"KeyM","Б":"Comma","Ю":"Period"}

def lat(c): return "Key" + c.upper()

ru_units = [
 # label, spoken name, word, emoji
 ("А","а","арбуз","1f349"),("Б","бэ","банан","1f34c"),("В","вэ","виноград","1f347"),("Г","гэ","гриб","1f344"),
 ("Д","дэ","дельфин","1f42c"),("Е","е","енот","1f99d"),("Ё","ё","ёлка","1f384"),("Ж","жэ","жираф","1f992"),
 ("З","зэ","зебра","1f993"),("И","и","индюк","1f983"),("Й","и краткое","йо-йо","1fa80"),("К","ка","кот","1f431"),
 ("Л","эль","лев","1f981"),("М","эм","мишка","1f43b"),("Н","эн","носорог","1f98f"),("О","о","обезьянка","1f435"),
 ("П","пэ","пингвин","1f427"),("Р","эр","ракета","1f680"),("С","эс","слон","1f418"),("Т","тэ","тигр","1f42f"),
 ("У","у","утка","1f986"),("Ф","эф","фламинго","1f9a9"),("Х","ха","хомяк","1f439"),("Ц","цэ","цветок","1f337"),
 ("Ч","чэ","черепаха","1f422"),("Ш","ша","шарик","1f388"),("Щ","ща","щенок","1f436"),("Ъ","твёрдый знак",None,None),
 ("Ы","ы","сыр","1f9c0"),("Ь","мягкий знак","конь","1f434"),("Э","э","эскимо","1f366"),("Ю","ю","салют","1f386"),
 ("Я","я","яблоко","1f34e"),
]
en_units = [
 ("A","ay","apple","1f34e"),("B","bee","ball","26bd"),("C","see","cat","1f431"),("D","dee","dog","1f436"),
 ("E","ee","elephant","1f418"),("F","ef","fish","1f41f"),("G","jee","giraffe","1f992"),("H","aitch","house","1f3e0"),
 ("I","eye","ice cream","1f366"),("J","jay","juice","1f9c3"),("K","kay","kite","1fa81"),("L","el","lion","1f981"),
 ("M","em","monkey","1f435"),("N","en","nest","1faba"),("O","oh","octopus","1f419"),("P","pee","pig","1f437"),
 ("Q","cue","queen","1f478"),("R","ar","rocket","1f680"),("S","ess","sun","1f31e"),("T","tee","turtle","1f422"),
 ("U","you","umbrella","2602"),("V","vee","violin","1f3bb"),("W","double you","whale","1f433"),("X","ex","fox","1f98a"),
 ("Y","why","yo-yo","1fa80"),("Z","zee","zebra","1f993"),
]
# Uzbek Latin (2019 alphabet). Oʻ/Gʻ are typed with O/G (the ʻ key is optional for a 4-year-old).
# Sh/Ch/Ng are two keys pressed one after another.
uz_units = [
 ("A","a","ari","1f41d",["KeyA"]),("B","be","baliq","1f41f",["KeyB"]),("D","de","daraxt","1f333",["KeyD"]),
 ("E","e","echki","1f410",["KeyE"]),("F","fe","fil","1f418",["KeyF"]),("G","ge","gilos","1f352",["KeyG"]),
 ("H","he","handalak","1f348",["KeyH"]),("I","i","it","1f436",["KeyI"]),("J","je","joʻja","1f425",["KeyJ"]),
 ("K","ke","kapalak","1f98b",["KeyK"]),("L","le","lola","1f337",["KeyL"]),("M","me","mushuk","1f431",["KeyM"]),
 ("N","ne","non","1fad3",["KeyN"]),("O","o","olma","1f34e",["KeyO"]),("P","pe","poyezd","1f682",["KeyP"]),
 ("Q","qe","quyon","1f430",["KeyQ"]),("R","re","raketa","1f680",["KeyR"]),("S","se","sabzi","1f955",["KeyS"]),
 ("T","te","toshbaqa","1f422",["KeyT"]),("U","u","uy","1f3e0",["KeyU"]),("V","ve","vertolyot","1f681",["KeyV"]),
 ("X","xe","xoʻroz","1f413",["KeyX"]),("Y","ye","yulduz","2b50",["KeyY"]),("Z","ze","zebra","1f993",["KeyZ"]),
 ("Oʻ","oʻ","oʻrdak","1f986",["KeyO"]),("Gʻ","gʻe","gʻoz","1fabf",["KeyG"]),
 ("Sh","she","sher","1f981",["KeyS","KeyH"]),("Ch","che","choynak","1fad6",["KeyC","KeyH"]),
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
   "name": "Русский", "flag": "ru", "voice": "ru-RU-SvetlanaNeural", "rate": "-12%",
   "script": "cyrillic",
   "keyboard": {"rows": [["Backquote:Ё","KeyQ:Й","KeyW:Ц","KeyE:У","KeyR:К","KeyT:Е","KeyY:Н","KeyU:Г","KeyI:Ш","KeyO:Щ","KeyP:З","BracketLeft:Х","BracketRight:Ъ"],
                         ["KeyA:Ф","KeyS:Ы","KeyD:В","KeyF:А","KeyG:П","KeyH:Р","KeyJ:О","KeyK:Л","KeyL:Д","Semicolon:Ж","Quote:Э"],
                         ["KeyZ:Я","KeyX:Ч","KeyC:С","KeyV:М","KeyB:И","KeyN:Т","KeyM:Ь","Comma:Б","Period:Ю"]]},
   "units": mk(ru_units, lambda l: RU_CODES[l]),
   "order": list("АОМУСКТЛНРИЫПДЕВБГЗЯЖШХФЧЦЩЮЭЁЙЬЪ"),
   "digits": ["ноль","один","два","три","четыре","пять","шесть","семь","восемь","девять"],
   "words": [["ЁЖ","1f994"],["КОТ","1f431"],["ДОМ","1f3e0"],["СОК","1f9c3"],["ЛЕВ","1f981"],["КИТ","1f433"],["СЫР","1f9c0"],
             ["МЯЧ","26bd"],["ЖУК","1fab2"],["МАМА","1f469"],["ПАПА","1f468"],["СОВА","1f989"],["РЫБА","1f41f"],["ЛИСА","1f98a"],
             ["ЛУНА","1f319"],["УТКА","1f986"],["СЛОН","1f418"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "Найди букву {L}!", "findDigit": "Найди цифру {N}!",
     "buildWord": "Давай напишем слово: {W}!", "wordDone": "{W}! Ура!", "hello": "Привет! Давай играть!",
     "praise": ["Молодец!","Ура!","Умница!","Здорово!","Отлично!","Супер!"],
     "tryAgain": "Ой! Попробуй ещё!", "sticker": "Ура! Новая наклейка!"
   }
  },
  "en": {
   "name": "English", "flag": "gb", "voice": "en-US-AnaNeural", "rate": "-8%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(en_units, lat),
   "order": list("ASTPINMDGOCKEURHBFLJVWXYZQ"),
   "digits": ["zero","one","two","three","four","five","six","seven","eight","nine"],
   "words": [["CAT","1f431"],["DOG","1f436"],["SUN","1f31e"],["BUS","1f68c"],["PIG","1f437"],["COW","1f42e"],["BEE","1f41d"],
             ["FOX","1f98a"],["EGG","1f95a"],["CAR","1f697"],["OWL","1f989"],["MOM","1f469"],["DAD","1f468"],["DUCK","1f986"],
             ["FISH","1f41f"],["CAKE","1f370"],["STAR","2b50"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "Find the letter {L}!", "findDigit": "Find the number {N}!",
     "buildWord": "Let's spell {W}!", "wordDone": "{W}! Hooray!", "hello": "Hi! Let's play!",
     "praise": ["Great job!","Yay!","Awesome!","Well done!","Super!","You did it!"],
     "tryAgain": "Oops! Try again!", "sticker": "Yay! A new sticker!"
   }
  },
  "uz": {
   "name": "Oʻzbekcha", "flag": "uz", "voice": "uz-UZ-MadinaNeural", "rate": "-12%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"]+["Quote:ʻ"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(uz_units, lat),
   "order": ["A","O","M","U","S","T","K","L","N","R","I","E","B","D","Q","Y","Z","G","H","J","P","V","X","F","Oʻ","Gʻ","Sh","Ch","Ng"],
   "digits": ["nol","bir","ikki","uch","toʻrt","besh","olti","yetti","sakkiz","toʻqqiz"],
   "words": [["OT","1f434"],["IT","1f436"],["UY","1f3e0"],["OY","1f319"],["NON","1fad3"],["ARI","1f41d"],["GUL","1f337"],
             ["SUT","1f95b"],["ONA","1f469"],["OTA","1f468"],["OLMA","1f34e"],["KEMA","1f6a2"],["SHER","1f981"],["BALIQ","1f41f"],
             ["QUYON","1f430"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "{L} harfini top!", "findDigit": "{N} raqamini top!",
     "buildWord": "Keling, yozamiz: {W}!", "wordDone": "{W}! Barakalla!", "hello": "Salom! Keling, oʻynaymiz!",
     "praise": ["Barakalla!","Ofarin!","Zoʻr!","Juda yaxshi!","Qoyil!","Ajoyib!"],
     "tryAgain": "Voy! Yana urinib koʻr!", "sticker": "Hurro! Yangi stiker!"
   }
  }
 },
 # Picture used to show "how many" for digits, and sticker rewards (codepoints).
 "countItems": ["1f34e","2b50","1f388","1f425","1f98b","1f352","1f33c","1f41e"],
 "stickers": ["1f984","1f43c","1f98a","1f981","1f427","1f42c","1f98b","1f422","1f425","1f433","1f419","1f99c","1f995",
              "1f9a5","1f428","1f42f","1f430","1f42e","1f437","1f438","1f41d","1f41e","1f9a9","1f989","1f994","1f9ad"],
 "ui": {"free":"1fa84","find":"1f50d","digits":"1f522","words":"1f9e9","home":"1f3e0","album":"1f4d2","play":"25b6",
        "star":"2b50","heart":"1f496","gift":"1f381","balloon":"1f388","party":"1f389","rainbow":"1f308","sparkles":"2728",
        "point":"1f447","mascots":["1f984","1f431","1f436","1f43c","1f430"]}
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
COLORS = [("red","#ef4444","красный","red","qizil"),("blue","#3b82f6","синий","blue","koʻk"),("yellow","#facc15","жёлтый","yellow","sariq"),
          ("green","#22c55e","зелёный","green","yashil"),("orange","#fb923c","оранжевый","orange","toʻq sariq"),
          ("purple","#a855f7","фиолетовый","purple","binafsha"),("pink","#f472b6","розовый","pink","pushti")]
SHAPES = [("circle","круг","circle","doira"),("square","квадрат","square","kvadrat"),("triangle","треугольник","triangle","uchburchak"),
          ("star","звезда","star","yulduz"),("heart","сердечко","heart","yurak")]
GAME_PHRASES = {
 "ru": {"where":"Где {X}?", "this":"{X}!", "whereColor":"Где {X} шарик?", "whereShape":"Где {X}?", "odd":"Что здесь лишнее?",
        "next":"Что будет дальше?", "big":"Где самый большой?", "small":"Где самый маленький?", "howMany":"Сколько здесь?",
        "count":"Давай посчитаем!", "more":"Где больше?", "shadow":"Чья это тень?", "pairs":"Найди одинаковые картинки!",
        "firstLetter":"{W}! С какой буквы начинается?", "introFree":"Нажимай любые клавиши!", "pickGame":"Выбери игру!",
        "levelDone":"Ура! Уровень пройден!", "chest":"Подарок! Открывай!", "chapterDone":"Ура! Новая глава!", "robotGo":"Помоги роботу добраться до звезды! Нажимай стрелки.", "robotPlan":"Составь программу стрелками, а потом нажми зелёную кнопку!", "robotBump":"Ой! Тут не пройти.", "robotStars":"Собери все звёздочки!", "robotFix":"Почти! Поправь программу.", "bpCopy":"Построй так же, как на картинке!", "bpMirror":"Дострой вторую половинку!", "bpAlmost":"Почти! Посмотри внимательно.", "total":"Сколько всего?", "missing":"Что здесь пропущено?"},
 "en": {"where":"Where is the {X}?", "this":"{X}!", "whereColor":"Where is the {X} balloon?", "whereShape":"Where is the {X}?",
        "odd":"Which one is different?", "next":"What comes next?", "big":"Which one is the biggest?", "small":"Which one is the smallest?",
        "howMany":"How many?", "count":"Let's count!", "more":"Where are there more?", "shadow":"Whose shadow is this?",
        "pairs":"Find the matching pictures!", "firstLetter":"{W}! What letter does it start with?", "introFree":"Press any key!",
        "pickGame":"Pick a game!",
        "levelDone":"Hooray! Level complete!", "chest":"A present! Open it!", "chapterDone":"Hooray! A new chapter!", "robotGo":"Help the robot get to the star! Press the arrows.", "robotPlan":"Make a program with the arrows, then press the green button!", "robotBump":"Oops! Can't go there.", "robotStars":"Collect all the stars!", "robotFix":"Almost! Fix the program.", "bpCopy":"Build it just like the picture!", "bpMirror":"Finish the other half!", "bpAlmost":"Almost! Look carefully.", "total":"How many altogether?", "missing":"What is missing?"},
 "uz": {"where":"{X} qayerda?", "this":"{X}!", "whereColor":"{X} shar qayerda?", "whereShape":"{X} qayerda?",
        "odd":"Qaysi biri ortiqcha?", "next":"Keyingisi qaysi?", "big":"Eng kattasi qaysi?", "small":"Eng kichigi qaysi?",
        "howMany":"Nechta?", "count":"Keling, sanaymiz!", "more":"Qayerda koʻproq?", "shadow":"Bu kimning soyasi?",
        "pairs":"Bir xil rasmlarni top!", "firstLetter":"{W}! Qaysi harf bilan boshlanadi?", "introFree":"Istalgan tugmani bos!",
        "pickGame":"Oʻyinni tanla!",
        "levelDone":"Ura! Bosqich tugadi!", "chest":"Sovgʻa! Och!", "chapterDone":"Ura! Yangi bob!", "robotGo":"Robotga yulduzgacha yetishga yordam ber! Strelkalarni bos.", "robotPlan":"Strelkalar bilan dastur tuz, keyin yashil tugmani bos!", "robotBump":"Voy! Bu yerdan oʻtib boʻlmaydi.", "robotStars":"Hamma yulduzlarni yigʻ!", "robotFix":"Oz qoldi! Dasturni tuzat.", "bpCopy":"Rasmdagidek qurib chiq!", "bpMirror":"Ikkinchi yarmini qurib chiq!", "bpAlmost":"Oz qoldi! Diqqat bilan qara.", "total":"Hammasi nechta?", "missing":"Bu yerda nima yetishmayapti?"},
}
GAME_TITLES = {  # spoken when the mouse hovers a game card on the home screen
 "ru": {"free":"Волшебные клавиши", "find":"Найди букву", "words":"Собери слово", "count":"Посчитаем",
        "vocab":"Что это?", "logic":"Подумай!", "memory":"Найди пару", "digits":"Найди цифру", "album":"Мои наклейки", "robot":"Робот", "blueprint":"Строим по схеме", "map":"Путешествие", "all":"Все игры"},
 "en": {"free":"Magic keys", "find":"Find the letter", "words":"Build a word", "count":"Let's count",
        "vocab":"What is it?", "logic":"Let's think!", "memory":"Find the pairs", "digits":"Find the number", "album":"My stickers", "robot":"Robot", "blueprint":"Build by the plan", "map":"Adventure", "all":"All games"},
 "uz": {"free":"Sehrli tugmalar", "find":"Harfni top", "words":"Soʻz yigʻ", "count":"Sanaymiz",
        "vocab":"Bu nima?", "logic":"Oʻylab koʻr!", "memory":"Juftini top", "digits":"Raqamni top", "album":"Mening stikerlarim", "robot":"Robot", "blueprint":"Chizma boʻyicha qur", "map":"Sayohat", "all":"Hamma oʻyinlar"},
}
LONG_WORDS = {  # level 3 of "build a word" (from the old ktrain banks, picture words only)
 "ru": [["ЗАЯЦ","1f430"],["МАШИНА","1f697"],["ЯБЛОКО","1f34e"],["РАКЕТА","1f680"],["ЦВЕТОК","1f337"],["ДЕРЕВО","1f333"],["РАДУГА","1f308"],["ЖИРАФ","1f992"]],
 "en": [["APPLE","1f34e"],["ROCKET","1f680"],["TURTLE","1f422"],["MONKEY","1f435"],["FLOWER","1f337"],["RAINBOW","1f308"],["BANANA","1f34c"],["ZEBRA","1f993"]],
 "uz": [["QUYOSH","1f31e"],["RAKETA","1f680"],["MUSHUK","1f431"],["KAPALAK","1f98b"],["TARVUZ","1f349"],["DARAXT","1f333"],["SABZI","1f955"],["ZEBRA","1f993"]],
}
THEMES = {  # original worlds inspired by the child's favourite stories (no copyrighted characters)
 "meadow": {"mascot":"1f984","icon":"1f308","burst":["2b50","1f496","1f308"]},
 "ice":    {"mascot":"1f478","icon":"2744","burst":["2744","1f48e","2728"]},
 "stage":  {"mascot":"1f469-200d-1f3a4","icon":"1f3a4","burst":["1f49c","2b50","1f3b6"]},
 "heroes": {"mascot":"1f40e","icon":"1f6e1","burst":["1f6e1","2b50","1f3c6"]},
}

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
content["themes"] = THEMES
content["extraImages"] = ["1f9b8-200d-2640","1f9da-200d-2640","1f3f0","1f409","1f451","1f31f","1f3c6","2764","1f53a","1f7e6","1f535","1f914","1f524","1f440","1f9f8","1f3a8","2601","1f3b4","1f9e0","1f916","1f9f1","1f512","1faa8","1f3c1","1f50b","1f5fa","1f9f0","1f6a9"]
for lang in content["languages"]:
    content["languages"][lang]["game"] = GAME_PHRASES[lang]
    content["languages"][lang]["titles"] = GAME_TITLES[lang]
    content["languages"][lang]["words"] += LONG_WORDS[lang]
    # unit labels are matched case-insensitively against word parts
    compile_words(lang)
    L = content["languages"][lang]
    ids = {u["id"] for u in L["units"]}
    assert set(L["order"]) == ids, (lang, set(L["order"]) ^ ids)

json.dump(content, sys.stdout, ensure_ascii=False, indent=1)
