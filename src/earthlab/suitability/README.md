# Historical suitability screen

Run from the repository root with the bundled pilot or a downloaded October–June field report.

```sh
uv run --frozen python -m earthlab.suitability pilot/urgench-example.json
uv run --frozen python -m earthlab.suitability pilot/urgench-example.json Wheat Barley
```

The CLI defaults to every ready species. It reads irrigation_m3_ha when provided.
The shared Python entry point is analyze(report, crops, water=None). It consumes
M3 soil layers and daily weather without network requests. The v1 JSON includes
the boundary, input hashes, dates, factors, missing inputs and limiting factors.
Unknown irrigation and zero irrigation have different meanings.

[Scientific assumptions and source links](../../../SCIENCE.md#m4--historical-crop-suitability-screening)
and [screening rules](../../../data/crop_catalog/screening.json) define the scope.
Run `uv run --frozen python -m pytest -q tests/test_suitability.py` after edits.

Crop cards and JSON include the latest valid NDVI, EVI, NDMI and SAVI where
available within each assumed crop cycle. Changes compare observations from
the same source. MODIS samples the representative 250 m pixel and provides
NDVI and EVI only. Sentinel-2 values average valid field pixels. New scene
downloads include SAVI with L = 0.5. Older three-band downloads supply their
available indices. Drops prompt checks of crop stage, harvest or irrigation
records. These observations have no locally validated crop suitability weights.
