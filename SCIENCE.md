# EarthLab · Crop evidence for Uzbekistan

**M1 review · 19 December 2026**

The research question is whether a field and a planting window support a particular crop within the farmer’s water and cash constraints. The inventory supplies candidates and reference data. **No parameter has been approved for an automated field decision yet.** A value can be transcribed correctly and still describe a different harvest, production system or population.

Start with the [variety inventory and source register](data/crop_catalog/INVENTORY.md) for links to all 17 profiles, missing fields, estimates and 66 source records. The [catalogue](data/crop_catalog/sources.json) records intended use and limitations. The [validation guide](data/crop_catalog/README.md) gives the commands to reproduce the checks.

## What the current data supports

| Recorded scope | Records | Interpretation |
|---|---:|---|
| Variety-specific | 84 | The profile attributes a trait to a named variety. Check the exact trial, measurement and environment. |
| Crop reference | 342 | General crop characteristics and model parameters. Check transfer to the district, season and cultivar. |
| Regional reference | 63 | A specific place, trial, practice or aggregate. Keep the original population and period. |
| Estimated | 69 | Temperature or pH bounds cited only to an overview. Require the original species record and derivation. |
| Unknown | 281 | Missing, disputed or requiring calculation. Preserve null. Some include a citation explaining the gap. |
| **Total** | **839** | Parameter objects across requirements and productivity. |

Six profiles have zero variety-specific parameters. They cover barley, cucumber, onion, peanut, potato and sugar beet. Their variety metadata still provides leads for research. The 839 records include repeated concepts such as root depth under both soil and growth. They are dependent observations. Text lists such as soil texture, growth stages and diseases sit outside the count. Texture has no per-entry citation in this format. Require supporting evidence before using it in a suitability rule.

The [earlier audit](crops/AUDIT_RU.md) describes a different snapshot. The current wheat file had local citations, raw nulls and four yield observations. M1 resolved its sources by URL, represented missing scalar parameters explicitly and kept the observations with conditions. The two added catalogue entries are the existing wheat PDF and the primary FAOSTAT download. SRC005 and SRC057 share one URL. SRC012 indexes the study in SRC039. Count each underlying study once.

## Report and file reconciliation

