"""Social comics: three frames, a choice, and what comes of it. There is no buzzer: a poor choice shows its consequence, then she chooses again.
Sprite: [picture, x, y, width] in % of the frame; fox-*, wolf-*, hare-* are our characters, anything else is an emoji picture.
Text: (ru, en, uz). Option: (small picture, what to do, what happens, good?)"""
def fr(bg, sprites, *t): return {"bg": bg, "s": sprites, "t": t}
COMICS = [
 {"id":"toy","frames":[
   fr("valley",[["fox-happy",34,62,38],["1f697",66,80,22]],"Лисёнок играет машинкой.","The little fox is playing with a car.","Tulkicha mashinacha oʻynayapti."),
   fr("valley",[["fox-wow",28,62,38],["wolf-calm",72,62,38],["1f697",60,82,20]],"Подошёл волчонок и взял её без спроса.","The wolf cub comes and takes it without asking.","Boʻricha keldi va uni soʻramasdan oldi."),
   fr("valley",[["fox-angry",28,62,38],["wolf-calm",72,62,38],["1f697",76,84,20]],"Лисёнок злится. Что ему сделать?","The little fox is angry. What should he do?","Tulkichaning jahli chiqdi. U nima qilsin?")],
  "options":[
   (["fox-angry",50,56,80],("Ударить","Hit him","Urish"),("Волчонку больно, он плачет. Теперь плохо обоим.","The wolf cub is hurt and cries. Now both feel bad.","Boʻrichaga ogʻridi, u yigʻlayapti. Endi ikkalasiga ham yomon."),False,[["wolf-sad",70,62,40],["fox-sad",28,62,38]]),
   (["fox-calm",50,56,80],("Сказать: это моё, верни","Say: it is mine, give it back","Aytish: bu meniki, qaytar"),("Волчонок вернул машинку и сказал: извини. Потом играли по очереди.","The wolf cub gave it back and said sorry. Then they took turns.","Boʻricha mashinachani qaytardi va kechir dedi. Keyin navbat bilan oʻynashdi."),True,[["wolf-happy",72,62,38],["fox-happy",28,62,38],["1f697",50,84,20]]),
   (["fox-sad",50,56,80],("Молча уйти","Walk away silently","Indamay ketish"),("Волчонок даже не понял, что обидел друга. Лучше сказать словами.","The wolf cub did not even know he hurt a friend. It is better to say it.","Boʻricha doʻstini xafa qilganini bilmay qoldi. Soʻz bilan aytgan yaxshi."),False,[["fox-sad",26,62,36],["wolf-wow",74,62,36]])]},
 {"id":"new","frames":[
   fr("valley",[["fox-happy",26,62,34],["wolf-happy",56,62,34],["26bd",42,86,14]],"Лисёнок и волчонок играют в мяч.","The fox and the wolf cub are playing ball.","Tulkicha va boʻricha toʻp oʻynashyapti."),
   fr("valley",[["hare-sad",74,64,34],["fox-calm",26,62,30]],"Зайчик новенький. Он стоит один и смотрит.","The little hare is new here. He stands alone and watches.","Quyoncha yangi keldi. U yolgʻiz turib qarayapti."),
   fr("valley",[["hare-sad",74,64,36],["fox-think",30,62,38]],"Лисёнок заметил его. Что сделать?","The little fox noticed him. What should he do?","Tulkicha uni koʻrib qoldi. Nima qilsin?")],
  "options":[
   (["26bd",50,50,60],("Позвать играть","Invite him to play","Oʻyinga chaqirish"),("Втроём веселее! У лисёнка появился новый друг.","It is more fun with three! The fox has a new friend.","Uch kishi boʻlib qiziqroq! Tulkicha yangi doʻst topdi."),True,[["fox-cheer",22,62,34],["hare-happy",52,62,34],["wolf-happy",80,62,32]]),
   (["fox-oops",50,56,80],("Отвернуться","Turn away","Teskari oʻgirilish"),("Зайчик ушёл грустный. А ты помнишь, как бывает, когда никого не знаешь?","The hare left feeling sad. Do you remember not knowing anybody?","Quyoncha xafa boʻlib ketdi. Hech kimni tanimaslik qanday ekanini eslaysanmi?"),False,[["hare-sad",60,62,38]]),
   (["wolf-happy",50,56,80],("Посмеяться над ним","Laugh at him","Uning ustidan kulish"),("Зайчику стало обидно. Смеяться хорошо вместе, а не над кем-то.","The hare is hurt. Laugh together, not at someone.","Quyoncha xafa boʻldi. Birgalikda kulgan yaxshi, birovning ustidan emas."),False,[["hare-sad",66,62,38],["wolf-oops",28,62,36]])]},
 {"id":"vase","frames":[
   fr("room",[["fox-happy",36,62,38],["26bd",72,40,14]],"Лисёнок играл мячом дома.","The little fox played ball at home.","Tulkicha uyda toʻp oʻynadi."),
   fr("room",[["fox-wow",30,62,38],["1fad6",72,82,22]],"Мяч попал в чайник. Чайник упал и треснул.","The ball hit the teapot. It fell and cracked.","Toʻp choynakka tegdi. Choynak tushib, darz ketdi."),
   fr("room",[["fox-scared",36,62,40]],"Мама спросит, что случилось. Что ему сделать?","Mum will ask what happened. What should he do?","Onasi nima boʻldi deb soʻraydi. U nima qilsin?")],
  "options":[
   (["fox-calm",50,56,80],("Сказать правду","Tell the truth","Rostini aytish"),("Мама вздохнула и обняла его. Осколки убрали вместе. От правды стало легче.","Mum sighed and hugged him. They cleaned up together. The truth made it easier.","Onasi xoʻrsinib, uni quchoqladi. Siniqlarni birga yigʻishdi. Rost gapdan yengil boʻldi."),True,[["fox-happy",40,62,40],["2764",74,40,20]]),
   (["wolf-calm",50,56,80],("Сказать, что это волчонок","Say it was the wolf cub","Boʻricha qildi deyish"),("Волчонка отругали ни за что. Лисёнку теперь стыдно.","The wolf cub was blamed for nothing. Now the fox feels ashamed.","Boʻrichani bekorga urishishdi. Endi tulkicha uyalyapti."),False,[["wolf-sad",72,62,38],["fox-oops",28,62,38]]),
   (["1f6cf",50,55,76],("Спрятаться","Hide","Yashirinish"),("Прятаться страшно и скучно. А чайник всё равно найдут.","Hiding is scary and boring. And they will find the teapot anyway.","Yashirinish qoʻrqinchli va zerikarli. Choynakni baribir topishadi."),False,[["fox-scared",50,62,40]])]},
 {"id":"stranger","frames":[
   fr("valley",[["fox-happy",40,62,38]],"Лисёнок гуляет во дворе. Мама рядом, на скамейке.","The little fox plays in the yard. Mum is close by, on a bench.","Tulkicha hovlida oʻynayapti. Onasi yaqinda, oʻrindiqda."),
   fr("valley",[["fox-calm",28,64,34],["bear-calm",72,52,58]],"Подходит незнакомый взрослый: «Пойдём, у меня в машине щенок».","A grown-up he does not know says: come, I have a puppy in my car.","Notanish katta odam keldi: yur, mashinamda kuchukcha bor, dedi."),
   fr("valley",[["fox-think",32,62,40],["1f436",74,40,20],["1f697",76,68,34]],"Щенка хочется увидеть. Что сделать?","He would like to see the puppy. What should he do?","Kuchukchani koʻrgisi keldi. Nima qilish kerak?")],
  "options":[
   (["1f697",50,55,76],("Пойти посмотреть","Go and see","Borib koʻrish"),("Стоп! С незнакомыми не уходят никогда, даже за щенком. Выбери ещё раз.","Stop! Never go with strangers, not even for a puppy. Choose again.","Toʻxta! Notanish odam bilan hech qachon ketilmaydi. Yana tanla."),False,[["fox-scared",50,62,42]]),
   (["fox-wow",50,56,80],("Громко сказать нет и бежать к маме","Shout no and run to mum","Baland ovozda yoʻq deb, onaga yugurish"),("Правильно! Мама похвалила. Можно кричать и убегать, это не грубо.","Right! Mum is proud. Shouting and running away is not rude here.","Toʻgʻri! Onasi maqtadi. Baqirish va qochish mumkin, bu qoʻpollik emas."),True,[["fox-happy",40,62,40],["2764",74,40,20]]),
   (["fox-calm",50,56,80],("Сказать, как тебя зовут и где живёшь","Say your name and address","Ismingni va qayerda yashashingni aytish"),("Незнакомым не говорят, где живут. Выбери ещё раз.","We do not tell strangers where we live. Choose again.","Notanishlarga qayerda yashashimizni aytmaymiz. Yana tanla."),False,[["fox-oops",50,62,42]])]},
 {"id":"lost","frames":[
   fr("shop",[["fox-calm",36,62,38],["1f34e",72,46,18],["1f34c",82,60,18]],"Лисёнок с мамой в магазине. Он засмотрелся на яблоки.","The little fox is in a shop with mum. He is looking at the apples.","Tulkicha onasi bilan doʻkonda. U olmalarga qarab qoldi."),
   fr("shop",[["fox-scared",46,62,40]],"Обернулся, а мамы нет.","He turns around and mum is not there.","Oʻgirilib qarasa, onasi yoʻq."),
   fr("shop",[["fox-think",46,62,40]],"Что лучше сделать?","What is the best thing to do?","Nima qilgan yaxshi?")],
  "options":[
   (["1f697",50,55,76],("Выбежать на улицу искать","Run outside to look","Koʻchaga yugurib chiqib izlash"),("На улице машины, и мама ищет не там. Оставайся в магазине.","There are cars outside, and mum looks inside. Stay in the shop.","Koʻchada mashinalar bor, onasi esa ichkarida izlayapti. Doʻkonda qol."),False,[["fox-scared",34,62,38],["1f697",74,74,34]]),
   (["1f989",50,54,74],("Подойти к кассиру и сказать: я потерялся","Go to the cashier and say: I am lost","Kassirga borib: men adashib qoldim, deyish"),("Кассир позвал маму по громкой связи. Мама прибежала! Запомни мамин телефон.","The cashier called mum on the speaker. Mum came running! Learn mum's phone number.","Kassir onasini chaqirdi. Onasi yugurib keldi! Onangning telefonini yodlab ol."),True,[["fox-happy",40,62,40],["2764",74,40,20]]),
   (["fox-sleep",50,56,80],("Спрятаться и ждать","Hide and wait","Yashirinib kutish"),("Так маме трудно найти. Стой на виду, где потерялся, и зови работника.","That makes it hard to find you. Stay where you can be seen and call a worker.","Bunda onangga topish qiyin. Koʻrinadigan joyda tur va xodimni chaqir."),False,[["fox-sad",50,62,40]])]},
 {"id":"stop","frames":[
   fr("valley",[["fox-cheer",30,62,38],["hare-happy",70,62,36]],"Лисёнок щекочет зайчика. Обоим смешно.","The little fox tickles the hare. Both laugh.","Tulkicha quyonchani qitiqlayapti. Ikkalasi kulyapti."),
   fr("valley",[["fox-happy",30,62,38],["hare-angry",70,62,36]],"Зайчик говорит: «Хватит, мне не нравится».","The hare says: stop, I do not like it.","Quyoncha: boʻldi, menga yoqmayapti, dedi."),
   fr("valley",[["fox-think",30,62,38],["hare-oops",70,62,36]],"А лисёнку ещё весело. Что сделать?","But the fox still has fun. What should he do?","Tulkichaga esa hali qiziq. Nima qilsin?")],
  "options":[
   (["fox-calm",50,56,80],("Сразу остановиться","Stop at once","Darrov toʻxtash"),("Верно. Стоп значит стоп. Тебе тоже можно сказать стоп любому, даже взрослому.","Right. Stop means stop. You can say stop to anyone too, even to a grown-up.","Toʻgʻri. Toʻxta degani toʻxta. Sen ham istalgan odamga, hatto kattalarga ham toʻxta deya olasan."),True,[["fox-happy",30,62,38],["hare-happy",70,62,36]]),
   (["fox-cheer",50,56,80],("Щекотать дальше","Keep tickling","Yana qitiqlash"),("Зайчик расстроился и больше не хочет играть.","The hare is upset and does not want to play any more.","Quyoncha xafa boʻldi va endi oʻynashni istamaydi."),False,[["hare-sad",68,62,38],["fox-oops",28,62,38]]),
   (["fox-angry",50,56,80],("Обидеться","Get offended","Arazlash"),("Зайчик не против тебя. Ему не нравится щекотка. Можно играть в другое.","The hare is not against you. He does not like tickling. You can play something else.","Quyoncha senga qarshi emas. Unga qitiq yoqmaydi. Boshqa narsa oʻynasa boʻladi."),False,[["fox-think",50,62,40]])]},
 {"id":"road","frames":[
   fr("valley",[["fox-happy",24,62,34],["26bd",64,84,14]],"Мяч выкатился на дорогу.","The ball rolled onto the road.","Toʻp yoʻlga dumalab ketdi."),
   fr("valley",[["fox-wow",20,62,34],["26bd",56,86,12],["1f697",80,74,34]],"А по дороге едут машины.","And cars are driving there.","Yoʻlda esa mashinalar yuribdi."),
   fr("valley",[["fox-think",36,62,40]],"Мяч жалко. Что сделать?","He wants the ball back. What should he do?","Toʻpga achindi. Nima qilsin?")],
  "options":[
   (["26bd",50,50,60],("Быстро сбегать за мячом","Quickly run for the ball","Tez borib toʻpni olish"),("Стоп! Машина не успеет остановиться: тормозам нужно время. Мяч можно купить новый.","Stop! The car cannot stop in time: brakes need time. A ball can be bought again.","Toʻxta! Mashina toʻxtab ulgurmaydi: tormozga vaqt kerak. Yangi toʻp olsa boʻladi."),False,[["fox-scared",30,62,38],["1f697",74,74,36]]),
   (["fox-calm",50,56,80],("Остаться и позвать взрослого","Stay and call a grown-up","Turib, kattalarni chaqirish"),("Папа посмотрел налево и направо и принёс мяч. Вот это умно.","Dad looked left and right and brought the ball. That was smart.","Otasi chapga va oʻngga qarab, toʻpni olib keldi. Mana bu aqlli ish."),True,[["fox-cheer",40,62,40],["26bd",76,82,16]]),
   (["1f6b2",50,55,72],("Поехать на велосипеде","Ride the bicycle","Velosipedda borish"),("На дороге с машинами ездить одному нельзя. Позови взрослого.","You cannot ride alone among cars. Call a grown-up.","Mashinali yoʻlda yolgʻiz yurib boʻlmaydi. Kattalarni chaqir."),False,[["fox-oops",50,62,40]])]},
 {"id":"lose","frames":[
   fr("valley",[["fox-happy",28,62,36],["wolf-happy",68,62,36]],"Лисёнок и волчонок бежали наперегонки.","The fox and the wolf cub had a race.","Tulkicha va boʻricha poyga qilishdi."),
   fr("valley",[["wolf-cheer",68,60,40],["fox-sad",26,64,34]],"Волчонок прибежал первым.","The wolf cub came first.","Boʻricha birinchi keldi."),
   fr("valley",[["fox-angry",40,62,42]],"Лисёнку обидно. Что ему сказать?","The fox is upset. What should he say?","Tulkichaga alam qildi. U nima desin?")],
  "options":[
   (["fox-angry",50,56,80],("Ты жульничал!","You cheated!","Sen aldading!"),("Это неправда, и друг обиделся. Проигрывать обидно, но это бывает у всех.","It is not true, and the friend is hurt. Losing is hard, but it happens to everyone.","Bu yolgʻon, doʻsti xafa boʻldi. Yutqazish alam qiladi, lekin hammada boʻladi."),False,[["wolf-sad",70,62,38],["fox-angry",28,62,36]]),
   (["fox-calm",50,56,80],("Мне обидно. Давай ещё раз?","I am upset. Shall we race again?","Menga alam qildi. Yana bir marta?"),("Отлично сказано. Побежали снова, и лисёнок стал быстрее.","Well said. They ran again and the fox got faster.","Zoʻr aytding. Yana yugurishdi va tulkicha tezroq boʻldi."),True,[["fox-happy",30,62,38],["wolf-happy",70,62,38]]),
   (["fox-sleep",50,56,80],("Больше никогда не бегать","Never race again","Endi hech qachon yugurmaslik"),("Кто перестал пробовать, тот не научится. Отдохни и попробуй снова.","If you stop trying, you do not learn. Rest and try again.","Urinishni toʻxtatgan oʻrganmaydi. Dam ol va yana urinib koʻr."),False,[["fox-think",50,62,40]])]},
]
