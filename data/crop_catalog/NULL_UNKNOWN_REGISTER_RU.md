# Реестр оставленных null / unknown значений

Сформирован автоматическим обходом всех 17 JSON-профилей после аудита 17.12.2026. Каждый пункт сверяется с реальным объектом параметра в JSON.

**Итого:** 263 параметрических `null/unknown` по 21 уникальным путям; дополнительно 4 обычных `null` в метаданных сорта. Числа пересчитываются при каждом изменении профилей.

Значения оставлены неизвестными, когда найденные источники не подтверждают требуемый уровень (конкретный сорт, регион, технология или поле), когда источники расходятся или когда показатель нельзя корректно свести к одной константе.

## Поля и культуры

### `productivity.average_yield_t_ha` — 10 профилей
Не найдено сопоставимой сортовой средней урожайности по нескольким репрезентативным опытам. Национальная статистика и отдельный лучший вариант не являются средней урожайностью этого сорта.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `t/ha`; источники: `SRC029`. No reliable national mean yield for Guliston found; do not substitute the reported potential yield.
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown

### `productivity.maximum_yield_t_ha` — 15 профилей
Не найдено документированного максимума сорта с ясной методикой и условиями. Рекорд/отдельный результат нельзя выдавать за стабильный максимум.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `t/ha`; источники: `SRC029`. Reported local trial/potential values are not a verified cultivar maximum across trials and environments.
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown

### `productivity.potential_yield_t_ha` — 16 профилей
Генетический потенциал требует многолетних испытаний при оптимизированной агротехнике; национальное среднее и один опыт его не определяют.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `t/ha`; источники: `нет прямого числового источника`. Unknown

### `productivity.thousand_seed_weight_g` — 10 профилей
Не найдено прямое измерение массы 1000 семян именно этого сорта. Значение другого сорта или среднее культуры не переносится без подтверждения.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `g per 1000 seeds`; источники: `нет прямого числового источника`. Unknown

### `requirements.climate.growing_degree_days` — 10 профилей
Для воспроизводимого GDD необходимы базовая температура, метод суммирования и точная стадия начала/окончания; единого сортового значения не найдено.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `GDD (cultivar-specific base temperature and start/end phase not established)`.

### `requirements.climate.photoperiod` — 16 профилей
Фотопериодический класс и критическая длина дня сортоспецифичны. Общие сведения о реакции культуры не подтверждают класс конкретного сорта.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `photoperiod class`; источники: `SRC063`. Peer-reviewed Allium review classifies onion cultivars by short/intermediate/long photoperiod response and explains cultivar-dependent bulbing thresholds (SRC063). It does not identify Peshpaz as any one class. Do not infer its bulbing class from Uzbekistan latitude or from the word “early”.
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `photoperiod class`; источники: `нет прямого числового источника`. Unknown

### `requirements.growth.plant_height_cm` — 10 профилей
Высота зависит от сорта, густоты, орошения, питания и условий опыта. Общая высота культуры не заменяет измерение выбранного сорта.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `cm`; источники: `нет прямого числового источника`. Unknown

### `requirements.nutrients.nitrogen` — 17 профилей
Норма N зависит от анализа почвы, предшественника, ожидаемой урожайности, органических удобрений и орошения. Без местных исходных данных фиксированная доза небезопасна для агрономической рекомендации.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `SRC042`. Unknown: ICRISAT 1999 proceedings show conflicting general guidance (recommended basal NPK 40–40–20 kg/ha, but also report that farmers generally applied no fertilizer/FYM except variable N 30–100 kg/ha); field-specific soil testing is required.
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `kg N/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown

### `requirements.nutrients.phosphorus` — 17 профилей
Норма P₂O₅ зависит от обеспеченности фосфором и pH почвы; без анализа поля универсальная доза не подтверждается.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `SRC042`. Unknown: ICRISAT 1999 proceedings show conflicting general guidance (recommended basal NPK 40–40–20 kg/ha, but also report that farmers generally applied no fertilizer/FYM except variable N 30–100 kg/ha); field-specific soil testing is required.
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `kg P2O5/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown

