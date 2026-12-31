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
