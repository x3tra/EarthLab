# EarthLab backend

From the checkout root, run `uv run --frozen uvicorn earthlab.prototype:app --host 127.0.0.1 --port 8015`. Open [the planner](http://127.0.0.1:8015/) or [the API schema](http://127.0.0.1:8015/docs). Start from the checkout to keep collected data in the project. No NASA credentials, database or frontend build required.

## M2.5 contract

- GET /demo reads the optional [Urgench example](../../pilot/urgench-example.json) on request. The page starts without calling this endpoint.
- POST /area takes points as an open list of 3–200 WGS84 [longitude, latitude] corners, checks polygon validity and returns ha calculated on the WGS84 ellipsoid. The 55–74° E, 37–46° N envelope and 0.01–10,000 ha bounds are interface limits. No cadastral or national boundary check is performed.
- POST /compare takes points, season (October start year as a string), water (seasonal m³/ha), budget (whole-field UZS) and salinity (root-zone ECe in dS/m or null). Returns ha and two sample crops with water minimum, salinity limit, reasons, missing evidence flag, suitability, affordability, yield (tonnes per ha), price (UZS/t), cost (UZS/ha) and cash (whole-field UZS).
- [Browser](web/README.md) computes scenario revenue, gross margin and differences from budget in whole-field UZS for immediate comparison. Demo assumptions are isolated in prototype.py and web/app.js. Replace with validated shared model functions in M4–M7.

POST /field-data collects or reuses soil and weather for the submitted polygon and season. It saves a portable field-report.json under environmental_data/fields/<field_id>/ and returns coverage status and display values. POST /field-export combines the cached data with the submitted planning inputs. Use only non-sensitive example data. Run [tests](../../tests/README.md) before changes.
