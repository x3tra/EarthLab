# EarthLab backend

From the checkout root, run `uv run --frozen uvicorn earthlab.prototype:app --host 127.0.0.1 --port 8015`. Open [the planner](http://127.0.0.1:8015/) or [the API schema](http://127.0.0.1:8015/docs). Use the checkout since the saved [pilot files](../../pilot/README.md) live outside the Python package. No NASA credentials, database or frontend build required.

## M2.5 contract

- GET /demo reads the synthetic polygon from pilot/window.geojson, the central SoilGrids pH pixel and nearby daily weather from pilot/snapshot. It adds the illustrative plan in [SCIENCE.md](../../SCIENCE.md#m25-field-planner). Only the saved pilot has snapshot data.
- POST /area takes points as an open list of 3–200 WGS84 [longitude, latitude] corners, checks polygon validity and returns ha calculated on the WGS84 ellipsoid. The 55–74° E, 37–46° N envelope and 0.01–10,000 ha bounds are interface limits. No cadastral or national boundary check is performed.
- POST /compare takes points, season (October start year as a string), water (seasonal m³/ha), budget (whole-field UZS) and salinity (root-zone ECe in dS/m or null). Returns ha and two sample crops with water minimum, salinity limit, reasons, missing evidence flag, suitability, affordability, yield (tonnes per ha), price (UZS/t), cost (UZS/ha) and cash (whole-field UZS).
- [Browser](web/README.md) computes scenario revenue, gross margin and differences from budget in whole-field UZS for immediate comparison. Demo assumptions are isolated in prototype.py and web/app.js. Replace with validated shared model functions in M4–M7.

Field collection stores the boundary, season and GIS inputs on the server. Use only non-sensitive example data. Run [tests](../../tests/README.md) before changes.

## M3 field input

From the repository root, run
`uv run --frozen python -m earthlab.field_report pilot/window.geojson 2024-10-01 2025-06-30 > field-input.json`.
Supply inclusive local season dates and optionally `--irrigation-m3-ha 3000`
for a known seasonal supply. Omission records unknown supply. The command
accepts a two-dimensional RFC 7946 Polygon or Polygon Feature within the
planner envelope, including holes, and retains the original GeoJSON in the
record. The record is the geometry and user-input portion of the M3 report.

Append `--soil` to include the 20 cached SoilGrids layers for the field.
Each depth and property reports the valid fraction of the entire field, the
area-weighted mean, the range of valid pixel predictions and the source file,
request URL and checksum. A field outside the snapshot gets zero coverage
and null statistics. Supply and season do not change the static soil maps.

POST /field-export takes the planner's points and season, with optional
water, budget and salinity. It returns the selected field's M3 soil summary
and current planning inputs as JSON. When water and budget are supplied, it
also includes the same illustrative comparison returned by POST /compare.

POST /field-data accepts points and season. The server stores field.json,
soil.json, weather.json and status.json under .earthlab-fields/<field_id>/.
EARTHLAB_FIELD_CACHE can select a subdirectory inside this checkout. Relative paths resolve from the checkout root. Paths that resolve outside it are rejected before writing. Use a POSIX
filesystem supporting file locks and atomic renames. Soil files from a remote
request are stored under soil-inputs/ with request URLs and SHA-256 hashes.
Pilot soil uses the versioned rasters in pilot/snapshot. Weather includes the
provider response, dates, units, returned location, request URL and valid-day
counts. Repeating the same field and season retries failed sources and
refreshes incomplete weather. The local planner synchronously collects the
data while the page remains interactive. A later model can load these files
by field_id and combine them with the current farmer inputs.
