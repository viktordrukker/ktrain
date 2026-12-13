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

for lang in content["languages"]:
    # unit labels are matched case-insensitively against word parts
    compile_words(lang)
    L = content["languages"][lang]
    ids = {u["id"] for u in L["units"]}
    assert set(L["order"]) == ids, (lang, set(L["order"]) ^ ids)

json.dump(content, sys.stdout, ensure_ascii=False, indent=1)
