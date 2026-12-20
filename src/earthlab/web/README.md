# Field planner

[Start FastAPI](../README.md) from the repository root. The static page uses Leaflet, plain JavaScript and CSS. No Node runtime required.

## Demonstration path

1. Open the preloaded Urgench pilot. Inspect Field snapshot and Data sources. Only the original October 2024 season has weather data. Select Compare crops.
2. Compare margin and cash required. Select Downside to see both sample margins turn negative. Edit inputs and raise the budget to 170,000,000 UZS for both options to qualify. Mark salinity Unknown to require a measurement.
3. Reset demo restores the original example. To try another boundary, pan and zoom, select Draw field, tap successive corners around the perimeter and Finish field. Supply fresh water and budget inputs. Custom fields have unknown GIS data until M3.
4. Save creates a named copy including inputs in localStorage under earthlab.demo.v1. Saved fields opens and deletes copies on this browser and origin only. The built-in example is always available. Clearing site data removes personal copies.

## Map zoom

Wheel scrolling uses 90 CSS pixels per zoom level and accumulates small trackpad movements in quarter-level increments. Trackpad pinch events reported as Ctrl + wheel use 15 pixels per level. Touchscreen pinch remains native to Leaflet. The planner batches input during each 100 ms transition and applies the pending change around the latest pointer location. This avoids Leaflet discarding input while animating. The centre button clears pending changes. Satellite detail can still take time to download.

## Assets and privacy

Open the Satellite menu and choose **OpenStreetMap** to see roads and places while keeping the current field and zoom. Satellite remains the default. The browser requests tiles for the visible area from the selected provider, Esri or OpenStreetMap. The map switches to the local pilot image on tile failure near the pilot. Other regions require connectivity. Display imagery does not establish parcel ownership or measured conditions.

Street map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Use the [standard tile service](https://operations.osmfoundation.org/policies/tiles/) only for interactive viewing. Browser tests use mock street tiles.

pilot.jpg contains modified Copernicus Sentinel-2 data (2025), [Earth Search scene S2C_40TGM_20250601_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_40TGM_20250601_0_L2A). To reproduce, reproject its visual TCI.tif RGB bands to EPSG:3857 over the projected bounds of 60.46–60.54° E and 41.53–41.59° N with rasterio.warp.reproject, bilinear sampling, 700 × 700 pixels and JPEG quality 92. This fallback covers only the vicinity of the example.

Vendored Leaflet 1.9.4, Lucide Static 1.94.0 SVG symbols and DM Sans variable Latin from Fontsource 5.3.1 include their respective licence files here.

After **Finish field**, choose **Download field data (JSON)** under the planting
inputs. The file includes the current polygon, hectares, season, irrigation,
budget, salinity and soil estimates with depth, units, coverage and sources.
Empty inputs stay null. Enter water and budget to include the planner’s
fictional wheat and barley comparison. Soil estimates are available within
the cached pilot extent. The file includes the selected field coordinates.
