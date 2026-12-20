# EarthLab evidence inventory

Generated from the crop profiles and source catalogue. See the [research notes](../../SCIENCE.md) for the comparison with the methodology and the interpretation of conflicting observations.

Counts cover parameter objects, including individual yield observations. Descriptive lists and variety metadata are outside these counts. A variety label describes the stated scope of a claim. Every parameter still needs review before use in a field decision.

| Profile | Variety | Crop | Region | Estimated | Unknown | Total |
|---|---:|---:|---:|---:|---:|---:|
| [Barley · Dobrinya 3](../../crops/barley/dobrinya_3.json) | 0 | 20 | 3 | 6 | 18 | 47 |
| [Carrot · Mirzoi qizil-228](../../crops/carrot/mirzoi_qizil_228.json) | 9 | 21 | 4 | 3 | 18 | 55 |
| [Chickpea · Iroda 96](../../crops/chickpea/iroda_96.json) | 1 | 17 | 7 | 6 | 16 | 47 |
| [Common bean · Zvezda Vostoka](../../crops/common_bean/zvezda_vostoka.json) | 8 | 23 | 0 | 3 | 13 | 47 |
| [Cotton · Buxoro-102](../../crops/cotton/buxoro_102.json) | 9 | 20 | 4 | 6 | 14 | 53 |
| [Cucumber · Zilol](../../crops/cucumber/zilol.json) | 0 | 24 | 6 | 0 | 17 | 47 |
| [Maize · O‘zbekiston 601 YESV](../../crops/maize/ozbekiston_601_esv.json) | 2 | 21 | 4 | 6 | 15 | 48 |
| [Onion · Peshpaz](../../crops/onion/peshpaz.json) | 0 | 26 | 4 | 0 | 17 | 47 |
| [Peanut · Salomat](../../crops/peanut/salomat.json) | 0 | 20 | 4 | 6 | 16 | 46 |
| [Potato · Arizona](../../crops/potato/arizona.json) | 0 | 24 | 6 | 3 | 15 | 48 |
| [Rice · Guliston](../../crops/rice/guliston.json) | 7 | 20 | 2 | 6 | 13 | 48 |
| [Sesame · Tashkentskiy 122](../../crops/sesame/tashkentskiy_122.json) | 9 | 16 | 3 | 6 | 17 | 51 |
| [Soybean · Nafis](../../crops/soybean/nafis.json) | 13 | 21 | 3 | 6 | 12 | 55 |
| [Sugar beet · Ariana](../../crops/sugar_beet/reference_profile.json) | 0 | 21 | 3 | 6 | 17 | 47 |
| [Sunflower · KK-60](../../crops/sunflower/kk_60.json) | 4 | 20 | 3 | 6 | 14 | 47 |
| [Tomato · Bohodir](../../crops/tomato/bohodir.json) | 7 | 26 | 3 | 0 | 17 | 53 |
| [Wheat · Chillaki](../../crops/wheat/chillaki.json) | 15 | 2 | 4 | 0 | 32 | 53 |

## Evidence gaps by variety

### Barley · Dobrinya 3

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC005, SRC017, SRC018, SRC019, SRC021, SRC027, SRC030, SRC038, SRC044, SRC057, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC005, SRC057

### Carrot · Mirzoi qizil-228

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.seasonal_requirement_mm.minimum`, `water.seasonal_requirement_mm.maximum`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC015, SRC017, SRC018, SRC019, SRC020, SRC027, SRC028, SRC030, SRC034, SRC035, SRC036, SRC041, SRC064
- Direct download failed on 2026-12-19 — SRC015, SRC020, SRC028, SRC041

### Chickpea · Iroda 96

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.seasonal_requirement_mm.minimum`, `water.seasonal_requirement_mm.maximum`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.plant_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC006, SRC017, SRC018, SRC019, SRC022, SRC027, SRC030, SRC044, SRC045, SRC046, SRC055, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC006, SRC022, SRC045, SRC046, SRC055

### Common bean · Zvezda Vostoka

