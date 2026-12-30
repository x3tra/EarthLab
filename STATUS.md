# EarthLab roadmap

Updated 2026-12-30 · Historical screening prototype · Independent field validation remains open

## Land cover and fertility · 2026-12-30

- Apply the historical WorldCover bare/sparse class to fields fully covered
  by it in the bundled overview. The ranking and combined map share this
  restriction in baseline and irrigation scenarios.
- Report organic carbon and total nitrogen for 0–30 cm with full coverage.
  Flag very low organic carbon and show available NPK as a data gap.
- Keep legacy SoilGrids snapshots readable. New downloads request total nitrogen.
- Verified a Kyzylkum polygon with live soil and weather inputs. Its water
  factor reached 100 and the baseline land-cover restriction held the crop
  score at zero. The planner passed five Chrome viewport and theme combinations.

## Automatic GIS salinity · 2026-12-30

- Bundle the Wang et al. 2024 topsoil ECe raster clipped to the planner area.
- Show the estimate when a field is selected. Use the area-weighted estimate
  in analysis and on the combined map when laboratory ECe is unavailable.
- Export the raster year, depth, resolution, source and field coverage.
- Save salinity during field downloads and let completed legacy collections add
  it without re-fetching existing data.

## Soil salinity in crop suitability · 2026-12-30

- Expose optional root-zone ECe and the laboratory method in Planting inputs.
- Use the same FAO crop response in the field analysis and the combined
  suitability map. The map applies one field-level salinity factor to all
  cells and supports absolute ECe in What if.
- Keep the salinity factor unavailable for unknown methods and crops without
  supported ECe parameters.

## Field download reliability · 2026-12-25

- Retry transient failures on shared provider GET requests and check for pause
  or cancellation before retrying.
- Show when the full season can first be requested from the weather archive,
  including for previously saved partial downloads.
- Let users continue a download while the current request is still finishing
  after a pause was requested.
- Group all seasons under one download entry per field boundary, with shared
  pause, continue and delete controls.
- Widen the Downloads dialog to 540 px, with a responsive limit for phones.
- Verified a clean locked installation, 152 Python tests and the download flow
  in five Chrome viewport and theme combinations with mocked provider data.

## Project review · 2026-12-25

- All 17 catalogue entries have sufficient rules for historical screening.
  The pilot covers one synthetic footprint. Validate the ranking on independent
  fields and seasons with recorded irrigation, yield and costs before using it
  to guide planting decisions.
- Analysis, export, map lookup and price selection now recognize the same pilot
  polygon after a change in starting vertex or winding direction.
- Repeating a pause request leaves a background collection paused.
- Verified 149 Python tests and linted the backend, tests and research scripts.
- Fixed dark-theme scenario text and verified the planner in five Chrome
  viewport/theme combinations plus preferences at three widths.

## Visible site version · 2026-12-25

- Display the installed release and Git revision in the shared planner and prices header.


## All-season field downloads · 2026-12-24

- Start all selectable seasons from one planner action. Reuse completed server
  collections and disable the button once every season is complete.
- Keep the season selector for analysis and refresh the summary as it changes.
- Verified 140 Python tests and the download flow in five Chrome viewport and
  theme configurations with mocked provider data.

## Installation guide · 2026-12-24

- Documented how to install EarthLab with uv, start the local planner, and open the bundled example.

## Soil texture classification · 2026-12-24

- Convert SoilGrids surface fractions from g/kg to percentages and classify them with the USDA texture triangle.
- Show the estimated class, percentages, depth and crop preferences in the planner.

## Planner map resizing · 2026-12-24

- Made the crop choices scroll within the expanded panel.
- Decoupled map height from the crop list and kept Leaflet synchronized with the map container.

## Annual screening and price benchmarks · 2026-12-24

- Extended the Urgench archive through September and added crop water-demand coverage.
- Added sourced monthly price benchmarks, a prices page, and planner display updates.
- Verified 124 automated tests. Independent field validation remains open.

## What if crop ranking · 2026-12-22

- Scenario cards and the exported scenario use descending recalculated suitability scores.

## Web planner launch · 2026-12-22

