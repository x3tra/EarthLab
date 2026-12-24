# Historical suitability screen

Run from the repository root with the bundled pilot or a downloaded October–September field report.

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

## Environmental factor inventory

The JSON `factor_context` array reports the full analysis surface:
soil pH, texture, salinity, NPK, air temperature, precipitation, soil moisture,
irrigation availability, solar radiation, elevation, slope, NDVI, EVI, SAVI,
NDMI, LST, actual evapotranspiration and land cover. Every entry names direct,
indirect or availability influence and whether the observation is available.

This inventory is contextual. Only soil pH, active-season temperature and
seasonal water supply are currently included in the crop index. Texture is
reported from SoilGrids particle fractions. A reviewed crop texture list adds
a soft 100/50 fit, but it is not a hard biological exclusion. A measured
saturated-paste ECe adds a crop-specific threshold fit. A known non-cropland
class scores zero. Missing field ECe, NPK, slope, LST and MOD16 actual
evapotranspiration remain explicitly missing instead of being inferred from
pH or other proxies.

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

When a field has daily radiation for its crop cycle, the Water factor compares
gross supply to estimated crop evapotranspiration. Each crop card shows the
demand in millimetres or identifies the reference-range fallback. The JSON
field estimated_demand_mm is null for that fallback. Temperature scenarios
also change the radiation-based demand. See the [worked pilot calculation](../../../SCIENCE.md#radiation-based-crop-water-score).

The planner defaults to ranking a rain-only scenario when irrigation is
unknown. The checkbox beside irrigation disables this assumption. A supplied
irrigation value always takes precedence. API clients opt in with rain_only.
The JSON records assumed_rain_only for this case. Scenario cards reorder by
the recalculated score with alphabetical ties.
