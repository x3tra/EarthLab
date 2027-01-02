# GAEZ regional reference

FAO / IIASA GAEZ v4, historical 1981–2010, low inputs, gravity irrigation, current cropland.
The 15 rasters are unresampled windows covering the planner extent with a one-degree margin.
The index records source URLs, source SHA-256 and local checksums. Run
`uv run --frozen python data/gaez/build.py` to regenerate from the source pins in the pilot.
Rasterio/GDAL versions can change compressed file hashes. A raw 5 arc-minute regional
class at a representative point is context only. It is never used as a field score.

## Fertility reference tables

The separate `fertility_reference.json` contains the SOC, whole-soil CEC and coarse-fragment thresholds selected from the official FAO/IIASA GAEZ v4
[appendices workbook](https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/documentation/GAEZ4_Appendices.xlsx)
linked on the [Supporting Documentation portal](https://gaez.fao.org/pages/glossary).
Its SHA-256, worksheet, row, original crop name, column coordinates and
six ratings are preserved. The worksheet metadata specifies rain-fed/sprinkler
(A6-3.1), gravity (A6-4.1) and drip (A6-5.1). Do not substitute similarly
named crops or copy across irrigation systems.
Regenerate with `python data/gaez/build_fertility.py /path/to/GAEZ4_Appendices.xlsx`
using openpyxl; the script rejects a changed workbook checksum. No workbook
or live GAEZ request is needed at runtime.

## SQ1–SQ7: availability and optional regional evidence

* [FAO legacy soil-quality data](https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v12/soil-qualities-data/en/):
  seven ASCII layers, cited as GAEZ 2008. Classes 1–4 are ordinal limitations;
  classes 5–7 describe non-soil, permafrost or water. Do not convert them to
  percentages, average class codes, or apply a crop/input-specific penalty.
* [GAEZ v4 model documentation](https://gaez-v4-data.fao.org/data/documentation/GAEZ%20v4%20Model%20Documentation.pdf),
  section 6.4: crop-, input- and water-system-specific attribute ratings and
  profile aggregation. The publicly catalogued combined maize rainfed high/low
  soil suitability rasters are not seven separate SQ layers:
  [high](https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/LR/soi2/siHr_sss_mze.tif),
  [low](https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/LR/soi2/siLr_sss_mze.tif).
  Both files were downloaded and verified to be 30-arcsecond thematic grids with
  codes 0–9, not continuous 0–100 ratings. The palette maps codes 1–9 to the
  classes in figures 6-4/6-5; code 0 is background. They are separate maize-only
  contextual evidence, not a numeric score.
* [GAEZ v5 portal](https://gaez.fao.org/): uses newer soil data and model.
  The subsequently located v5 SQX and RES05 datasets are integrated separately below. Do not transfer v4 tables to v5.

Optional one-time download (large global grids; retries skip existing files):
```sh
uv run --frozen python -m earthlab.gaez_soils
```
The downloader streams the seven FAO legacy URLs plus two v4 rainfed maize soil-only grids, records content hashes and
sizes, validates the geographical 5-arcminute (legacy) or 30-arcsecond (v4 maize) grid, and caches under
`.local/gaez-soil-qualities/`. The original unresampled grids are used for
polygon intersection in EPSG:6933. All seven original FAO ASCII grids and both maize GeoTIFFs were successfully
downloaded and inspected. The old grids are 4320 × 2160, the v4 maize grids
43200 × 21600; invalid or unavailable files fail explicitly.
Use `--legacy-only` to skip the two maize layers. Collection writes class area fractions
and coverage to `gaez-soil-qualities.json` and the field report; collect again
after populating the cache. No global download is triggered by a field request.
This contextual evidence does not change any score. A field smaller than a
cell receives only regional evidence, not a field-scale soil diagnosis.

The coarse-fragment rating is extracted from columns BX:CC (76–81) in the
same workbook, and uses the workbook's increasing upper limits, skipping
sentinel 999. This is one shared attribute of SQ3/SQ7 in SoilGrids 0–30 cm,
not two penalties. The FAO document's narrative example of 60% fragments
for rainfed maize disagrees with Table 6-6 and the workbook (50 by the latter
tables, not 10); the detailed workbook is the explicitly chosen reference.
Upper bounds are inclusive as a workbook interpretation (the printed rice
example instead uses a strict first bound). No interpolation or new thresholds.


## GAEZ v5: official crop suitability and SQX (separate reference)

In the analysis screen, open **Official GAEZ v5**, choose one of four
water/management scenarios, then load the data. The new comparison column
and sort criterion rank the *published* crop suitability (RES05-SXX30AS),
independent from EarthLab's field screening and What-if adjustments. Export
JSON includes the v5 scenario, scores, coverage, source files and soil evidence.
Neither SQX nor RES05 modifies the legacy factors, predicted yield or economics.

* [FAO SQX catalogue](https://data.fao.org/catalog/api/3/action/package_show?id=476ffbd9-4af5-4429-bf99-2df6a34b5733):
  SQ0–SQ7, HIM and LIM, dominant soil, **reference maize**, 30 arcseconds,
  HWSD v2.01. Water system is not specified; do not assign SQX to other crops.
* [Official SQX legend](https://data.apps.fao.org/gismgr/api/v2/catalog/workspaces/GAEZ-V5/styles/SQX/sld):
  codes 1–10 are successive rating deciles; 0 is background, 11 steep
  terrain, 12 permafrost/glacier, 13 miscellaneous/no information, 14 water.
  SQ0 is the most limiting quality rating, not a factor in SSR.
* [RES05 data dictionary](https://data.apps.fao.org/catalog/dataset/514c92d5-9e01-4c70-814a-80ea1ca9fe6a/resource/768b08ad-be9c-427a-84be-3a3d6dd7835a/download/_readme_res05.xlsx):
  verified inventory for 64 selected RES05-SXX30AS products. The dictionary
  SHA-256 is recorded in `v5_catalog.json`; `build_v5_catalog.py` reproduces it
  from the downloaded workbook. Each official original raster is 43200×21600,
  30 arcseconds, WGS84. Historical AgERA5 2001–2020 (HP0120).
  LRLM/HRLM = rainfed low/high; LILM/HILM = irrigated low/high.
  The numeric index 0–10000 is converted to 0–100; zero is valid, negatives and
  masked/out-of-range values are not ratings. Native pixel contributions are
  area-weighted in EPSG:6933; a score requires complete valid polygon coverage.
* Sixteen mapped species: barley, carrot, chickpea, common bean, cotton,
  maize, onion, peanut, potato (white potato), rice (wetland rice), sesame,
  soybean, sugar beet, sunflower, tomato and wheat. Cucumber has no reviewed
  matching index. The published products are not Uzbek variety-specific.
* [GAEZ methodology, eq. 11–12](https://doi.org/10.4060/cd8206en):
  conventional low/high soil suitability = SQ1 (low) or SQ2 (high) × minimum
  of SQ3–SQ7 × mean of the other four, with normalized qualities. Apply to
  both ends of each decile **within each cell**, then area-weight the lower
  and upper bounds. The monotone formula preserves interval bounds; no
  midpoint is invented. A range requires complete joint coverage.
  This is only a regional, dominant-soil maize reference interval; it is
  not an exact crop-specific soil rating or a field-scale soil survey.
* The v5 precomputed products use HWSD v2.01. The later HWSD v2.2
  database and updated methodology are not silently substituted;
  no independent complete soil model is reconstructed from unmapped
  crop requirements. A 30-arcsecond pixel is approximately 1 km, not
  field-level precision. Irrigation is an assumed scenario, not proof
  of actual access to water; historical score is not a current yield forecast.

First use downloads the full original TIFFs (several hundred MB for each
crop, plus eight SQX maps); four parallel transfers, source grid validation,
atomic locked regional caches under `.local/gaez-v5/`. Only the native
Uzbekistan envelope (55°E–74°E, 37°N–46°N) is retained, with source generation
and SHA-256 of each original and clipped TIFF. Cached rasters are reused.
Optional prefetch:

```sh
uv run --frozen python -m earthlab.gaez_v5 --mode irrigated_high --crop Wheat --crop Maize
```

Failed downloads are reported as unavailable and can be retried.