The [author’s methodology](methodology.md) defines eight selections with availability grade A. One name matches directly, six pairs have different names or numbers, and one has a possible naming variant. The other nine profiles expand the inventory. Confirm substitutions with the author before assigning the report’s grade or combining evidence. Source numbers below refer to the [linked register](data/crop_catalog/INVENTORY.md#source-register).

| Crop | Report | Profile | Evidence and open decision |
|---|---|---|---|
| Wheat | Chillaki | [Chillaki](crops/wheat/chillaki.json) | Same name. SRC065, printed p. 11, confirms autumn planting on irrigated land, 171 days in the south and 198–212 elsewhere. Preserve the two regions. Recheck height and yield conflicts below. |
| Rice | Avangard | [Guliston](crops/rice/guliston.json) | Different selection. SRC022 record 2013087 gives 2019 and region 1. SRC029, PDF p. 30, gives 90–100 days. Verify the start date and direct seeding versus transplanting. |
| Barley | Mavlona | [Dobrinya 3](crops/barley/dobrinya_3.json) | Different selection. Recover the catalogue page SRC005/057. SRC017 Table 6 groups barley, oats and wheat. Obtain winter-barley phenology and local yield. |
| Cotton | Buxoro-6 | [Buxoro-102](crops/cotton/buxoro_102.json) | Different number. Recheck the 115–124 days against SRC004. The 3.05 t/ha average in the profile comes from national statistics. Match seed cotton and lint to the correct price basis. |
| Sesame | Tashkent-122 | [Tashkentskiy 122](crops/sesame/tashkentskiy_122.json) | Confirm synonymy using a register identifier. SRC031 PDF p. 48 gives 119 days for the comparator and 23.4 g per plant. SRC011 returned 404. Recheck the wider duration range. |
| Tomato | Surxon-142 | [Bohodir](crops/tomato/bohodir.json) | Different selection. SRC033 Table 1 supports the repeated-crop trial below. Verify registration and the proposed Boxodir alias independently. |
| Potato | Sante | [Arizona](crops/potato/arizona.json) | Different selection. Recheck SRC007. SRC047 gives regional guidance. Resolve the national yield gap below and collect farm-level marketable tuber yields. |
| Carrot | Mirzoi Yellow 304 | [Mirzoi qizil-228](crops/carrot/mirzoi_qizil_228.json) | Different colour and number. SRC034 PDF p. 251 gives 82–92 days for red 228. Resolve the contrasting maturity descriptions attributed to SRC035/041 and obtain the harvest definition. |
| Chickpea | — | [Iroda 96](crops/chickpea/iroda_96.json) | SRC022 record 1997017 gives 2010 and 1–13 (L). Recover SRC045 for the 0.76 t/ha trial. SRC027 supplies a qualitative rating only. Check SRC055 for the experimental endpoint. |
| Common bean | — | [Zvezda Vostoka](crops/common_bean/zvezda_vostoka.json) | SRC013 p. 55 distinguishes first green harvest at day 65 from seed maturity at 90–95 days. Check the intended product and the translated seeding-rate terminology. |
| Cucumber | — | [Zilol](crops/cucumber/zilol.json) | SRC022 record 2006025 gives 2008 and 1–13. Check local harvest dates and marketable yield. SRC008 describes crop practices. The national item includes gherkins. |
| Maize | — | [O‘zbekiston 601 YESV](crops/maize/ozbekiston_601_esv.json) | SRC022 record 9100096 uses YESV. SRC039 uses ESV and describes a June 15 treatment. Verify identity and trial context before combining with April planting windows in SRC052. |
| Onion | — | [Peshpaz](crops/onion/peshpaz.json) | Resolve registration, photoperiod and the seeding-rate conflict below. SRC062 measured another variety. The national item includes shallots. |
| Peanut | — | [Salomat](crops/peanut/salomat.json) | SRC022 record 2002007 gives 2006, 1–13 (S). SRC042 compares a historical 180-day cycle with a possible 120-day short-season crop. Establish Salomat duration directly. |
| Soybean | — | [Nafis](crops/soybean/nafis.json) | SRC022 record 2008080 gives 2012 and 11 (S). SRC058 PDF p. 3 describes 115–120 days. Recover SRC032 to check trial density, sowing date and the maximum yield. |
| Sugar beet | — | [Ariana](crops/sugar_beet/reference_profile.json) | SRC022 record 9806031 gives Germany, 2001 and regions 3–13. Obtain a local trial. SRC064 supplies model parameters and SRC066 supplies national context. |
| Sunflower | — | [KK-60](crops/sunflower/kk_60.json) | SRC010 p. 159 reports 101 days for main sowing and 84–98 for repeat sowing. Record the correct season and check the reported yield against trial records. |

Registration codes above come from the indexed [2024 State Register](https://www.agro.uz/wp-content/uploads/2024/06/reyestr-05.06.2024.pdf). Preserve the printed codes and check the edition, code legend and current district eligibility for the pilot. The report also calls for replacements for maize and onion. Their inclusion here records available evidence pending that decision.

## Source checks that change interpretation

### Yield and planting decisions

- **Wheat.** The original embedded SRC001, SRC002 and SRC003 now resolve respectively to SRC003, SRC065 and SRC017. The 2015 entry reports height up to 85 cm, average grain yield 4.28–6.16 t/ha and a catalogue maximum of 7.94 t/ha. The profile separately attributes 85–95 cm and an Istiklol observation of 8.52–8.79 t/ha to the seed centre. Its page returned HTTP 500. Recover that page and compare sites, years and management before using any maximum. The 2015 entry lists Uzbekistan, Russia and China as origin. [Wheat catalogue, printed p. 11](https://mel.cgiar.org/reporting/downloadmelspace/hash/bbb4013f85e73b800c62300571d5cfcb/v/9ece45bc3e73051aed9ff849d6b51382#page=18) · [Seed centre](https://new.uzbekseeds.uz/en/navlar-katalogi/34/)
- **Tomato.** Bohodir’s annual yields of 29.8, 27.7 and 25.9 average 27.8 t/ha. The same table reports marketable yield of 25.6 t/ha. Use the saleable product when estimating revenue. Preserve this repeated-crop trial’s Samarkand setting. [Table 1, p. 57](https://agriacad.eu/ojs/index.php/bjcs/article/download/2099/1925#page=3)
- **Rice.** The authors report potential yield of 85–90 centners/ha under optimal sowing and 45–55 after winter wheat. Multiplying by 0.1 gives 8.5–9.0 and 4.5–5.5 t/ha. A field’s previous crop can change the relevant comparison. [Guliston article, p. 28](https://staff.tiiame.uz/storage/users/764/articles/OKrkk2TZMYDLqOQK0cNcF4i2UXRK56q44oy2UgYp.pdf#page=30)
- **Onion.** One hectare contains 100 plots of 100 m². The ministry’s spring figure of 1.0–1.2 kg per plot converts to 100–120 kg/ha. The technical paper gives 10–12 kg/ha for spring, and another paper reports farmer practice of 15–22 kg/ha. Keep Peshpaz seeding rate null pending clarification of units, seed preparation and planting method. [Ministry advisory](https://gov.uz/ru/agro/news/view/208075) · [Technical article, PDF p. 2](https://ittjournal.uz/index.php/itt/article/download/120/118#page=2) · [Farmer practice, PDF p. 1](https://doi.org/10.22616/ERDev.2024.23.TF095)

### GIS inputs and agronomic constraints

| Input | Evidence and required interpretation |
|---|---|
| Temperature and pH | The ECOCROP overview describes the database. It provides insufficient detail for 69 estimates and 80 additional crop references citing only that page. Retrieve species-level rows, version, units and transformation. Deveci Table 2 reproduces the temperature bounds for cucumber, onion and tomato in a Türkiye model. It supplies no soil pH table. [ECOCROP](https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/en) · [Deveci, Table 2](https://riviste.fupress.net/index.php/IJAm/article/download/3064/2429?inline=1) |
| Water | All 13 populated seasonal ranges agree with Table 14 as indicative crop needs. Derive irrigation separately using weather, effective rainfall, soil storage and irrigation efficiency. Record any paddy losses. FAO-56 uses ETc = Kc × ET₀ under standard conditions. Interpolate the development stage. Rice initial Kc 1.15 assumes arid or semi-arid conditions and moderate wind in Table 14. [Water needs, §3.3.4](https://www.fao.org/4/s2022e/s2022e07.htm) · [FAO-56, Tables 12 and 14](https://www.fao.org/4/X0490E/x0490e0b.htm) |
| Salinity | The JSON key `salinity_ec.maximum` often holds the threshold where yield starts declining. Preserve the measured endpoint, soil depth and method. A saturated-paste extract, irrigation water and flooded rice soil water require different interpretation. FAO gives qualitative entries for chickpea and sesame. [FAO salt tolerance, Annex 1](https://www.fao.org/4/y4263e/y4263e0e.htm) |
| Roots and thermal time | Annex 3 gives conservative rooting depths for accounting, including broad crop groups. The repeated depth fields represent one input. AquaCrop maturity parameters require the specified base, upper limit, planting method and growth stages. For example, the maize timing adds 60–100 and 1,450–1,850 degree days to give a model envelope of 1,510–1,950. Verify local phenology before assigning a cultivar threshold. [Rooting depth, Annex 3](https://www.fao.org/4/y5749e/y5749e0j.htm) · [AquaCrop v7.2, Annex I](https://www.fao.org/media/docs/aquacroplibraries/default-document-library/annexesaquacropversion7-2.pdf) |

## Reproducing the 2024 yield comparison

Use the [FAOSTAT QCL normalized archive](<https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip>) and the [13-row extract](data/crop_catalog/qcl_2024.csv). The archive retrieved on 19 December 2026 contained a CSV dated 23 December 2025. Its ZIP SHA-256 was `c5835418c18f9322e7decbd6800f93a216eaae3cdfa31acb08f0518c0c6d6853`. Record a new version if FAO revises the file.

1. Filter the normalized CSV by area code 235 (Uzbekistan), year 2024, element code 5412 (yield), unit kg/ha and the extract’s item codes. Retain the commodity label and flag. The archive defines A as official and E as estimated. Dry chickpea carries E.
2. Divide kg/ha by 1,000. Twelve fields match when rounded to stored precision. The sugar beet observation of 12.8597 t/ha lies inside the profile’s 12.8–12.9 range from secondary sites. That range reflects publication differences, with no statistical confidence level.
3. Compare with the [Uzbekistan SDG publication, printed p. 11](https://nsdg.stat.uz/publication/2025/en.pdf#page=12). Multiply centners/ha by 0.1. Both sources report national data.

| Commodity | FAOSTAT t/ha | Uzbek publication t/ha | Treatment |
|---|---:|---:|---|
| Seed cotton / cotton | 3.0507 | 3.05 | Agree to two decimals. Confirm product basis. |
| Maize / grain maize | 11.9151 | 3.26 | Investigate the coverage and denominator. |
| Rice | 8.3854 | 3.65 | Check processing basis and harvested area. |
| Potato | 29.8015 | 19.42 | Check farm categories and seasons included. |

For each discrepancy, retrieve production and harvested area from the same release, check commodity definitions and farm coverage, then recompute tonnes divided by harvested hectares. The causes remain open. Keep each series separately identifiable. Use local saleable yields and dated farm-gate prices for the eventual economic comparison.

## Review protocol for the pilot

Direct downloads returned HTTP 200 for 44 of 66 records. The remaining 22 included eight 403 responses, ten 500 responses, one 404 and three connection or timeout failures. The indexed 2024 register allowed selected checks despite the direct timeout. The access log describes retrieval on one date. The checks above cover selected claims. Full verification of every quotation, trial design and field transfer remains open.

For each decision rule, record the following in the pilot research log.

1. **Claim** — profile ID, parameter path, original value, unit, crop product, growth stage and proposed use.
2. **Source** — ID, author, year, edition, page or table, original language, URL, retrieval date and archived version where permitted. Trace summaries back to the underlying trial.
3. **Applicability** — district, years, variety identity, soil test method, irrigation regime, previous crop, treatment, sample size, replication and uncertainty. Record each missing detail explicitly.
4. **Transformation** — original and converted units, formula, assumptions, rounding and any conflicting evidence. Preserve distinct observations when studies cover different conditions.
5. **Review outcome** — record reviewer, date, allowed use and limits. Admit only explicitly reviewed claims to a decision rule. Return insufficient evidence for missing critical inputs. Reserve independent farms or seasons before selecting thresholds.

The next research decision is which two crops share a real planting window in one district with field measurements, comparable costs and independent harvest observations. A profile’s count of filled fields alone cannot answer that question.

## M2 Urgench District

**Exploratory protocol frozen 19 December 2026, before farm outcomes.** [Pilot map and inputs](pilot/README.md). The [district salinity study](https://journal.namdu.uz/archive/2026-issue-9/analysis-of-salinization-of-irrigated-soils-in-the-urgench-district-of-the-khore) describes 14 irrigation tracts. Its abstract motivates sampling across tracts. No underlying samples have been linked to the site.

Compare whole-field winter bread wheat and winter grain barley under canal-fed surface irrigation. Enrol October 2024 sowings and follow through June 2025 for a retrospective feasibility study. This is a record selection window, with no claim about optimal dates. Verify actual water delivery, harvest date and winter cultivar before inclusion. Keep Chillaki and Mavlona as author candidates only. Dobrinya 3 cannot stand in for Mavlona.

[FAO Irrigation and Drainage Paper 29 Rev. 1, Table 4, notes 2 and 4](https://www.fao.org/4/t0234e/t0234e03.htm) lists 100% yield potential at root-zone ECe 6.0 dS/m for bread wheat and 8.0 for grain barley. ECe uses saturated soil paste extract at 25 °C. The same source cautions about upper-soil ECe above 4–5 during establishment for both. These are general reference points, with different growth stages and sampling depths. Neither a local cutoff nor a prediction of absolute yield follows. Require original trial checks and local validation before setting any decision threshold. Keep water EC, soil pH and soil ECe separate.

### Independent records needed

Zero permission-cleared farm records available in each category below. Record consent scope, retention and reuse rights before ingestion. Store identity keys and exact boundaries separately under restricted access outside Git. Use random farm and field IDs for analysis.

| Record | Collect for each candidate |
|---|---|
| Land and soil | Surveyed boundary, dated georeferenced replicate samples by depth, pre-sowing and establishment ECe, lab method, texture, pH and drainage |
| Irrigation | Allocation, dates, measured m³ delivered, meter method, water EC and interruptions |
| Outcome | Cultivar, sowing, emergence, management, failure reason, dated weigh tickets, moisture, marketable tonnes and hectares |
| Economics | Opening budget, dated invoices and payments for seed, labour, water, nutrients, machinery, harvest and transport, noncash items, dated farm-gate receipts in UZS/t |

### Held-out evaluation

Reserve entire farms by seeded random split (seed 20261219, 30% holdout within crop/tract where possible, shared farms assigned once). Freeze rules on development farms. Use one prespecified field per independent test farm per crop. Two agronomists blinded to predictions review measured conditions and harvest. Label suitable if marketable grain harvested without documented environmental failure, unsuitable if environmental failure prevented marketable harvest, otherwise unknown including disagreement. Report unknowns separately. Never label an unplanted alternative.

Compare the same pre-sowing rules using district development medians versus field GIS for spatial variables, holding measured critical inputs constant. Abstain on missing critical inputs. Exclude future weather from predictions. Require at least 80% classified coverage among labelled cases per crop and a lower false-suitable fraction among positive calls than baseline at matched coverage. Compare predicted affordability against actual maximum cumulative cash outflows less receipts exceeding opening budget. Compare overrun frequency with and without filtering on the same observed choices and report retained share. Require fewer overruns and at least 80% retention of actually affordable choices.

For each crop require one-sided 95% exact upper error bounds ≤10% for false suitability and ≤5% for overruns among accepted cases. With zero errors the bound is 1 − 0.05^(1/n), requiring 29 positive and 59 affordable independent test farms respectively. These are minimum safety screens, insufficient to establish comparative power. Report paired farm bootstrap intervals for improvements and withhold claims if intervals include zero, denominators are insufficient or dependence invalidates the bounds. These targets are project choices. Access and sample size remain unconfirmed.

## M2.5 Field planner

**Interface experiment · 19 December 2026.** The [saved example](src/earthlab/web/README.md) separates mapped context from fictional decision inputs. WGS84 ellipsoidal area of the M2 rectangle is 14.823866 ha. The central SoilGrids pixel gives pH 7.5 (water, 0–5 cm). Nearby 273-day mean daily ERA5-Land air temperature is 11.7 °C and cumulative ERA5 precipitation rounds to 74 mm. These point summaries give context only. They cannot establish root-zone salinity or irrigation. New boundaries inherit none of them.

**Fictional fixtures only.** The planning form starts with 4,500 m³/ha seasonal irrigation, 150,000,000 UZS cash and 3.5 dS/m ECe. The following values were chosen to exercise the interface. They have no evidentiary status and must never enter the crop inventory or a field recommendation.

| Example | Min water m³/ha | Max ECe dS/m | Sold t/ha | UZS/t | Variable UZS/ha |
|---|---:|---:|---:|---:|---:|
| Winter wheat | 4,200 | 5 | 5 | 3,200,000 | 11,000,000 |
| Winter barley | 3,400 | 7 | 4 | 2,900,000 | 8,000,000 |

Both inclusive conditions and a known ECe are required. Assume all variable expenses paid before any sales. Cash required equals hectares × variable cost per hectare. Revenue equals hectares × marketable t/ha × UZS/t. Round each whole-field amount to UZS before subtracting costs for gross margin. Fixed costs are excluded. Downside multiplies yield and price by 0.75 and 0.80 respectively. Upside uses 1.15 and 1.10. These are sensitivity examples without assigned probabilities. Changing the season does not forecast yield.

For the default plan, wheat requires 163,062,529 UZS and returns a sample gross margin of 74,119,331 UZS. Barley requires 118,590,930 UZS and returns 53,365,919 UZS. Only barley fits the sample budget. Unknown ECe withholds both options. A real comparison requires the M2 evidence and M3–M6 validation.

## Polygon collection and offline replay

For a farmer-selected field the server weights SoilGrids pixels by their
valid area inside the boundary. Weather is an archive query at a
representative point for the requested dates. Report seasonal mean
temperature and total precipitation only for complete seasons. Missing values
and coverage stay explicit in the portable field report. The optional
Urgench example packages the original nearby weather query and twenty soil
layers for offline comparison. Its water, budget and salinity inputs are
illustrative. The demo crop comparison has not been validated against
independent harvests.

## M3 seasonal weather verification · 2026-12-20

The season includes both endpoints in Asia/Tashkent. Count non-null daily
observations independently for ERA5-Land 2 m mean temperature (°C) and ERA5
precipitation (mm). For N calendar days, report ΣT/N and ΣP when the
respective count equals N. Missing days include dates beyond the archive
cutoff. The collector uses a five-day delay as a retrieval policy. A missing
observation leaves the corresponding seasonal statistic null. Reject duplicate
dates, wrong units, nonfinite observations and negative rainfall.

The October 2024–June 2025 Urgench example has 273 of 273 local days for both
series, 11.734 °C mean temperature and 74.1 mm precipitation. These are
regional reanalysis estimates. Coverage measures completeness. Field-scale
accuracy remains unquantified until independent measurements are available.

## M3 source review

| Pilot input | Coverage and units | Applicability |
| --- | --- | --- |
| SoilGrids 2.0 | 250 m nominal grid. The Urgench cache covers four intervals from 0 to 60 cm. Divide mapped pH and organic carbon by 10. Report organic carbon and texture in g/kg. | Static model predictions. Use for context and sampling design. Min and max across pixels describe mapped variation. Local accuracy and prediction intervals are unavailable in this report. |
| ERA5-Land 2 m air temperature via Open-Meteo | 0.1° grid. Daily mean in °C. All 273 local days in the archived Urgench season. | Regional temperature context. The grid is too coarse to resolve field microclimate. |
| ERA5 precipitation via Open-Meteo | 0.25° grid. Daily precipitation in mm water equivalent. All 273 local days in the archived Urgench season. | Regional precipitation context. It cannot establish irrigation delivered to the field. |

[ISRIC product and attribution](https://docs.isric.org/globaldata/soilgrids/)
and [unit and depth definitions](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html)
document the soil inputs. SoilGrids data are CC BY 4.0. Cite Copernicus/ECMWF
and Open-Meteo when using the weather records. The [archive API documentation](https://open-meteo.com/en/docs/historical-weather-api)
lists model coverage and variables. The [provider terms](https://open-meteo.com/en/terms)
limit free API access to non-commercial use under CC BY 4.0.

Collect dated soil lab results with sampling depth and test method on the
same field. Soil salinity requires saturated-paste extract EC (ECe, dS/m).
Record available irrigation for the same season in m³/ha. For validation,
match comparable properties and depths to the soil estimates and compare
weather to local station records for the same days. There are no independent
local records cleared for this comparison. Treat the pilot as exploratory.

## Alternative input candidates

CHIRPS v3 combines satellite and station rainfall at 0.05° within 60° S–60° N,
including Uzbekistan. This is a finer grid than the current 0.25° ERA5
rainfall. Accuracy in Khorezm still needs evaluation.
[Provider FAQ](https://wiki.chc.ucsb.edu/CHIRPS3_FAQ).

Uzhydromet exposes a station data portal with API access by application.
Station distance, completeness and metadata must be checked for each field.
[Portal](https://data.meteo.uz/index.php).

WoSIS provides measured soil profiles with laboratory metadata. Local profile
availability and independence from SoilGrids training observations must be
checked before using it for validation.
[ISRIC](https://isric.org/explore/wosis).

Sentinel-2 provides 10–20 m bands suitable for vegetation monitoring.
These reflectance data require a validated model and local observations to
infer agronomic properties.
[Copernicus](https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html).

## M4 · Historical crop suitability screening

**20 December 2026.** Which species had the closest match to modelled pH and historical temperature, and how much water might be missing? This is a retrospective comparison of alternative whole-field uses. It cannot confirm that a particular cultivar will survive or estimate profit. Adding early onion and potato scenarios alongside the two winter grains is exploratory and does not change the frozen M2 validation cohort.

### Source audit and readiness

All 17 species have [screening records](data/crop_catalog/screening.json). The links below identify the FAO EcoCrop data sheets. Read the Ecology rows for soil pH and temperature and the crop cycle row for days. Each four-number range is ordered from lower envelope through preferred minimum and maximum to upper envelope. EcoCrop uses global species-level references. The model does not transfer them to named cultivars. Original profile estimates remain visible for audit. For example, the barley profile estimates an optimum of 6.5–7.8, while EcoCrop gives 6.5–7.5. The screen uses the latter consistently. The wheat profile lacks pH. A [FAO production overview](https://www.fao.org/4/al376e/al376e.pdf#page=8) suggests 5.5–6.5 for wheat, while EcoCrop prefers 6–7. These differences are a source of model uncertainty. No hard exclusion follows.

Ready requires a complete reference envelope for both factors, a cycle range, seasonal water reference and a reviewed planting scenario fitting the archived October–June dates. A missing calendar means no approved scenario in this release. It says nothing about whether the crop grows locally. Water figures come from [FAO irrigation training manual, Chapter 2, Table 5](https://www.fao.org/4/s2022e/s2022e02.htm). The same approximate range covers barley, wheat and oats. Paddy values do not include all field preparation and seepage needs.

| Species reference | Preferred pH | Preferred °C | Cycle days | Water mm | Readiness or missing input |
|---|---|---|---|---|---|
| [Barley](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1232) | 6.5–7.5 | 15–20 | 90–240 | 450–650 | Ready |
| [Carrot](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=871) | 5.8–6.8 | 15–24 | 40–150 | — | seasonal water need |
| [Chickpea](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=2479) | 6–8.5 | 15–29 | 90–180 | — | seasonal water need, reviewed planting window within October–June |
| [Common bean](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1668) | 5.5–7.5 | 16–25 | 50–270 | 300–500 | reviewed planting window within October–June |
| [Cotton](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1160) | 6–7.5 | 22–36 | 150–200 | 700–1300 | reviewed planting window within October–June |
| [Cucumber](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=817) | 6–7.5 | 18–32 | 40–180 | — | seasonal water need, reviewed planting window within October–June |
| [Maize](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=2175) | 5–7 | 18–33 | 65–365 | 500–800 | reviewed planting window within October–June |
| [Onion](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=551) | 6–7 | 12–25 | 85–175 | 350–550 | Ready |
| [Peanut](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=2199) | 5.5–6.5 | 22–32 | 90–150 | 500–700 | reviewed planting window within October–June |
| [Potato](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1971) | 5–6.2 | 15–25 | 90–160 | 500–700 | Ready |
| [Rice](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1574) | 5.5–7 | 20–30 | 80–180 | 450–700 | reviewed planting window within October–June |
| [Sesame](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1937) | 5.5–7.5 | 20–30 | 40–180 | — | seasonal water need, reviewed planting window within October–June |
| [Soybean](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1150) | 5.5–6.5 | 20–33 | 75–180 | 450–700 | reviewed planting window within October–June |
| [Sugar beet](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=48742) | 6–6.8 | 15–25 | 60–140 | 550–750 | reviewed planting window within October–June |
| [Sunflower](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1191) | 6–7.5 | 17–34 | 70–200 | 600–1000 | reviewed planting window within October–June |
| [Tomato](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=1379) | 5.5–6.8 | 20–27 | 70–150 | 400–800 | reviewed planting window within October–June |
| [Wheat](https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=2114) | 6–7 | 15–23 | 90–250 | 450–650 | Ready |

The [Khorezm winter wheat study, English summary p. 41](https://api.ziyonet.uz/uploads/books/607016/5c052d2e4a839.pdf#page=41) describes October 1–10 for the studied varieties. Use October 5 as a scenario. The [Uzbekistan cereal breeding text, p. 143](https://api.ziyonet.uz/uploads/books/10000014/ikPKG4x6cWAnhru.pdf#page=143) describes mid-October for winter barley, subject to regional variation. Use October 15. Use March 1 for [early potato](https://gov.uz/oz/uchkurgan/news/view/74161) and [spring onion and carrot sowing](https://gov.uz/oz/agro/news/view/89614). These sources support a planting season. The assumed durations of 245, 235, 110, 120 and 100 days respectively are illustrative points inside the species ranges, not observed maturity dates. They keep the cycles inside the available weather window. No regional optimization is implied.

Carrot remains disabled. [Oregon State](https://horticulture.oregonstate.edu/oregon-vegetables/article/carrots-western-oregon) and [Arizona Extension](https://efotg.sc.egov.usda.gov/references/Public/AZ/Water_Use_in_Carrots.pdf) describe water use in specific environments. Neither supplies a transferable local seasonal range. [FAO-56 Table 12](https://www.fao.org/4/x0490e/x0490e0b.htm) provides crop coefficients. Applying them requires reference evapotranspiration, stage lengths and appropriate adjustment. Annual rainfall ranges cannot substitute for seasonal crop demand.

### Index and assumptions

1. For bounds a < b < c < d, define F(x) = max(0, min(1, (x−a)/(b−a), (d−x)/(d−c))). Both preferred endpoints score one. The outer endpoints score zero. Linear slopes and the limiting-factor approach are hypotheses, without local calibration.
2. Soil score is the minimum F of the four M3 polygon-mean SoilGrids pH values in water (0–5, 5–15, 15–30 and 30–60 cm). Each layer needs complete valid area within a fraction tolerance of 0.000001. This assumes comparable pH methods and equal importance of all depths. The 250 m grid may hide within-field extremes. Texture, carbon, salinity and drainage are not inferred from pH.
3. Temperature score is the arithmetic mean of F applied to each ERA5-Land daily mean air temperature during the assumed cycle, excluding December–February as a fixed winter dormancy proxy. This interprets broad reference temperatures as daily preferences. Neither frost damage nor local emergence, vernalization and heat injury are modelled. Regional point weather cannot establish plot conditions.
4. Sum ERA5 precipitation P over the entire inclusive cycle, including winter. Given irrigation I in m³/ha, gross supply B = P + I/10 mm. For approximate demand [L,H], display [max(0,L−B), max(0,H−B)] mm. Multiply by ten for m³/ha. Water score is min(1,B/L). Full credit at L only means the gross amount reaches the low reference. Losses, timing, stored moisture and effective rainfall are unknown. This is a sensitivity calculation, unsuitable for scheduling irrigation.
5. With unknown I, report a rain-only gap and rank by soil and temperature. Explicit zero irrigation includes water in the index. Index = 100 × minimum of included scores, rounded once to one decimal. Equal indices share the same standing. The website lists ties alphabetically. Missing required days, incompatible units or incomplete pH coverage prevent ranking that crop. A zero indicates departure from the screen, not demonstrated biological impossibility. A positive match remains conditional. A water shortfall is flagged even when another factor scores lower.
6. When the 0–5 cm SoilGrids texture fractions are available, check that their field means sum to 1,000 g/kg within 3 g/kg for raster rounding. Normalize the fractions to percentages and classify them using the twelve [USDA texture classes](https://www.nrcs.usda.gov/sites/default/files/2022-09/SSM-ch3.pdf#page=42). The original screening rule gave full credit for an exact match and half credit otherwise. The December 28 FAO audit removed that automatic penalty because the crop profiles do not provide a locally validated response curve. Texture now provides context unless the user explicitly simulates a hypothetical texture-fit score. See [the current methods and full quality audit](SUITABILITY_RU.md#9-аудит-fao-framework-for-land-evaluation-1976-24-table-1a). A mapped surface class does not establish the class throughout the rooting zone.

GAEZ regional classes for 15 crops were recovered from the original SHA-256-pinned FAO files. The 1981–2010 gravity irrigation scenario, vegetation series and fictional financial inputs never enter the score. The generic values do not justify hard local exclusions. The site can show insufficient evidence without requiring manual measurements.

### Reproduction and sensitivity

Run the [offline comparison](src/earthlab/suitability/README.md). The synthetic polygon has mapped pH 7.5294, 7.50, 7.60 and 7.70. For barley the deepest layer gives (8−7.7)/(8−7.5) = 0.60. Daily temperature fit averages 0.635 across 145 active days. The lower score gives 60.0. From October 15 through June 6, rain totals 66.4 mm, leaving a rain-only gap of 383.6–583.6 mm. Entering zero irrigation lowers the index to 100 × 66.4/450 = 14.8. Entering 3,836 m³/ha returns the index to 60.0 under the gross supply assumption.

| Pilot 2024–25 | Soil | Temperature | Cycle rain mm | Index with unknown irrigation |
|---|---:|---:|---:|---:|
| Barley | 60.0 | 63.5 | 66.4 | 60.0 |
| Wheat | 53.3 | 50.1 | 67.2 | 50.1 |
| Onion | 46.2 | 65.6 | 37.2 | 46.2 |
| Potato | 34.8 | 62.7 | 37.2 | 34.8 |

A separate 13.897 ha rectangle near Urgench gave a 50.0 tie for the two grains. MODIS timed out during that run. Both soil and weather were available. Neither run validates predictions. Before field recommendations, test calendar and threshold sensitivity, incorporate full-year multiseason weather and effective water supply, and evaluate errors on withheld observations as specified in M2.

### Within-field map

Crop layers apply the existing M4 pH fit to each cell at 0–5, 5–15, 15–30 and
30–60 cm. The cell score is 100 times the weakest fit among those depths. All
four pH values must be valid. The source is a modelled mean on the nominal
250 m SoilGrids grid. The display preserves cell values with nearest-neighbor
rendering and clips them to the polygon. Local variation below the source
resolution remains unresolved. See the [ISRIC pH dataset](https://data.isric.org/srv/api/records/713396fd-1687-11ea-a7c0-a0481ca9e724?language=all)
and [layer conversion factors](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html).

Vegetation maps use a single Sentinel-2 Collection 1 L2A scene per selected
month. Scene search ranks footprint coverage and reported tile cloud cover.
Up to four candidates are inspected for valid pixels inside the field, stopping
at 98% joint index coverage. Reflectance uses the STAC scale and offset.
The indices use the 20 m SWIR grid, averaged reflectance bands and
nearest-neighbor scene classes. Only SCL vegetation and bare-soil pixels
are retained. NDVI uses red and near infrared, EVI adds blue, and NDMI uses
near infrared and short-wave infrared. Missing cells remain transparent.
The fixed −1 to +1 color scale supports visual comparisons across dates.
These historical reflectance measurements describe surface and canopy
conditions. The crop pH fit and yield require separate evidence. See the
[Copernicus processing guide](https://sentiwiki.copernicus.eu/web/s2-processing)
and [Urgench index reference](research/urgench/indices_c1/README.md).

The combined crop layer extends the within-field pH fit with the same M4
temperature and optional gross water factors. Each cell takes the minimum
of its pH fit and the field-wide factors. A single weather series represents
the field, and the irrigation input is uniform in m³/ha. With unknown
irrigation, the score uses pH and temperature and shows the rain-only gap
separately. With explicit zero irrigation, rainfall alone supplies the water
factor. The map cannot resolve spatial variation in water supply or
temperature. The field-scale screening assumptions and validation limits in
M4 apply. For broader assessment context, see
[FAO SoilFER crop suitability assessment](https://www.fao.org/in-action/soilfer/in-action/crop-suitability-assessment/en).

Crop guidance compares the last two valid observations per sensor and index
within the assumed cycle. Sentinel-2 SAVI uses surface reflectance in the red
and near-infrared bands with L = 0.5. A decrease prompts review of actual crop
stage, harvest dates or irrigation records. Sampling dates and valid pixel
coverage can differ. These changes have no calibrated suitability weights.
[USGS SAVI equation](https://www.usgs.gov/landsat-missions/landsat-soil-adjusted-vegetation-index).

## M5 · Seasonal affordability

Use a common accounting period covering all payments and receipts. Revenue per hectare is the sum of sold tonnes per hectare times each lot's farm-gate price. Gross margin subtracts cash and imputed variable costs. Net profit also subtracts allocated fixed costs and requires explicit complete coverage. Multiply per-hectare amounts by field hectares. The gross-margin break-even average price divides variable costs by total tonnes sold and is undefined at zero sales.

Starting from zero, accumulate dated cash receipts less cash payments, including cash fixed costs. The largest deficit is the opening cash requirement. Charge expenses before same-day receipts where intraday order is unknown. Assume no borrowing, interest, or household cash flows unless the applicable enterprise costs are entered. Compare this requirement inclusively with the farmer's available opening balance. Rank only suitable, affordable crops using the same period's gross margin. Scenario ledgers are explicit assumptions without probability weights.

**Hand check.** On two fictional hectares both crops sell 4 t/ha. Barley's seven variable items each cost 1 million UZS/ha, including one noncash labour item. At 3 million UZS/t, revenue is 12 million/ha and gross margin is 5 million/ha. Its six cash items require exactly 12 million for the field. Wheat at 4 million UZS/t with each item costing 1.5 million/ha earns 11 million for the field versus barley's 10 million, but needs 18 million before harvest. At 1.5 million UZS/t barley loses 2 million across the field. Its break-even price is 7 million / 4 = 1.75 million UZS/t.

**Pilot evidence.** Khorezm's private wheat farms averaged 4.1 harvested t/ha in 2005 (Table 5.3). The surveyed farms averaged 3.6 t/ha. Neither figure measures tonnes sold per hectare in the pilot season. The 2025 Khorezm receiving inspection counted 103,176 tonnes and reported quality, without farm-level area, prices or payment schedules. We lack matched pilot receipts and dated costs for wheat and barley, including noncash labour and allocated overhead. The pilot therefore has no evidence-backed economic ranking. Collect sales slips, input invoices, payment dates and labour records for the same farms and accounting period before M6. [Rudenko, chapter 5](https://www.zef.de/fileadmin/webfiles/downloads/projects/khorezm/downloads/Publications/Doctoral_Theses/Rudenko_2008.pdf#page=140), [Khorezm grain inspection](https://gov.uz/ru/agroinspeksiya/news/view/64741).

Regional market benchmarks now cover eight crop commodities across all 14 SIAT regional series. The [monthly export and reproduction instructions](data/economics/README.md#regional-price-observations) retain nominal prices and re-express December observations in December 2025 UZS using chained national CPI. Market stage and sale month matter when comparing a farm receipt to these benchmarks.

### Radiation-based crop water score

For complete crop-cycle radiation and temperature, compute daily reference
evapotranspiration as 0.0135 × 0.408 × Rs × max(0, Tmean + 17.8) mm/day.
Rs is ERA5 incoming shortwave energy in MJ/m²/day. The 0.408 factor converts
energy to equivalent water depth. The zero floor is an implementation
assumption. The equation is empirical. [Hargreaves equation and units](https://doi.org/10.3390/su10114277).

Seasonal crop demand is the sum of daily reference ET × Kc. The coefficient
curve uses initial, development, mid-season and late-season stages, with
linear transitions during development and senescence. The code records the
chosen stage durations and coefficients for each species. Scaling the stage
lengths to the assumed planting cycle, selecting the frozen-soil winter
wheat initial value, and using tabulated coefficients without local wind or
humidity adjustment are exploratory choices. [FAO-56 chapter 6, Tables 11 and 12](https://www.fao.org/4/x0490e/x0490e0b.htm).

With a known irrigation amount, water fit is min(1, gross supply / estimated
demand). With unknown irrigation, report the rain-only gap. Missing daily
radiation or temperature anywhere in the cycle selects the earlier seasonal
reference method, identified on the card. The gross balance omits delivery
losses and stored water. Soil moisture at two shallow model levels does not
establish field capacity, wilting point or depletion across the crop root
zone. [FAO-56 chapter 8](https://www.fao.org/4/x0490e/x0490e0e.htm).

For the October 2024–June 2025 pilot, 273 daily reference ET estimates sum
to 771.1 mm. The Open-Meteo ERA5 FAO reference series totals 930.1 mm over
the same dates, a 17.1% lower total for the radiation method. This comparison
uses gridded models and measures method sensitivity. Field validation would
require independent local observations. For barley the stage-adjusted cycle
demand is 457.4 mm. Rain supplies 66.4 mm, giving 14.5/100 when irrigation
is explicitly zero. [Comparison series](https://archive-api.open-meteo.com/v1/archive?longitude=60.5&latitude=41.56&start_date=2024-10-01&end_date=2025-06-30&timezone=Asia%2FTashkent&daily=et0_fao_evapotranspiration&models=era5).

## Annual screening update, 22 December 2026

The October–September screen includes 17 species. Each calendar URL in
data/crop_catalog/screening.json supports a planting window. Dates and durations
are scenario assumptions within the EcoCrop envelopes. They do not establish
cultivar maturity. In particular, cotton, chickpea and sugar beet have different
cycle lengths in the local profiles. Peanut harvest may extend into October
outside the simulated period. The Khorezm dates for cotton and maize use
[Table 3.3](https://www.cawater-info.net/bk/water_land_resources_use/english/english_ver/wb/18.pdf#page=55).

[FAO-56 tables 11 and 12](https://www.fao.org/4/x0490e/x0490e0b.htm)
provide stage proportions and crop coefficients. Stage lengths scale to each
scenario. Chickpea uses dry bean stage proportions with chickpea coefficients.
Where ranges exist, demand.py fixes a scenario value. For carrot, cucumber,
chickpea and sesame there is no fallback water range. Missing radiation or
temperature precludes a score. Rice ET excludes seepage and initial flooding.
Historical demand is unsuitable for sizing irrigation infrastructure.
## GIS estimate of soil salinity

The planner uses the 2024 modelled ECe of the 0–30 cm soil layer as a screening
proxy when a laboratory root-zone measurement is unavailable. It weights each
pixel by its intersection with the field in EPSG:6933 and omits the GIS factor
when valid pixels do not cover the field. The nominal 1 km grid can be coarser
than the field, and the selected weather season does not change the raster
year. This component cannot resolve within-field variation below the native
grid or represent deeper soil salinity by itself.
[Raster and attribution](data/salinity/README.md)

## M4 · Land cover and fertility

Class 60 of ESA WorldCover 2021 v200 indicates bare or sparse vegetation.
It can include dunes, bare rock and exposed soil. The class triggers a
site verification warning when it covers the entire field in the bundled
overview. Land cover has no calibrated crop response in this screen.
The coarse historical map may miss small fields or recent conversion.
[ESA WorldCover product manual](https://worldcover2021.esa.int/data/docs/WorldCover_PUM_V2.0.pdf#page=15)

Irrigation scenarios change the gross water supply term. Assessing a proposal
for irrigated cultivation also requires effective rooting depth, water
retention, drainage, root-zone salinity, available nutrients, access to usable
water and the cost of site preparation and operation.
[FAO land evaluation for irrigated agriculture](https://www.fao.org/4/x5648e/x5648e04.htm)

The field report displays thickness-weighted means of 0–5, 5–15 and 15–30 cm
SoilGrids predictions for organic carbon and total nitrogen. Carbon below
2 g/kg (0.2%) is flagged using the very-poor organic carbon description in
GAEZ 2009, section 6.3. The threshold flags a soil property. Crop response and
fertilizer rates depend on locally comparable measurements of available
nutrients, crop demand and management. Both mapped indicators are diagnostic.
[FAO GAEZ model documentation](https://www.fao.org/fileadmin/user_upload/gaez/docs/GAEZ_Model_Documentation.pdf)
· [ISRIC SoilGrids layer units](https://dev-docs.isric.containers.wur.nl/globaldata/soilgrids/SoilGrids_faqs_01.html)
