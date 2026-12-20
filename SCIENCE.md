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
