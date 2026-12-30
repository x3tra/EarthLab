# Environmental data

Open [fields/](fields/) to inspect the live planner's saved data. The server stores records here directly. Each directory
named with a field ID represents one boundary and season.

| File | Contents |
| --- | --- |
| field-report.json | All available GIS values, polygon, season, source details and collection status in one file |
| download.json | User-provided collection name, separate from the scientific cache identity |
| field.json | Original polygon, area in hectares and season dates |
| soil.json | Soil estimates by depth, spatial coverage, units and sources |
| weather.json | Daily weather data, source URL and coverage |
| status.json | Collection status and missing sources |
| soil-inputs/ | Downloaded rasters when the field needs a new soil request |

Soil downloads use 20 base rasters and up to 15 additional SoilGrids rasters
(three depths each for nitrogen, CEC, coarse fragments and water content at
33 and 1500 kPa). Within a multi-season download the server shares WCS
responses for identical URLs. `soil.json` lists missing optional files.
Retry **Download field data** to complete an older raster-backed archive.
The server retains earlier price snapshots and verifies the updated soil
manifest against the raster files before publishing it.

A partial collection may contain only some of these files. The optional [offline example](../pilot/urgench-example.json) is independent of this cache.

Open `weather.seasonal` in field-report.json for inclusive dates, missing
days by series, seasonal mean temperature (°C) and precipitation total (mm).
A null aggregate indicates an incomplete series. Recollecting a field upgrades
older cached weather records offline when coverage is complete. Before
refreshing partial data, the server keeps previous versions in weather-history/.
The data_sha256 field identifies the raw data object serialized with Python
json.dumps, sorted keys, ASCII escaping and compact separators. The pilot's
additional sha256 identifies the original source file bytes.

The planner starts all selected field seasons with one download request.
**Downloads** shows one entry per field boundary, with each season's files,
coverage and map inside it. Pause, continue and delete apply to the field's
season collections together. Deletion removes each season's directory once
its current request stops.

Shared provider GET requests retry temporary connection failures, timeouts and
selected server errors twice. If coverage is still incomplete, the list keeps
the available files and offers **Retry / continue**. For a partial season that
is still filling, it shows the earliest full-season weather request date under
the five-day archive cutoff. The date is a collection policy and actual
coverage still depends on the source.
