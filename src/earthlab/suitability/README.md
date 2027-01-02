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
soil pH, texture, salinity, organic carbon, total nitrogen, CEC, coarse fragments,
water retention difference, the gap in plant-available NPK,
air temperature, precipitation, soil moisture,
irrigation availability, solar radiation, elevation, slope, NDVI, EVI, SAVI,
NDMI, LST, actual evapotranspiration and land cover. Every entry names direct,
indirect or availability influence and whether the observation is available.

The crop-level `quality_audit` covers all 17 crop-related FAO 1976 Table 1A
items. It distinguishes partial scores, diagnostic context, missing evidence
and yield as an outcome. Its full-cycle weather summaries and theoretical
daylength are not new score multipliers. See [the Russian audit and sources](../../../SUITABILITY_RU.md).
`score_comparison` records whether all rows use the same factor set and the
intersection of their factors. Scores may still be incomplete or methodologically
different; the ranking must not be interpreted as a certified FAO class.

Texture is diagnostic; only a user-selected hypothetical texture-fit scenario
introduces a numerical texture factor. Saturated-paste ECe is scored using
FAO Annex 1, Table A1.1, only for the supported species. The baseline API
accepts `salinity` (dS/m) and `salinity_method: "saturated_paste_extract"`.
Without a verified laboratory value, the planner API uses the area-weighted
mean from the [bundled 2024 ECe raster](../../../data/salinity/README.md)
when valid pixels cover the entire field within a 0.000001 area-fraction
tolerance. It uses the modelled 0–30 cm value as a proxy for root-zone ECe.
The estimate has a nominal 1 km resolution and its year is independent of
the planner season. The JSON distinguishes GIS, laboratory and scenario
inputs.

The [bundled ESA WorldCover overview](../../../data/land_cover/README.md)
provides historical land-cover context. An entirely bare or sparse field is
marked for site verification in the ranking and combined map. Scores use
the available crop and site factors. The report exports observed class,
GIS coverage and the field verification flag in `land_cover_evidence`.
An explicit land-cover record takes precedence over the GIS class.
A `land_cover` What if input sets hypothetical field availability. This
scenario is independent of the observed land-cover class.

The `soil_fertility` object records SoilGrids organic carbon and total
nitrogen in g/kg over 0–30 cm. The thickness-weighted means require full
valid coverage at 0–5, 5–15 and 15–30 cm. FAO GAEZ marks organic carbon below
2 g/kg (0.2%) as very poor. These mapped indicators describe nutrient context
without estimating plant-available N, P or K. Existing snapshots can supply
organic carbon. New downloads also request total nitrogen and pH 7 cation
exchange capacity (`cec_cmolc_kg`). The `soil_physics` block reports coarse
fragment volume percentage and the 33–1500 kPa retention difference in mm.
This difference describes the top 30 cm only. It never augments water supply.
The `topsoil_layers` list retains units, dates where provided, source URLs,
coverage and checksums from the field report. Climate diagnostics include
daily air temperature extremes and counts of subzero minima when both
ERA5-Land series cover the entire crop window.

The combined map accepts the same salinity inputs as query parameters.
It uses the field-level salinity fit as a ceiling on the cell scores.
A `salinity` scenario sets absolute ECe in dS/m in both views. The map
response includes `salinity_evidence` with the applied ECe or the reason
the factor was omitted.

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

### Optional GAEZ fertility reference

Select an explicit `fertility_mode` (e.g. `rainfed_low`,
`gravity_intermediate`, `drip_high`) in the planner or `POST /suitability`.
The verified GAEZ v4 workbook supplies topsoil SOC ratings for low inputs,
whole-soil CEC ratings for high inputs, and both for intermediate inputs.
The same field-level minimum is used in the combined map. No additional pH,
texture, salinity or N score is introduced. This is an EarthLab attribute
screen, **not** full SQ1/SQ2. An applicable mode with missing required
data produces no score; unsupported crop/system combinations remain
explicitly partial. See [SUITABILITY_RU.md](../../../SUITABILITY_RU.md)
and [provenance](../../../data/gaez/README.md).

The same selected mode may add one `Topsoil coarse fragments (GAEZ reference)`
factor (applicable published crop/system threshold and complete SoilGrids
0–30 cm volume fraction). It is a shared attribute of SQ3 and SQ7, counted once.
If missing, report unavailable evidence without assuming it is suitable.
The result remains a partial EarthLab screen. The optional legacy SQ maps
and the two v4 rainfed maize soil-only categorical layers are context only;
see `data/gaez/README.md`.
