"""The story, see STORY.md. Every skill is one episode: what stands in the way, how the skill helps, what has changed when it is learned.
start: shown before the first level; mid: one line after some of the levels; end: when the goal of the season is reached. (ru, en, uz)"""
EPISODES = {
 "count": {
  "start": [("Библиотека застряла в облаках. Моста впереди нет.", "The library is stuck in the clouds. There is no bridge ahead.", "Kutubxona bulutlarda qolib ketdi. Oldinda koʻprik yoʻq."),
            ("Но под облаками лежат камни, и они слышат счёт.", "But there are stones under the clouds, and they can hear counting.", "Lekin bulutlar ostida toshlar bor, ular sanashni eshitadi."),
            ("Сосчитай, и камень всплывёт. Поможешь Айе?", "Count, and a stone comes up. Will you help Aya?", "Sanasang, tosh koʻtariladi. Ayaga yordam berasanmi?")],
  "mid": [("Там было окно.", "There was a window.", "U yerda deraza bor edi."), ("В окне горел свет.", "A light was on in the window.", "Derazada chiroq yonib turardi."),
          ("Под окном росла трава.", "Grass grew under the window.", "Deraza tagida oʻt oʻsardi."), ("К двери вели ступеньки.", "Steps led up to the door.", "Eshikka zinalar olib borardi."),
          ("Дверь немного скрипела.", "The door creaked a little.", "Eshik sal gʻijirlardi."), ("Пахло хлебом.", "It smelled of bread.", "Non hidi kelardi."),
          ("На крыше сидели птицы.", "Birds sat on the roof.", "Tomda qushlar oʻtirardi."), ("Из трубы шёл дым.", "Smoke rose from the chimney.", "Moʻridan tutun chiqardi."),
          ("Рядом стояло большое дерево.", "A big tree stood nearby.", "Yonida katta daraxt turardi."), ("На ветке висели качели.", "A swing hung from a branch.", "Shoxda arqon belanchak osilgan edi."),
          ("Вечером там зажигали фонарь.", "In the evening they lit a lantern.", "Kechqurun u yerda fonar yoqishardi."), ("Кто-то пел тихую песню.", "Someone sang a quiet song.", "Kimdir sekin qoʻshiq aytardi."),
          ("Меня звали ужинать.", "I was called to supper.", "Meni kechki ovqatga chaqirishardi."), ("Кто-то стоял у двери и ждал.", "Someone stood at the door and waited.", "Kimdir eshik oldida kutib turardi."),
          ("Это мой дом. Я найду его!", "It is my home. I will find it!", "Bu mening uyim. Men uni topaman!")],
  "end": [("Десять камней всплыли, и мост готов!", "Ten stones are up, and the bridge is ready!", "Oʻnta tosh koʻtarildi, koʻprik tayyor!"),
          ("Бумажный журавлик ожил и летит впереди.", "The paper crane has come alive and flies ahead.", "Qogʻoz turna jonlandi va oldinda uchyapti.")]},
 "digit": {
  "start": [("В библиотеке десять дверей, и все закрыты.", "There are ten doors in the library, and all of them are shut.", "Kutubxonada oʻnta eshik bor, hammasi yopiq."),
            ("На каждой была цифра, но туман её стёр.", "Each had a number on it, but the fog wiped it away.", "Har birida raqam bor edi, ammo tuman uni oʻchirib yubordi."),
            ("Напиши цифру, и дверь откроется.", "Write the number, and the door will open.", "Raqamni yozsang, eshik ochiladi.")],
  "mid": [("За дверью лестница. Идём выше!", "There is a staircase behind the door. Up we go!", "Eshik ortida zina bor. Yuqoriga!"), ("Здесь стоит маленькая кровать. Чья она?", "There is a small bed here. Whose is it?", "Bu yerda kichkina karavot bor. U kimniki?"), ("На полке сидит старый плюшевый мишка. Он ждал.", "An old teddy bear sits on the shelf. It has been waiting.", "Tokchada eski ayiqcha oʻtiribdi. U kutgan edi.")],
  "end": [("Все десять дверей открыты!", "All ten doors are open!", "Oʻnta eshikning hammasi ochiq!"), ("За последней идёт снег. Нам туда.", "Behind the last one it is snowing. That is our way.", "Oxirgisining ortida qor yogʻyapti. Yoʻlimiz oʻsha yoqqa.")]},
 "pen": {
  "start": [("На столе лежит старая тетрадь. На обложке: «Айя».", "An old copybook lies on the desk. The cover says “Aya”.", "Stolda eski daftar yotibdi. Muqovasida: “Aya”."),
            ("Туман почти стёр строчки. Проведи по ним пером, и они вернутся.", "The fog has nearly wiped the lines away. Go over them with the pen, and they will come back.", "Tuman satrlarni deyarli oʻchirdi. Ustidan qalam yurgizsang, ular qaytadi.")],
  "mid": [("На полях маленький рисунок: дом и три человека.", "There is a little drawing in the margin: a house and three people.", "Hoshiyada kichik rasm: uy va uch kishi."),
          ("А тут мамин почерк: «Хорошая палочка!»", "And here is Mum's handwriting: “A fine stroke!”", "Bu yerda onamning yozuvi: “Yaxshi chiziq!”"),
          ("Я помню, как мама держала мою руку.", "I remember Mum holding my hand.", "Onam qoʻlimni qanday ushlaganini eslayman.")],
  "end": [("Страница дописана, и туман ушёл из тетради.", "The page is finished, and the fog has left the copybook.", "Bet yozib tugatildi, tuman daftardan ketdi."),
          ("Теперь Айя сможет написать письмо домой.", "Now Aya will be able to write a letter home.", "Endi Aya uyga xat yoza oladi.")]},
 "order": {
  "start": [("Ветер перепутал страницы книги.", "The wind has mixed up the pages of the book.", "Shamol kitob varaqlarini aralashtirib yubordi."), ("Журавлик собрал их, но не знает, что за чем.", "The crane has gathered them but does not know what comes after what.", "Turna ularni yigʻdi, lekin tartibini bilmaydi."), ("Разложи страницы по порядку.", "Put the pages in order.", "Varaqlarni tartib bilan qoʻy.")],
  "mid": [("В книге нарисована девочка в красном шарфе. Это же я!", "There is a girl in a red scarf in the book. That is me!", "Kitobda qizil sharfli qiz chizilgan. Bu men-ku!")],
  "end": [("Книга снова рассказывает по порядку.", "The book tells its story in order again.", "Kitob yana tartib bilan hikoya qiladi."), ("На последней странице карта. По ней и пойдём.", "There is a map on the last page. We will follow it.", "Oxirgi betda xarita bor. Shu boʻyicha boramiz.")]},
 "keys": {
  "start": [("На перевале метель, все фонари погасли.", "There is a snowstorm on the pass, and all the lanterns are out.", "Dovonda boʻron, hamma fonarlar oʻchgan."), ("Это Руна. Она играет на ледяном органе с буквами.", "This is Runa. She plays an organ of ice, with letters on its keys.", "Bu Runa. U harfli muz organini chaladi."), ("Верная клавиша зажигает фонарь. Помоги Руне!", "The right key lights a lantern. Help Runa!", "Toʻgʻri tugma fonarni yoqadi. Runaga yordam ber!")],
  "mid": [("Стало светлее. Видно следы на снегу.", "It is lighter now. There are footprints in the snow.", "Yorugʻroq boʻldi. Qorda izlar koʻrinyapti."), ("Мой шарф тёплый. Его кто-то связал для меня.", "My scarf is warm. Somebody knitted it for me.", "Sharfim issiq. Uni kimdir men uchun toʻqigan."), ("Я помню руки. Это мама вязала шарф!", "I remember the hands. My mother knitted the scarf!", "Qoʻllarini eslayman. Sharfni onam toʻqigan!")],
  "end": [("Все фонари горят, и дорога видна.", "All the lanterns are lit, and we can see the way.", "Hamma fonarlar yonyapti, yoʻl koʻrinyapti."), ("Руна идёт с нами. Она ищет своего брата.", "Runa is coming with us. She is looking for her brother.", "Runa biz bilan boradi. U akasini qidiryapti.")]},
 "memory": {
  "start": [("Снег засыпал наши вещи. Они лежат парами.", "The snow has covered our things. They lie in pairs.", "Qor narsalarimizni bosib qoldi. Ular juft-juft yotibdi."), ("Запоминай, где что лежит, и находи пары.", "Remember where things are and find the pairs.", "Qayerda nima yotganini eslab qol va juftini top.")],
  "mid": [("Нашлась варежка Руниного брата. Он здесь был!", "We have found her brother's mitten. He was here!", "Runaning akasining qoʻlqopi topildi. U shu yerda boʻlgan!")],
  "end": [("Всё нашлось. Можно идти дальше.", "Everything is found. We can go on.", "Hammasi topildi. Yoʻlga chiqsak boʻladi.")]},
 "abc": {
  "start": [("В ночном городе с вывесок осыпались буквы.", "In the night city the letters have fallen off the signs.", "Tungi shaharda peshlavhalardan harflar toʻkilib ketdi."), ("Никто не может найти свою дверь.", "Nobody can find their own door.", "Hech kim oʻz eshigini topa olmayapti."), ("Узнай букву и верни её на место.", "Learn a letter and put it back in its place.", "Harfni tanib, joyiga qaytar.")],
  "mid": [("Булочная открылась! Пахнет, как дома.", "The bakery is open! It smells like home.", "Novvoyxona ochildi! Uydagidek hid kelyapti."), ("Мио, Дана и Соль нашли свою мастерскую и играют.", "Mio, Dana and Sol have found their workshop, and they are playing.", "Mio, Dana va Sol ustaxonasini topib, chalishyapti."), ("Я знаю эту мелодию. Мне её пели перед сном.", "I know this tune. It was sung to me at bedtime.", "Men bu kuyni bilaman. Uni menga uxlashdan oldin aytishardi.")],
  "end": [("Город снова читает, и все дома.", "The city can read again, and everyone is home.", "Shahar yana oʻqiyapti, hamma uyida."), ("Мио, Дана и Соль идут с нами.", "Mio, Dana and Sol are coming with us.", "Mio, Dana va Sol biz bilan boradi.")]},
 "trace": {
  "start": [("Фонарщик забыл, как пишутся буквы.", "The lamplighter has forgotten how to write letters.", "Fonarchi harflar qanday yozilishini unutdi."), ("Веди линию, и огонёк побежит за ней.", "Draw the line, and a little light will run after it.", "Chiziq torting, chiroqcha ortidan yuguradi.")],
  "mid": [("На стене кто-то написал: АЙЯ. Это моё имя!", "Someone has written AYA on the wall. That is my name!", "Devorga kimdir AYA deb yozibdi. Bu mening ismim!")],
  "end": [("Все улицы подписаны светом.", "All the streets are signed with light.", "Hamma koʻchalar nur bilan yozilgan.")]},
 "math": {
  "start": [("Большие часы стоят, и в городе всегда вечер.", "The big clock has stopped, and it is always evening in the city.", "Katta soat toʻxtagan, shaharda doim kech."), ("Болт и Пин чинят их: сюда три детали, сюда ещё две.", "Bolt and Pin are mending it: three parts here, two more there.", "Bolt va Pin uni tuzatyapti: bu yerga uchta detal, bu yerga yana ikkita."), ("Сложи правильно, и часы тикнут.", "Add them up right, and the clock will tick.", "Toʻgʻri qoʻshsang, soat chiqillaydi.")],
  "mid": [("Тик! Стрелка сдвинулась.", "Tick! The hand has moved.", "Chiq! Mil siljidi."), ("Над нашей дверью тоже висели часы.", "There was a clock above our door too.", "Bizning eshik tepasida ham soat osilgan edi."), ("В семь мы ужинали. Все вместе.", "At seven we had supper. All together.", "Yettida kechki ovqat yerdik. Hammamiz birga.")],
  "end": [("Часы пошли, и наступило утро!", "The clock is running, and morning has come!", "Soat yurdi, tong otdi!"), ("Болт и Пин собирают инструменты. Они с нами.", "Bolt and Pin are packing their tools. They are with us.", "Bolt va Pin asboblarini yigʻyapti. Ular biz bilan.")]},
 "logic": {
  "start": [("Дорогу закрыла стена с узором. В нём не хватает куска.", "A wall with a pattern blocks the way. One piece is missing.", "Yoʻlni naqshli devor toʻsdi. Naqshda bir boʻlak yetishmaydi."), ("Найди правило, и стена откроется.", "Find the rule, and the wall will open.", "Qoidani top, devor ochiladi.")],
  "mid": [("Щёлк! Один камень отошёл.", "Click! One stone has moved.", "Shiq! Bitta tosh surildi.")],
  "end": [("Стена открылась. За ней сад.", "The wall has opened. There is a garden behind it.", "Devor ochildi. Ortida bogʻ bor.")]},
 "robot": {
  "start": [("Это Тук. Он делает ровно то, что ему сказали.", "This is Tuk. He does exactly what he is told.", "Bu Tuk. U aytilganini aynan bajaradi."), ("Скажи ему по шагам, куда идти.", "Tell him step by step where to go.", "Unga qadamma-qadam qayerga borishni ayt."), ("Если вышло не так, проверь, что мы сказали.", "If it goes wrong, check what we told him.", "Boshqacha chiqsa, nima deganimizni tekshir.")],
  "mid": [("Тук принёс ключ. Мы сказали точно!", "Tuk has brought the key. We told him just right!", "Tuk kalitni olib keldi. Biz aniq aytdik!")],
  "end": [("Теперь мы умеем говорить точно, а Тук умеет помогать.", "Now we can speak exactly, and Tuk can help.", "Endi biz aniq ayta olamiz, Tuk esa yordam bera oladi.")]},
 "blueprint": {
  "start": [("Мостик сломался, но остался чертёж.", "The little bridge is broken, but the plan is left.", "Koʻprikcha sindi, lekin chizmasi qoldi."), ("Собери точно так же.", "Build it exactly the same.", "Xuddi shunday yigʻ.")],
  "mid": [("Держит! Ещё немного, и пройдём.", "It holds! A little more, and we can cross.", "Ushlab turibdi! Yana ozgina, keyin oʻtamiz.")],
  "end": [("Мост готов. Проходим по одному.", "The bridge is ready. One at a time.", "Koʻprik tayyor. Bittadan oʻtamiz.")]},
 "read": {
  "start": [("В лесу тропа ведёт по кругу.", "In the forest the path goes round in a circle.", "Oʻrmonda soʻqmoq aylana boʻylab olib boradi."), ("Три следопыта нашли указатели. Их надо прочитать.", "Three pathfinders have found the signs. They have to be read.", "Uch izquvar koʻrsatkichlarni topdi. Ularni oʻqish kerak."), ("Прочитай, и мы выберем верную тропу.", "Read them, and we will take the right path.", "Oʻqisang, toʻgʻri soʻqmoqni tanlaymiz.")],
  "mid": [("Здесь написано: ДОМ. Стрелка туда!", "It says HOME here. The arrow points that way!", "Bu yerda UY deb yozilgan. Koʻrsatkich oʻsha yoqqa!"), ("В дупле лежит письмо. На нём моё имя.", "There is a letter in the hollow tree. It has my name on it.", "Daraxt kovagida xat bor. Unda mening ismim yozilgan."), ("«Айя, мы ждём тебя. Мама и папа». Я прочитала сама!", "“Aya, we are waiting for you. Mum and Dad.” I read it myself!", "“Aya, seni kutyapmiz. Onang va otang”. Oʻzim oʻqidim!")],
  "end": [("Мы вышли из леса. Следопыты идут с нами.", "We are out of the forest. The pathfinders are coming with us.", "Oʻrmondan chiqdik. Izquvarlar biz bilan boradi.")]},
 "numword": {
  "start": [("На лесных столбах числа написаны словами.", "On the posts in the forest the numbers are written in words.", "Oʻrmondagi ustunlarda sonlar soʻz bilan yozilgan."), ("Узнай, какое число прячется в слове.", "Find out which number is hiding in the word.", "Soʻzda qaysi son yashiringanini top.")],
  "mid": [("ТРИ столба до ручья. Верно!", "THREE posts to the stream. Right!", "Irmoqqacha UCH ustun. Toʻgʻri!")],
  "end": [("Теперь мы знаем, сколько осталось до дома.", "Now we know how far it is to home.", "Endi uygacha qancha qolganini bilamiz.")]},
 "type": {
  "start": [("На письмо надо ответить.", "The letter needs an answer.", "Xatga javob yozish kerak."), ("Следопыты принесли печатную машинку.", "The pathfinders have brought a typewriter.", "Izquvarlar yozuv mashinkasini olib kelishdi."), ("Печатай слова, а журавлик отнесёт ответ.", "Type the words, and the crane will carry the answer.", "Soʻzlarni ter, turna javobni eltib beradi.")],
  "mid": [("Первая строчка готова: «Я ЖИВА, Я ИДУ».", "The first line is ready: “I AM WELL, I AM COMING.”", "Birinchi satr tayyor: “MEN YAXSHIMAN, YOʻLDAMAN”."), ("Журавлик ждёт. Ему нравится, как стучат клавиши.", "The crane is waiting. It likes the sound of the keys.", "Turna kutyapti. Unga tugmalar ovozi yoqadi.")],
  "end": [("Письмо улетело домой!", "The letter has flown home!", "Xat uyga uchib ketdi!")]},
 "money": {
  "start": [("На лесной ярмарке нужно купить еды в дорогу.", "At the forest fair we need to buy food for the road.", "Oʻrmon yarmarkasida yoʻlga ovqat olish kerak."), ("Заплати ровно столько, сколько стоит.", "Pay exactly what it costs.", "Narxi qancha boʻlsa, shuncha toʻla.")],
  "mid": [("Хлеб, сыр и яблоки. Хватит на всех.", "Bread, cheese and apples. There is enough for everyone.", "Non, pishloq va olma. Hammaga yetadi.")],
  "end": [("Рюкзаки полны, и монеты сошлись.", "The rucksacks are full, and the coins add up.", "Ryukzaklar toʻla, tangalar ham toʻgʻri chiqdi.")]},
 "clock": {
  "start": [("Поезд через лес уходит точно по часам.", "The train through the forest leaves exactly on time.", "Oʻrmondan oʻtadigan poyezd aniq vaqtida joʻnaydi."), ("Узнай время, чтобы мы не опоздали.", "Tell the time, so that we are not late.", "Vaqtni bil, kechikib qolmaylik.")],
  "mid": [("Ещё час. Успеем попить чаю.", "One more hour. There is time for tea.", "Yana bir soat. Choy ichishga ulguramiz.")],
  "end": [("Успели! Поезд трогается.", "We made it! The train is leaving.", "Ulgurdik! Poyezd joʻnayapti.")]},
 "mul": {
  "start": [("На крышах темно. Это Вега, она бережёт город.", "It is dark on the roofs. This is Vega, she guards the town.", "Tomlarda qorongʻi. Bu Vega, u shaharni qoʻriqlaydi."), ("Окна зажигаются рядами. Сосчитай ряды сразу.", "The windows light up in rows. Count the rows all at once.", "Derazalar qator-qator yonadi. Qatorlarni birdan sana.")],
  "mid": [("Три ряда по четыре, и вся улица светится.", "Three rows of four, and the whole street is bright.", "Toʻrttadan uch qator, butun koʻcha yorishdi."), ("Отсюда видно далеко. Там, на краю, огонёк!", "You can see far from here. There, at the edge, a light!", "Bu yerdan uzoq koʻrinadi. Ana, chetda chiroqcha!")],
  "end": [("Весь город горит, и дорога по крышам видна.", "The whole town is lit, and we can see the way over the roofs.", "Butun shahar yongan, tomlardagi yoʻl koʻrinyapti."), ("Вега идёт с нами.", "Vega is coming with us.", "Vega biz bilan boradi.")]},
 "eqn": {
  "start": [("Вега спрятала звёзды в мешочек.", "Vega has hidden stars in a bag.", "Vega yulduzlarni xaltachaga yashirdi."), ("Весы подскажут, сколько их внутри.", "The scales will tell how many are inside.", "Tarozi ichida nechta ekanini aytadi.")],
  "mid": [("Угадали, не открывая. Мы думали!", "We knew it without opening the bag. We were thinking!", "Ochmasdan bildik. Biz oʻyladik!")],
  "end": [("Все звёзды на месте.", "All the stars are in their places.", "Hamma yulduzlar joyida.")]},
 "sudoku": {
  "start": [("Созвездие рассыпалось.", "A constellation has fallen apart.", "Yulduz turkumi sochilib ketdi."), ("В каждом ряду каждая фигура бывает один раз.", "In every row each shape comes only once.", "Har qatorda har bir shakl bir marta boʻladi.")],
  "mid": [("Я помню это созвездие. Оно висело над нашей крышей.", "I remember this constellation. It hung above our roof.", "Men bu turkumni eslayman. U tomimiz ustida edi.")],
  "end": [("Созвездие собрано. Оно показывает на мой дом!", "The constellation is whole. It points to my home!", "Turkum yigʻildi. U mening uyimni koʻrsatyapti!")]},
}


def text(lang):
    k = ("ru", "en", "uz").index(lang)
    return {g: {part: [t[k] for t in e[part]] for part in ("start", "mid", "end")} for g, e in EPISODES.items()}
