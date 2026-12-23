"""What is taught: reading, typing, arithmetic, how a car works. Plain data in three languages, used by content_src.py.
Level: a four-year-old who looks through books on how cars work. No "find the frog"."""
import re

# ---------------------------------------------------------------- numbers
NUMBERS = {
 "ru": "ноль один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать двадцать".split(),
 "en": "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),
 "uz": ["nol","bir","ikki","uch","toʻrt","besh","olti","yetti","sakkiz","toʻqqiz","oʻn"] + ["oʻn " + x for x in ["bir","ikki","uch","toʻrt","besh","olti","yetti","sakkiz","toʻqqiz"]] + ["yigirma"],
}
TENS = {"ru": "тридцать сорок пятьдесят шестьдесят семьдесят восемьдесят девяносто сто".split(), "en": "thirty forty fifty sixty seventy eighty ninety".split() + ["one hundred"],
        "uz": ["oʻttiz","qirq","ellik","oltmish","yetmish","sakson","toʻqson","yuz"]}

# ---------------------------------------------------------------- reading
VOW = {"ru": "АЕЁИОУЫЭЮЯ", "uz": "AEIOU"}
def syllables(word, lang):
    """МАШИНА -> МА ШИ НА, РЫБКА -> РЫБ КА. A syllable ends with its vowel; of several consonants all but the last stay behind."""
    if lang == "en": return [word]
    un = re.findall(r"[OG]ʻ|SH|CH|.", word) if lang == "uz" else re.findall(r".[ЬЪЙ]?", word)
    isv = lambda u: u[0] in VOW[lang]
    vs = [i for i, u in enumerate(un) if isv(u)]
    cuts = []
    for a, b in zip(vs, vs[1:]):
        gap = b - a - 1  # consonants between two vowels
        cut = b if gap == 0 else b - 1
        if lang == "ru":
            if gap == 1 and un[a + 1][-1] in "ЬЪЙ": cut = b  # О-БЕЗЬ-ЯН-КА
            if gap >= 2 and un[b - 1][0] in "РЛ" and un[b - 2] in "БВГДЖКПТФ": cut = b - 2  # ВИ-НО-ГРАД
        cuts.append(cut)
    return ["".join(un[i:j]) for i, j in zip([0] + cuts, cuts + [len(un)])]

