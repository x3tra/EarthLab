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
Each requested catalogue species receives a `classification` of `suitable`,
`unsuitable` or `insufficient_evidence` for its historical scenario. Compare
`failed_checks` and `classification_gaps` with the crop's measured or
modelled inputs and reference ranges. For example, request `Barley Carrot`
to see an evaluated crop alongside one missing a seasonal water reference.
The score orders the available factors. A crop can have a score with unknown
irrigation and still lack enough evidence for a classification of suitable.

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

## What-if sensitivity

`POST /suitability` accepts an optional `scenario` object with `factor` and
`value`. A `ph` scenario shifts each supported depth mean by the given delta
and clips values to 0–14. A `temperature` scenario adds the specified °C
delta to each day in the existing active window. An `irrigation` scenario
sets total seasonal irrigation in m³/ha. Setting it to zero models rain
only. A baseline with unknown irrigation uses the soil and temperature
factors, while a specified irrigation scenario includes the water factor.

To vary several factors together, pass
`{"scenario":{"adjustments":[{"factor":"ph","value":-0.3},{"factor":"temperature","value":2}]}}`
alongside the other request fields. Each factor can appear once. The API
recalculates the score using all adjustments together before comparing it
with the baseline. The map API accepts the same `adjustments` object as JSON
in the `scenario_group` query parameter and validates factors against the layer.

An index scenario (`NDVI`, `EVI`, `NDMI`, or `SAVI`) shifts the latest valid
reading per source and crop cycle within the planner's display range of
−1 to +1. The scenario reports a hypothetical reading alongside the archived
value. Indices are observational context for the crop score. Crop suitability
continues to use the soil and climate factors. Tests compare each scenario
against its original result. Source data and missing coverage are preserved.