- Missing variety metadata — country_of_origin
- Unknown — `climate.growing_degree_days`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC013, SRC017, SRC018, SRC019, SRC020, SRC021, SRC027, SRC030, SRC064
- Direct download failed on 2026-12-19 — SRC020

### Cotton · Buxoro-102

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC004, SRC017, SRC018, SRC019, SRC021, SRC027, SRC030, SRC043, SRC044, SRC051, SRC052, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC004

### Cucumber · Zilol

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.seasonal_requirement_mm.minimum`, `water.seasonal_requirement_mm.maximum`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC008, SRC017, SRC018, SRC019, SRC020, SRC022, SRC025, SRC027, SRC030, SRC044, SRC050, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC020, SRC022

### Maize · O‘zbekiston 601 YESV

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC012, SRC017, SRC018, SRC019, SRC021, SRC022, SRC027, SRC030, SRC039, SRC043, SRC044, SRC052, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC022

### Onion · Peshpaz

- Missing variety metadata — country_of_origin, registration_year
- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC009, SRC017, SRC018, SRC019, SRC020, SRC025, SRC027, SRC030, SRC037, SRC044, SRC059, SRC060, SRC061, SRC062, SRC063, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC009, SRC020, SRC063

### Peanut · Salomat

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC017, SRC018, SRC019, SRC021, SRC022, SRC027, SRC030, SRC042, SRC064
- Direct download failed on 2026-12-19 — SRC022

### Potato · Arizona

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC007, SRC017, SRC018, SRC019, SRC020, SRC027, SRC030, SRC043, SRC044, SRC047, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC007, SRC020

### Rice · Guliston

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC017, SRC018, SRC019, SRC022, SRC027, SRC029, SRC030, SRC043, SRC044, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC022

### Sesame · Tashkentskiy 122

- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.salinity_ec.maximum`, `soil.organic_matter`, `water.seasonal_requirement_mm.minimum`, `water.seasonal_requirement_mm.maximum`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC011, SRC017, SRC018, SRC019, SRC022, SRC023, SRC027, SRC030, SRC031, SRC044, SRC048, SRC049, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC011, SRC022, SRC049

### Soybean · Nafis

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.plant_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.potential_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC006, SRC017, SRC018, SRC019, SRC021, SRC022, SRC027, SRC030, SRC032, SRC040, SRC044, SRC058, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC006, SRC022, SRC032

