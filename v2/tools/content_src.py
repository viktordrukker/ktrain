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
   "name": "Русский", "flag": "ru", "voice": "ru-RU-SvetlanaNeural", "rate": "+0%",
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
     "buildWord": "Давай напишем слово: {W}!", "wordDone": "{W}. Получилось!", "hello": "Привет! Я рада тебя видеть.",
     "praise": ["Верно.","Получилось!","Ты внимательно смотрела.","Да, это так.","Хорошо подумала.","Ты старалась."],
     "tryAgain": "Попробуй ещё раз."
   }
  },
  "en": {
   "name": "English", "flag": "gb", "voice": "en-US-AnaNeural", "rate": "+0%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(en_units, lat),
   "order": list("ASTPINMDGOCKEURHBFLJVWXYZQ"),
   "digits": ["zero","one","two","three","four","five","six","seven","eight","nine"],
   "words": [["CAT","1f431"],["DOG","1f436"],["SUN","1f31e"],["BUS","1f68c"],["PIG","1f437"],["COW","1f42e"],["BEE","1f41d"],
             ["FOX","1f98a"],["EGG","1f95a"],["CAR","1f697"],["OWL","1f989"],["MOM","1f469"],["DAD","1f468"],["DUCK","1f986"],
             ["FISH","1f41f"],["CAKE","1f370"],["STAR","2b50"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "Find the letter {L}!", "findDigit": "Find the number {N}!",
     "buildWord": "Let's spell {W}!", "wordDone": "{W}. You did it!", "hello": "Hello! I am glad to see you.",
     "praise": ["That is right.","You did it!","You looked carefully.","Yes, that is it.","Good thinking.","You worked hard."],
     "tryAgain": "Try once more."
   }
  },
  "uz": {
   "name": "Oʻzbekcha", "flag": "uz", "voice": "uz-UZ-MadinaNeural", "rate": "-4%", "script": "latin",
   "keyboard": {"rows": [[f"Key{c}:{c}" for c in "QWERTYUIOP"],[f"Key{c}:{c}" for c in "ASDFGHJKL"]+["Quote:ʻ"],[f"Key{c}:{c}" for c in "ZXCVBNM"]]},
   "units": mk(uz_units, lat),
   "order": ["A","O","M","U","S","T","K","L","N","R","I","E","B","D","Q","Y","Z","G","H","J","P","V","X","F","Oʻ","Gʻ","Sh","Ch","Ng"],
   "digits": ["nol","bir","ikki","uch","toʻrt","besh","olti","yetti","sakkiz","toʻqqiz"],
   "words": [["OT","1f434"],["IT","1f436"],["UY","1f3e0"],["OY","1f319"],["NON","1fad3"],["ARI","1f41d"],["GUL","1f337"],
             ["SUT","1f95b"],["ONA","1f469"],["OTA","1f468"],["OLMA","1f34e"],["KEMA","1f6a2"],["SHER","1f981"],["BALIQ","1f41f"],
             ["QUYON","1f430"]],
   "phrases": {
     "letterWord": "{L}! {W}!", "find": "{L} harfini top!", "findDigit": "{N} raqamini top!",
     "buildWord": "Keling, yozamiz: {W}!", "wordDone": "{W}. Uddalading!", "hello": "Salom! Seni koʻrganimdan xursandman.",
     "praise": ["Toʻgʻri.","Uddalading!","Diqqat bilan qarading.","Ha, xuddi shunday.","Yaxshi oʻylading.","Harakat qilding."],
     "tryAgain": "Yana bir bor urinib koʻr."
   }
  }
 },
 # Picture used to show "how many" for digits, and sticker rewards (codepoints).
 "countItems": ["1f34e","1f425","1f352","1f33c","1f41e","1f344","1f350","1f41f"],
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
GAME_PHRASES = {
 "ru": {"where":"Где {X}?", "this":"{X}!", "whereColor":"Где {X} шарик?", "whereShape":"Где {X}?", "odd":"Что здесь лишнее?",
        "next":"Что будет дальше?", "big":"Где самый большой?", "small":"Где самый маленький?", "howMany":"Сколько здесь?",
        "count":"Давай посчитаем!", "more":"Где больше?", "shadow":"Чья это тень?", "pairs":"Найди одинаковые картинки!",
        "firstLetter":"{W}! С какой буквы начинается?", "introFree":"Нажимай любые клавиши!", "pickGame":"Выбери игру!",
        "robotGo":"Помоги роботу добраться до звезды! Нажимай стрелки.", "robotPlan":"Составь программу стрелками, а потом нажми зелёную кнопку!", "robotBump":"Тут не пройти.", "robotStars":"Собери все звёздочки!", "robotFix":"Почти! Поправь программу.", "bpCopy":"Построй так же, как на картинке!", "bpMirror":"Дострой вторую половинку!", "bpAlmost":"Почти! Посмотри внимательно.", "total":"Сколько всего?", "missing":"Что здесь пропущено?"},
 "en": {"where":"Where is the {X}?", "this":"{X}!", "whereColor":"Where is the {X} balloon?", "whereShape":"Where is the {X}?",
        "odd":"Which one is different?", "next":"What comes next?", "big":"Which one is the biggest?", "small":"Which one is the smallest?",
        "howMany":"How many?", "count":"Let's count!", "more":"Where are there more?", "shadow":"Whose shadow is this?",
        "pairs":"Find the matching pictures!", "firstLetter":"{W}! What letter does it start with?", "introFree":"Press any key!",
        "pickGame":"Pick a game!",
        "robotGo":"Help the robot get to the star! Press the arrows.", "robotPlan":"Make a program with the arrows, then press the green button!", "robotBump":"The way is closed here.", "robotStars":"Collect all the stars!", "robotFix":"Almost! Fix the program.", "bpCopy":"Build it just like the picture!", "bpMirror":"Finish the other half!", "bpAlmost":"Almost! Look carefully.", "total":"How many altogether?", "missing":"What is missing?"},
 "uz": {"where":"{X} qayerda?", "this":"{X}!", "whereColor":"{X} shar qayerda?", "whereShape":"{X} qayerda?",
        "odd":"Qaysi biri ortiqcha?", "next":"Keyingisi qaysi?", "big":"Eng kattasi qaysi?", "small":"Eng kichigi qaysi?",
        "howMany":"Nechta?", "count":"Keling, sanaymiz!", "more":"Qayerda koʻproq?", "shadow":"Bu kimning soyasi?",
        "pairs":"Bir xil rasmlarni top!", "firstLetter":"{W}! Qaysi harf bilan boshlanadi?", "introFree":"Istalgan tugmani bos!",
        "pickGame":"Oʻyinni tanla!",
        "robotGo":"Robotga yulduzgacha yetishga yordam ber! Strelkalarni bos.", "robotPlan":"Strelkalar bilan dastur tuz, keyin yashil tugmani bos!", "robotBump":"Bu yerdan oʻtib boʻlmaydi.", "robotStars":"Hamma yulduzlarni yigʻ!", "robotFix":"Oz qoldi! Dasturni tuzat.", "bpCopy":"Rasmdagidek qurib chiq!", "bpMirror":"Ikkinchi yarmini qurib chiq!", "bpAlmost":"Oz qoldi! Diqqat bilan qara.", "total":"Hammasi nechta?", "missing":"Bu yerda nima yetishmayapti?"},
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

# ---------------------------------------------------------------- the calm-learning update
PHRASES_MORE = {
 "ru": {"walkStart":"Пойдём погуляем! Нажми на первый камешек.", "walkNext":"Идём дальше.", "plant":"Прогулка окончена. Что посадим в саду?",
        "planted":"Посадили. Пусть растёт!", "evening":"Солнышко садится. Пора отдохнуть. До завтра!", "slow":"Потихоньку. Одним пальчиком.",
        "trace":"Обведи букву. Начни с жёлтой точки.", "traceDigit":"Обведи цифру. Начни с жёлтой точки.", "order":"Что сначала, а что потом?",
        "left":"Кто-то ушёл. Сколько осталось?", "feel":"Что он чувствует?"},
 "en": {"walkStart":"Let's go for a walk! Tap the first stone.", "walkNext":"Let's go on.", "plant":"The walk is over. What shall we plant?",
        "planted":"It is planted. Let it grow!", "evening":"The sun is setting. Time to rest. See you tomorrow!", "slow":"Slowly. With one finger.",
        "trace":"Trace the letter. Start at the yellow dot.", "traceDigit":"Trace the number. Start at the yellow dot.", "order":"What comes first, and what comes next?",
        "left":"Some have gone away. How many are left?", "feel":"How does he feel?"},
 "uz": {"walkStart":"Keling, sayr qilamiz! Birinchi toshni bos.", "walkNext":"Yana yuramiz.", "plant":"Sayr tugadi. Bogʻga nima ekamiz?",
        "planted":"Ekdik. Oʻsaversin!", "evening":"Quyosh botyapti. Dam olish vaqti. Ertagacha!", "slow":"Sekin. Bitta barmoq bilan.",
        "trace":"Harfni chiz. Sariq nuqtadan boshla.", "traceDigit":"Raqamni chiz. Sariq nuqtadan boshla.", "order":"Avval nima, keyin nima?",
        "left":"Kimdir ketdi. Nechta qoldi?", "feel":"U nimani his qilyapti?"},
}
TITLES_MORE = {
 "ru": {"trace":"Обводим буквы", "sounds":"Слушаем слова", "order":"Что потом?", "feelings":"Чувства", "garden":"Мой сад"},
 "en": {"trace":"Trace letters", "sounds":"Listen to words", "order":"What comes next?", "feelings":"Feelings", "garden":"My garden"},
 "uz": {"trace":"Harflarni chizamiz", "sounds":"Soʻzlarni tinglaymiz", "order":"Keyin nima?", "feelings":"Tuygʻular", "garden":"Mening bogʻim"},
}
# A small thing to do away from the screen, said when the day's walk is over.
MISSIONS = {
 "ru": ["Найди дома три круглых предмета.","Помоги накрыть на стол и посчитай ложки.","Построй башню и посчитай кубики.","Расскажи маме или папе, что ты сегодня узнала.",
        "Нарисуй домик и дерево.","Попрыгай десять раз и посчитай вслух.","Найди на улице пять разных листиков или камешков.","Вспомни слова, которые начинаются так же, как твоё имя."],
 "en": ["Find three round things at home.","Help set the table and count the spoons.","Build a tower and count the blocks.","Tell mum or dad what you learned today.",
        "Draw a house and a tree.","Jump ten times and count out loud.","Find five different leaves or stones outside.","Think of words that start like your name."],
 "uz": ["Uydan uchta dumaloq narsa top.","Dasturxon tuzashga yordam ber va qoshiqlarni sana.","Minora qur va kubiklarni sana.","Onangga yoki otangga bugun nimani oʻrganganingni aytib ber.",
        "Uycha va daraxt rasmini chiz.","Oʻn marta sakra va ovoz chiqarib sana.","Koʻchadan beshta har xil barg yoki tosh top.","Isming kabi boshlanadigan soʻzlarni oʻyla."],
}
# Hearing words: syllables (blending and clapping). English syllables read badly one by one, so English uses first sounds only.
SYLLABLES = {
 "ru": {"1f42e":"ко ро ва","1f98a":"ли са","1f989":"со ва","1f986":"ут ка","1f41f":"рыб ка","1f347":"ви но град","1f34c":"ба нан","1f349":"ар буз","1f345":"по ми дор",
        "1f697":"ма ши на","1f680":"ра ке та","1f422":"че ре па ха","1f98b":"ба боч ка","1f438":"ля гуш ка","1f34b":"ли мон","1f95b":"мо ло ко","1f319":"лу на","1f333":"де ре во",
        "1f337":"цве ток","1f434":"ло шад ка","1f43b":"мед ведь","1f413":"пе тух","1f352":"виш ня","1f350":"гру ша","1f68c":"ав то бус","1f41d":"пче ла"},
 "en": {},
 "uz": {"1f431":"mu shuk","1f42e":"si gir","1f98a":"tul ki","1f422":"tosh ba qa","1f98b":"ka pa lak","1f41d":"a ri","1f34e":"ol ma","1f34c":"ba nan","1f347":"u zum","1f349":"tar vuz",
        "1f34b":"li mon","1f345":"po mi dor","1f955":"sab zi","1f697":"ma shi na","1f680":"ra ke ta","1f333":"da raxt","1f41f":"ba liq","1f430":"qu yon","1f31e":"qu yosh","2b50":"yul duz","1f6a2":"ke ma","1fad6":"choy nak"},
}
# Words that begin with the same SOUND (not just the same letter).
FIRST_SOUND = {
 "ru": [["1f431","1f42e","1f428","1f6a2"],["1f697","1f95b","1f955"],["1f43c","1f345","1f682"],["1f436","1f418","1f989","1f31e","2708","1f9c0","26c4"],["1f434","1f319"],["1f41f","1f680"],
        ["1f422","1fad6"],["1f425","1f337"],["1f3e0","1f348"],["1f34c","1f98b"],["1f68c","1f349"]],
 "en": [["1f431","1f42e","1f428","1f697","1f370","1f955","1f33d","1fa81"],["1f43b","1f430","1f41d","1f98b","1f68c","26bd","1fad3","1f34c","1f388","1f6b2"],["1f435","1f319","1f95b","1f348"],["1f427","1f43c","1f350"],
        ["1f42f","1f422","1f345","1fad6"],["1f436","1f986","1f42c"],["1f98a","1f41f","1f438","1f337"],["1f981","1f34b","1f41e"],["1f434","1f994","1f3e0","1f681"],["1f413","1f680"]],
 "uz": [["1f430","1f438","1f31e","1f348","1f353","26c4"],["1f42e","1f95b","1f955","2708","2602"],["1f98a","1f994","1f422","1f349","1f95a","1f370","26bd"],["1f98b","1f433","1f6a2","1f428"],["1f41f","1f989","1f34c"],
        ["1f431","1f435","1f697","1f33d"],["1f434","1f34e","1f319"],["1f427","1f43c","1f9c0","1f345","1f682"],["1f992","1f425"],["1f350","1fad3"],["1f42c","1f333"],["1f413","1f41e"]],
}
SOUND_PHRASES = {"ru":{"blend":"Угадай слово! {S}","clap":"{W}. Сколько раз хлопнем?","first":"{W}. Что ещё начинается так же?"},
                 "en":{"blend":"Guess the word! {S}","clap":"{W}. How many claps?","first":"{W}. What else starts the same way?"},
                 "uz":{"blend":"Soʻzni top! {S}","clap":"{W}. Necha marta chapak chalamiz?","first":"{W}. Yana nima xuddi shunday boshlanadi?"}}
# (id, pictures in order, short story told at the end)
ORDER = [
 ("plant",["1f331","1f33f","1f33b"],"Сначала росток, потом листья, а потом цветок.","First a sprout, then leaves, and then a flower.","Avval nihol, keyin barglar, keyin esa gul."),
 ("chick",["1f95a","1f423","1f414"],"Сначала яйцо, потом цыплёнок, а потом курица.","First an egg, then a chick, and then a hen.","Avval tuxum, keyin joʻja, keyin esa tovuq."),
 ("day",["1f305","1f31e","1f319"],"Сначала утро, потом день, а потом ночь.","First morning, then day, and then night.","Avval tong, keyin kun, keyin esa tun."),
 ("rain",["2601","1f327","1f308"],"Сначала туча, потом дождь, а потом радуга.","First a cloud, then rain, and then a rainbow.","Avval bulut, keyin yomgʻir, keyin esa kamalak."),
 ("cheese",["1f42e","1f95b","1f9c0"],"Корова даёт молоко, а из молока делают сыр.","A cow gives milk, and milk becomes cheese.","Sigir sut beradi, sutdan esa pishloq qilinadi."),
 ("bread",["1f33e","1f35e","1f96a"],"Из пшеницы пекут хлеб, а из хлеба делают бутерброд.","Wheat becomes bread, and bread becomes a sandwich.","Bugʻdoydan non yopiladi, nondan esa buterbrod qilinadi."),
 ("walk",["1f9e6","1f45f","1f6b2"],"Сначала носки, потом ботинки, а потом можно кататься.","First socks, then shoes, and then we can ride.","Avval paypoq, keyin poyabzal, keyin esa velosiped minamiz."),
 ("bedtime",["1f6c1","1f4d6","1f6cf"],"Сначала купаемся, потом читаем книжку, а потом спим.","First a bath, then a book, and then sleep.","Avval choʻmilamiz, keyin kitob oʻqiymiz, keyin esa uxlaymiz."),
 ("grow",["1f476","1f467","1f475"],"Сначала малыш, потом девочка, а потом бабушка.","First a baby, then a girl, and then a grandmother.","Avval chaqaloq, keyin qizcha, keyin esa buvi."),
 ("pie",["1f333","1f34e","1f967"],"На дереве растёт яблоко, а из яблок пекут пирог.","An apple grows on a tree, and apples go into a pie.","Daraxtda olma oʻsadi, olmadan esa pirog pishiriladi."),
]
# (picture, feeling, ru, en, uz)
FEELINGS = [
 ("1f388","sad","У лисёнка улетел шарик.","The little fox's balloon flew away.","Tulkichaning shari uchib ketdi."),
 ("1f91d","happy","К лисёнку пришли друзья.","Friends came to see the little fox.","Tulkichaning oldiga doʻstlari keldi."),
 ("26c8","scared","Ночью загремел гром.","At night there was loud thunder.","Kechasi momaqaldiroq gumburladi."),
 ("1f9f1","angry","Кто-то нарочно сломал его башню.","Somebody broke his tower on purpose.","Kimdir uning minorasini ataylab buzdi."),
 ("1f423","wow","Из яйца вдруг вылупился птенец.","Suddenly a chick came out of the egg.","Tuxumdan birdan joʻja chiqdi."),
 ("1f366","sad","Мороженое упало на землю.","The ice cream fell on the ground.","Muzqaymoq yerga tushib ketdi."),
 ("2764","happy","Мама обняла лисёнка.","Mum hugged the little fox.","Onasi tulkichani quchoqladi."),
 ("1f319","scared","В темноте что-то скрипнуло.","Something creaked in the dark.","Qorongʻida nimadir gʻichirladi."),
 ("1f9f8","angry","Игрушку забрали и не спросили.","His toy was taken without asking.","Oʻyinchogʻini soʻramasdan olib qoʻyishdi."),
 ("1f344","wow","Лисёнок нашёл огромный гриб.","The little fox found a huge mushroom.","Tulkicha juda katta qoʻziqorin topdi."),
]
FEEL_HELP = {  # name the feeling and one thing that helps
 "ru":{"sad":"Ему грустно. Можно обнять его и посидеть рядом.","happy":"Он радуется! Радостью хорошо поделиться.","scared":"Ему страшно. Можно взять кого-нибудь за руку.","angry":"Он злится. Поможет подышать: вдох, и медленный выдох.","wow":"Он удивился! Интересно, что будет дальше."},
 "en":{"sad":"He is sad. We can hug him and sit beside him.","happy":"He is happy! It is good to share joy.","scared":"He is scared. He can hold somebody's hand.","angry":"He is angry. Breathing helps: in, and slowly out.","wow":"He is surprised! What will happen next?"},
 "uz":{"sad":"U xafa. Uni quchoqlab, yonida oʻtirsa boʻladi.","happy":"U xursand! Quvonchni boʻlishish yaxshi.","scared":"U qoʻrqyapti. Birovning qoʻlidan ushlasa boʻladi.","angry":"Uning jahli chiqdi. Chuqur nafas olish yordam beradi.","wow":"U hayron boʻldi! Qiziq, keyin nima boʻladi?"},
}
PLANTS = ["1f33b","1f337","1f33c","1f955","1f353","1f345","1f33d","1fabb","1f347","1f33f"]
EXTRA_IMAGES = ["1f33f","1f9e9","1f916","1f9f1","1f4d6","1f44f","270f","1f442","1faa8","1f3b9","1f50d"] + PLANTS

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
content["order"] = [{"id": i, "pics": p, "ru": r, "en": e, "uz": u} for i, p, r, e, u in ORDER]
content["feelings"] = [{"pic": p, "feel": f, "ru": r, "en": e, "uz": u} for p, f, r, e, u in FEELINGS]
content["plants"] = PLANTS
for lang in content["languages"]:
    L = content["languages"][lang]
    L["game"] = {**GAME_PHRASES[lang], **PHRASES_MORE[lang]}
    L["titles"] = {k: v for k, v in {**GAME_TITLES[lang], **TITLES_MORE[lang]}.items() if k not in ("album", "map")}
    L["missions"] = MISSIONS[lang]
    L["syllables"] = {k: v.split() for k, v in SYLLABLES[lang].items()}
    L["firstSound"] = FIRST_SOUND[lang]
    L["soundPhrases"] = SOUND_PHRASES[lang]
    L["feelHelp"] = FEEL_HELP[lang]
    content["languages"][lang]["words"] += LONG_WORDS[lang]
    # unit labels are matched case-insensitively against word parts
    compile_words(lang)
    L = content["languages"][lang]
    ids = {u["id"] for u in L["units"]}
    assert set(L["order"]) == ids, (lang, set(L["order"]) ^ ids)

json.dump(content, sys.stdout, ensure_ascii=False, indent=1)
