# Field planner

[Start FastAPI](../README.md) from the repository root. The static page uses Leaflet, plain JavaScript and CSS. No Node runtime required.

## Planner flow

1. Select **Draw field**, place corners on the map and select **Finish field**.
   The server gathers data for that polygon and season. The snapshot shows
   topsoil pH and seasonal weather when sufficient data is available.
2. Enter irrigation, budget and measured salinity (or choose **Unknown**).
   **Compare crops** evaluates illustrative scenarios. Validated agronomic
   recommendations are a later milestone.
3. **Save** keeps a named plan in this browser. **Open pilot example** loads
   the bundled Urgench case on demand. A new page starts with an empty map.

## Map zoom

Wheel scrolling uses 90 CSS pixels per zoom level and accumulates small trackpad movements in quarter-level increments. Trackpad pinch events reported as Ctrl + wheel use 15 pixels per level. Touchscreen pinch remains native to Leaflet. The planner batches input during each 100 ms transition and applies the pending change around the latest pointer location. This avoids Leaflet discarding input while animating. The centre button clears pending changes. Satellite detail can still take time to download.

## Assets and privacy

Open the Satellite menu and choose **OpenStreetMap** to see roads and places while keeping the current field and zoom. Satellite remains the default. The browser requests tiles for the visible area from the selected provider, Esri or OpenStreetMap. The map switches to the local pilot image on tile failure near the pilot. Other regions require connectivity. Display imagery does not establish parcel ownership or measured conditions.

Street map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Use the [standard tile service](https://operations.osmfoundation.org/policies/tiles/) only for interactive viewing. Browser tests use mock street tiles.

pilot.jpg contains modified Copernicus Sentinel-2 data (2025), [Earth Search scene S2C_40TGM_20250601_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_40TGM_20250601_0_L2A). To reproduce, reproject its visual TCI.tif RGB bands to EPSG:3857 over the projected bounds of 60.46–60.54° E and 41.53–41.59° N with rasterio.warp.reproject, bilinear sampling, 700 × 700 pixels and JPEG quality 92. This fallback covers only the vicinity of the example.

Vendored Leaflet 1.9.4, Lucide Static 1.94.0 SVG symbols and DM Sans variable Latin from Fontsource 5.3.1 include their respective licence files here.

**Download field report** includes available cached GIS inputs and the
current form values. Unentered irrigation remains null. If ECe is available,
select the method shown on the lab report. An unspecified method remains
a gap in the evidence.
