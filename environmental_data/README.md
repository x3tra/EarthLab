# Environmental data

Open [fields/](fields/) to inspect the live planner's saved data. The server stores records here directly. Each directory
named with a field ID represents one boundary and season.

| File | Contents |
| --- | --- |
| field-report.json | All available GIS values, polygon, season, source details and collection status in one file |
| field.json | Original polygon, area in hectares and season dates |
| soil.json | Soil estimates by depth, spatial coverage, units and sources |
| weather.json | Daily weather data, source URL and coverage |
| status.json | Collection status and missing sources |
| soil-inputs/ | Downloaded rasters when the field needs a new soil request |

A partial collection may contain only some of these files. The optional [offline example](../pilot/urgench-example.json) is independent of this cache.