- [x] Serve the field planner and its API with `uv run earthlab` at `http://127.0.0.1:8000/`.
- Verified the planner and map in Chrome at 390 and 1440 px. `uv run pytest -q` passed 120 tests.

## API entry point · 2026-12-22

- [x] Add a FastAPI application, root and `/health` endpoints, and `earthlab` server command.
- [ ] Connect the field planner and analysis functions to API routes; the current endpoint only confirms server availability.
- Verified that `uv run earthlab` serves `/health` at `127.0.0.1:8000`. Both API tests passed with `uv run pytest -q`.

**Decision to support** — For a field in Uzbekistan, a planting season, available irrigation and a cash budget in UZS, which crops have enough evidence to recommend, which are affordable, and how does their expected return change under adverse conditions?

**First pilot** — [Urgench District, Khorezm](pilot/README.md). Compare winter bread wheat and winter grain barley, October 2024–June 2025, under canal-fed surface irrigation. Synthetic cropland rectangle only. Cultivars pending verification.

## What-if scenarios · 2026-12-21

- [x] Compare pH, temperature and irrigation scenarios against the original scores in crop suitability and on the field map.
- [x] Show hypothetical vegetation-index readings in the report and on saved index layers, with original values retained for comparison.
- [x] Use a keyboard-accessible slider with a live readout and keep scenario controls within the panel at desktop and mobile widths.
- [x] Refresh scenarios as the slider moves and show mapped changes against the baseline on a diverging scale.
- [x] Report outdated server responses and render the scenario overlay independently of point-value decoding.
- [x] Accept exact scenario values in the slider readout and keep the two controls synchronized.
- [x] Refresh the score, factor meters, limiting factor and water gap directly inside each crop card.
- [x] Default the pH slider to ±1 with 0.01 increments and extend its range for larger typed shifts.
- [x] Add and remove sliders and recalculate their joint effect on crop suitability and the combined map.
- Verified with the Urgench pilot, 108 backend tests and Chrome at 1440, 768, 390 and 320 px. Scenarios describe sensitivity of the historical screening model.

## Map zoom fix · 2026-12-20

- [x] Confirmed live Urgench tiles: level 17 contains imagery; levels 18–19 return the provider placeholder (HTTP 200). Set native tile limit to 17 and version the app script to refresh cached code.
- [x] Cap satellite zoom at 17, retain street zoom at 19 and clamp zoom when switching layers. Disable touch overshoot.
- Verified: browser regression passed at 1440, 768, 390 and 320 px, including the zoom cap and switching from streets at level 19; 16 prototype tests passed. Tile coverage still depends on the provider and location.

## Download manager · 2026-12-20

- [x] Background collection with pause, continuation and cancellation/deletion.
- [x] Downloads dialog lists saved sources, sizes, JSON previews and file links.
- [x] Lifecycle and path safety checks: 23 related backend tests passed; browser preview, pause, continue and delete passed at 1440, 768, 390 and 320 px.
- Single server process required; unfinished sources may restart after a server restart.

## Named manual downloads · 2026-12-20

- [x] Require a field name after drawing; start collection only with Download field data.
- [x] Season changes update the preview without starting requests.
- [x] Persist collection names separately from cache identity and show them beside deletion controls.
- Verified: 24 related backend tests passed, including required names, persistence, cache reuse and deletion; manual-start and naming browser checks passed at 1440, 768, 390 and 320 px.

## M0 · Repository review

- [x] Read [project instructions](AGENT.md), [overview](README.md), [methodology](methodology.md), [crop format](crops/README.md) and the [audit summary](crops/AUDIT_RU.md).
- [x] Parse 17 crop profiles and check the 17 [index](data/crop_catalog/index.json) paths. All resolve from the repository root. M1 corrected the original [strict validator](src/earthlab/inventory/strict_validate.py) search path.
- [x] Identify scope differences. The methodology lists eight crops. For example, it names Avangard rice and Sante potato, while the files contain Guliston and Arizona. The audit describes a prior review. M1 records selected independent checks below.
- [x] Inspect the Python scaffold. The package entry file is empty. No field analysis or economic model is implemented.

## M1 · Establish a trustworthy crop inventory

