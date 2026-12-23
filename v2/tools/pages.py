"""Pages of the encyclopedia: a painted place with things that can be touched. Nothing is asked and nothing can be wrong.
Every thing: picture, place on the page (x, y in %, size), a chain of pictures (where it comes from, what comes of it; may be empty),
and in each language: name, one fact, a "why" question and its answer. Short sentences, only what is true.
"night" lists those who are awake at night, "still" those who neither sleep nor wake."""

PAGES = {
 "farm": {"bg": "yard", "night": ["1f431"], "things": [
  ("1f42e", 20, 50, 25, ["1f33e", "1f42e", "1f95b", "1f9c0"], {
   "ru": ("Корова", "Весь день ест траву и даёт молоко.", "Почему корова всё время жуёт?", "Трава жёсткая. Корова глотает её, а потом возвращает в рот и жуёт ещё раз."),
   "en": ("Cow", "It eats grass all day and gives milk.", "Why is a cow always chewing?", "Grass is tough. The cow swallows it, brings it back up and chews it again."),
   "uz": ("Sigir", "Kun boʻyi oʻt yeydi va sut beradi.", "Nega sigir doim kavshanadi?", "Oʻt qattiq. Sigir uni yutadi, keyin ogʻziga qaytarib, yana chaynaydi.")}),
  ("1f434", 47, 40, 21, [], {
   "ru": ("Лошадь", "Умеет спать стоя.", "Зачем лошади подковы?", "Копыта стираются о дорогу, как карандаш о бумагу. Подкова их бережёт."),
   "en": ("Horse", "It can sleep standing up.", "Why does a horse wear shoes?", "Hooves wear down on the road like a pencil on paper. A horseshoe protects them."),
   "uz": ("Ot", "Tik turib uxlay oladi.", "Otga taqa nega kerak?", "Tuyoq yoʻlda qogʻozdagi qalamdek yeyiladi. Taqa uni asraydi.")}),
  ("1f411", 34, 70, 18, ["1f411", "1f9e6"], {
   "ru": ("Овца", "Из её шерсти вяжут тёплые носки.", "Овце больно, когда её стригут?", "Нет, это как стрижка волос. Потом шерсть вырастет снова."),
   "en": ("Sheep", "Warm socks are knitted from its wool.", "Does it hurt when a sheep is shorn?", "No, it is like a haircut. The wool grows again."),
   "uz": ("Qoʻy", "Uning junidan issiq paypoq toʻqiladi.", "Junini olganda qoʻyga ogʻriydimi?", "Yoʻq, bu soch olishga oʻxshaydi. Jun yana oʻsib chiqadi.")}),
  ("1f413", 10, 76, 14, [], {
   "ru": ("Петух", "Поёт раньше всех, когда ещё темно.", "Почему петух кричит?", "Он говорит другим петухам: это мой двор."),
   "en": ("Rooster", "It sings before anyone else, while it is still dark.", "Why does a rooster crow?", "It tells other roosters: this yard is mine."),
   "uz": ("Xoʻroz", "Hammadan oldin, hali qorongʻida qichqiradi.", "Nega xoʻroz qichqiradi?", "U boshqa xoʻrozlarga aytadi: bu hovli meniki.")}),
  ("1f425", 23, 85, 10, ["1f95a", "1f425", "1f413"], {
   "ru": ("Цыплёнок", "Три недели растёт в яйце и сам разбивает скорлупу.", "Как он дышит в яйце?", "В скорлупе есть крошечные дырочки. Через них проходит воздух."),
   "en": ("Chick", "It grows in the egg for three weeks and breaks the shell itself.", "How does it breathe in the egg?", "The shell has tiny holes. Air comes in through them."),
   "uz": ("Joʻja", "Tuxum ichida uch hafta oʻsadi va poʻchoqni oʻzi yoradi.", "Tuxumda u qanday nafas oladi?", "Poʻchoqda juda mayda teshikchalar bor. Havo oʻshalardan oʻtadi.")}),
  ("1f986", 80, 57, 13, [], {
   "ru": ("Утка", "Умеет плавать, ходить и летать.", "Почему утка не намокает?", "Она смазывает перья жиром, и вода скатывается каплями."),
   "en": ("Duck", "It can swim, walk and fly.", "Why does a duck stay dry?", "It rubs oil on its feathers, and the water rolls off in drops."),
   "uz": ("Oʻrdak", "Suzadi, yuradi va uchadi.", "Nega oʻrdak hoʻl boʻlmaydi?", "U patlariga yogʻ surtadi, suv esa tomchi boʻlib tushib ketadi.")}),
  ("1f437", 62, 78, 19, [], {
   "ru": ("Свинья", "Очень умная: может выучить своё имя.", "Почему свинья лежит в луже?", "Она почти не потеет. Грязь охлаждает её и бережёт от солнца."),
   "en": ("Pig", "It is very clever and can learn its name.", "Why does a pig lie in the mud?", "It hardly sweats. Mud cools it and keeps the sun off."),
   "uz": ("Choʻchqa", "Juda aqlli: oʻz ismini oʻrgana oladi.", "Nega choʻchqa loyga yotadi?", "U deyarli terlamaydi. Loy uni salqinlatadi va quyoshdan asraydi.")}),
  ("1f436", 81, 82, 15, [], {
   "ru": ("Собака", "Чует запахи намного лучше человека.", "Почему собака виляет хвостом?", "Хвостом она разговаривает. Чаще всего он говорит: я рада!"),
   "en": ("Dog", "It smells things far better than people do.", "Why does a dog wag its tail?", "It talks with its tail. Most often it says: I am glad!"),
   "uz": ("It", "Hidni odamdan ancha yaxshi sezadi.", "Nega it dumini likillatadi?", "U dumi bilan gapiradi. Koʻpincha bu: men xursandman, degani.")}),
  ("1f431", 93, 72, 13, [], {
   "ru": ("Кошка", "В темноте видит лучше нас и любит гулять ночью.", "Почему кошка падает на лапы?", "Она успевает повернуться в воздухе."),
   "en": ("Cat", "It sees better than we do in the dark and likes to walk at night.", "Why does a cat land on its feet?", "It has time to turn around in the air."),
   "uz": ("Mushuk", "Qorongʻida bizdan yaxshi koʻradi va tunda sayr qilishni yaxshi koʻradi.", "Nega mushuk oyogʻiga tushadi?", "U havoda aylanib olishga ulguradi.")}),
 ]},
 "forest": {"bg": "forest", "night": ["1f989", "1f994", "1f98a"], "still": ["1f344"], "things": [
  ("1f43b", 20, 62, 25, [], {
   "ru": ("Медведь", "Зимой спит в берлоге.", "Почему медведь спит зимой?", "Зимой ему нечего есть. Летом он наедается, а потом спит до весны."),
   "en": ("Bear", "It sleeps in a den in winter.", "Why does a bear sleep in winter?", "There is nothing to eat in winter. It eats a lot in summer and then sleeps until spring."),
   "uz": ("Ayiq", "Qishda inida uxlaydi.", "Nega ayiq qishda uxlaydi?", "Qishda yeydigan narsa yoʻq. Yozda toʻyib yeydi, keyin bahorgacha uxlaydi.")}),
  ("1f98a", 44, 76, 19, [], {
   "ru": ("Лиса", "Слышит мышку даже под снегом.", "Зачем лисе пушистый хвост?", "Она укрывается им, как одеялом."),
   "en": ("Fox", "It can hear a mouse even under the snow.", "Why does a fox have a fluffy tail?", "It covers itself with it like a blanket."),
   "uz": ("Tulki", "Sichqonni qor ostida ham eshitadi.", "Tulkiga momiq dum nega kerak?", "U dumi bilan koʻrpadek oʻranib yotadi.")}),
  ("1f430", 61, 63, 13, [], {
   "ru": ("Заяц", "Не роет нор, а спит в ямке под кустом.", "Зачем зайцу длинные уши?", "Чтобы издалека услышать опасность. А в жару уши помогают остыть."),
   "en": ("Hare", "It does not dig a burrow but sleeps in a hollow under a bush.", "Why does a hare have long ears?", "To hear danger from far away. On hot days they help it cool down."),
   "uz": ("Quyon", "In qazimaydi, buta tagidagi chuqurchada uxlaydi.", "Quyonga uzun quloq nega kerak?", "Xavfni uzoqdan eshitish uchun. Issiqda esa quloqlari salqinlatadi.")}),
  ("1f994", 62, 87, 13, [], {
   "ru": ("Ёж", "Когда страшно, сворачивается в колючий клубок.", "Ёжик носит яблоки на иголках?", "Нет, это только в сказках. Он ест жуков и червяков."),
   "en": ("Hedgehog", "When it is scared, it rolls into a prickly ball.", "Does a hedgehog carry apples on its back?", "No, only in fairy tales. It eats beetles and worms."),
   "uz": ("Tipratikan", "Qoʻrqsa, tikanli koptok boʻlib oladi.", "Tipratikan ignasida olma tashiydimi?", "Yoʻq, bu faqat ertaklarda. U qoʻngʻiz va chuvalchang yeydi.")}),
  ("1f989", 77, 27, 13, [], {
   "ru": ("Сова", "Охотится ночью и летает бесшумно.", "Почему сова крутит головой?", "Её глаза не двигаются. Чтобы посмотреть вбок, она поворачивает голову."),
   "en": ("Owl", "It hunts at night and flies without a sound.", "Why does an owl turn its head so far?", "Its eyes cannot move. To look sideways it turns its head."),
   "uz": ("Boyqush", "Tunda ov qiladi va ovozsiz uchadi.", "Nega boyqush boshini buradi?", "Uning koʻzlari qimirlamaydi. Yonga qarash uchun boshini buradi.")}),
  ("1f43f", 88, 60, 13, ["1f43f", "1f331", "1f333"], {
   "ru": ("Белка", "Осенью прячет жёлуди и орехи на зиму.", "Белка помнит, где всё спрятала?", "Не всё. Из забытых желудей вырастают новые дубы."),
   "en": ("Squirrel", "In autumn it hides acorns and nuts for winter.", "Does a squirrel remember where everything is?", "Not everything. New oak trees grow from the forgotten acorns."),
   "uz": ("Olmaxon", "Kuzda qishga yongʻoq yashiradi.", "Olmaxon hammasini eslab qoladimi?", "Hammasini emas. Unutilganidan yangi daraxtlar oʻsib chiqadi.")}),
  ("1f98c", 36, 44, 18, [], {
   "ru": ("Олень", "Каждый год у него вырастают новые рога.", "Куда деваются старые рога?", "Они сами отпадают в конце зимы. Это не больно."),
   "en": ("Deer", "It grows new antlers every year.", "What happens to the old antlers?", "They fall off by themselves at the end of winter. It does not hurt."),
   "uz": ("Bugʻu", "Har yili yangi shox chiqaradi.", "Eski shoxlari qayerga ketadi?", "Qish oxirida oʻzi tushib ketadi. Bu ogʻrimaydi.")}),
  ("1f344", 28, 88, 12, [], {
   "ru": ("Мухомор", "Красивый, но ядовитый. Его не трогают.", "Гриб это растение?", "Нет. Растения питаются светом, а грибы так не умеют. Они живут сами по себе."),
   "en": ("Fly agaric", "Pretty but poisonous. Do not touch it.", "Is a mushroom a plant?", "No. Plants feed on light, and mushrooms cannot. They are a kind of their own."),
   "uz": ("Zaharli qoʻziqorin", "Chiroyli, lekin zaharli. Unga tegilmaydi.", "Qoʻziqorin oʻsimlikmi?", "Yoʻq. Oʻsimlik yorugʻlikdan oziqlanadi, qoʻziqorin esa bunday qila olmaydi.")}),
  ("1f41e", 86, 86, 9, [], {
   "ru": ("Божья коровка", "Съедает вредных тлей и спасает растения.", "Почему она такая яркая?", "Цвет предупреждает птиц: не ешь меня, я горькая."),
   "en": ("Ladybird", "It eats greenfly and saves the plants.", "Why is it so bright?", "The colour warns birds: do not eat me, I taste bitter."),
   "uz": ("Xonqizi", "Zararli bitlarni yeb, oʻsimliklarni qutqaradi.", "Nega u juda yorqin?", "Rangi qushlarni ogohlantiradi: meni yema, men achchiqman.")}),
 ]},
 "sea": {"bg": "deep", "night": [], "things": [
  ("1f433", 27, 53, 40, [], {
   "ru": ("Кит", "Самое большое животное на Земле.", "Кит это рыба?", "Нет. Он дышит воздухом, как мы, и всплывает, чтобы вдохнуть."),
   "en": ("Whale", "The biggest animal on Earth.", "Is a whale a fish?", "No. It breathes air like us and comes up for a breath."),
   "uz": ("Kit", "Yerdagi eng katta hayvon.", "Kit baliqmi?", "Yoʻq. U bizdek havodan nafas oladi va nafas olish uchun suv yuziga chiqadi.")}),
  ("1f42c", 74, 47, 22, [], {
   "ru": ("Дельфин", "У каждого свой свист, как имя. Так они зовут друг друга.", "Как дельфин спит?", "Половина головы спит, а вторая следит, чтобы он вовремя вдохнул."),
   "en": ("Dolphin", "Each has its own whistle, like a name. That is how they call each other.", "How does a dolphin sleep?", "One half of its head sleeps while the other makes sure it breathes in time."),
   "uz": ("Delfin", "Har birining oʻz hushtagi bor, xuddi ismdek. Ular shunday chaqirishadi.", "Delfin qanday uxlaydi?", "Boshining yarmi uxlaydi, yarmi esa vaqtida nafas olishini kuzatadi.")}),
  ("1f41f", 55, 72, 16, [], {
   "ru": ("Рыба", "Дышит под водой жабрами.", "Рыбы спят?", "Да, только с открытыми глазами: у них нет век."),
   "en": ("Fish", "It breathes under water with gills.", "Do fish sleep?", "Yes, but with open eyes: they have no eyelids."),
   "uz": ("Baliq", "Suv ostida jabrasi bilan nafas oladi.", "Baliqlar uxlaydimi?", "Ha, faqat koʻzi ochiq: ularda qovoq yoʻq.")}),
  ("1fabc", 88, 72, 13, [], {
   "ru": ("Медуза", "Почти вся состоит из воды.", "Почему медузу не трогают?", "Её щупальца жгутся, как крапива."),
   "en": ("Jellyfish", "It is almost all water.", "Why should you not touch a jellyfish?", "Its tentacles sting like nettles."),
   "uz": ("Meduza", "Deyarli butunlay suvdan iborat.", "Nega meduzaga tegilmaydi?", "Uning paypaslagichlari qichitqi oʻtdek achitadi.")}),
  ("1f427", 86, 11, 14, [], {
   "ru": ("Пингвин", "Птица, которая не летает, а плавает.", "Как пингвины греются?", "Встают тесно вместе и по очереди греются в середине."),
   "en": ("Penguin", "A bird that does not fly but swims.", "How do penguins keep warm?", "They stand close together and take turns in the middle."),
   "uz": ("Pingvin", "Uchmaydigan, lekin suzadigan qush.", "Pingvinlar qanday isinadi?", "Zich turib olishadi va navbat bilan oʻrtada isinishadi.")}),
  ("1f6a2", 36, 13, 27, [], {
   "ru": ("Корабль", "Везёт людей и грузы через море.", "Почему железный корабль не тонет?", "Внутри он пустой, там воздух. Вода выталкивает его вверх."),
   "en": ("Ship", "It carries people and goods across the sea.", "Why does an iron ship not sink?", "It is hollow, with air inside. The water pushes it up."),
   "uz": ("Kema", "Odamlar va yuklarni dengizdan olib oʻtadi.", "Nega temir kema choʻkmaydi?", "Ichi boʻsh, u yerda havo bor. Suv uni yuqoriga itaradi.")}),
  ("2693", 70, 88, 11, [], {
   "ru": ("Якорь", "Держит корабль на месте.", "Как якорь держит такой большой корабль?", "Он цепляется за дно, а тяжёлая цепь лежит и не даёт сдвинуться."),
   "en": ("Anchor", "It keeps the ship in place.", "How can an anchor hold such a big ship?", "It hooks into the sea floor, and the heavy chain keeps it there."),
   "uz": ("Langar", "Kemani bir joyda ushlab turadi.", "Langar shunday katta kemani qanday ushlaydi?", "U dengiz tubiga ilinadi, ogʻir zanjir esa qimirlashga qoʻymaydi.")}),
 ]},
 "food": {"bg": "garden", "night": [], "things": [
  ("1f34e", 14, 34, 15, ["1f331", "1f333", "1f34e"], {
   "ru": ("Яблоко", "Внутри семечки. Из семечка может вырасти яблоня.", "Почему разрезанное яблоко темнеет?", "Его трогает воздух. Такое яблоко можно есть."),
   "en": ("Apple", "It has seeds inside. A seed can become an apple tree.", "Why does a cut apple turn brown?", "The air touches it. You can still eat it."),
   "uz": ("Olma", "Ichida urugʻi bor. Urugʻdan olma daraxti oʻsadi.", "Nega kesilgan olma qorayadi?", "Unga havo tegadi. Bunday olmani yesa boʻladi.")}),
  ("1f955", 34, 55, 13, [], {
   "ru": ("Морковь", "Это корень. Он растёт под землёй.", "Почему морковь оранжевая?", "В ней есть каротин. Он помогает глазам видеть в сумерках."),
   "en": ("Carrot", "It is a root. It grows under the ground.", "Why is a carrot orange?", "It has carotene inside. It helps your eyes see in dim light."),
   "uz": ("Sabzi", "Bu ildiz. U yer ostida oʻsadi.", "Nega sabzi toʻq sariq?", "Unda karotin bor. U koʻzga gʻira-shirada koʻrishga yordam beradi.")}),
  ("1f33d", 53, 50, 14, [], {
   "ru": ("Кукуруза", "Каждое зёрнышко это семечко.", "Как получается попкорн?", "В зёрнышке есть капелька воды. От жара она становится паром, и зёрнышко лопается."),
   "en": ("Corn", "Every kernel is a seed.", "How does popcorn pop?", "There is a drop of water in each kernel. Heat turns it into steam, and the kernel bursts."),
   "uz": ("Makkajoʻxori", "Har bir doni urugʻ.", "Popkorn qanday hosil boʻladi?", "Don ichida bir tomchi suv bor. Issiqda u bugʻga aylanadi va don yoriladi.")}),
  ("1f33e", 72, 55, 16, ["1f33e", "1f35e", "1f950"], {
   "ru": ("Пшеница", "Из её зёрен делают муку, а из муки хлеб.", "Почему хлеб мягкий, с дырочками?", "В тесте живут дрожжи. Они надувают пузырьки."),
   "en": ("Wheat", "Its grains become flour, and flour becomes bread.", "Why is bread soft and full of holes?", "Yeast lives in the dough. It blows little bubbles."),
   "uz": ("Bugʻdoy", "Donidan un, undan esa non qilinadi.", "Nega non yumshoq va teshik-teshik?", "Xamirda xamirturush yashaydi. U pufakchalar hosil qiladi.")}),
  ("1f345", 24, 80, 14, [], {
   "ru": ("Помидор", "Сначала зелёный, а потом краснеет.", "Помидор это овощ или ягода?", "Для повара овощ, а для учёного ягода: внутри у него семена."),
   "en": ("Tomato", "First it is green, then it turns red.", "Is a tomato a vegetable or a berry?", "For a cook it is a vegetable, for a scientist a berry: it has seeds inside."),
   "uz": ("Pomidor", "Avval yashil boʻladi, keyin qizaradi.", "Pomidor sabzavotmi yoki rezavor meva?", "Oshpaz uchun sabzavot, olim uchun rezavor meva: ichida urugʻi bor.")}),
  ("1f353", 44, 86, 12, [], {
   "ru": ("Клубника", "Её семечки сидят снаружи.", "Зачем клубника красная и сладкая?", "Чтобы птицы её заметили, съели и разнесли семечки."),
   "en": ("Strawberry", "Its seeds sit on the outside.", "Why is a strawberry red and sweet?", "So that birds notice it, eat it and carry the seeds away."),
   "uz": ("Qulupnay", "Urugʻlari tashqarisida turadi.", "Nega qulupnay qizil va shirin?", "Qushlar uni koʻrib yesin va urugʻini tarqatsin, deb.")}),
  ("1f41d", 87, 32, 12, ["1f33c", "1f41d", "1f34e"], {
   "ru": ("Пчела", "Собирает сладкий сок цветов и делает мёд.", "Зачем пчела летает с цветка на цветок?", "Она переносит пыльцу. Без этого не будет яблок и вишен."),
   "en": ("Bee", "It gathers sweet juice from flowers and makes honey.", "Why does a bee fly from flower to flower?", "It carries pollen. Without that there would be no apples or cherries."),
   "uz": ("Ari", "Gullarning shirin sharbatini yigʻib, asal qiladi.", "Nega ari guldan gulga uchadi?", "U changni tashiydi. Busiz olma ham, gilos ham boʻlmaydi.")}),
  ("1f349", 73, 84, 18, [], {
   "ru": ("Арбуз", "Лежит на земле и растёт на длинном стебле.", "Почему арбуз такой сочный?", "Он почти весь из воды. Её собирают корни глубоко в земле."),
   "en": ("Watermelon", "It lies on the ground and grows on a long stem.", "Why is a watermelon so juicy?", "It is almost all water. Its roots gather it deep in the ground."),
   "uz": ("Tarvuz", "Yerda yotadi va uzun palakda oʻsadi.", "Nega tarvuz sersuv?", "U deyarli butunlay suv. Suvni ildizlari yer tagidan yigʻadi.")}),
 ]},
 "africa": {"bg": "savanna", "night": ["1f981", "1f42f"], "things": [
  ("1f981", 16, 73, 22, [], {
   "ru": ("Лев", "Живёт большой семьёй. Она называется прайд.", "Зачем льву грива?", "С ней он кажется больше и страшнее."),
   "en": ("Lion", "It lives in a big family called a pride.", "Why does a lion have a mane?", "It makes him look bigger and more frightening."),
   "uz": ("Sher", "Katta oila boʻlib yashaydi. U prayd deyiladi.", "Sherga yol nega kerak?", "Yoli bilan u kattaroq va qoʻrqinchliroq koʻrinadi.")}),
  ("1f418", 37, 50, 29, [], {
   "ru": ("Слон", "Хоботом дышит, берёт ветки и набирает воду.", "Зачем слону большие уши?", "Он машет ими, как веером, и остывает."),
   "en": ("Elephant", "It breathes, picks up branches and draws water with its trunk.", "Why does an elephant have big ears?", "It waves them like a fan to cool down."),
   "uz": ("Fil", "Xartumi bilan nafas oladi, shox ushlaydi va suv tortadi.", "Filga katta quloq nega kerak?", "U quloqlarini yelpigʻichdek silkitib, salqinlaydi.")}),
  ("1f992", 61, 38, 27, [], {
   "ru": ("Жираф", "Самый высокий зверь: достанет до окна второго этажа.", "Зачем жирафу длинная шея?", "Чтобы есть листья на верхушках, где никто не достаёт."),
   "en": ("Giraffe", "The tallest animal: it could look into an upstairs window.", "Why does a giraffe have a long neck?", "To eat leaves at the top, where nobody else can reach."),
   "uz": ("Jirafa", "Eng baland hayvon: ikkinchi qavat derazasiga yetadi.", "Jirafaga uzun boʻyin nega kerak?", "Hech kim yetmaydigan balanddagi barglarni yeyish uchun.")}),
  ("1f993", 57, 76, 20, [], {
   "ru": ("Зебра", "У каждой свои полоски, одинаковых зебр нет.", "Зачем зебре полоски?", "Учёные думают, что полоски мешают мухам сесть."),
   "en": ("Zebra", "Each has its own stripes; no two are alike.", "Why does a zebra have stripes?", "Scientists think that stripes make it hard for flies to land."),
   "uz": ("Zebra", "Har birining chiziqlari oʻzgacha, bir xil zebra yoʻq.", "Zebraga chiziqlar nega kerak?", "Olimlar chiziqlar pashshalarning qoʻnishiga xalaqit beradi, deb oʻylashadi.")}),
  ("1f435", 90, 38, 15, [], {
   "ru": ("Обезьяна", "Берёт вещи и руками, и ногами.", "Зачем обезьяне хвост?", "Хвост помогает не упасть, когда она прыгает по веткам."),
   "en": ("Monkey", "It can hold things with its hands and its feet.", "Why does a monkey have a tail?", "The tail helps it not to fall when it jumps from branch to branch."),
   "uz": ("Maymun", "Narsalarni qoʻli bilan ham, oyogʻi bilan ham ushlaydi.", "Maymunga dum nega kerak?", "Shoxdan shoxga sakraganda dumi yiqilmaslikka yordam beradi.")}),
  ("1f42f", 84, 79, 21, [], {
   "ru": ("Тигр", "Любит воду и хорошо плавает.", "Почему тигр полосатый?", "В высокой траве полоски похожи на тени и прячут его."),
   "en": ("Tiger", "It likes water and swims well.", "Why is a tiger striped?", "In tall grass the stripes look like shadows and hide it."),
   "uz": ("Yoʻlbars", "Suvni yaxshi koʻradi va yaxshi suzadi.", "Nega yoʻlbars yoʻl-yoʻl?", "Baland oʻtda chiziqlar soyaga oʻxshaydi va uni yashiradi.")}),
  ("1f422", 36, 89, 12, [], {
   "ru": ("Черепаха", "Может прожить дольше ста лет.", "Может ли черепаха снять панцирь?", "Нет. Это её кости, панцирь растёт вместе с ней."),
   "en": ("Tortoise", "It can live for more than a hundred years.", "Can a tortoise take off its shell?", "No. The shell is part of its bones and grows with it."),
   "uz": ("Toshbaqa", "Yuz yildan ortiq yashashi mumkin.", "Toshbaqa kosasini yecha oladimi?", "Yoʻq. Bu uning suyagi, kosasi oʻzi bilan birga oʻsadi.")}),
 ]},
}

TITLES = {
 "ru": {"farm": "Ферма", "forest": "Лес", "sea": "Море", "food": "Откуда еда", "africa": "Жаркие страны", "film": "Мультфильмы", "numword": "Числа словами", "pen": "Прописи"},
 "en": {"farm": "The farm", "forest": "The forest", "sea": "The sea", "food": "Where food comes from", "africa": "Hot countries", "film": "Films", "numword": "Numbers in words", "pen": "Handwriting"},
 "uz": {"farm": "Ferma", "forest": "Oʻrmon", "sea": "Dengiz", "food": "Ovqat qayerdan", "africa": "Issiq oʻlkalar", "film": "Multfilmlar", "numword": "Sonlar soʻz bilan", "pen": "Husnixat"},
}


def page_text(lang):
    """{page: {picture: {name, fact, q, a}}}"""
    return {p: {t[0]: dict(zip(("name", "fact", "q", "a"), t[5][lang])) for t in v["things"]} for p, v in PAGES.items()}


def page_layout():
    return {p: {"bg": v["bg"], "night": v["night"], "still": v.get("still", []), "things": [{"id": t[0], "x": t[1], "y": t[2], "w": t[3], "chain": t[4]} for t in v["things"]]} for p, v in PAGES.items()}