on = lambda a, b: [[b, 50, 68, 58], [a, 50, 25, 40]]
under = lambda a, b: [[b, 50, 27, 52], [a, 50, 76, 40]]
def row(*p):
    n = len(p); w = min(40, 92 // n); return [[e, round(50 + (i - (n - 1) / 2) * (94 / n)), 52, w] for i, e in enumerate(p)]
def sizes(big, small): return [[big, 34, 50, 62], [small, 80, 66, 28]]
def to(a, b): return [[a, 24, 38, 36], [b, 74, 58, 48]]

# three pictures of one group look alike: only reading helps
SENTENCES = [
 [(on("1f431","1f697"),"Кошка сидит на машине","The cat is on the car","Mushuk mashina ustida"),
  (under("1f431","1f697"),"Кошка сидит под машиной","The cat is under the car","Mushuk mashina ostida"),
  (on("1f436","1f697"),"Собака сидит на машине","The dog is on the car","It mashina ustida")],
 [(row("1f34e","1f34e","1f350"),"Два яблока и груша","Two apples and a pear","Ikkita olma va bitta nok"),
  (row("1f34e","1f350","1f350"),"Яблоко и две груши","An apple and two pears","Bitta olma va ikkita nok"),
  (row("1f34e","1f34e","1f350","1f350"),"Два яблока и две груши","Two apples and two pears","Ikkita olma va ikkita nok")],
 [(sizes("1f433","1f41f"),"Большой кит и маленькая рыба","A big whale and a small fish","Katta kit va kichik baliq"),
  (sizes("1f41f","1f433"),"Большая рыба и маленький кит","A big fish and a small whale","Katta baliq va kichik kit"),
  (sizes("1f433","1f6a2"),"Большой кит и маленький корабль","A big whale and a small ship","Katta kit va kichik kema")],
 [(on("1f989","1f333"),"Сова сидит на дереве","The owl is on the tree","Boyqush daraxt ustida"),
  (under("1f989","1f333"),"Сова сидит под деревом","The owl is under the tree","Boyqush daraxt ostida"),
  (under("1f98a","1f333"),"Лиса сидит под деревом","The fox is under the tree","Tulki daraxt ostida")],
 [(on("1f43b","1f682"),"Медведь едет на поезде","The bear rides on the train","Ayiq poyezdda ketyapti"),
  (on("1f43b","1f68c"),"Медведь едет на автобусе","The bear rides on the bus","Ayiq avtobusda ketyapti"),
  (on("1f981","1f682"),"Лев едет на поезде","The lion rides on the train","Sher poyezdda ketyapti")],
 [([["1f327",50,24,44],["1f994",36,76,42],["2602",76,66,34]],"Идёт дождь, и у ёжика есть зонт","It rains and the hedgehog has an umbrella","Yomgʻir yogʻyapti va tipratikanda soyabon bor"),
  ([["1f327",50,24,44],["1f994",50,76,42]],"Идёт дождь, а зонта нет","It rains and there is no umbrella","Yomgʻir yogʻyapti, ammo soyabon yoʻq"),
  ([["1f31e",50,24,44],["1f994",36,76,42],["2602",76,66,34]],"Светит солнце, а у ёжика зонт","The sun shines and the hedgehog has an umbrella","Quyosh chiqqan va tipratikanda soyabon bor")],
 [(row("26bd","26bd","26bd","2b50"),"Три мяча и звезда","Three balls and a star","Uchta toʻp va bitta yulduz"),
  (row("26bd","2b50","2b50","2b50"),"Мяч и три звезды","A ball and three stars","Bitta toʻp va uchta yulduz"),
  (row("26bd","26bd","2b50","2b50"),"Два мяча и две звезды","Two balls and two stars","Ikkita toʻp va ikkita yulduz")],
 [(on("1f98a","1f6b2"),"Лиса едет на велосипеде","The fox rides a bicycle","Tulki velosipedda ketyapti"),
  (on("1f430","1f6b2"),"Заяц едет на велосипеде","The rabbit rides a bicycle","Quyon velosipedda ketyapti"),
  (on("1f98a","1f697"),"Лиса едет на машине","The fox rides in a car","Tulki mashinada ketyapti")],
 [(to("1f41d","1f337"),"Пчела летит к цветку","The bee flies to the flower","Ari gulga uchyapti"),
  (to("1f98b","1f337"),"Бабочка летит к цветку","The butterfly flies to the flower","Kapalak gulga uchyapti"),
  (to("1f41d","1f333"),"Пчела летит к дереву","The bee flies to the tree","Ari daraxtga uchyapti")],
 [(on("2708","1f6a2"),"Над кораблём летит самолёт","A plane flies over the ship","Kema ustida samolyot uchyapti"),
  (under("1f433","1f6a2"),"Под кораблём плывёт кит","A whale swims under the ship","Kema ostida kit suzyapti"),
  (under("1f433","2708"),"Самолёт летит над китом","A plane flies over the whale","Kit ustida samolyot uchyapti")],
 [(row("1f431","1f95b"),"Кошка пьёт молоко","The cat drinks milk","Mushuk sut ichyapti"),
  (row("1f431","1f9c0"),"Кошка ест сыр","The cat eats cheese","Mushuk pishloq yeyapti"),
  (row("1f436","1f95b"),"Собака пьёт молоко","The dog drinks milk","It sut ichyapti")],
 [(row("1f319","2b50"),"Ночью видно луну и звезду","At night we see the moon and a star","Kechasi oy va yulduz koʻrinadi"),
  (row("1f31e","2601"),"Днём видно солнце и тучу","By day we see the sun and a cloud","Kunduzi quyosh va bulut koʻrinadi"),
  (row("1f319","2601"),"Ночью видно луну и тучу","At night we see the moon and a cloud","Kechasi oy va bulut koʻrinadi")],
]
# read silently and do it on the keyboard
DO_IT = {
 "ru": {"digit":"Нажми цифру {N}","letter":"Нажми букву {L}","word":"Напиши слово {W}","sum":"Сложи {A} и {B}","space":"Нажми пробел {N} раза"},
 "en": {"digit":"Press the number {N}","letter":"Press the letter {L}","word":"Type the word {W}","sum":"Add {A} and {B}","space":"Press space {N} times"},
 "uz": {"digit":"{N} raqamini bos","letter":"{L} harfini bos","word":"{W} soʻzini yoz","sum":"{A} va {B} ni qoʻsh","space":"Probelni {N} marta bos"},
}
TYPE_PHRASES = {
 "ru": ["красный мяч","новый дом","синяя машина","добрый кот","тёплый хлеб","быстрый поезд","белый снег","мой папа","моя мама","большой мотор","зелёный лес","полный бак"],
 "en": ["red ball","new house","blue car","kind cat","warm bread","fast train","white snow","my dad","my mum","big engine","green tree","full tank"],
 "uz": ["qizil koptok","yangi uy","tez mashina","oq qor","issiq non","mening otam","mening onam","katta motor","yashil daraxt","kichik mushuk"],
}

# ---------------------------------------------------------------- arithmetic with a story (picture, answer, ru, en, uz)
STORIES = [
 ("1f697",5,"В машине ехали трое. Сели ещё двое. Сколько теперь едет?","Three people were in the car. Two more got in. How many are in the car now?","Mashinada uch kishi bor edi. Yana ikki kishi oʻtirdi. Endi necha kishi?"),
 ("1f697",3,"У машины четыре колеса. Одно сняли для ремонта. Сколько осталось?","A car has four wheels. One was taken off for repair. How many are left?","Mashinada toʻrtta gʻildirak bor. Bittasini yechib olishdi. Nechta qoldi?"),
 ("1f697",4,"На стоянке было шесть машин. Две уехали. Сколько осталось?","There were six cars in the car park. Two drove away. How many are left?","Turargohda oltita mashina bor edi. Ikkitasi ketdi. Nechta qoldi?"),
 ("1f6b2",4,"У велосипеда два колеса. Сколько колёс у двух велосипедов?","A bicycle has two wheels. How many wheels do two bicycles have?","Velosipedda ikkita gʻildirak bor. Ikkita velosipedda nechta gʻildirak bor?"),
 ("1f68c",10,"В автобусе пять пассажиров. На остановке вошли ещё пять. Сколько стало?","There are five passengers on the bus. Five more get on. How many are there now?","Avtobusda beshta yoʻlovchi bor. Bekatda yana beshtasi chiqdi. Endi nechta?"),
 ("1f34e",4,"Было семь яблок. Три съели. Сколько осталось?","There were seven apples. Three were eaten. How many are left?","Yettita olma bor edi. Uchtasini yeyishdi. Nechta qoldi?"),
 ("1f682",7,"У паровоза три вагона. Прицепили ещё четыре. Сколько вагонов стало?","The engine pulls three wagons. Four more were added. How many wagons are there now?","Parovozda uchta vagon bor. Yana toʻrttasini ulashdi. Endi nechta vagon?"),
 ("1f370",6,"Тебе четыре года. Сколько тебе будет через два года?","You are four years old. How old will you be in two years?","Sen toʻrt yoshdasan. Ikki yildan keyin necha yoshga toʻlasan?"),
 ("1f9f1",6,"В коробке десять кубиков. Из четырёх построили башню. Сколько осталось в коробке?","There are ten blocks in a box. Four were used for a tower. How many are left in the box?","Qutida oʻnta kubik bor. Toʻrttasidan minora qurishdi. Qutida nechta qoldi?"),
 ("1f697",8,"У одной машины четыре колеса. Сколько колёс у двух машин?","One car has four wheels. How many wheels do two cars have?","Bitta mashinada toʻrtta gʻildirak bor. Ikkita mashinada nechta gʻildirak bor?"),
]

# ---------------------------------------------------------------- how a car works
# id: (name said, short label to read, what it does, question)
CAR = {
 "ru": {
  "battery":("Аккумулятор","АККУМУЛЯТОР","Он даёт электричество, чтобы завести мотор и зажечь фары.","Что даёт электричество?"),
  "engine":("Мотор","МОТОР","В нём сгорает бензин и толкает поршни. Поршни крутят вал.","Где сгорает бензин?"),
  "radiator":("Радиатор","РАДИАТОР","Он охлаждает мотор, чтобы тот не перегрелся.","Что охлаждает мотор?"),
  "gearbox":("Коробка передач","КОРОБКА","Она меняет силу и скорость.","Что меняет силу и скорость?"),
  "shaft":("Карданный вал","ВАЛ","Он передаёт вращение от мотора к задним колёсам.","Что передаёт вращение задним колёсам?"),
  "tank":("Бак","БАК","Здесь хранится бензин.","Где хранится бензин?"),
  "exhaust":("Выхлопная труба","ТРУБА","Через неё выходят газы из мотора.","Откуда выходят газы?"),
  "wheel":("Колесо","КОЛЕСО","Оно катится и держится за дорогу.","Что держится за дорогу, чтобы машину не занесло?"),
  "brake":("Тормоз","ТОРМОЗ","Он зажимает диск, и машина останавливается.","Что останавливает машину?"),
  "steer":("Руль","РУЛЬ","Он поворачивает передние колёса.","От чего зависит, куда повернут передние колёса?"),
  "light":("Фара","ФАРА","Она освещает дорогу в темноте.","Без чего нельзя ехать ночью?"),
  "spring":("Пружина","ПРУЖИНА","Она смягчает толчки на ямах.","Что смягчает толчки?"),
 },
 "en": {
  "battery":("Battery","BATTERY","It gives electricity to start the engine and light the lamps.","What gives electricity?"),
  "engine":("Engine","ENGINE","Fuel burns inside and pushes the pistons. The pistons turn a shaft.","Where does the fuel burn?"),
  "radiator":("Radiator","RADIATOR","It cools the engine so that it does not get too hot.","What cools the engine?"),
  "gearbox":("Gearbox","GEARBOX","It changes power and speed.","What changes power and speed?"),
  "shaft":("Drive shaft","SHAFT","It carries the turning from the engine to the back wheels.","What turns the back wheels?"),
  "tank":("Fuel tank","TANK","The fuel is kept here.","Where is the fuel kept?"),
  "exhaust":("Exhaust pipe","PIPE","Gases leave the engine through it.","Where do the gases come out?"),
  "wheel":("Wheel","WHEEL","It rolls and holds on to the road.","What holds on to the road so that the car does not slide?"),
  "brake":("Brake","BRAKE","It squeezes the disc and the car stops.","What stops the car?"),
  "steer":("Steering wheel","STEERING","It turns the front wheels.","What decides where the front wheels turn?"),
  "light":("Headlight","LIGHT","It lights the road in the dark.","What do we need to drive at night?"),
  "spring":("Spring","SPRING","It softens the bumps.","What softens the bumps?"),
 },
 "uz": {
  "battery":("Akkumulyator","AKKUMULYATOR","U motorni ishga tushirish va faralarni yoqish uchun elektr beradi.","Elektrni nima beradi?"),
  "engine":("Motor","MOTOR","Uning ichida benzin yonadi va porshenlarni itaradi. Porshenlar valni aylantiradi.","Benzin qayerda yonadi?"),
  "radiator":("Radiator","RADIATOR","U motorni sovitadi.","Motorni nima sovitadi?"),
  "gearbox":("Uzatmalar qutisi","QUTI","U kuch va tezlikni oʻzgartiradi.","Kuch va tezlikni nima oʻzgartiradi?"),
  "shaft":("Kardan vali","VAL","U aylanishni motordan orqa gʻildiraklarga uzatadi.","Orqa gʻildiraklarga aylanishni nima uzatadi?"),
  "tank":("Bak","BAK","Bu yerda benzin turadi.","Benzin qayerda turadi?"),
  "exhaust":("Tutun quvuri","QUVUR","Motordan gazlar shu yerdan chiqadi.","Gazlar qayerdan chiqadi?"),
  "wheel":("Gʻildirak","GʻILDIRAK","U yoʻlda dumalaydi.","Mashina sirgʻanmasligi uchun yoʻlni nima ushlaydi?"),
  "brake":("Tormoz","TORMOZ","U diskni qisadi va mashina toʻxtaydi.","Mashinani nima toʻxtatadi?"),
  "steer":("Rul","RUL","U oldingi gʻildiraklarni buradi.","Oldingi gʻildiraklar qayoqqa burilishini nima hal qiladi?"),
  "light":("Fara","FARA","U qorongʻida yoʻlni yoritadi.","Kechasi nimasiz yurib boʻlmaydi?"),
  "spring":("Prujina","PRUJINA","U chuqurlardagi zarbani yumshatadi.","Zarbani nima yumshatadi?"),
 },
}
CAR_CHAIN = ["tank", "engine", "gearbox", "shaft", "wheel"]
CAR_FIX = [  # (part, ru, en, uz)
 ("battery","Фары не горят, и мотор молчит. Что проверим?","The lights are off and the engine is silent. What shall we check?","Faralar yonmayapti, motor ham jim. Nimani tekshiramiz?"),
 ("radiator","Мотор сильно нагрелся, идёт пар. Что проверим?","The engine is very hot and there is steam. What shall we check?","Motor juda qizib ketdi, bugʻ chiqyapti. Nimani tekshiramiz?"),
 ("spring","Мотор работает, но на кочках очень трясёт. Что проверим?","The engine works, but the bumps shake us a lot. What shall we check?","Motor ishlayapti, lekin chuqurlarda juda silkinyapti. Nimani tekshiramiz?"),
 ("tank","Мотор чихнул и заглох: бензин кончился. Куда его наливают?","The engine coughed and stopped: no fuel. Where do we pour it?","Motor oʻchib qoldi: benzin tugadi. Uni qayerga quyamiz?"),
 ("brake","Машина плохо останавливается. Что проверим?","The car does not stop well. What shall we check?","Mashina yaxshi toʻxtamayapti. Nimani tekshiramiz?"),
 ("exhaust","Машина громко рычит, и пахнет дымом. Что проверим?","The car roars and smells of smoke. What shall we check?","Mashina qattiq guvullayapti va tutun hidi keldi. Nimani tekshiramiz?"),
 ("wheel","Машину тянет в сторону, что-то спустило. Что проверим?","The car pulls to one side, something is flat. What shall we check?","Mashina bir tomonga tortyapti, nimadir yel chiqargan. Nimani tekshiramiz?"),
]

# ---------------------------------------------------------------- what the voice says
SAY = {
 "ru": {"firstLetter":"{W}! С какой буквы начинается?","next":"Что будет дальше?","missing":"Что здесь пропущено?","pairs":"Прочитай слово и найди к нему картинку.",
  "robotGo":"Помоги роботу добраться до звезды! Нажимай стрелки.","robotPlan":"Составь программу стрелками, а потом нажми зелёную кнопку!","robotBump":"Тут не пройти.","robotStars":"Собери все звёздочки!","robotFix":"Почти! Поправь программу.",
  "bpCopy":"Построй так же, как на картинке!","bpMirror":"Дострой вторую половинку!","bpAlmost":"Почти! Посмотри внимательно.",
  "walkStart":"Пойдём! Нажми на первый камешек.","walkNext":"Идём дальше.","found":"Находка для твоей долины!","valley":"Это твоя долина. Поставь находки, куда захочешь.","tooMany":"Это многовато. Попробуй меньше.","tooFew":"Этого мало. Попробуй больше.","tipNext":"Назови узор вслух по порядку. Что повторяется?","tipTable":"Посмотри на строчку, а потом на столбик. Чего в них ещё не было?","evening":"Солнышко садится. Пора отдохнуть. До завтра!","slow":"Потихоньку. Одним пальчиком.",
  "trace":"Обведи букву. Начни с жёлтой точки.","again":"А как ещё можно?",
  "readFind":"Найди, где это написано.","readPic":"Прочитай слово и найди картинку.","readWord":"Найди, где это написано правильно.","readSent":"Прочитай и выбери картинку.","readDo":"Прочитай и сделай.",
  "typeCopy":"Набери это слово.","typeEar":"Напиши сама, что нарисовано.","typePhrase":"Набери строчку. Между словами нажимай пробел.","typeName":"Набери своё имя.",
  "line":"Проведи машину по числам. Где она остановится?","ten":"Сколько не хватает до десяти?","scale":"Сделай так, чтобы весы были ровно.","build":"Собери это число. Столбик это десять, кубик это один.","which":"Какое это число?","seq":"Какое число дальше?","cmp":"Какое число больше?","solve":"Сколько получится?","plus":"плюс","minus":"минус","equals":"равно",
  "pay":"Заплати ровно столько, сколько стоит.","coins":"Сколько здесь денег?","enough":"Хватит ли денег на это?","change":"Сколько сдачи тебе дадут?","both":"Сколько стоят обе вещи вместе?","clockRead":"Который час?","clockSet":"Поставь стрелки на это время.","clockHelp":"Короткая стрелка показывает часы, а длинная минуты.",
  "partHere":"Прочитай, что написано, и найди это на картинке.","carChain":"Как едет машина? Покажи по порядку, откуда берётся сила и как она доходит до колёс. Начни с бензина.","carGo":"Бензин сгорает в моторе. Мотор через коробку крутит вал, а вал крутит колёса. Поехали!"},
 "en": {"firstLetter":"{W}! What letter does it start with?","next":"What comes next?","missing":"What is missing?","pairs":"Read the word and find its picture.",
  "robotGo":"Help the robot get to the star! Press the arrows.","robotPlan":"Make a program with the arrows, then press the green button!","robotBump":"The way is closed here.","robotStars":"Collect all the stars!","robotFix":"Almost! Fix the program.",
  "bpCopy":"Build it just like the picture!","bpMirror":"Finish the other half!","bpAlmost":"Almost! Look carefully.",
  "walkStart":"Let's go! Tap the first stone.","walkNext":"Let's go on.","found":"A find for your valley!","valley":"This is your valley. Put your finds wherever you like.","tooMany":"That is too many. Try a smaller number.","tooFew":"That is not enough. Try a bigger number.","tipNext":"Say the pattern out loud. What repeats?","tipTable":"Look along the row, then down the column. What is not there yet?","evening":"The sun is setting. Time to rest. See you tomorrow!","slow":"Slowly. With one finger.",
  "trace":"Trace the letter. Start at the yellow dot.","again":"What else could he do?",
  "readFind":"Find where it is written.","readPic":"Read the word and find the picture.","readWord":"Find the right spelling.","readSent":"Read and choose the picture.","readDo":"Read and do it.",
  "typeCopy":"Type this word.","typeEar":"Write what is in the picture.","typePhrase":"Type the line. Press space between the words.","typeName":"Type your name.",
  "line":"Drive the car along the numbers. Where will it stop?","ten":"How many more to make ten?","scale":"Make the scales level.","build":"Build this number. A stick is ten, a cube is one.","which":"What number is this?","seq":"What number comes next?","cmp":"Which number is bigger?","solve":"What do we get?","plus":"plus","minus":"minus","equals":"equals",
  "pay":"Pay exactly what it costs.","coins":"How much money is here?","enough":"Is there enough money for this?","change":"How much change will you get?","both":"How much are both things together?","clockRead":"What time is it?","clockSet":"Set the hands to this time.","clockHelp":"The short hand shows the hours, and the long one the minutes.",
  "partHere":"Read the label and find it in the picture.","carChain":"How does a car move? Show in order where the power comes from and how it gets to the wheels. Start with the fuel.","carGo":"Fuel burns in the engine. The engine turns the shaft through the gearbox, and the shaft turns the wheels. Off we go!"},
 "uz": {"firstLetter":"{W}! Qaysi harf bilan boshlanadi?","next":"Keyingisi qaysi?","missing":"Bu yerda nima yetishmayapti?","pairs":"Soʻzni oʻqi va rasmini top.",
  "robotGo":"Robotga yulduzgacha yetishga yordam ber! Strelkalarni bos.","robotPlan":"Strelkalar bilan dastur tuz, keyin yashil tugmani bos!","robotBump":"Bu yerdan oʻtib boʻlmaydi.","robotStars":"Hamma yulduzlarni yigʻ!","robotFix":"Oz qoldi! Dasturni tuzat.",
  "bpCopy":"Rasmdagidek qurib chiq!","bpMirror":"Ikkinchi yarmini qurib chiq!","bpAlmost":"Oz qoldi! Diqqat bilan qara.",
  "walkStart":"Ketdik! Birinchi toshni bos.","walkNext":"Yana yuramiz.","found":"Voding uchun topildiq!","valley":"Bu sening voding. Topilgan narsalarni xohlagan joyingga qoʻy.","tooMany":"Bu koʻp. Kichikroq son ayt.","tooFew":"Bu kam. Kattaroq son ayt.","tipNext":"Naqshni ovoz chiqarib ayt. Nima takrorlanyapti?","tipTable":"Avval qatorga, keyin ustunga qara. Ularda hali nima yoʻq?","evening":"Quyosh botyapti. Dam olish vaqti. Ertagacha!","slow":"Sekin. Bitta barmoq bilan.",
  "trace":"Harfni chiz. Sariq nuqtadan boshla.","again":"Yana nima qilsa boʻladi?",
  "readFind":"Qayerda yozilganini top.","readPic":"Soʻzni oʻqi va rasmini top.","readWord":"Toʻgʻri yozilganini top.","readSent":"Oʻqi va rasmni tanla.","readDo":"Oʻqi va bajar.",
  "typeCopy":"Bu soʻzni yoz.","typeEar":"Rasmda nima bor? Oʻzing yoz.","typePhrase":"Qatorni yoz. Soʻzlar orasida probelni bos.","typeName":"Ismingni yoz.",
  "line":"Mashinani sonlar boʻylab hayda. U qayerda toʻxtaydi?","ten":"Oʻngacha nechta yetmaydi?","scale":"Tarozini tenglashtir.","build":"Bu sonni yigʻ. Ustun bu oʻn, kubik bu bir.","which":"Bu qaysi son?","seq":"Keyingi son qaysi?","cmp":"Qaysi son katta?","solve":"Nechta boʻladi?","plus":"plyus","minus":"minus","equals":"teng",
  "pay":"Qancha tursa, shuncha toʻla.","coins":"Bu yerda qancha pul bor?","enough":"Bunga pul yetadimi?","change":"Senga qancha qaytim berishadi?","both":"Ikkalasi birga qancha turadi?","clockRead":"Soat necha boʻldi?","clockSet":"Millarni shu vaqtga qoʻy.","clockHelp":"Kalta mil soatni, uzun mil daqiqani koʻrsatadi.",
  "partHere":"Yozuvni oʻqi va uni rasmdan top.","carChain":"Mashina qanday yuradi? Kuch qayerdan kelib, gʻildirakka qanday yetishini tartib bilan koʻrsat. Benzindan boshla.","carGo":"Benzin motorda yonadi. Motor quti orqali valni, val esa gʻildiraklarni aylantiradi. Ketdik!"},
}
TITLES = {
 "ru": {"read":"Читаем","type":"Печатаем","math":"Считаем","car":"Как устроена машина","space":"Космос","house":"Строим дом","money":"Деньги","clock":"Часы","body":"Как устроено тело","comic":"Истории","find":"Буквы на клавиатуре","trace":"Пишем буквы","robot":"Робот","blueprint":"Строим по схеме","logic":"Подумай","memory":"Слово и картинка","garden":"Моя долина","album":"Книга открытий","all":"Все занятия"},
 "en": {"read":"Reading","type":"Typing","math":"Counting","car":"How a car works","space":"Space","house":"Building a house","money":"Money","clock":"The clock","body":"How the body works","comic":"Stories","find":"Letters on the keyboard","trace":"Writing letters","robot":"Robot","blueprint":"Build by the plan","logic":"Think","memory":"Word and picture","garden":"My valley","album":"The book of discoveries","all":"All activities"},
 "uz": {"read":"Oʻqiymiz","type":"Yozamiz","math":"Sanaymiz","car":"Mashina qanday tuzilgan","space":"Koinot","house":"Uy quramiz","money":"Pul","clock":"Soat","body":"Tana qanday tuzilgan","comic":"Hikoyalar","find":"Klaviaturadagi harflar","trace":"Harflarni yozamiz","robot":"Robot","blueprint":"Chizma boʻyicha qur","logic":"Oʻylab koʻr","memory":"Soʻz va rasm","garden":"Mening vodim","album":"Kashfiyotlar kitobi","all":"Hamma mashgʻulotlar"},
}

# ---------------------------------------------------------------- clock: full hours, half hours, "in N hours"
_ORD = "первого второго третьего четвёртого пятого шестого седьмого восьмого девятого десятого одиннадцатого двенадцатого".split()
_RU = "один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать".split()
CLOCK = {
 "ru": {"hour": ["Час."] + [f"{w.capitalize()} {'часа' if i < 4 else 'часов'}." for i, w in enumerate(_RU) if i], "half": [f"Половина {_ORD[(i + 1) % 12]}." for i in range(12)],
        "later": ["Который час будет через час?", "Который час будет через два часа?", "Который час будет через три часа?"], "yes": ["Хватит", "Не хватит"]},
 "en": {"hour": [f"{w.capitalize()} o'clock." for w in NUMBERS["en"][1:13]], "half": [f"Half past {w}." for w in NUMBERS["en"][1:13]],
        "later": ["What time will it be in one hour?", "What time will it be in two hours?", "What time will it be in three hours?"], "yes": ["Enough", "Not enough"]},
 "uz": {"hour": [f"Soat {w}." for w in NUMBERS["uz"][1:13]], "half": [f"{w.capitalize()} yarim." for w in NUMBERS["uz"][1:13]],
        "later": ["Bir soatdan keyin soat necha boʻladi?", "Ikki soatdan keyin soat necha boʻladi?", "Uch soatdan keyin soat necha boʻladi?"], "yes": ["Yetadi", "Yetmaydi"]},
}
# things in the shop: picture, price for beginners
SHOP = [["1f34e",2],["1f34c",3],["1f950",4],["1f9c3",4],["1f366",5],["26bd",7],["1f388",3],["1f4d6",9],["1f697",10],["1f9f8",12],["1fa81",8],["1f370",6],["1f35e",3],["1f9c0",6],["1f353",5],["2602",11]]

# ---------------------------------------------------------------- letters, multiplication, equations, experiments, new logic
_MORE = {
 "ru": {
  "tale": "Картинки перепутались. Нажимай их по порядку: что было сначала, а что потом?", "taleNo": "А что случилось раньше?", "taleTell": "Теперь расскажи эту историю вслух. Закончишь, нажми на стрелку, и я расскажу свою.", "abcSyl": "Сколько слогов в этом слове? Похлопай и посчитай.", "startName": "Привет! Набери своё имя, и мы начнём.",
  "startWord": "Привет! Набери это слово, и мы начнём.",
  "keysNew": "Две новые клавиши. Одну нажимает левая рука, другую правая.",
  "keysRow": "Набери строчку по порядку, не спеши.",
  "keysEar": "Слушай букву и найди её.",
  "keysPic": "Что здесь нарисовано? Нажми первую букву.",
  "keysWord": "Набери это слово.",
  "abcKey": "Найди эту букву на клавиатуре.",
  "abcStart": "Что начинается с этой буквы?",
  "abcAll": "Найди в слове все такие буквы.",
  "abcSmall": "Найди такую же маленькую букву.",
  "times": "умножить на",
  "mulArray": "Здесь ряды одинаковые. Сколько всего?",
  "mulRect": "Закрась столько рядов и столько клеток в каждом.",
  "mulSkip": "Считаем через равные шаги. Что дальше?",
  "eqnBag": "Сколько кубиков в мешочке? Снимай поровну с обеих сторон, и узнаешь.",
  "eqnTwins": "Мешочки одинаковые. Сколько кубиков в каждом?",
  "eqnShapes": "Каждая фигура прячет число. Узнай сначала первую, потом вторую.",
  "eqnX": "Какое число прячется за иксом?",
  "physLever": "Поставь груз так, чтобы качели встали ровно.",
  "physLeverB": "Лёгкий груз далеко от середины давит так же сильно, как тяжёлый рядом с ней.",
  "physGears": "Первая шестерёнка крутится по стрелке. Куда повернётся последняя?",
  "physGearsB": "Соседние шестерёнки всегда крутятся в разные стороны.",
  "physCircuit": "Лампа не горит: цепь разорвана. Чем её соединить?",
  "physCircuitB": "Металл пропускает электричество, и лампа зажглась.",
  "physCircuitNo": "Электричество через это не проходит. Из чего сделан провод?",
  "physFloat": "Утонет или поплывёт? Сначала подумай, потом проверим.",
  "physFloatB": "Эта вещь легче, чем столько же воды. Поэтому плывёт.",
  "physSinkB": "Эта вещь тяжелее, чем столько же воды. Поэтому тонет.",
  "physShipB": "Корабль тяжёлый, но внутри у него много воздуха. Поэтому он плывёт.",
  "physMirror": "Поверни зеркала так, чтобы луч попал в фонарь.",
  "physMirrorB": "Свет летит прямо, а от зеркала отскакивает, как мячик от стены.",
  "sudoku": "В каждой строчке, в каждом столбике и в каждом квадрате все фигуры разные. Заполни пустые места.",
  "sudokuNo": "Такая фигура здесь уже есть. Посмотри, где.",
  "weighMax": "Что здесь самое тяжёлое?",
  "weighMin": "Что здесь самое лёгкое?",
  "odd": "Что здесь лишнее?",
  "weighTip": "Посмотри, что есть на обоих весах.",
  "oddTip": "Чем похожи три из них?",
  "newWorld": "Ты открыла новый мир!",
  "chooseWorld": "С кем пойдём сегодня?"
 },
 "en": {
  "tale": "The pictures are mixed up. Tap them in order: what came first and what came next?", "taleNo": "What happened before that?", "taleTell": "Now tell the story aloud. When you finish, press the arrow and I will tell mine.", "abcSyl": "How many syllables are in this word? Clap and count.", "startName": "Hello! Type your name and we will begin.",
  "startWord": "Hello! Type this word and we will begin.",
  "keysNew": "Two new keys. The left hand presses one, the right hand the other.",
  "keysRow": "Type the line in order, take your time.",
  "keysEar": "Listen to the letter and find it.",
  "keysPic": "What is in the picture? Press its first letter.",
  "keysWord": "Type this word.",
  "abcKey": "Find this letter on the keyboard.",
  "abcStart": "What begins with this letter?",
  "abcAll": "Find all these letters in the word.",
  "abcSmall": "Find the same small letter.",
  "times": "times",
  "mulArray": "All the rows are the same. How many altogether?",
  "mulRect": "Paint this many rows with this many squares in each.",
  "mulSkip": "We count in equal steps. What comes next?",
  "eqnBag": "How many cubes are in the bag? Take the same from both sides to find out.",
  "eqnTwins": "The bags are the same. How many cubes are in each?",
  "eqnShapes": "Every shape hides a number. Find the first one, then the second.",
  "eqnX": "What number is hiding behind the x?",
  "physLever": "Put the weight so that the seesaw is level.",
  "physLeverB": "A light weight far from the middle pushes as hard as a heavy one close to it.",
  "physGears": "The first gear turns along the arrow. Which way will the last one turn?",
  "physGearsB": "Gears next to each other always turn in opposite directions.",
  "physCircuit": "The lamp is off: the circuit is broken. What can join it?",
  "physCircuitB": "Metal lets electricity through, and the lamp came on.",
  "physCircuitNo": "Electricity does not go through this. What is a wire made of?",
  "physFloat": "Will it sink or float? Think first, then we will check.",
  "physFloatB": "This thing is lighter than the same amount of water. So it floats.",
  "physSinkB": "This thing is heavier than the same amount of water. So it sinks.",
  "physShipB": "A ship is heavy, but there is a lot of air inside. So it floats.",
  "physMirror": "Turn the mirrors so that the beam reaches the lantern.",
  "physMirrorB": "Light flies straight and bounces off a mirror like a ball off a wall.",
  "sudoku": "In every row, every column and every square all the shapes are different. Fill in the empty places.",
  "sudokuNo": "This shape is here already. Look where.",
  "weighMax": "Which one is the heaviest?",
  "weighMin": "Which one is the lightest?",
  "odd": "Which one does not belong?",
  "weighTip": "Look for the thing that is on both scales.",
  "oddTip": "How are three of them alike?",
  "newWorld": "You have opened a new world!",
  "chooseWorld": "Who shall we go with today?"
 },
 "uz": {
  "tale": "Rasmlar aralashib ketdi. Ularni tartib bilan bos: avval nima boʻldi, keyin nima?", "taleNo": "Undan oldin nima boʻldi?", "taleTell": "Endi bu hikoyani ovoz chiqarib aytib ber. Tugatsang, strelkani bos, men ham aytib beraman.", "abcSyl": "Bu soʻzda nechta boʻgʻin bor? Qarsak chalib sana.", "startName": "Salom! Ismingni yoz, keyin boshlaymiz.",
  "startWord": "Salom! Bu soʻzni yoz, keyin boshlaymiz.",
  "keysNew": "Ikkita yangi tugma. Birini chap qoʻl, ikkinchisini oʻng qoʻl bosadi.",
  "keysRow": "Qatorni tartib bilan yoz, shoshilma.",
  "keysEar": "Harfni eshit va uni top.",
  "keysPic": "Rasmda nima bor? Birinchi harfini bos.",
  "keysWord": "Bu soʻzni yoz.",
  "abcKey": "Bu harfni klaviaturadan top.",
  "abcStart": "Bu harf bilan nima boshlanadi?",
  "abcAll": "Soʻzdagi hamma shunday harflarni top.",
  "abcSmall": "Xuddi shunday kichik harfni top.",
  "times": "karra",
  "mulArray": "Qatorlar bir xil. Hammasi nechta?",
  "mulRect": "Shuncha qator va har birida shuncha katakni boʻya.",
  "mulSkip": "Teng qadamlar bilan sanaymiz. Keyingisi nechchi?",
  "eqnBag": "Xaltachada nechta kubik bor? Ikki tomondan teng olib tashla, shunda bilasan.",
  "eqnTwins": "Xaltachalar bir xil. Har birida nechta kubik bor?",
  "eqnShapes": "Har bir shakl bitta sonni yashirgan. Avval birinchisini, keyin ikkinchisini top.",
  "eqnX": "Iks ortida qaysi son yashiringan?",
  "physLever": "Yukni shunday qoʻyki, taxta tekis tursin.",
  "physLeverB": "Oʻrtadan uzoqdagi yengil yuk yaqindagi ogʻir yukdek kuchli bosadi.",
  "physGears": "Birinchi gʻildirak strelka boʻylab aylanadi. Oxirgisi qaysi tomonga aylanadi?",
  "physGearsB": "Yonma-yon tishli gʻildiraklar doim qarama-qarshi aylanadi.",
  "physCircuit": "Chiroq yonmayapti: zanjir uzilgan. Uni nima bilan ulaymiz?",
  "physCircuitB": "Metall elektrni oʻtkazadi va chiroq yondi.",
  "physCircuitNo": "Elektr bundan oʻtmaydi. Sim nimadan qilingan?",
  "physFloat": "Choʻkadimi yoki suzadimi? Avval oʻyla, keyin tekshiramiz.",
  "physFloatB": "Bu narsa shuncha suvdan yengil. Shuning uchun suzadi.",
  "physSinkB": "Bu narsa shuncha suvdan ogʻir. Shuning uchun choʻkadi.",
  "physShipB": "Kema ogʻir, lekin ichida havo koʻp. Shuning uchun u suzadi.",
  "physMirror": "Oynalarni shunday burki, nur fonarga tushsin.",
  "physMirrorB": "Nur toʻgʻri uchadi, oynadan esa devordan qaytgan toʻpdek qaytadi.",
  "sudoku": "Har bir qator, ustun va kvadratda hamma shakllar har xil. Boʻsh joylarni toʻldir.",
  "sudokuNo": "Bunday shakl bu yerda bor. Qayerdaligini top.",
  "weighMax": "Qaysi biri eng ogʻir?",
  "weighMin": "Qaysi biri eng yengil?",
  "odd": "Bu yerda qaysi biri ortiqcha?",
  "weighTip": "Ikkala tarozida ham bor narsaga qara.",
  "oddTip": "Uchtasi nimasi bilan oʻxshash?",
  "newWorld": "Sen yangi dunyoni ochding!",
  "chooseWorld": "Bugun kim bilan boramiz?"
 }
}
_TITLES = {"ru": {"tale": "Расскажи историю", "keys": "Клавиатура", "abc": "Букварь", "mul": "Таблица умножения", "eqn": "Уравнения", "phys": "Опыты", "sudoku": "Судоку"}, "en": {"tale": "Tell the story", "keys": "Keyboard", "abc": "The alphabet book", "mul": "Times table", "eqn": "Equations", "phys": "Experiments", "sudoku": "Sudoku"}, "uz": {"tale": "Hikoya aytib ber", "keys": "Klaviatura", "abc": "Alifbe", "mul": "Koʻpaytirish jadvali", "eqn": "Tenglamalar", "phys": "Tajribalar", "sudoku": "Sudoku"}}
for _l in _MORE:
    SAY[_l].update(_MORE[_l]); TITLES[_l].update(_TITLES[_l]); TITLES[_l].pop("find", None)
_START = {
 "ru": {
  "countUp": "Беги вверх! Считай по порядку.",
  "countDown": "Теперь вниз! Считай назад.",
  "countBoth": "Туда и обратно!",
  "helper": "Давай вместе. Смотри сюда.",
  "penWrite": "Веди пером, как показывает точка.",
  "numRead": "Прочитай и найди цифру.",
  "numWrite": "Как это написать словом?",
  "numType": "Напечатай это число словом.",
  "countFind": "Где столько? Найди.",
  "countHow": "Сколько здесь?",
  "pairsNum": "Найди пару: цифра и столько же предметов.",
  "digitHear": "Послушай и найди цифру.",
  "digitMeet": "Обведи цифру.",
  "order": "Что было сначала? Поставь картинки по порядку.",
  "taleWatch": "Посмотри историю. Потом разложишь её сама.",
  "lesson": "Сначала посмотрим, как это работает."
 },
 "en": {
  "countUp": "Run up! Count in order.",
  "countDown": "Now down! Count back.",
  "countBoth": "There and back!",
  "helper": "Let us do it together. Look here.",
  "penWrite": "Write with the pen, the way the dot goes.",
  "numRead": "Read it and find the number.",
  "numWrite": "How is it written in words?",
  "numType": "Type this number as a word.",
  "countFind": "Where are there so many?",
  "countHow": "How many are here?",
  "pairsNum": "Find a pair: a number and as many things.",
  "digitHear": "Listen and find the number.",
  "digitMeet": "Trace the number.",
  "order": "What came first? Put the pictures in order.",
  "taleWatch": "Watch the story. Then you will put it together.",
  "lesson": "First let us see how it works."
 },
 "uz": {
  "countUp": "Yuqoriga chop! Tartib bilan sana.",
  "countDown": "Endi pastga! Orqaga sana.",
  "countBoth": "Borib-kelish!",
  "helper": "Kel, birga qilamiz. Bu yerga qara.",
  "penWrite": "Nuqta koʻrsatgandek qalam bilan yoz.",
  "numRead": "Oʻqi va raqamni top.",
  "numWrite": "Bu soʻz bilan qanday yoziladi?",
  "numType": "Bu sonni soʻz bilan ter.",
  "countFind": "Shuncha qayerda? Top.",
  "countHow": "Bu yerda nechta?",
  "pairsNum": "Juftini top: raqam va shuncha narsa.",
  "digitHear": "Eshit va raqamni top.",
  "digitMeet": "Raqamni chiz.",
  "order": "Avval nima boʻldi? Rasmlarni tartib bilan qoʻy.",
  "taleWatch": "Hikoyani koʻr. Keyin oʻzing terasan.",
  "lesson": "Avval bu qanday ishlashini koʻramiz."
 }
}
_START_T = {"ru": {"count": "Сколько?", "digit": "Цифры", "order": "Что сначала?"}, "en": {"count": "How many?", "digit": "Numbers", "order": "What comes first?"}, "uz": {"count": "Nechta?", "digit": "Raqamlar", "order": "Avval nima?"}}
for _l in _START: SAY[_l].update(_START[_l]); TITLES[_l].update(_START_T[_l])
# words on buttons, not spoken
UI = {
 "ru": {"level": "Уровень", "skin": "Новый наряд!", "skill": "Умею", "know": "Узнаю", "hello": "ПРИВЕТ", "sink": "Утонет", "float": "Поплывёт"},
 "en": {"level": "Level", "skin": "New clothes!", "skill": "I can", "know": "I find out", "hello": "HELLO", "sink": "It sinks", "float": "It floats"},
 "uz": {"level": "Daraja", "skin": "Yangi kiyim!", "skill": "Qila olaman", "know": "Bilib olaman", "hello": "SALOM", "sink": "Choʻkadi", "float": "Suzadi"},
}
# our own heroes: name and first words. No character of any film or series is copied.
WORLDS = {
 "sky": {"ru":("Айя","Я Айя, хранительница летающей библиотеки. Каждая буква поднимает её выше."),"en":("Aya","I am Aya, the keeper of a flying library. Every letter lifts it higher."),"uz":("Aya","Men Aya, uchar kutubxona posboniman. Har bir harf uni balandroq koʻtaradi.")},
 "snow": {"ru":("Руна","Я Руна. Я вырезаю фонари изо льда. Решённая задача зажигает новый фонарь."),"en":("Runa","I am Runa. I carve lanterns out of ice. Every solved task lights a new one."),"uz":("Runa","Men Runa. Men muzdan fonar yasayman. Yechilgan har bir masala yangi fonarni yoqadi.")},
 "sound": {"ru":("Мио, Дана и Соль","Мы Мио, Дана и Соль. Когда мы играем, в ночном городе загораются огни."),"en":("Mio, Dana and Sol","We are Mio, Dana and Sol. When we play, the lights come on in the night city."),"uz":("Mio, Dana va Sol","Biz Mio, Dana va Sol. Biz chalganda tungi shaharda chiroqlar yonadi.")},
 "spark": {"ru":("Болт и Пин","Мы Болт и Пин. Мы живём внутри больших часов и чиним всё, что крутится."),"en":("Bolt and Pin","We are Bolt and Pin. We live inside a big clock and fix everything that turns."),"uz":("Bolt va Pin","Biz Bolt va Pin. Biz katta soat ichida yashaymiz va aylanadigan hamma narsani tuzatamiz.")},
 "cubs": {"ru":("Три следопыта","Мы три следопыта. У нас есть карта, верёвка и компас. Идём с нами?"),"en":("Three pathfinders","We are three pathfinders. We have a map, a rope and a compass. Will you come along?"),"uz":("Uch izquvar","Biz uch izquvarmiz. Bizda xarita, arqon va kompas bor. Biz bilan yurasanmi?")},
 "swift": {"ru":("Вега","Я Вега. Ночью я берегу крыши старого города и считаю звёзды."),"en":("Vega","I am Vega. At night I guard the roofs of the old town and count the stars."),"uz":("Vega","Men Vega. Kechasi eski shahar tomlarini qoʻriqlayman va yulduzlarni sanayman.")},
 "steppe": {"ru":("Алп, Тимур и Яра","Мы Алп, Тимур и Яра. Сильный тот, кто думает и помогает."),"en":("Alp, Timur and Yara","We are Alp, Timur and Yara. The strong one is the one who thinks and helps."),"uz":("Alp, Temur va Yara","Biz Alp, Temur va Yaramiz. Kim oʻylab, yordam bersa, oʻsha kuchli.")},
}