- [x] Fix validator path resolution and add a test that fails on zero profiles, missing or duplicate entries, and unindexed files. Compare index names with actual profile contents.
- [x] Produce a table comparing the report, files and source catalogue. Flag substitutions, conflicting values and missing evidence for author review. Keep the author's methodology unchanged.
- [x] Validate units, ranges, source IDs, source type, region, confidence and evidence scope. Preserve unknowns as null. Separate crop references, regional observations, estimates and variety-specific measurements.

**Verified 2026-12-19** — `uv run --frozen python -m pytest -q` passed 33 tests. The [inventory](data/crop_catalog/INVENTORY.md) covers 17 profiles, 66 source records and 839 parameters. Both validator commands use the [same implementation](data/crop_catalog/README.md). M1 reconciled the wheat citation IDs by URL and checked 13 national yields against the FAOSTAT extract.

**Open for M2** — Review the [variety comparison and evidence gaps](SCIENCE.md) with the author before selecting candidates. Direct retrieval failed for 22 source records. Selected register records were available through an indexed copy. All decision rules await review, including 69 estimates and the applicability of crop references. Keep 281 unknown parameters null.

## M2 · Define the research pilot before fitting rules

- [x] Select the district, crops, planting window and irrigation regime.
- [ ] Verify original publications or official records for each proposed threshold. Record page or table, measurement method, local applicability and limitations in SCIENCE.md.
- [x] Inventory independent soil samples, water records, harvests, farm-gate prices and input costs. Record permissions and separate identifying farm details from research data.
- [x] Write a dated evaluation plan. Test whether GIS improves suitability decisions over a district-only baseline and whether budget filtering avoids unaffordable choices. Define outcome labels, minimum sample size rationale, acceptable error rates and coverage before reviewing held-out results. Reserve entire farms or later seasons for evaluation.

**Done when** both candidates have comparable evidence, a documented baseline and a feasible independent evaluation. If observations are unavailable, label the work exploratory and specify what to collect.

