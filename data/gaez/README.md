# GAEZ regional reference

FAO / IIASA GAEZ v4, historical 1981–2010, low inputs, gravity irrigation, current cropland.
The 15 rasters are unresampled windows covering the planner extent with a one-degree margin.
The index records source URLs, source SHA-256 and local checksums. Run
`uv run --frozen python data/gaez/build.py` to regenerate from the source pins in the pilot.
Rasterio/GDAL versions can change compressed file hashes. A raw 5 arc-minute regional
class at a representative point is context only. It is never used as a field score.

## Fertility reference tables

The separate `fertility_reference.json` contains only the SOC and whole-soil
CEC thresholds selected from the official FAO/IIASA GAEZ v4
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
  Their pixel encoding was not verified; do not score them or use them for other crops.
* [GAEZ v5 portal](https://gaez.fao.org/): uses newer soil data and model.
  Separate, downloadable, scenario-specific SQ1–SQ7 grids were not confirmed
  in the catalogues investigated. This is not proof that they do not exist.
  Do not transfer v4 tables to v5 or label this implementation as v5.

Optional one-time download (large global grids; retries skip existing files):
```sh
uv run --frozen python -m earthlab.gaez_soils
```
The downloader streams the seven FAO legacy URLs, records content hashes and
sizes, validates the geographical 30-arcsecond grid, and caches under
`.local/gaez-soil-qualities/`. The original unresampled grids are used for
polygon intersection in EPSG:6933. The FAO link listing was verified but live
raster bytes could not be tested in the development environment; unavailable
or incompatible files fail explicitly. Collection writes class area fractions
and coverage to `gaez-soil-qualities.json` and the field report; collect again
after populating the cache. No global download is triggered by a field request.
This contextual evidence does not change any score. A field smaller than a
cell receives only regional evidence, not a field-scale soil diagnosis.
