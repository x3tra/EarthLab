# EarthLab backend

From the checkout root, run `uv run earthlab`. Open [the planner](http://127.0.0.1:8000/) or [the API schema](http://127.0.0.1:8000/docs). Start from the checkout to keep collected data in the project. No NASA credentials, database or frontend build required.

## M2.5 contract

- GET /demo reads the optional [Urgench example](../../pilot/urgench-example.json) on request. The page starts without calling this endpoint.
- POST /area takes points as an open list of 3–200 WGS84 [longitude, latitude] corners, checks polygon validity and returns ha calculated on the WGS84 ellipsoid. The 55–74° E, 37–46° N envelope and 0.01–10,000 ha bounds are interface limits. No cadastral or national boundary check is performed.
- POST /compare takes points, season (October start year as a string), water (seasonal m³/ha), budget (whole-field UZS) and salinity (root-zone ECe in dS/m or null). Returns ha and each selected ready crop with water minimum, salinity limit, reasons, missing evidence flag, suitability, affordability, yield (tonnes per ha), price (UZS/t), cost (UZS/ha), cash (whole-field UZS), expected revenue, gross margin and downside yield/revenue loss. The browser demo currently covers wheat, barley, onion and potato with explicitly fictional values.
- [Browser](web/README.md) computes scenario revenue, gross margin and differences from budget in whole-field UZS for immediate comparison. Demo assumptions are isolated in prototype.py and web/app.js. Replace with validated shared model functions in M4–M7.

POST /field-data collects or reuses soil, GIS salinity and weather for the submitted polygon and season. POST /downloads runs the same collection in the background. Both save the GIS estimate as salinity.json and include it in the portable field-report.json under environmental_data/fields/<field_id>/. POST /field-export combines the cached data with the submitted planning inputs. Use only non-sensitive example data. Run [tests](../../tests/README.md) before changes.

## Background collection API

The planner sends points and a required name of 1–48 characters to
`POST /downloads`. Omitting `season` starts one collection per supported season
and returns each season's field ID and state, keyed by October start year.
Existing callers can pass `season` to start one collection and receive its field
ID and state directly. Active and completed jobs are reused, including completed
jobs saved by a previous server process. Partial collections can be retried.
`POST /downloads/status` checks the saved and active states for a boundary given
its points. `GET /downloads` lists the individual collections.
`POST /downloads/{field_id}/pause`, `/resume`, and
`/delete` control a collection. Deletion waits for the active provider request
to finish, then removes cached files. `GET /downloads/{field_id}/file?name=...`
serves saved sources; JSON can be previewed in the planner. Path traversal
and symlink file access are rejected. `/snapshot` returns the field summary.
Names are stored in `download.json` separately from the scientific input record. Renaming the same boundary and season reuses its cache identity.
Use one server process: task controls are in memory, source files persist.
The synchronous `/field-data` endpoint remains for existing callers.

## M4 historical screening

GET /crop-options returns crop, variety, ready and missing. Only crop names are
used in scoring. POST /suitability accepts points, season, selected_crops,
pilot_example and optional irrigation_m3_ha. It uses the exact cached field and
season or the matching pilot. Pilot matching accepts the same polygon with a different starting corner or winding direction. Unready selections return 422. Missing field
evidence yields unranked rows in a successful response. See the
[offline API and reproduction guide](suitability/README.md).

## Field quality map API

- `POST /field-map/task` resolves the active polygon and season to a saved task
  or the matching pilot. `GET /field-map/{key}` returns the boundary, season,
  selectable crops, months and cached scenes.
- `GET /field-map/{key}/layer?layer=Wheat` uses cached SoilGrids pH GeoTIFFs.
  For vegetation, pass an index name and a `month=YYYY-MM` query parameter.
  Responses include a clipped, transparent PNG in Web Mercator, geographic
  bounds, palette and coverage. A layer with no visible values has a null image.
- `POST /field-map/{key}/sentinel/{month}` searches Earth Search and saves a
  three-band `sentinel-YYYY-MM.tif` with scene date, ID and asset URLs next to
  the task data. The pilot caches newly downloaded rasters in `pilot-map/`.
  PNG rendering and switching cached indices require no provider requests.

For a crop overlay, pass `mode=combined` to apply the historical temperature
factor and optional water factor as an upper bound on the per-cell pH fit.
`irrigation_m3_ha` accepts 0–100000 and may be omitted. The response includes
the factors, crop-cycle rainfall and the gross water gap. Incomplete crop-cycle
weather returns 422. The default `mode=ph` uses cached soil data alone.

The `samples` member of a painted overlay contains its width, height and
`float32_deflate`, the base64-encoded zlib stream of the row-major little-endian
float32 display grid. Missing and clipped pixels are NaN. The map reads this
grid for tooltips, including values within the same color range.

### Seasonal environmental downloads

**Download field data** also saves surface.json with daily ERA5-Land soil
moisture at 0–7 and 7–28 cm (m³/m³), ERA5 shortwave radiation (MJ/m² per
day), the archive query, coordinates, point elevation (m) and valid-day
counts. These are regional model estimates. See the
[Open-Meteo archive documentation](https://open-meteo.com/en/docs/historical-weather-api).
The collector searches each elapsed month of the selected October–June season
for one usable Sentinel-2 scene. Downloaded field rasters supply NDVI, EVI,
SAVI and NDMI. Older three-band rasters retain their original bands.
sentinel2.json identifies missing months and records dated field means.
Retrying reuses saved rasters. Both JSON sources appear in the portable report.
Soil salinity, available NPK and irrigation deliveries require independent
field or farm records. The new series are contextual inputs.
