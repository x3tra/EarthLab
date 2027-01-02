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
  Separate, downloadable, scenario-specific SQ1–SQ7 grids were not confirmed
  in the catalogues investigated. This is not proof that they do not exist.
  Do not transfer v4 tables to v5 or label this implementation as v5.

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