### `requirements.nutrients.potassium` — 17 профилей
Норма K₂O зависит от доступного калия, типа почвы, выноса урожаем и режима полива; без анализа поля универсальная доза не подтверждается.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `SRC042`. Unknown: ICRISAT 1999 proceedings show conflicting general guidance (recommended basal NPK 40–40–20 kg/ha, but also report that farmers generally applied no fertilizer/FYM except variable N 30–100 kg/ha); field-specific soil testing is required.
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `kg K2O/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown

### `requirements.nutrients.sulfur` — 17 профилей
Потребность в сере зависит от почвы, органического вещества, полива и ожидаемого урожая; надёжной сортовой нормы не найдено.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown: the regional source does not give a sulfur rate; fertilizer prescription requires soil testing.
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `kg S/ha; prescribe only after soil test`; источники: `нет прямого числового источника`. Unknown

### `requirements.soil.organic_matter` — 17 профилей
Содержание органического вещества — характеристика конкретного поля и слоя почвы, устанавливается анализом почвы; универсальная сортовая норма некорректна.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `% by dry soil mass; test locally`; источники: `нет прямого числового источника`. Unknown

### `requirements.soil.salinity_ec.maximum` — 1 профилей
Для этого поля не найдено значение, которое можно безопасно перенести на конкретный профиль без дополнительного сортового или регионального подтверждения.
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `dS/m ECe; FAO table supplies no numeric threshold for this crop`; источники: `SRC027`. FAO salt-tolerance annex reports qualitative class only; not a measured optimal or safe EC. FAO gives no numerical threshold; two specific cultivars Sesaco 7 and 8 may be more tolerant, but that exception is not transferable to Tashkentskiy 122.

### `requirements.soil.salinity_ec.optimal` — 17 профилей
Порог начала снижения урожая (ECe) не является оптимальным значением почвенной солёности. Без сортового/регионального опыта оптимум не задаётся.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `dS/m ECe (saturated-paste extract)`; источники: `нет прямого числового источника`. Unknown

### `requirements.sowing.plant_spacing_cm` — 12 профилей
Расстояние внутри ряда зависит от схемы посадки, целевой густоты, техники и способа выращивания; сортовая рекомендация не подтверждена.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `cm within row`; источники: `нет прямого числового источника`. Unknown

### `requirements.sowing.row_spacing_cm` — 10 профилей
Междурядье зависит от региона, оборудования и схемы посева. Универсальное сортовое число не подтверждено.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `cm between rows`; источники: `нет прямого числового источника`. Unknown

### `requirements.sowing.seeding_rate` — 9 профилей
Норма высева требует совпадения культуры, сорта, назначения, всхожести/массы семян, способа посева и региона. Несопоставимые источники не усреднялись.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `kg/ha seed; unresolved source discrepancy`; источники: `SRC037, SRC059, SRC062`. Not resolved for Peshpaz. Ministry of Agriculture (SRC037) prints 1.0–1.2 kg per 100 m² for spring and 1.4–1.6 kg per 100 m² for summer/autumn and winter (direct conversion 100–120 / 140–160 kg/ha). An Andijan technical article (SRC059) cites 10–12 kg/ha for spring and 14–16 kg/ha for autumn/winter; a 2024 Uzbekistan paper (SRC062) reports farmer practice around 15–22 kg/ha. The Ministry figures differ by roughly 10×; the rate must remain unresolved until the source units/method are clarified.
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `kg/ha seed; cultivar and seed-size dependent`; источники: `нет прямого числового источника`. Unknown

### `requirements.water.crop_coefficients.development` — 17 профилей
FAO-56 задаёт опорные Kc initial, Kc mid и Kc end; коэффициент во время развития культуры меняется постепенно и вычисляется интерполяцией, поэтому одна фиксированная величина была бы ложной точностью.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `dimensionless Kc; interpolate between Kc initial and Kc mid`; источники: `SRC030`. FAO-56 constructs the crop coefficient curve with Kc initial, Kc mid and Kc end; Kc during crop development is interpolated rather than assigned one universal fixed value.

### `requirements.water.seasonal_requirement_mm.maximum` — 4 профилей
Для этой культуры не найдено достаточно сопоставимого источника с указанной фазой/условиями для надёжной сезонной потребности в воде; ETc зависит от климата, календаря и технологии.
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown

### `requirements.water.seasonal_requirement_mm.minimum` — 4 профилей
Для этой культуры не найдено достаточно сопоставимого источника с указанной фазой/условиями для надёжной сезонной потребности в воде; ETc зависит от климата, календаря и технологии.
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `mm per total growing period (net crop water need)`; источники: `нет прямого числового источника`. Unknown

### `requirements.water.soil_moisture` — 17 профилей
Влажность почвы нужно задавать по текстуре, глубине корнеобитаемого слоя, водоудерживающей способности и локальной калибровке датчика; универсальная доля не подтверждена.
- Barley — **Dobrinya 3** (`crops/barley/dobrinya_3.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Carrot — **Mirzoi qizil-228** (`crops/carrot/mirzoi_qizil_228.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Chickpea — **Iroda 96** (`crops/chickpea/iroda_96.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Cotton — **Buxoro-102** (`crops/cotton/buxoro_102.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Cucumber — **Zilol** (`crops/cucumber/zilol.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Maize — **O‘zbekiston 601 YESV** (`crops/maize/ozbekiston_601_esv.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Peanut — **Salomat** (`crops/peanut/salomat.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Potato — **Arizona** (`crops/potato/arizona.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Rice — **Guliston** (`crops/rice/guliston.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Sesame — **Tashkentskiy 122** (`crops/sesame/tashkentskiy_122.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Soybean — **Nafis** (`crops/soybean/nafis.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Sugar beet — **Ariana** (`crops/sugar_beet/reference_profile.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Sunflower — **KK-60** (`crops/sunflower/kk_60.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown
- Wheat — **Chillaki** (`crops/wheat/chillaki.json`); единица: `fraction of field capacity or volumetric water content; local sensor/soil calibration required`; источники: `нет прямого числового источника`. Unknown

## Обычные null в метаданных сорта

- Common bean — **Zvezda Vostoka** (`crops/common_bean/zvezda_vostoka.json`): не установлено поле «страна происхождения» (`country_of_origin`).
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`): не установлено поле «страна происхождения» (`country_of_origin`).
- Onion — **Peshpaz** (`crops/onion/peshpaz.json`): не установлено поле «год регистрации» (`registration_year`).
- Tomato — **Bohodir** (`crops/tomato/bohodir.json`): не установлено поле «год регистрации» (`registration_year`).

## Важное уточнение по GDD

- Для хлопчатника, кукурузы, картофеля, затопленного риса, сои, сахарной свёклы и подсолнечника заполнены общекультурные модельные диапазоны FAO AquaCrop v7.2, но они маркированы `crop_reference` и имеют низкую уверенность; это не сортовые измерения для Узбекистана.
- Для пшеницы диапазон FAO не перенесён на Chillaki: область применимости таблицы имеет климатическое ограничение по зимнему охлаждению.
- Для томата модельная таблица относится к промышленному томату, а Bohodir здесь документирован как столовый.
- Для зелёной фасоли модельная таблица сухой фасоли не считается эквивалентной овощной фасоли.
- Для ячменя FAO показывает 1 296 GDD как сортоспецифичный параметр модели; без подтверждения соответствия Dobrinya 3 поле не заполнено.
- Для моркови, нута, огурца, лука, арахиса и кунжута в Annex I нет отдельной фенологической таблицы для этой культуры.
См. `SRC064` в `sources.json` и `SOURCES_RU.md`.