**Verified 2026-12-19** — [Protocol and inventory](SCIENCE.md#m2-urgench-district) and [GIS snapshot](research/urgench/snapshot/README.md). 36 tests passed including checksums, spatial coverage and 273 local days. No permission-cleared farm records. Obtain boundaries, samples, water logs, harvest and cash records before validation. M2 remains exploratory. Use labelled sample data for M2.5.

## M2.5 · Outline and prototype the web app

- [x] Sketch the farmer’s path from drawing a field boundary to entering the planting season, irrigation availability and budget in UZS, then comparing two crops.
- [x] Build a clickable prototype with clearly labeled sample data. Show why each crop is suitable or excluded, whether it fits the budget, and how returns vary with yield and price. Include a case that requires a missing measurement, such as soil salinity.
- [x] Check the flow on phone, tablet and desktop. Record the inputs, result fields and units that the GIS and models will need to provide.

**Done when** a reviewer can complete the sample flow, explain the crop comparison and identify what information could change the result.

**Verified 2026-12-19** — [Walkthrough](src/earthlab/web/README.md), [backend contract](src/earthlab/README.md) and [sample calculations](SCIENCE.md#m25-field-planner). 47 pytest checks passed. Chrome automation passed at 1440×960, 768×1024, 390×844 and 320×680 including local fallback, custom polygon, save and reload, unknown ECe and zero budget. Reviewed live imagery and layouts. Independent farmer comprehension remains untested. M3 should generalize the pilot point summaries to polygon reports and preserve unknowns. M2 evidence collection remains open.

**Map interaction follow-up · 2026-12-19** — [Zoom handling](src/earthlab/web/README.md#map-zoom) now accumulates wheel and button input during transitions. A local Chrome check with a 100 px wheel event on the pilot image took approximately 110 ms to finish zooming versus 295 ms before. [Browser checks](tests/planner_browser.py) passed rapid scrolling, repeated clicks and recentering at all four widths. 47 pytest checks passed. Network tile loading is separate.

**OpenStreetMap · 2026-12-19** — Added a [street map option](src/earthlab/web/README.md#assets-and-privacy) alongside satellite and local imagery. Verified live Urgench tiles in Chrome. Mock tile tests passed at all four widths for switching, attribution, boundary position and fallback. 47 pytest checks passed.

**Draft review · 2026-12-19** — [PR #1](https://github.com/x3tra/EarthLab/pull/1) covers the Urgench pilot and planner on `feat/urgench-field-planner`. The isolated worktree passed 14 pytest checks, four Chrome widths, Ruff and JavaScript syntax checks. M1 inventory remains local. Await human review.

**Module documentation · 2026-12-19** — Added module descriptions with usage, inputs, outputs and important limitations to project source and test files. Draft [PR #2](https://github.com/x3tra/EarthLab/pull/2) targets the planner branch. Local inventory checks passed 47 tests.

## M3 · Build a reproducible field report

- [x] Accept a field polygon, season and irrigation supply. Validate geometry and coordinate system, calculate hectares, and retain the original boundary.
- [x] Evaluate the methodology's candidate sources, starting with SoilGrids for soil properties, ERA5-Land for air temperature and a precipitation dataset. Check local coverage, depth, units, native resolution, dates and licensing before adoption.
- [x] Summarize overlapping pixels by area. Report variation, missing coverage and fields smaller than the source grid. Request measured salinity with its test method and irrigation availability.
- [ ] Compare the report with independent local soil measurements and weather observations. No permission-cleared records are available.
- [x] Cache versioned inputs. Test known areas, boundary pixels, missing values, soil depths, seasonal windows and unit conversions with small offline fixtures.

**Started 2026-12-20** — Field input CLI on branch `feat/m3-field-input` validates GeoJSON, saves the original boundary, season and nullable irrigation supply, and computes 14.824 ha for the pilot window. Soil summaries follow below.

**Soil extraction 2026-12-20** — [Draft PR #4](https://github.com/x3tra/EarthLab/pull/4) summarizes five SoilGrids properties at four depths with valid coverage, ranges and checksums. The pilot report regenerated byte for byte and 24 branch tests passed. Next: seasonal temperature and precipitation with explicit spatial and temporal coverage. Field measurements remain unavailable.

**Planner export 2026-12-20** — [Draft PR #5](https://github.com/x3tra/EarthLab/pull/5) adds a JSON download after drawing a field, including polygon soil estimates, current inputs and the sample comparison when water and budget are provided. Verified 25 backend tests and Chrome downloads at four widths.

**Server collection 2026-12-20** — [Draft PR #6](https://github.com/x3tra/EarthLab/pull/6) replaces the browser download action with automatic server collection on field completion and season changes. Live off-snapshot collection retrieved 20 soil layers and 273 days of weather. Server cache preserves sources for later crop calculations. 26 tests passed; Chrome checked four widths. Seasonal aggregation, local evidence and validated recommendations remain open.

**Storage location 2026-12-20** — Active planner checkout and existing field records moved under the project to `.worktrees/m3/`. Field cache paths must resolve inside that checkout. Verified 29 tests and live access to an existing record after the move.

**Project storage** — All registered Git worktrees now reside inside this project. Earlier GIS downloads, research scratch files, planner screenshots and test outputs were moved into `.local/archive/`.

**Directory layout** — The root README maps code, tests, crop evidence, pilot inputs and saved field records. Open `environmental_data/fields/` for live server data. Local archives are grouped by GIS, research, planner and development.

**Standalone planner** — The primary checkout now serves the empty-map workflow. Each collected field has one portable field-report.json. The optional Urgench example is a single JSON file; original GIS inputs are archived in research/urgench. Inventory code and data are integrated under src/earthlab/inventory and data/crop_catalog. Verified 63 offline tests, four Chrome viewport sizes and a fresh field collection inside the former pilot extent.

**Seasonal weather · 2026-12-20** — The [offline example](pilot/urgench-example.json) and eight cached reports now include independently checked temperature and precipitation coverage, local dates, units and weather content hashes. The 273-day example averages 11.73 °C with 74.1 mm total precipitation. Verified 73 pytest tests and Ruff. [Draft PR #8](https://github.com/x3tra/EarthLab/pull/8) adds seasonal coverage checks, legacy cache migration and partial weather history. Next: review source applicability and capture measured ECe with its test method and water supply. Local validation is open.

**M3 report implementation · 2026-12-20** — [Draft PR #9](https://github.com/x3tra/EarthLab/pull/9). Source applicability, units and licensing are documented in [SCIENCE.md](SCIENCE.md#m3-source-review). The pilot reproduces offline. Reports include map resolution, coverage and explicit uncertainty limits. The planner exports optional irrigation supply and the ECe test method and lists missing evidence. Verified 75 pytest tests, Ruff and pilot downloads in Chrome at 320 and 1440 px. Local comparison remains open pending independent observations.

**Done when** a saved pilot field report can be regenerated and each value traced to its source, processing steps and uncertainty. Identify inputs too coarse for field decisions.

**Map layer update** — Removed the Pilot · Sentinel-2 display option, its automatic fallback and web image asset. Satellite (Esri) and OpenStreetMap remain available. The single-file pilot report remains an optional test dataset.

## M4 · Explain agronomic suitability

**2026-12-20** — The planner compares four species for the pilot and downloaded polygons. All 17 have EcoCrop references. Thirteen lack a reviewed planting scenario or water range. See [M4](SCIENCE.md#m4--historical-crop-suitability-screening). Tested 99 offline checks, Ruff and four Chrome widths. One live collection lacked MODIS but supplied both scoring sources. Independent validation and defensible hard exclusions remain open. Next steps include full-year weather, local calendars, water balance and independent field records.


- [x] Compare field observations with documented limits for soil, sowing dates, temperature and water. Distinguish hard exclusions from preferences. Document any derived variables and assumptions.
- [x] Return suitable, unsuitable or insufficient evidence for each candidate. Show the limiting factor, observed value, threshold, evidence scope and missing measurements. Keep yield estimation separate.
- [x] Test exact thresholds, contradictory evidence, absent critical inputs and a case where neither crop qualifies.

**Done when** a reviewer can reproduce each classification by hand and identify what evidence would change it.

**Verified 2026-12-21** — [Draft PR #22](https://github.com/x3tra/EarthLab/pull/22) implements the three historical screening classifications with reasons for abstaining, failed checks, and reproducible inputs. The four reviewed sowing scenarios use assumed dates. The other 13 species identify missing crop references. SCIENCE.md works through unknown, zero and exactly sufficient irrigation for pilot barley. 110 offline tests passed and Chrome exercised four viewport widths. No field-validated exclusion or yield prediction is available. Independent validation remains open under M6.

## M5 · Compare affordable choices

**2026-12-21** — Added a reproducible [ledger and hand check](data/economics/README.md). The research CLI compares three seasonal scenarios. Pilot data collection remains open pending matched farm sales and cost records. See [M5 evidence and equations](SCIENCE.md#m5--seasonal-affordability).

- [ ] Collect dated local marketable yields, farm-gate prices and itemized costs by crop, region and season. Include labour, seed, fertilizer, irrigation, machinery, harvest and transport. Record payment dates and distinguish cash expenses from noncash costs.
- [x] Calculate revenue per hectare as tonnes sold per hectare × UZS per tonne. Subtract variable costs for gross margin. Report net profit only when all relevant costs, including allocated fixed costs, are covered. Show per-hectare and whole-field amounts.
- [x] Compare peak cumulative cash shortfall with the farmer's budget. Rank qualifying affordable options by the same return measure over the same period. Show downside, central and upside scenarios based on documented inputs, break-even price and ranking changes. Flag missing data and allow no affordable option.
- [x] Show the fictional economics demo for every ready crop: wheat, barley, onion and potato. Each crop card reports base and scenario yield, sale price, variable cost, expected field revenue, gross margin or loss, and lost yield and revenue in the downside scenario.

**Done when** a hand-calculated example matches the software, including a higher-margin crop that exceeds the budget, a budget exactly met and a loss scenario.

## M6 · Evaluate on independent observations

- [ ] Freeze data and rule versions. Compare against M2 baselines on reserved farms or seasons. Report sample counts, false suitable decisions, abstention rate, yield and margin errors, budget overruns and uncertainty by crop.
- [ ] Compare alternative crop returns only where comparable observations exist. A single observed harvest cannot establish what another crop would have earned on that field.
- [ ] Review failures with local growers or agronomists. Record limitations and any rule revisions. Use fresh evaluation data after tuning.

**Done when** results and reproducible calculations are published in the project research notes. Restrict farmer-facing claims to conditions meeting the predefined criteria.

## M7 · Deliver and test the farmer interface

- [ ] Connect the M2.5 prototype to the tested Python functions through FastAPI. Verify that the field, season, water and budget inputs reach the backend and that the results display in UZS.
- [ ] Show reasons for exclusions, missing measurements, uncertainty and data dates. Test comprehension with pilot users and confirm language needs.
- [ ] Test the complete flow at phone, tablet and desktop widths, including map controls, keyboard navigation, invalid fields, missing data and no affordable crop.

**Done when** the UI reproduces the evaluated examples and users can explain the recommendation and its limits. Repeat M2–M6 for each expansion in geography or crops.

## Working agreements

- Use uv, Python and pytest. Keep GIS processing, agronomic rules and economic calculations independently testable so the research workflow and API use the same calculations.
- Maintain SCIENCE.md for evidence, equations, assumptions and validation results starting in M1. The author owns methodology.md. Add a README.md to each new module or data folder describing inputs, outputs and reproduction steps.
- After each task, run relevant checks, document significant decisions and update this file with completed items, evidence, open issues and the next task.

**Catalogue loading fix · 2026-12-20** — Restarted the stale planner on port 8026. The browser validates readiness fields before rendering and reports catalogue failures instead of showing an empty list. Chrome checked stale and current API responses at four widths.

## Field quality maps

**2026-12-21** — Added per-task red-to-green SoilGrids pH fit maps for barley,
onion, potato and wheat, plus monthly Sentinel-2 NDVI, EVI and NDMI overlays.
A live Urgench request returned a usable Sentinel-2 scene. Spatial salinity,
water and yield observations remain open. See the
[field map guide](src/earthlab/web/README.md#field-quality-map).
Verified 102 pytest checks, Ruff, and Chrome at 1440, 768, 390 and 320 px.
[Draft PR #15](https://github.com/x3tra/EarthLab/pull/15).

**Combined crop layer · 2026-12-21** — Added crop-cycle temperature and seasonal
water supply to the field map using the M4 rules. These factors apply uniformly
over the field and constrain the spatial pH fit. An unknown irrigation input
keeps the separate rain-only gap. Verified 103 pytest checks, four Chrome
viewport widths, a saved Urgench field and both local planner ports.
[Draft PR #16](https://github.com/x3tra/EarthLab/pull/16).

**Point values · 2026-12-21** — Field map tooltips show the numeric crop score
or vegetation index on hover and tap. Values use the same clipped display grid
as the color overlay. Verified 103 pytest checks, four Chrome viewport widths
with hover and touch coverage, and both planner ports.
[Draft PR #17](https://github.com/x3tra/EarthLab/pull/17).

Crop recommendations now include cycle-specific satellite observations and
follow-up guidance, with SAVI in new Sentinel-2 downloads and the Urgench pilot.

**Zoom colors · 2026-12-21** — Valid field pixels now render in opaque palette
colors independently of basemap tiles. Missing cells stay transparent.
Verified exact rendered colors across two zoom levels at four Chrome viewport
widths, 103 pytest checks and both local servers.
[Draft PR #18](https://github.com/x3tra/EarthLab/pull/18).

**M5 regional price evidence · 2026-12-21** — Collected monthly dehkan market prices for eight crops across 14 regions, with December CPI comparisons. Producer receipts remain open. See data/economics/README.md.

## Seasonal environmental downloads · 2026-12-21

[Draft PR #24](https://github.com/x3tra/EarthLab/pull/24) adds daily soil moisture and radiation, point elevation and monthly Sentinel-2 acquisition to field downloads. A live Urgench check returned 273 days for each surface variable and a usable four-index scene for May 2025. 111 offline tests passed. Salinity, available nutrients, irrigation deliveries and local validation remain open.

## Radiation-based water assessment · 2026-12-21

[Draft PR #25](https://github.com/x3tra/EarthLab/pull/25) connects archived radiation and temperature to the stage-adjusted water score on crop cards and combined maps. 113 tests and four Chrome viewport widths passed. The barley pilot gives 457.4 mm estimated demand. Seasonal reference ET differs by 17.1% from the ERA5 FAO comparison. Local stage and demand validation remains open.

## Default water ranking · 2026-12-21

[Draft PR #26](https://github.com/x3tra/EarthLab/pull/26) makes the rain-only comparison explicit and selectable when irrigation is unknown. Crop cards reorder on scenario changes. Verified 113 backend tests, Chrome at four widths and matching pilot responses on ports 8000, 8016 and 8026.

## Full environmental factor inventory · 2026-12-21

The suitability JSON and crop analysis panel now list soil pH, texture,
salinity, NPK, temperature, precipitation, soil moisture, irrigation availability,
radiation, elevation, slope, NDVI, EVI, SAVI, NDMI, LST, actual
evapotranspiration and land cover. Direct index factors remain limited to
reviewed pH, temperature and water rules plus crop-reviewed texture preference,
measured saturated-paste ECe and land-cover availability. Indirect and
unavailable factors are clearly labelled and are not given fabricated
suitability weights.

What-if controls now expose numeric sliders for texture preference, ECe,
land-cover availability, soil moisture, precipitation, solar radiation,
elevation, slope, LST and actual evapotranspiration in addition to pH,
temperature, irrigation and the four vegetation indices. Only field factors
with a reviewed or explicit sensitivity model enter recalculated scoring.
2026-12-22 — Annual pilot screening covers 17 species. Added Khorezm cabbage and garlic price comparisons. Monthly producer prices for chickpea and common bean remain unresolved.

### Field download price benchmarks

Field downloads now include the historical price table used during screening.
Crop cards show an economics section even when a gross margin is unavailable.
Chickpea still lacks a comparable producer-price series in the bundled sources.

The economics grid now supports on-card scenario inputs for crops without a
sample budget, with automatic calculation of field revenue, margin and losses.

The planner now attaches sourced historical budgets for eleven crops and
dated market quotes for chickpea and fresh green beans. The economics grid
adapts to each card width and supports dark mode.

Download file links and preview buttons use the same high-contrast color
regardless of visit history, with a dark palette for the download dialog.

MODIS vegetation requests now allow a 90-second read timeout per request.

## Planner languages and appearance · 2026-12-24

The planner and prices page share browser-local language and appearance
preferences. Russian and Uzbek (Latin script) cover the main workflow,
with English available and used for untranslated technical details.
Light and dark palettes can be selected independently of the system setting.

## Price benchmark coverage · 2026-12-28

- All 17 catalogue crops have low/base/high price references in all 12 month buckets. The 324-row table also retains cabbage and garlic alternatives.
- Chickpea and dried white bean are explicitly nonseasonal wholesale scenarios with dated sources. The dry-bean benchmark must not be applied to green pods. Sesame reports the observed two-year extrema with a sparse sample flag.
- Historical budgets remain separate. No missing yield or production cost was fabricated. Older price snapshots fill only missing entries with explicit provenance.
- Price page, CSV generator and analysis cards share the benchmarks. Verified 88 local Python tests and both JavaScript syntax checks; API coverage includes pilot and non-pilot fields. Independent farm-gate prices, local costs and field validation remain open.

### Field crop comparison

The main analysis view now includes a sortable summary of the selected crops:
screening score, total seasonal water demand (m³/ha), sourced harvest-month
price benchmark (UZS/t), and a per-hectare margin. The criterion switches the
table and matching detail cards together. Missing values never become zero.
Water ranking uses field model estimates if available; if none are available,
it uses the midpoint of the existing seasonal reference ranges and labels that
fallback. The water column is total seasonal crop demand, not withdrawal or
irrigation demand. Historical case margins use original case yield, price and
costs; different years and regions are not current or like-for-like estimates.
The alternative user scenario computes yield × sale price − variable cost per
hectare, with reference price and available yield as editable starting values
and current costs intentionally blank. Fictional sample budgets do not rank in
the real comparison. The field's What if agronomic controls update water and
suitability but do not predict a yield or price response.

Tests: `node --test tests/test_crop_comparison.cjs`; existing Python API,
suitability and price coverage tests remain applicable.
