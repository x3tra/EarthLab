// UI phrases for the shared header, planner and price table.
(() => {
  const phrases = `
Language|Язык|Til
Theme|Тема|Mavzu
System theme|Системная тема|Tizim mavzusi
Light|Светлая|Yorugʻ
Dark|Тёмная|Qorongʻi
EarthLab home|Главная EarthLab|EarthLab bosh sahifasi
Main navigation|Главное меню|Asosiy menyu
Field planner|Планировщик поля|Dala rejalashtirgichi
Crop prices|Цены на культуры|Ekin narxlari
Downloads|Загрузки|Yuklamalar
Saved fields|Сохранённые поля|Saqlangan dalalar
How it works|Как это работает|Bu qanday ishlaydi
Draw a field and download its data, or open the pilot for an instant analysis.|Нарисуйте границы поля и загрузите данные или откройте готовый пример анализа.|Dala chegarasini chizing va maʼlumotlarni yuklab oling yoki tayyor tahlil namunasini oching.
Open pilot example|Открыть пример|Namunani ochish
Draw field|Нарисовать поле|Dalani chizish
Draw your field|Нарисуйте своё поле|Dalangizni chizing
Uzbekistan|Узбекистан|Oʻzbekiston
Field quality map|Карта пригодности поля|Dalaning yaroqlilik xaritasi
Field boundary map|Карта границ поля|Dala chegarasi xaritasi
Map layer|Слой карты|Xarita qatlami
Image month|Месяц съёмки|Tasvir oyi
Download Sentinel-2|Загрузить снимки Sentinel-2|Sentinel-2 tasvirlarini yuklash
Scenario map|Карта сценария|Ssenariy xaritasi
Change from baseline|Изменение относительно исходных значений|Boshlangʻich qiymatdan farq
Scenario values|Значения сценария|Ssenariy qiymatlari
Unchanged|Без изменений|Oʻzgarishsiz
Satellite|Спутник|Sunʼiy yoʻldosh
Satellite · Esri|Спутник · Esri|Sunʼiy yoʻldosh · Esri
Expand map|Развернуть карту|Xaritani kengaytirish
Center field|Показать поле по центру|Dalani markazga olish
Zoom in|Приблизить|Kattalashtirish
Zoom out|Отдалить|Kichraytirish
Cancel|Отмена|Bekor qilish
Undo corner|Удалить последнюю точку|Oxirgi nuqtani olib tashlash
Finish field|Завершить контур|Chegarani yakunlash
Save|Сохранить|Saqlash
Planting inputs|Параметры посева|Ekish parametrlari
Pilot|Пример|Namuna
Historical season|Исторический сезон|Tarixiy mavsum
Irrigation for this crop cycle (optional)|Полив за цикл выращивания (необязательно)|Yetishtirish davridagi sugʻorish (ixtiyoriy)
Unknown|Неизвестно|Nomaʼlum
Unavailable|Недоступно|Mavjud emas
Rank a rain-only scenario when irrigation is unknown|Если объём полива неизвестен, сравнить культуры без полива|Sugʻorish hajmi nomaʼlum boʻlsa, ekinlarni sugʻorishsiz taqqoslash
Sample economics|Пример экономического расчёта|Iqtisodiy hisob-kitob namunasi
Laboratory salinity (ECe)|Лабораторное засоление (ECe)|Laboratoriya shoʻrlanishi (ECe)
No lab result|Нет анализа|Laboratoriya natijasi yoʻq
The GIS estimate is used unless a verified laboratory result is entered.|Если лабораторного анализа нет, в расчёт берётся оценка по ГИС.|Tasdiqlangan laboratoriya natijasi kiritilmasa, GIS bahosi qoʻllanadi.
GIS estimate|Оценка по ГИС|GIS bahosi
GIS salinity unavailable for this field.|Оценка засолённости по ГИС для этого поля недоступна.|Bu dala uchun shoʻrlanish boʻyicha GIS bahosi mavjud emas.
The GIS layer estimates topsoil ECe (0–30 cm) for 2024 on a 1 km grid. It provides a field-average screening value.|Слой ГИС даёт оценку ECe верхнего слоя почвы (0–30 см) за 2024 год на сетке 1 км. Для расчёта берётся среднее по полю.|GIS qatlami 2024-yil uchun 1 km panjarada ustki tuproq ECe qiymatini (0–30 sm) baholaydi. Hisobda dala boʻyicha oʻrtacha qiymat olinadi.
For a laboratory override, enter a root-zone result in dS/m and select Saturated paste extract (ECe).|Чтобы использовать лабораторные данные, введите ECe корневой зоны в дС/м и выберите «Вытяжка из насыщенной пасты (ECe)».|Laboratoriya maʼlumotidan foydalanish uchun ildiz zonasi ECe qiymatini dS/m da kiriting va «Toʻyingan pasta ekstrakti (ECe)»ni tanlang.
Correct the soil salinity in Planting inputs.|Исправьте значение засолённости в параметрах посева.|Ekish parametrlarida tuproq shoʻrlanishi qiymatini tuzating.
Cash budget|Доступный бюджет|Mavjud byudjet
Soil salinity (ECe)|Засолённость почвы (ECe)|Tuproq shoʻrlanishi (ECe)
About soil salinity|О засолённости почвы|Tuproq shoʻrlanishi haqida
Salinity test method|Метод измерения засолённости|Shoʻrlanishni oʻlchash usuli
Saturated paste extract (ECe)|Вытяжка из насыщенной пасты (ECe)|Toʻyingan pasta ekstrakti (ECe)
Fictional economics demo|Пример расчёта с условными данными|Shartli maʼlumotlar bilan hisoblash namunasi
Download field report|Скачать отчёт по полю|Dala hisobotini yuklab olish
Available crops|Доступные культуры|Mavjud ekinlar
Select all ready|Выбрать все доступные|Barcha mavjudlarini tanlash
Crop choices|Выбор культур|Ekinlarni tanlash
Species-level screening|Оценка на уровне вида|Tur darajasida baholash
Download field data|Загрузить данные поля|Dala maʼlumotlarini yuklash
Select Download field data to start collection.|Нажмите «Загрузить данные поля», чтобы начать сбор.|Yigʻishni boshlash uchun «Dala maʼlumotlarini yuklash» tugmasini bosing.
Select Download field data to collect all listed seasons.|Нажмите «Загрузить данные поля», чтобы собрать данные за все сезоны из списка.|Roʻyxatdagi barcha mavsumlar uchun «Dala maʼlumotlarini yuklash» tugmasini bosing.
Analyze field|Анализировать поле|Dalani tahlil qilish
Field snapshot|Сводка по полю|Dala haqida qisqacha
Data sources|Источники данных|Maʼlumot manbalari
← Edit field|← Редактировать поле|← Dalani tahrirlash
Crop suitability|Пригодность для культур|Ekinlar uchun yaroqlilik
Download analysis|Скачать анализ|Tahlilni yuklab olish
Compare crops|Сравнение культур|Ekinlarni taqqoslash
Compare by|Критерий сравнения|Taqqoslash mezoni
Best growing conditions|Лучшие условия выращивания|Eng yaxshi yetishtirish sharoitlari
Lowest seasonal water demand|Наименьшая сезонная потребность в воде|Eng kam mavsumiy suv talabi
Economic benefit|Экономическая выгода|Iqtisodiy foyda
Economic basis|Основа экономического расчёта|Iqtisodiy hisob asosi
My sale and cost scenario|Мой сценарий цены и затрат|Mening narx va xarajat ssenariyim
Historical case margins|Маржа исторических примеров|Tarixiy misollardagi marja
Price benchmarks are market references. Historical margins use their original case sale prices, not these benchmarks.|Цены — рыночные ориентиры. Историческая маржа использует исходные цены продажи из соответствующих примеров, а не эти ориентиры.|Narxlar bozor moʻljallaridir. Tarixiy marja bu moʻljallar emas, har bir misolning asl sotuv narxiga asoslanadi.
Crop comparison table|Таблица сравнения культур|Ekinlarni taqqoslash jadvali
Suitability (0–100)|Пригодность (0–100)|Yaroqlilik (0–100)
Seasonal water (m³/ha)|Вода за сезон (м³/га)|Mavsumiy suv (m³/ga)
Price benchmark (UZS/t)|Ориентир цены (сум/т)|Narx moʻljali (soʻm/t)
Historical margin (UZS/ha)|Историческая маржа (сум/га)|Tarixiy marja (soʻm/ga)
Scenario margin (UZS/ha)|Маржа сценария (сум/га)|Ssenariy marjasi (soʻm/ga)
Sparse sample|Малая выборка|Kichik tanlanma
Higher historical screening score first. Not a yield forecast.|Сначала более высокая историческая оценка пригодности. Это не прогноз урожая.|Avval yuqori tarixiy yaroqlilik bahosi. Bu hosil bashorati emas.
Higher screening score first. Scored factors differ; results are not directly comparable.|Сначала более высокая оценка. Наборы оценённых факторов различаются; прямое сравнение ограничено.|Avval yuqori baho. Baholangan omillar farq qiladi; natijalarni bevosita taqqoslash cheklangan.
Lowest modelled total seasonal water demand first. Reference-only values are not ranked.|Сначала минимальная расчётная потребность в воде за сезон. Только справочные диапазоны не участвуют в ранжировании.|Avval eng kam hisoblangan mavsumiy suv talabi. Faqat maʼlumotnoma qiymatlari reytingga kirmaydi.
No modelled water estimates. Ranking uses the midpoint of the seasonal reference range, not field-specific demand.|Нет расчётных оценок воды. Сравнение по середине справочного сезонного диапазона, а не по потребности конкретного поля.|Suvning hisoblangan bahosi yoʻq. Taqqoslash dala talabi emas, mavsumiy maʼlumotnoma oraligʻi oʻrtasiga asoslanadi.
Historical margins use each case’s original price, yield and costs. Years and locations differ; these are not current profit forecasts.|Историческая маржа использует исходные цены, урожайность и затраты каждого примера. Годы и регионы различаются; это не прогноз текущей прибыли.|Tarixiy marja har bir misolning asl narxi, hosili va xarajatiga asoslanadi. Yil va joylar farq qiladi; bu joriy foyda bashorati emas.
Scenario margin = yield × sale price − variable costs. Open crop cards to enter costs and verify yield and price. Incomplete scenarios are unranked.|Маржа сценария = урожайность × цена продажи − переменные затраты. Откройте карточки культур, введите затраты и проверьте урожайность и цену. Неполные сценарии не ранжируются.|Ssenariy marjasi = hosildorlik × sotuv narxi − oʻzgaruvchan xarajatlar. Ekin kartalarida xarajat kiriting, hosil va narxni tekshiring. Toʻliq boʻlmagan ssenariylar baholanmaydi.
Verify reference yield and sale price; enter your current variable costs. No cost is assumed.|Проверьте справочную урожайность и цену продажи; введите текущие переменные затраты. Затраты не подставляются автоматически.|Maʼlumotnoma hosildorligi va sotuv narxini tekshiring; joriy oʻzgaruvchan xarajatlarni kiriting. Xarajat avtomatik kiritilmaydi.
Not ranked|Без ранга|Reytingga kirmaydi
Modelled demand|Расчётная потребность|Hisoblangan talab
Reference range|Справочный диапазон|Maʼlumotnoma oraligʻi
Wholesale scenario|Оптовый ориентир|Ulgurji narx moʻljali
Regional market median|Медиана региональных рынков|Hududiy bozor medianasi
Producer price median|Медиана цен производителей|Ishlab chiqaruvchi narxlari medianasi
Dry beans|Сухая фасоль|Quruq loviya
Scenario margin|Маржа сценария|Ssenariy marjasi
Insufficient data for this comparison|Недостаточно данных для сравнения|Taqqoslash uchun maʼlumot yetarli emas
Highest historical case margin|Наибольшая историческая маржа|Eng yuqori tarixiy marja
Highest scenario margin|Наибольшая маржа сценария|Eng yuqori ssenariy marjasi
All suitability factors|Все факторы пригодности|Yaroqlilikning barcha omillari
Edit inputs|Изменить параметры|Parametrlarni oʻzgartirish
Illustrative crop comparison|Пример сравнения культур|Ekinlarni taqqoslash namunasi
Yield & price scenario|Сценарий урожайности и цены|Hosildorlik va narx ssenariysi
Downside|Неблагоприятный|Salbiy
Base case|Базовый|Asosiy
Upside|Благоприятный|Ijobiy
Research preview · Field conditions need local verification.|Исследовательская версия · Условия поля нужно уточнять на месте.|Tadqiqot versiyasi · Dala sharoitlarini joyida aniqlash kerak.
What if?|Что если?|Agar shunday boʻlsa-chi?
Add factor|Добавить фактор|Omil qoʻshish
Reset scenario|Сбросить сценарий|Ssenariyni tiklash
Factor|Фактор|Omil
Remove factor|Убрать фактор|Omilni olib tashlash
Close|Закрыть|Yopish
GAEZ soil reference (optional)|Оценка почвенных свойств GAEZ (необязательно)|GAEZ tuproq xossalarini baholash (ixtiyoriy)
Not selected|Не выбрано|Tanlanmagan
Rain-fed · low inputs|Без полива · низкий уровень затрат|Lalmi · past agrotexnika darajasi
Rain-fed · intermediate inputs|Без полива · средний уровень затрат|Lalmi · oʻrta agrotexnika darajasi
Rain-fed · high inputs|Без полива · высокий уровень затрат|Lalmi · yuqori agrotexnika darajasi
Gravity irrigation · intermediate inputs|Поверхностный полив · средний уровень затрат|Yer usti sugʻorish · oʻrta agrotexnika darajasi
Gravity irrigation · high inputs|Поверхностный полив · высокий уровень затрат|Yer usti sugʻorish · yuqori agrotexnika darajasi
Sprinkler · low inputs|Дождевание · низкий уровень затрат|Yomgʻirlatib sugʻorish · past agrotexnika darajasi
Sprinkler · intermediate inputs|Дождевание · средний уровень затрат|Yomgʻirlatib sugʻorish · oʻrta agrotexnika darajasi
Sprinkler · high inputs|Дождевание · высокий уровень затрат|Yomgʻirlatib sugʻorish · yuqori agrotexnika darajasi
Drip · intermediate inputs|Капельный полив · средний уровень затрат|Tomchilatib sugʻorish · oʻrta agrotexnika darajasi
Drip · high inputs|Капельный полив · высокий уровень затрат|Tomchilatib sugʻorish · yuqori agrotexnika darajasi
Topsoil coarse fragments (GAEZ reference)|Крупные обломки верхнего слоя (GAEZ)|Ustki tuproq yirik bo‘laklari (GAEZ)
Topsoil fertility (GAEZ reference)|Плодородие верхнего слоя (GAEZ)|Ustki tuproq unumdorligi (GAEZ)
Conditional topsoil attribute screening only; not a full SQ1 or SQ2 assessment.|Частичная условная оценка верхнего слоя; не полный расчёт SQ1 или SQ2.|Ustki qatlamning shartli qisman bahosi; toʻliq SQ1 yoki SQ2 bahosi emas.
No verified GAEZ row for this crop and water system.|Нет подтверждённой строки GAEZ для этой культуры и способа полива.|Bu ekin va sugʻorish usuli uchun tasdiqlangan GAEZ qatori yoʻq.
The GAEZ reference does not match the scenario irrigation amount.|Режим GAEZ не соответствует объёму полива в сценарии.|GAEZ rejimi ssenariydagi sugʻorish hajmiga mos emas.
Required topsoil data or a verified rating is missing; check SoilGrids coverage and table range.|Не хватает данных верхнего слоя или подтверждённой оценки; проверьте покрытие SoilGrids и диапазон таблицы.|Ustki qatlam maʼlumotlari yoki tasdiqlangan baho yetishmaydi; SoilGrids qamrovi va jadval oraligʻini tekshiring.
Verified GAEZ topsoil fertility reference data|Подтверждённые данные GAEZ о плодородии верхнего слоя|GAEZ ustki qatlam unumdorligi maʼlumotlari
Soil salinity|Засолённость почвы|Tuproq shoʻrlanishi
Soil organic carbon|Органический углерод почвы|Tuproqdagi organik uglerod
Cation exchange capacity|Ёмкость катионного обмена|Kation almashinish sig‘imi
Coarse fragments|Крупные фрагменты почвы|Tuproqdagi yirik bo‘laklar
Water retention difference|Разность водоудержания|Suv tutish farqi
Retention of nutrient cations at pH 7 in 0–30 cm. This does not measure available NPK.|Характеризует удержание катионов при pH 7 в слое 0–30 см. По этому показателю нельзя определить доступные NPK.|0–30 sm qatlamda pH 7 da kationlarni ushlash qobiliyati. O‘zlashtiriladigan NPK miqdorini ko‘rsatmaydi.
Volume share in 0–30 cm. Effective rooting depth remains unknown.|Доля по объёму в слое 0–30 см. Доступная корням глубина неизвестна.|0–30 sm qatlamdagi hajm ulushi. Ildizlar uchun mavjud chuqurlik noma’lum.
Between 33 and 1500 kPa in 0–30 cm. Current water storage is unknown.|Для 33 и 1500 кПа в слое 0–30 см. Текущий запас воды неизвестен.|0–30 sm qatlamda 33 va 1500 kPa orasidagi farq. Joriy suv zaxirasi noma’lum.
Total nitrogen|Общий азот|Umumiy azot
Estimated|Оценка по данным карты|Xarita boʻyicha baho
Context|Справочные данные|Maʼlumot uchun
Bare/sparse vegetation|Голая поверхность или редкая растительность|Ochiq yer yoki siyrak oʻsimlik
Very low organic carbon (below 2 g/kg in 0–30 cm). Irrigation alone does not address soil fertility.|Очень низкое содержание органического углерода в слое 0–30 см (ниже 2 г/кг). Полив сам по себе не повышает плодородие почвы.|0–30 sm qatlamda organik uglerod juda kam (2 g/kg dan past). Sugʻorishning oʻzi tuproq unumdorligini oshirmaydi.
SoilGrids estimate for 0–30 cm.|Оценка SoilGrids для слоя 0–30 см.|0–30 sm qatlam uchun SoilGrids bahosi.
Total nitrogen in 0–30 cm. Available nitrogen requires a soil test.|Общий азот в слое 0–30 см. Для определения доступного азота нужен анализ почвы.|0–30 sm qatlamdagi umumiy azot. Oʻsimlik oʻzlashtira oladigan azot uchun tuproq tahlili kerak.
nutrient indicator|показатель плодородия|unumdorlik ko‘rsatkichi
Field unavailable in this scenario|Участок недоступен в этом сценарии|Bu ssenariyda dala mavjud emas
Preliminary|Предварительная оценка|Dastlabki baho
site suitability unverified|пригодность участка не подтверждена|dala yaroqliligi tasdiqlanmagan
Highest preliminary fit|Наивысшая предварительная оценка|Eng yuqori dastlabki baho
Bare or sparse cover mapped. Suitability for cultivation is unverified.|На карте голая поверхность или редкая растительность. Пригодность для посевов не подтверждена.|Xaritada ochiq yer yoki siyrak oʻsimlik. Ekin ekishga yaroqlilik tasdiqlanmagan.
Bare or sparse cover mapped. Suitability for cultivation is unverified. Check rooting depth, water retention, drainage, root-zone salinity and available nutrients on site.|На карте голая поверхность или редкая растительность. Пригодность для посевов не подтверждена. На участке нужно проверить глубину корнеобитаемого слоя, влагоёмкость, дренаж, засоление и доступные питательные вещества.|Xaritada ochiq yer yoki siyrak oʻsimlik. Ekin ekishga yaroqlilik tasdiqlanmagan. Ildiz qatlami chuqurligi, nam saqlash qobiliyati, drenaj, shoʻrlanish va oʻzlashtiriladigan oziqa moddalarini dalada tekshiring.
Land availability|Доступность участка|Dalaning mavjudligi
Use 0 to assume the field is unavailable or 1 to assume it is available.|0 — участок недоступен, 1 — участок доступен.|0 — dala mavjud emas, 1 — dala mavjud.
Check your plan|Проверьте параметры|Parametrlarni tekshiring
Save field|Сохранить поле|Dalani saqlash
Field name|Название поля|Dala nomi
This browser will keep the boundary and planting inputs. Avoid sensitive information on shared devices.|Границы и параметры посева сохраняются в этом браузере. На общих устройствах не вводите конфиденциальные данные.|Chegara va ekish parametrlari shu brauzerda saqlanadi. Umumiy qurilmalarda maxfiy maʼlumotlarni kiritmang.
Open a plan saved in this browser.|Откройте план, сохранённый в этом браузере.|Bu brauzerda saqlangan rejani oching.
Start with the saved Urgench example or select Draw field, tap at least three corners, finish and name the field. Select Download field data to collect all listed seasons. Drag or zoom to move around Uzbekistan.|Откройте готовый пример из Ургенча или нажмите «Нарисовать поле», отметьте минимум три точки, завершите контур и назовите поле. Чтобы собрать данные за все сезоны из списка, нажмите «Загрузить данные поля». Карту можно перемещать и масштабировать.|Urganch namunasini oching yoki «Dalani chizish» tugmasini bosib, kamida uchta nuqtani belgilang, chegarani yakunlang va dalaga nom bering. Roʻyxatdagi barcha mavsumlar uchun «Dala maʼlumotlarini yuklash» tugmasini bosing. Xaritani siljitish va masshtabini oʻzgartirish mumkin.
Choose a completed season and select Analyze field. Irrigation is optional. Save keeps a copy in this browser.|Выберите завершённый сезон и нажмите «Анализировать поле». Объём полива можно оставить пустым. Кнопка «Сохранить» оставляет копию в этом браузере.|Tugagan mavsumni tanlab «Dalani tahlil qilish» tugmasini bosing. Sugʻorish hajmini kiritish ixtiyoriy. «Saqlash» tugmasi nusxani shu brauzerda saqlaydi.
Only crops with reviewed data and a planting scenario are selectable. Open unavailable crops to see missing evidence. The separate economics demo uses fictional values.|Выбрать можно культуры с проверенными данными и сценарием посева. Откройте недоступную культуру, чтобы узнать, каких данных не хватает. В примере экономического расчёта используются условные значения.|Tekshirilgan maʼlumot va ekish ssenariysi bor ekinlarni tanlash mumkin. Qaysi maʼlumotlar yetishmasligini koʻrish uchun mavjud boʻlmagan ekinni oching. Iqtisodiy misolda shartli qiymatlar ishlatilgan.
Use the layer menu to switch between satellite imagery and OpenStreetMap streets. Live maps request the visible area from the selected provider.|В меню слоёв можно переключаться между спутниковыми снимками и картой OpenStreetMap. Видимая область загружается у выбранного поставщика.|Qatlamlar menyusida sunʼiy yoʻldosh tasviri va OpenStreetMap xaritasi oʻrtasida almashing. Koʻrinib turgan hudud tanlangan provayderdan yuklanadi.
No downloads yet. Draw and name a field, then select Download field data.|Загрузок пока нет. Нарисуйте и назовите поле, затем нажмите «Загрузить данные поля».|Hali yuklamalar yoʻq. Dalani chizing, nom bering va «Dala maʼlumotlarini yuklash» tugmasini bosing.
Field opened from Downloads.|Поле открыто из загрузок.|Dala yuklamalardan ochildi.
Collecting field data… Manage it in Downloads.|Идёт сбор данных поля. Управление в разделе «Загрузки».|Dala maʼlumotlari yigʻilmoqda. «Yuklamalar» boʻlimida boshqaring.
Field data for all seasons is saved on the server.|Данные поля за все сезоны сохранены на сервере.|Barcha mavsumlar uchun dala maʼlumotlari serverda saqlandi.
Collection paused. Continue in Downloads.|Сбор приостановлен. Продолжить можно в разделе «Загрузки».|Yigʻish toʻxtatildi. «Yuklamalar» boʻlimida davom ettiring.
Collection failed. You can retry collection.|Не удалось собрать данные. Можно повторить загрузку.|Maʼlumotlar yigʻilmadi. Yuklashni qayta boshlashingiz mumkin.
Crop|Культура|Ekin
All crops|Все культуры|Barcha ekinlar
Sale month|Месяц продажи|Sotuv oyi
Download all months|Скачать данные за все месяцы|Barcha oylar maʼlumotlarini yuklab olish
Loading prices|Загрузка цен|Narxlar yuklanmoqda
Source and market|Источник и рынок|Manba va bozor
Years|Годы|Yillar
Low|Низкая|Past
Base|Базовая|Asosiy
High|Высокая|Yuqori
Chickpeas and beans|Нут и фасоль|Noʻxat va loviya
Wheat exchange quotes|Биржевые котировки пшеницы|Bugʻdoyning birja kotirovkalari
Historical prices by sale month in nominal UZS per tonne. The base is the median of monthly averages across the listed years. Low and high values require at least three years.|Исторические цены по месяцам продажи в номинальных сумах за тонну. Базовая цена — медиана среднемесячных цен за указанные годы. Для низкой и высокой оценки нужны данные минимум за три года.|Sotuv oyi boʻyicha tarixiy narxlar, tonnasiga nominal soʻmda. Asosiy narx — koʻrsatilgan yillardagi oylik oʻrtacha narxlarning medianasi. Past va yuqori baho uchun kamida uch yillik maʼlumot kerak.
FAOSTAT reports national producer prices. Carrot, cucumber and onion use broader commodity groups. SIAT reports Khorezm market prices. Farm revenue depends on grade, delivery terms and selling costs.|FAOSTAT публикует национальные цены производителей. Морковь, огурцы и лук представлены более широкими товарными группами. SIAT публикует рыночные цены Хорезма. Выручка зависит от качества продукции, условий поставки и затрат на продажу.|FAOSTAT mamlakat boʻyicha ishlab chiqaruvchi narxlarini eʼlon qiladi. Sabzi, bodring va piyoz kengroq tovar guruhlari tarkibida berilgan. SIAT Xorazm bozor narxlarini eʼlon qiladi. Tushum mahsulot sifati, yetkazib berish shartlari va sotish xarajatlariga bogʻliq.
Monthly farm prices are unavailable. For Khorezm market comparisons, see cabbage and garlic in the table. These crops have their own prices.|Помесячные цены хозяйств недоступны. Для сравнения рыночных цен Хорезма в таблице приведены капуста и чеснок. Для них указаны собственные цены.|Xoʻjaliklarning oylik narxlari mavjud emas. Xorazm bozori bilan taqqoslash uchun jadvaldagi karam va sarimsoq narxlariga qarang. Bu ekinlar uchun oʻz narxlari berilgan.
SIAT · Khorezm|SIAT · Хорезм|SIAT · Xorazm
FAOSTAT · Producer prices|FAOSTAT · Цены производителей|FAOSTAT · Ishlab chiqaruvchi narxlari
FAOSTAT · Uzbekistan producers|FAOSTAT · Производители Узбекистана|FAOSTAT · Oʻzbekiston ishlab chiqaruvchilari
SIAT · Khorezm markets|SIAT · Рынки Хорезма|SIAT · Xorazm bozorlari
No comparable prices|Нет сопоставимых цен|Taqqoslanadigan narxlar yoʻq
Could not load prices. Reload the page.|Не удалось загрузить цены. Обновите страницу.|Narxlarni yuklab boʻlmadi. Sahifani yangilang.
Economics|Экономика|Iqtisodiy hisob
Sample yield and costs|Пример урожайности и затрат|Hosildorlik va xarajat namunasi
Historical case|Исторический пример|Tarixiy misol
Scenario inputs|Параметры сценария|Ssenariy parametrlari
Yield|Урожайность|Hosildorlik
Case price|Цена в примере|Misoldagi narx
Production cost|Производственные затраты|Ishlab chiqarish xarajati
Field cost|Затраты на поле|Dala boʻyicha xarajat
Expected revenue|Ожидаемая выручка|Kutilayotgan tushum
Gross margin|Валовая маржа|Yalpi marja
Revenue less costs|Выручка за вычетом затрат|Tushumdan xarajatlar ayirmasi
Downside yield loss|Потери урожая в неблагоприятном сценарии|Salbiy ssenariyda hosil yoʻqotilishi
Downside revenue loss|Потери выручки в неблагоприятном сценарии|Salbiy ssenariyda tushum yoʻqotilishi
Yield (t/ha)|Урожайность (т/га)|Hosildorlik (t/ga)
Sale price (UZS/t)|Цена продажи (сум/т)|Sotuv narxi (soʻm/t)
Variable cost (UZS/ha)|Переменные затраты (сум/га)|Oʻzgaruvchan xarajat (soʻm/ga)
Conditions & sources|Условия и источники|Sharoitlar va manbalar
Insufficient field data|Недостаточно данных о поле|Dala maʼlumotlari yetarli emas
Calculating scenario…|Расчёт сценария…|Ssenariy hisoblanmoqda…
Loading map layer…|Загрузка слоя карты…|Xarita qatlami yuklanmoqda…
Updating map…|Обновление карты…|Xarita yangilanmoqda…
Deleting field data…|Данные поля удаляются…|Dala maʼlumotlari oʻchirilmoqda…
All seasons downloaded|Все сезоны загружены|Barcha mavsumlar yuklandi
Checking downloaded seasons…|Проверяем загруженные сезоны…|Yuklangan mavsumlar tekshirilmoqda…
Could not confirm collection. Check Downloads or retry.|Не удалось проверить загрузку. Откройте «Загрузки» или повторите попытку.|Yuklash holatini tekshirib boʻlmadi. «Yuklamalar» boʻlimini oching yoki qayta urinib koʻring.
Pausing after the current request…|Сбор остановится после текущего запроса…|Joriy soʻrov tugagach yigʻish toʻxtatiladi…
Some seasonal data is unavailable. You can retry collection.|Часть сезонных данных недоступна. Можно повторить загрузку.|Ayrim mavsumiy maʼlumotlar mavjud emas. Yuklashni qayta boshlashingiz mumkin.
Collection interrupted. You can retry collection.|Сбор данных прерван. Можно повторить загрузку.|Maʼlumot yigʻish uzildi. Yuklashni qayta boshlashingiz mumkin.
Pilot data is included. Select Analyze field.|Данные примера уже доступны. Нажмите «Анализировать поле».|Namuna maʼlumotlari mavjud. «Dalani tahlil qilish» tugmasini bosing.
Starting collection…|Начинается сбор данных…|Maʼlumot yigʻish boshlanmoqda…
View field map|Открыть карту поля|Dala xaritasini ochish
View downloaded data|Просмотреть загруженные данные|Yuklangan maʼlumotlarni koʻrish
View|Просмотр|Koʻrish
Pause|Приостановить|Toʻxtatib turish
Continue|Продолжить|Davom ettirish
Delete|Удалить|Oʻchirish
wheat|Пшеница|Bugʻdoy
barley|Ячмень|Arpa
rice|Рис|Sholi
maize|Кукуруза|Makkajoʻxori
cotton|Хлопчатник|Gʻoʻza
sesame|Кунжут|Kunjut
tomato|Томат|Pomidor
potato|Картофель|Kartoshka
carrot|Морковь|Sabzi
onion|Лук|Piyoz
cabbage|Капуста|Karam
garlic|Чеснок|Sarimsoq
cucumber|Огурец|Bodring
chickpea|Нут|Noʻxat
common bean|Фасоль|Loviya
soybean|Соя|Soya
sunflower|Подсолнечник|Kungaboqar
groundnut|Арахис|Yeryongʻoq
sugar beet|Сахарная свёкла|Qand lavlagi
Land cover|Наземный покров|Yer qoplami
Topsoil pH|pH верхнего слоя почвы|Tuproq ustki qatlamining pH qiymati
Mean temp.|Средняя температура|Oʻrtacha harorat
Precipitation|Осадки|Yogʻin
temperature|температура|harorat
water|вода|suv
texture|механический состав|mexanik tarkib
salinity|засолённость|shoʻrlanish
Not ready|Нет данных для оценки|Baholash uchun maʼlumot yoʻq
Missing|Недостающие данные|Yetishmayotgan maʼlumotlar
Limiting factor|Ограничивающий фактор|Cheklovchi omil
Highest model fit|Наивысшая пригодность по модели|Model boʻyicha eng yuqori yaroqlilik
Highest scenario fit|Наивысшая пригодность в сценарии|Ssenariyda eng yuqori yaroqlilik
No match in the screening range|Нет подходящих культур по расчёту|Hisob boʻyicha mos ekin topilmadi
Rain-only gap|Дефицит воды без полива|Sugʻorishsiz suv tanqisligi
Gross water gap|Общий дефицит воды|Umumiy suv tanqisligi
Water gap unavailable|Дефицит воды не рассчитан|Suv tanqisligi hisoblanmagan
Water demand unavailable. Daily radiation and temperature are required.|Потребность в воде не рассчитана. Нужны суточные данные о солнечной радиации и температуре.|Suvga talab hisoblanmagan. Kunlik quyosh radiatsiyasi va harorat maʼlumotlari kerak.
Water score uses the seasonal reference range (complete radiation estimate unavailable).|Оценка воды опирается на справочный диапазон за сезон. Данных для полного расчёта по радиации нет.|Suv bahosi mavsumiy maʼlumotnoma oraligʻiga asoslanadi. Radiatsiya boʻyicha toʻliq hisob uchun maʼlumot yetarli emas.
Download field data or choose a completed season. Missing observations are listed below.|Загрузите данные поля или выберите завершённый сезон. Ниже перечислены недостающие наблюдения.|Dala maʼlumotlarini yuklang yoki tugagan mavsumni tanlang. Yetishmayotgan kuzatuvlar quyida keltirilgan.
SoilGrids pH in water|pH в воде по SoilGrids|SoilGrids boʻyicha suvdagi pH
Oct|Окт.|Okt.
Sep|Сен.|Sen.
Alternative|Альтернатива|Muqobil
suitable|Пригодно|Yaroqli
unsuitable|Непригодно|Yaroqsiz
insufficient evidence|Недостаточно данных|Maʼlumot yetarli emas
`
  const dictionary = new Map(phrases.trim().split('\n').map(line => {
    const [english, russian, uzbek] = line.split('|')
    return [english, {ru: russian, uz: uzbek}]
  }))
  for (let month = 0; month < 12; month++) {
    const date = new Date(2000, month, 1)
    const name = locale => date.toLocaleString(locale, {month: 'long'})
    dictionary.set(name('en-GB'), {ru: name('ru'), uz: name('uz-Latn')})
  }

  const translate = (text, language) => {
    if (language === 'en') return text
    const key = text.trim()
    const phrase = dictionary.get(key) ?? dictionary.get(key.toLowerCase().replaceAll('_', ' '))
    if (phrase?.[language]) return text.replace(key, () => phrase[language])
    const count = /^(\d+) of (\d+) ready · (\d+) selected$/.exec(key)
    if (count && language === 'ru') return `Доступно: ${count[1]} из ${count[2]} · Выбрано: ${count[3]}`
    if (count && language === 'uz') return `Mavjud: ${count[1]} / ${count[2]} · Tanlangan: ${count[3]}`
    const rows = /^Rows shown: (\d+)$/.exec(key)
    if (rows && language === 'ru') return `Строк в таблице: ${rows[1]}`
    if (rows && language === 'uz') return `Jadvaldagi qatorlar: ${rows[1]}`
    if (key.includes(' · ') || key.includes(': ') || key.includes(' & ')) {
      return text.split(/( · |: | & )/).map((part, index) => index % 2 ? part : translate(part, language)).join('')
    }
    const unavailableCrop = /^(.*?) \(Not ready\)$/.exec(key)
    if (unavailableCrop) {
      return text.replace(key, () => `${translate(unavailableCrop[1], language)} (${translate('Not ready', language)})`)
    }
    const season = /^Oct (\d{4}) – Sep (\d{4})$/.exec(key)
    if (season) return `${translate('Oct', language)} ${season[1]} – ${translate('Sep', language)} ${season[2]}`
    return text
  }

  // Keep the original UI copy so changing language preserves the open view and form.
  const originals = new WeakMap()
  const attributes = ['aria-label', 'placeholder', 'title']
  const ignored = 'script, style, svg, pre, code, #name, #fieldSummary, .download-file, .saved-name'

  function localize(node) {
    const element = node.nodeType === Node.TEXT_NODE ? node.parentElement : node
    if (!element || element.closest?.(ignored)) return
    const language = document.documentElement.lang
    if (node.nodeType === Node.TEXT_NODE) {
      const previous = originals.get(node)
      const source = previous?.result === node.data ? previous.source : node.data
      const result = translate(source, language)
      if (result !== source || previous) originals.set(node, {source, result})
      if (node.data !== result) node.data = result
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      const previous = originals.get(node) || {}
      for (const attribute of attributes) {
        const current = node.getAttribute(attribute)
        if (current === null) continue
        const source = previous[attribute]?.result === current ? previous[attribute].source : current
        const result = translate(source, language)
        if (result !== source || previous[attribute]) previous[attribute] = {source, result}
        if (current !== result) node.setAttribute(attribute, result)
      }
      if (Object.keys(previous).length) originals.set(node, previous)
      for (const child of node.childNodes) localize(child)
    }
  }

  const observer = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'childList') {
        for (const node of record.addedNodes) localize(node)
      } else {
        localize(record.target)
      }
    }
  })
  function refresh() {
    localize(document.body)
    document.title = 'EarthLab · ' + translate(
      location.pathname === '/prices' ? 'Crop prices' : 'Field planner',
      document.documentElement.lang,
    )
  }
  document.addEventListener('earthlab-language', event => {
    document.documentElement.lang = event.detail
    refresh()
  })
  refresh()
  observer.observe(document.body, {
    subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: attributes,
  })
})()
