# M5 enterprise budgets

Run `uv run python -m earthlab.economics data/economics/hand-check.json` from the repository root. All figures and screening decisions in that file are fictional. For a research run, supply the M4 decision for each crop on the same field, region and accounting period. See the M5 section of SCIENCE.md for the equations and evidence gaps.

Each scenario has its own complete cost and sales ledger. Enter actual or scenario-specific tonnes sold per hectare, receipt dates and prices in UZS per tonne. Split instalments into separate rows. Enter each cost in UZS per hectare with a payment date (valuation date for noncash items). Cite the dated invoice, receipt, interview or scenario derivation in each source field. Include all seven named variable categories, with explicit sourced zeros for inapplicable items, plus other relevant costs. Mark imputed family labour as noncash. Assign fixed costs to the field before entering per-hectare values. Coverage flags record the analyst's assessment and require supporting records.

The JSON output includes each scenario's eligible crops in descending whole-field gross margin, with crop IDs breaking exact ties. A loss can still fit the opening budget. An empty ranking means no candidate passed every check. Missing evidence appears on the affected crop and scenario. Decimal monetary results are serialized as strings.

## Historical evidence collected

For Khorezm wheat in 2005, surveyed production cost averaged about USD 296/ha. In the marketed wheat account, seed, fertilizer, labour, harvesting and irrigation respectively represented 10%, 19%, 3.1%, 5.4% and 3.3% of the sale price per tonne. The study also records delayed transfers. These regional historical figures lack individual payment dates and quantities sold per hectare, so the example ledger uses separate fictional values. [Rudenko (2008), pp. 122–124, Figure 5.7](https://www.zef.de/fileadmin/webfiles/downloads/projects/khorezm/downloads/Publications/Doctoral_Theses/Rudenko_2008.pdf#page=141).

## Regional price observations

Run `uv run python data/economics/regional_prices.py` to refresh regional-market-prices.csv. SIAT regional series 3771–3784 report monthly dehkan market averages in UZS/kg. The export selects eight commodities identified directly in the crop catalogue. A blank nominal price means a missing or nonpositive observation. Multiply by 1,000 for UZS/t. Market surveys provide regional benchmarks. Farm revenue calculations still require producer sales evidence.

The December column expresses December observations in December 2025 purchasing power. Multiply the original price by each subsequent national December-to-December CPI through 2025 divided by 100. Other months retain nominal prices only. For Khorezm wheat, December 2024's 2,855 × 1.073 rounds to 3,063.42 UZS/kg (nearest even); December 2025's observed price was 3,702. CPI measures general purchasing power. [Market series catalogue](https://stat.uz/ru/ofitsialnaya-statistika/prices-and-indexes), [national CPI series 3003](https://siat.stat.uz/data/3003/?lang=en).

## Ориентиры цены по 17 культурам для пилота в Ургенче

[Таблица по месяцам продажи](crop-price-ranges.csv) пересчитывается командой
`uv run python data/economics/crop_price_ranges.py`. Все суммы выражены в номинальных
сумах за тонну. В каждой строке указаны календарный месяц, годы наблюдений и их
число. База — медиана опубликованных средних за один и тот же месяц в разные годы.
Низкая и высокая оценки — минимум и максимум этих средних при наличии хотя бы
трёх лет. Инфляция влияет на разброс. Границы описывают историю и сами по себе
не задают прогноз или интервал цен сделок внутри месяца.

- SIAT_3783 — средние цены дехканских рынков Хорезма с 2022 года. Источник хранит сум/кг, множитель для таблицы равен 1000. [Метаданные SIAT](https://siat.stat.uz/data/3783/?lang=ru).
- FAOSTAT — цены производителей в среднем по Узбекистану. [Сохранённые наблюдения](producer-prices-uz.csv) извлечены 22 декабря 2026 года из [архива PP](https://bulks-faostat.fao.org/production/Prices_E_All_Data_%28Normalized%29.zip). Фильтр — Uzbekistan, элемент 5530, месячные положительные значения с 2022 года. В файле сохранены исходное название товара, код и флаг FAO. Для моркови, огурца и лука названия показывают укрупнённые товарные группы. Для арахиса указан продукт в скорлупе, для хлопка — хлопок-сырец. [Методика FAO](https://files-faostat.fao.org/production/PP/PP_e.pdf).
- Для нута и обыкновенной фасоли оставлены пустые оценки. Для фасоли требуется подтверждение товарной формы, для нута — собственный ряд. Объявления с запрашиваемой ценой и статистика по гороху или машу не подтверждают цену продажи нута.

Для расчёта маржи хозяйства выбирать сопоставимую товарную форму и канал сбыта.
Фактическую продажу подтверждает документ хозяйства. Для сценария реализации в
Ташкенте нужны оптовая цена на месяц продажи, объём товарной партии и расходы
хозяйства на доставку, упаковку и комиссию. Каждый расход учитывается один раз.

**Другие проверенные площадки.** Для UZEX доступны [недельные котировки](https://uzex.uz/ru/pages/weekly-quotes)
и [предложения со стартовой ценой](https://spot.uzex.uz/Home/Contract?Filter.Status=0).
Для [Agro UZEX](https://agro.uzex.uz/) и [Агропромбиржи](https://exchange.uz/ru/)
сопоставимый ряд завершённых сделок по Хорезму в расчёт не получен.
Для [FPMA](https://fpma.wiut.uz/giews/fpmat4/) местное покрытие и происхождение
конкретных рядов требуют подтверждения. [EastFruit](https://east-fruit.com/podpiska/)
предлагает исторические выгрузки по заказу. [AgroIndex](https://agroindex.ufarmer.uz/)
показывает оптовый рынок FoodCity в Ташкенте, история отдельных товарных позиций
входит в тарифы. Эти площадки не использовались для заполнения пропусков.

Для сверки зернового рынка в недельном бюллетене UZEX за 30 ноября —
4 декабря 2026 года котировки пшеницы составили 3 369 455,12 сум/т
для 3-го класса, 3 294 087,69 для 4-го и 3 093 541,60 для 5-го.
Это отдельный ориентир для биржевой продажи с учётом качества партии.
[Бюллетень UZEX, с. 22, позиции 737, 739 и 740](https://uzex.uz/WeeklyQuotes/Pdf?importId=121#page=22).

### Альтернативы для сравнения цен

Для нута показана отдельная строка капусты, для фасоли — чеснока. Обе культуры
выращиваются в Узбекистане по данным [SIAT 337](https://siat.stat.uz/data/337/?lang=en)
и [SIAT 335](https://siat.stat.uz/data/335/?lang=ru). Это варианты для сравнения
рынков, без переноса цен на бобовые. В khorezm-alternatives.csv сохранены
положительные значения Cabbage и Garlic с 2022 года из
[SIAT 3783](https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_3783.json).

На странице цен отдельно приведена удельная стоимость экспорта по WITS за 2024 год.
Для [нута](https://wits.worldbank.org/trade/comtrade/en/country/UZB/year/2024/tradeflow/Exports/partner/ALL/product/071320)
1 705 880 USD делятся на 2 128,38 т, для [фасоли](https://wits.worldbank.org/trade/comtrade/en/country/UZB/year/2024/tradeflow/Exports/partner/ALL/product/071333)
31 468 080 USD на 25 417 т. Эти величины исключены из расчёта маржи.

## Field downloads

The website saves a copy of the benchmark table as `crop-prices.json` in each
field download. Field screening uses that copy to look up the expected harvest
month. Older downloads fall back to the bundled table. Starting the download
again saves the current bundled table. Source refreshes run separately from
field downloads so the same public series need only be downloaded once.
The economics card identifies missing evidence when a crop lacks a benchmark
or sample yield and variable costs.

For crops without sample budgets, the economics grid accepts marketable yield,
sale price and variable costs. Historical benchmarks prefill the sale price
where available. The grid recalculates field totals as values are entered.
These scenario inputs belong to the displayed analysis and are not persisted.

## Published case budgets and market quotes

`reference-economics.json` is bundled and copied into new website downloads.
The card scales the source yield, production cost and revenue to the field
area. Case price is the source revenue divided by its yield. The downside
scenario applies 75% of yield and 80% of price while retaining the case costs.
The crops with published cases use nominal amounts from a single case rather
than applying a modern price to historical expenditure. The separate harvest
month benchmark continues to use FAOSTAT or SIAT. Case yields and production
costs describe the cited farm, study or project model.

Dated wholesale, dehkan-market and retail quotes are displayed with their
channels and excluded from the automatic case calculations. The fresh green
bean quote refers to pods. Sources for quotes and budgets are recorded in the
file. The chickpea yield is from crop catalogue source SRC045. These archived
observations can be updated by reviewing the linked publications.