### Sugar beet · Ariana

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.average_yield_t_ha`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC017, SRC018, SRC019, SRC020, SRC021, SRC022, SRC024, SRC026, SRC027, SRC030, SRC044, SRC054, SRC060, SRC061, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC020, SRC022

### Sunflower · KK-60

- Unknown — `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`
- Estimated — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC010, SRC017, SRC018, SRC019, SRC027, SRC030, SRC044, SRC053, SRC060, SRC064, SRC066

### Tomato · Bohodir

- Missing variety metadata — registration_year, recommended_regions
- Unknown — `climate.growing_degree_days`, `climate.photoperiod`, `soil.salinity_ec.optimal`, `soil.organic_matter`, `water.soil_moisture`, `water.crop_coefficients.development`, `growth.plant_height_cm`, `sowing.seeding_rate`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `productivity.maximum_yield_t_ha`, `productivity.potential_yield_t_ha`, `productivity.thousand_seed_weight_g`
- Only the ECOCROP overview cited for a populated reference — `climate.frost_tolerance`, `climate.heat_tolerance`, `soil.drainage`, `resistance.heat`, `resistance.frost`
- Profile sources — SRC014, SRC017, SRC018, SRC019, SRC020, SRC022, SRC025, SRC027, SRC030, SRC033, SRC044, SRC050, SRC056, SRC060, SRC064, SRC066
- Direct download failed on 2026-12-19 — SRC014, SRC020, SRC022

### Wheat · Chillaki

- Unknown — `climate.temperature.minimum`, `climate.temperature.optimal`, `climate.temperature.maximum`, `climate.growing_degree_days`, `climate.photoperiod`, `climate.heat_tolerance`, `soil.ph.minimum`, `soil.ph.optimal`, `soil.ph.maximum`, `soil.drainage`, `soil.salinity_ec.optimal`, `soil.salinity_ec.maximum`, `soil.organic_matter`, `soil.rooting_depth_cm`, `water.waterlogging_tolerance`, `water.soil_moisture`, `water.crop_coefficients.initial`, `water.crop_coefficients.development`, `water.crop_coefficients.mid_season`, `water.crop_coefficients.late_season`, `growth.root_depth_cm`, `sowing.sowing_period`, `sowing.plant_spacing_cm`, `sowing.row_spacing_cm`, `nutrients.nitrogen`, `nutrients.phosphorus`, `nutrients.potassium`, `nutrients.sulfur`, `resistance.heat`, `resistance.salinity`, `resistance.waterlogging`, `productivity.potential_yield_t_ha`
- Profile sources — SRC003, SRC017, SRC065
- Direct download failed on 2026-12-19 — SRC003

## Source register

Direct HTTP results are a snapshot from 2026-12-19. A successful response confirms retrieval only. A failure may be temporary. References count parameter citations, including explanations of unknowns. A zero count indicates background or unused material. The [catalogue](sources.json) records publisher, year, intended use and limitations.

| ID | Source | Type | Access | References |
|---|---|---|---|---:|
| SRC001 | [EarthLab crops README (schema specification)](<https://github.com/x3tra/EarthLab/blob/main/crops/README.md>) | schema | 200 | 0 |
| SRC002 | [Plant seed catalog / State Register 2026 context](<https://uzbekseeds.uz/en/navlar-katalogi/>) | official catalogue | 500 | 0 |
| SRC003 | [Chillaki — Plant seed catalog](<https://new.uzbekseeds.uz/en/navlar-katalogi/34/>) | official catalogue | 500 | 10 |
| SRC004 | [Buxoro-102 — Plant seed catalog](<https://new.uzbekseeds.uz/en/navlar-katalogi/3/>) | official catalogue | 500 | 9 |
| SRC005 | [Dobrinya 3 — Plant seed catalog](<https://new.uzbekseeds.uz/en/navlar-katalogi/347/>) | official catalogue | 500 | 0 |
| SRC006 | [Seed production — grain legumes list](<https://uzbekseeds.uz/en/urugchilik/?ekin=legume>) | official catalogue | 500 | 0 |
| SRC007 | [Arizona — Plant seed catalog / potato list](<https://new.uzbekseeds.uz/en/navlar-katalogi/702/>) | official catalogue | 500 | 0 |
| SRC008 | [Agrotechnical measures for cucumber cultivation](<https://gov.uz/ru/agro/news/view/18348>) | extension | 200 | 3 |
| SRC009 | [To‘qsonbosti crop season / onion varieties](<https://uzbekseeds.uz/yangiliklar/toqsonbosti-ekinlari-mavsumi-boshlandi-wp1891/>) | extension | 500 | 1 |
| SRC010 | [O‘simlikshunoslik fanidan amaliy mashg‘ulotlar (practical crop science manual)](<https://arm.ssuv.uz/frontend/web/books/68d50b1dd18f5.pdf>) | textbook | 200 | 4 |
| SRC011 | [O‘zbekistonda yetishtiriladigan kunjut navlari (Sesame varieties grown in Uzbekistan)](<https://doi.org/10.71337/inlibrary.uz.journal-science-innovative.71866>) | research article | 404 | 4 |
| SRC012 | [Maize sowing dates and schemes: O‘zbekiston 601 ESV](<https://agris.fao.org/search/en/providers/126429/records/6aac276867233b48113c803b>) | bibliographic record | 200 | 0 |
| SRC013 | [Varieties of vegetable beans in Uzbekistan](<https://myjournal.uz/uploads/varieties-of-vegetable-beans-in-uzbekistan.pdf>) | research article | 200 | 9 |
| SRC014 | [Seed production — vegetables list](<https://uzbekseeds.uz/en/urugchilik/?ekin=vegetable>) | official catalogue | 500 | 0 |
| SRC015 | [Carrot germplasm accession Mirzoi Krasnaia 228](<https://npgsweb.ars-grin.gov/gringlobal/accessiondetail?id=1241823>) | germplasm record | ReadTimeout | 0 |
| SRC016 | [The Billur rice variety](<https://uzbekseeds.uz/en/press-markaz/video/?topic=center>) | official catalogue | 500 | 0 |
| SRC017 | [Chapter 3: Crop Water Needs (FAO training reference / Irrigation Water Management: Training Manual No. 3)](<https://www.fao.org/4/s2022e/s2022e07.htm>) | technical reference | 200 | 114 |
| SRC018 | [Annex 3: Rooting depth](<https://www.fao.org/4/y5749e/y5749e0j.htm>) | technical reference | 200 | 30 |
| SRC019 | [ECOCROP — Database of crop constraints and characteristics](<https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/en>) | database metadata | 200 | 167 |
| SRC020 | [Appendix of Useful Tables — vegetable soil pH tolerances](<https://aggie-horticulture.tamu.edu/vegetable/guides/organic-vegetable-production-guide/appendix-of-useful-tables/>) | extension | 403 | 18 |
| SRC021 | [Soil salinity resources / crop salinity tolerance table](<https://eit-wagpress-prod.s3.amazonaws.com/media/documents/2024-Salinity-Resources.pdf>) | extension | 200 | 0 |
| SRC022 | [Uzbekistan 2024 State Register of agricultural crops recommended for sowing](<https://www.agro.uz/wp-content/uploads/2024/06/reyestr-05.06.2024.pdf>) | official catalogue | Timeout, indexed PDF read | 1 |
| SRC023 | [Efficiency of seed production in growing sesame variety in the southern region of Uzbekistan](<https://agris.fao.org/search/en/records/6970e59d358c6013267e01c0>) | bibliographic record | 200 | 3 |
| SRC024 | [Sugar beet production in all categories of farms (SIAT)](<https://siat.stat.uz/data/320/?lang=en>) | official statistics | 200 | 0 |
| SRC025 | [Modeling the impact of climate change on the climatic suitability of some horticultural crops](<https://riviste.fupress.net/index.php/IJAm/article/download/3064/2429?inline=1>) | research article | 200 | 9 |
| SRC026 | [AquaCrop Reference Manual — Annexes: Sugar beet crop phenology and root-zone development](<https://www.fao.org/fileadmin/user_upload/faowater/docs/Annexes.pdf>) | technical reference | 200 | 0 |
| SRC027 | [Annex 1. Crop salt tolerance data (FAO Irrigation and Drainage Paper 29 Rev. 1)](<https://www.fao.org/4/y4263e/y4263e0e.htm>) | technical reference | 200 | 32 |
| SRC028 | [Sabzavotchilik (Vegetable Growing) — textbook](<https://uzsmart.uz/kitoblar/files/Elektron%20kutubxona/Meva-sabzavotchilik_va_uzumchilik/Sabzavotchilik%20Ostonokulov%202010.pdf>) | textbook | 403 | 1 |
| SRC029 | [Ultra-early rice variety “Guliston”](<https://staff.tiiame.uz/storage/users/764/articles/OKrkk2TZMYDLqOQK0cNcF4i2UXRK56q44oy2UgYp.pdf>) | research article | 200 | 9 |
| SRC030 | [Crop Evapotranspiration: Guidelines for Computing Crop Water Requirements (FAO Irrigation and Drainage Paper 56)](<https://www.fao.org/4/X0490E/x0490e0b.htm>) | technical reference | 200 | 64 |
| SRC031 | [Selection of primary sources for the creation of early, high-yield and heat-resistant export varieties of sesame for the southern regions of our republic](<https://scientists.uz/uploads/journal/202502D.pdf>) | research article | 200 | 6 |
| SRC032 | [Soya navlari hosildorligining ekish muddat va me’yorlariga bog‘liqligi (Dependence of soybean variety yield on sowing date and rate)](<https://api.scienceweb.uz/storage/publication_files/10620/28343/67a1ce1259ed2___4-%D1%81%D0%BE%D0%BD%2C%202024.pdf#page=191>) | research article | ConnectionError | 3 |
| SRC033 | [Comparative study of tomato varieties for repeated cultivation in irrigated meadow-sierozem soils of Samarkand region](<https://agriacad.eu/ojs/index.php/bjcs/article/view/2099>) | research article | 200 | 5 |
| SRC034 | [TIAME conference proceedings (90th anniversary): Uzbek carrot cultivar descriptions, including Mirzoi qizil-228](<https://cdn.tiiame.uz/assets/uploads/cda7deb70bfd49bf83a9d9f26f56aac0.pdf#page=251>) | proceedings | 200 | 4 |
| SRC035 | [Ovoshchevodstvo (Vegetable Growing), 4th edition](<https://www.agrowebcee.net/fileadmin/content/aw-uzbekistan/files/library/Ovoshchevodstvo..pdf>) | textbook | 200 | 1 |
| SRC036 | [“Early carrot” Cultivation Technology](<https://tdau.uz/en/carrot-cultivation-technology/>) | extension | 200 | 3 |
| SRC037 | [Сезонная культура: секреты выращивания лука](<https://gov.uz/ru/agro/news/view/208075>) | extension | 200 | 3 |
| SRC038 | [Care of autumn crops](<https://gov.uz/en/paxtachi/news/view/222659>) | extension | 200 | 2 |
| SRC039 | [Urug‘ ekish muddatlari va tizimlarining makkajo‘xori nav va duragaylarining unuvchanligi, ko‘chat qalinligi va ko‘chatlarning yashovchanligiga ta’siri](<https://qxjurnal.uz/index.php/qx/article/view/2>) | research article | 200 | 4 |
| SRC040 | [Natural source of protein](<https://tdau.uz/en/natural-source-of-protein/>) | extension | 200 | 2 |
| SRC041 | [Meva-sabzavotchilik (Fruit and Vegetable Growing) — vocational college textbook](<https://uzsmart.uz/kitoblar/files/Elektron%20kutubxona/Meva-sabzavotchilik_va_uzumchilik/D.Y.Yormatova%20%20Meva%20sabzavotchilik.pdf#page=39>) | textbook | 403 | 11 |
| SRC042 | [Groundnut Production in Central Asia and Caucasus Countries: Outlook for the Future](<https://oar.icrisat.org/10033/1/Groundnut%20production%20in%20Central%20Asia%20and%20Caucases%20Countries_Outlook%20for%20the%20future.pdf#page=28>) | technical reference | 200 | 8 |
| SRC043 | [Sustainable Development Goals in the Republic of Uzbekistan (2nd edition)](<https://nsdg.stat.uz/publication/2025/en.pdf#page=12>) | official statistics | 200 | 4 |
| SRC044 | [Crops and livestock products — FAOSTAT dataset metadata](<https://data.fao.org/catalog/iso/d24a448b-3b62-4c09-8c1d-4a39bb599876>) | database metadata | 200 | 14 |
| SRC045 | [New Varieties of Chickpea in Rainfed Fields](<https://inlibrary.uz/index.php/ajahi/article/download/84343/86168>) | research article | 403 | 3 |
| SRC046 | [Agrotechnology for Growing Spring Crops on Rainfed Lands of Uzbekistan](<https://cyberleninka.ru/article/n/agrotechnology-for-growing-spring-crops-on-rainfed-lands-of-uzbekistan/pdf>) | extension | 403 | 4 |
| SRC047 | [Bahorgi kartoshkani yetishtirish bo‘yicha tavsiyalar (Recommendations for spring potato cultivation)](<https://gov.uz/oz/oqoltin/news/view/141339>) | extension | 200 | 4 |
| SRC048 | [The effect of sowing dates on the growth and yield components of sesame cultivars](<https://refocus-conferences.uz/index.php/PCISJRF/article/view/2680>) | research article | 200 | 3 |
| SRC049 | [Studying the effect of sowing norms and times on the productivity of the sesame variety in the soil-climate conditions of the Republic of Karakalpakstan](<https://inlibrary.uz/index.php/ajast/article/view/84352>) | research article | 403 | 2 |
| SRC050 | [Dala chetlarida sabzavot va poliz ekinlarini yetishtirish texnologiyasi (Technology for growing vegetables and melons on field edges)](<https://gov.uz/oz/agro/news/view/89614>) | extension | 200 | 4 |
| SRC051 | [Cotton, Water, Salts and Soums: Economic and Ecological Restructuring in Khorezm, Uzbekistan — Agro-Meteorological Trends of Recent Climate Development](<https://staff.tiiame.uz/storage/users/162/books/eFBFM5vQLv3psK4F0U8XEWycrOnkk2T9ZewbQSnY.pdf#page=46>) | textbook | 200 | 2 |
| SRC052 | [Recommended terms of sowing by province — Table 3.3 in Management of Water-Salt Processes on Irrigated Lands](<https://www.cawater-info.net/bk/water_land_resources_use/english/english_ver/wb/18.pdf#page=55>) | technical reference | 200 | 4 |
| SRC053 | [Productivity of Early Varieties of Sunflowers Sown at Different Times in Irrigated Conditions of Uzbekistan](<https://repo.journalnx.com/index.php/nx/article/view/822>) | research article | 200 | 2 |
| SRC054 | [Sugar beet planting and harvest calendar (FAO Crop Calendar transcribed by agroecological zone)](<https://agricultureid.com/crop-calendars/sugar-beet>) | secondary data | 200 | 2 |
| SRC055 | [The effects of salinity and sodicity upon nodulation and nitrogen fixation in chickpea (Cicer arietinum)](<https://doi.org/10.1093/aob/mcf097>) | research article | 403 | 1 |
| SRC056 | [Tomato varieties of Uzbek breeding for different uses (conference proceedings)](<https://agroilm.uz/wp-content/uploads/2026/09/%D0%A1%D0%9F%D0%AD%D0%B2%D0%B0%D0%9A%D0%98%D0%A2%D0%98_%D0%90%D0%BD%D0%B6%D1%83%D0%BC%D0%B0%D0%BD_%D1%82%D1%9E%D0%BF%D0%BB%D0%B0%D0%BC%D0%B8_%D1%81%D0%B6%D0%B0%D1%82%D1%8B%D0%B9.pdf>) | proceedings | 200 | 2 |
| SRC057 | [Dobrinya 3 — Plant seed catalog](<https://new.uzbekseeds.uz/en/navlar-katalogi/347/>) | official catalogue | 500 | 0 |
| SRC058 | [Assessment of the value characteristics of local “Sochilmas” and “Nafis” varieties of soy](<https://internationaljournals.co.in/index.php/giirj/article/download/4372/4082>) | research article | 200 | 11 |
| SRC059 | [Substantiation of the shape and geometric dimensions of the ridge for sowing onion seeds](<https://ittjournal.uz/article.php?id=157>) | research article | 200 | 2 |
| SRC060 | [Uzbekistan: Crops and Farm Production — FAOSTAT 2024 crop table](<https://growearth.farm/regions/uzbekistan>) | secondary data | 200 | 13 |
| SRC061 | [Crop yields in Uzbekistan, 2024 — crop-level yields and harvested area](<https://husfarm.com/crop-yields/country/uzbekistan/>) | secondary data | 200 | 1 |
| SRC062 | [Physical-mechanical properties of onion seeds and soil](<https://doi.org/10.22616/ERDev.2024.23.TF095>) | proceedings | 200 | 2 |
| SRC063 | [Mechanism of Allium Crops Bulb Enlargement in Response to Photoperiod: A Review](<https://doi.org/10.3390/ijms21041325>) | review | 403 | 1 |
| SRC064 | [AquaCrop Reference Manual, Version 7.2 — Annex I: Crop parameters](<https://www.fao.org/media/docs/aquacroplibraries/default-document-library/annexesaquacropversion7-2.pdf>) | technical reference | 200 | 18 |
| SRC065 | [Catalog of the Wheat Varieties Released in Uzbekistan](<https://mel.cgiar.org/reporting/downloadmelspace/hash/bbb4013f85e73b800c62300571d5cfcb/v/9ece45bc3e73051aed9ff849d6b51382>) | scientific catalogue | 200 | 9 |
| SRC066 | [FAOSTAT Crops and livestock products (QCL), normalized bulk data](<https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip>) | official statistics | 200 | 13 |
