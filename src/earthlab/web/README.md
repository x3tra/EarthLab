# Field planner

[Start FastAPI](../README.md) from the repository root. The static page uses Leaflet, plain JavaScript and CSS. No Node runtime required.

## Planner flow

1. Select **Draw field**, place corners on the map and select **Finish field**.
   Enter a required field name. Select **Download field data** when ready to
   collect data for that polygon across every season in the selector. Drawing,
   naming and changing the season do not start collection. Completed seasons
   are skipped, and the button is disabled once all seasons are complete.
   You can retry partial seasons as more observations become available. The
   snapshot shows topsoil pH and weather for the selected season when sufficient
   data is available.
2. Open **Available crops** to change the selection. Expand a disabled
   **(Not ready)** row to see missing evidence. Enter a water supply in m³/ha
   if known. EarthLab estimates ECe automatically from the 2024 topsoil layer
   for the field polygon. To override it, enter root-zone laboratory ECe in
   dS/m under **Planting inputs** and select **Saturated paste extract (ECe)**.
   The crop screening and combined map use the same crop-specific response.
3. Select **Analyze field** for a historical comparison. Open **Conditions & sources**
   to inspect reference values. **Download analysis** exports the scored JSON.
   The optional cash budget is under **Sample economics**.
   The fictional economics view shows ready wheat, barley, onion and potato rows
   with variable cost, sale price, expected revenue, gross margin or loss, and
   downside yield/revenue losses. These values do not replace local evidence.
4. **Save** keeps a named plan in this browser. **Open pilot example** loads
   the bundled Urgench case on demand. It can be analyzed immediately.

## Map zoom

Wheel scrolling uses 90 CSS pixels per zoom level and accumulates small trackpad movements in quarter-level increments. Trackpad pinch events reported as Ctrl + wheel use 15 pixels per level. Touchscreen pinch remains native to Leaflet. The planner batches input during each 100 ms transition and applies the pending change around the latest pointer location. This avoids Leaflet discarding input while animating. The centre button clears pending changes. Satellite zoom and native tile requests are capped at level 17 to avoid requesting unavailable high-detail imagery. OpenStreetMap allows level 19; switching back to satellite clamps the current zoom to 17. Touch pinch cannot overshoot the active layer limit. Satellite detail can still take time to download.

## Assets and privacy

Open the Satellite menu and choose **OpenStreetMap** to see roads and places while keeping the current field and zoom. Satellite remains the default. The browser requests tiles for the visible area from the selected provider, Esri or OpenStreetMap. Map imagery requires connectivity. Display imagery does not establish parcel ownership or measured conditions.

Street map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Use the [standard tile service](https://operations.osmfoundation.org/policies/tiles/) only for interactive viewing. Browser tests use mock street tiles.

Vendored Leaflet 1.9.4, Lucide Static 1.94.0 SVG symbols and DM Sans variable Latin from Fontsource 5.3.1 include their respective licence files here.

**Soil salinity source** defaults to **GIS estimate**. The planner displays the
field-average ECe when the raster covers the entire field. Crop analysis and
the combined suitability map use this estimate where the crop has an ECe
response. To use a laboratory result, select **Saturated paste extract (ECe)**
and enter the root-zone ECe in dS/m. Select **GIS estimate** to switch back.

**Download field report** includes available cached GIS inputs and the
current form values. Unentered irrigation remains null. The report includes
the GIS salinity source and coverage alongside any user-entered ECe and method.

## Downloads

**Download field data** calculates salinity from the bundled GIS raster and
saves `salinity.json` with the field and season. The estimate and its coverage
are also included in `field-report.json`. Older completed downloads can add
salinity through the same button while reusing their existing sources.

Open **Downloads** in the header to see server collections by field name and
season. Names are kept on the server with the collection, so they survive page
reloads. Use **Delete** on the named collection to remove its data. Older
collections without names display **Unnamed field** with a short identifier. Expand **View downloaded data** to inspect JSON or download source
files, including soil rasters. The list shows saved file count and byte size,
not an estimated completion percentage. **Pause** takes effect between provider
requests; the current request completes first. **Continue** resumes the same
worker. **Delete** stops the job and removes its saved collection after the
current request finishes. Browser-saved planning inputs remain separate.

Run a single server process. Active workers and pause state live in memory.
After a restart, unfinished collections appear as interrupted and can be
continued; completed sources are reused. An unfinished source may restart
from the beginning. No data collection resumes automatically on restart.

## Field quality map

Open **What if?** to compare a hypothetical input with the original field.
Move the slider with a pointer or the arrow keys, or type an exact value in
the field beside it. Both controls stay in sync and valid values refresh the
scenario automatically. The field accepts a decimal point or comma.
The pH slider starts at −1 to +1 pH units with 0.01 steps. Typing a larger
shift extends the slider to include it, and resetting restores the default.
The pH layer accepts a pH shift. The combined crop layer also accepts a
daily temperature shift or a replacement seasonal irrigation amount.
Use **Add factor** in the combined crop layer or crop analysis to add a
slider. Move it or enter a value to include that adjustment in the scenario.
**Remove factor** recalculates the scenario using the remaining adjustments.
On a saved Sentinel-2 layer, move the slider to shift that layer's index.
The scenario map shows the difference from baseline by default. Red indicates
a decrease, green an increase, and gray a change of zero at the display
precision. Darker shades represent larger changes on a fixed scale that
emphasizes small differences. Use **Scenario values** to view the result
on the original color scale. Hover or tap a zone to see its baseline,
scenario value and difference.
**Reset scenario** restores the baseline overlay.
The overlay also renders in browsers where the compressed point values
are unavailable. The map status identifies an outdated server if it returns
the baseline layer in response to a scenario.

The crop analysis has its own **What if?** control. Crop card headings show
the original score, the new score and the difference. Factor meters, the
limiting factor and the water gap refresh in place. Index scenarios compare
satellite readings within each card. **Download analysis** includes the scenario.

Open **Downloads → View field map** for a saved task, or select
**Field quality map** above the active field. The map uses that field's boundary
and season. Pick a crop to see where the modelled pH fits its reference range
on a red-to-green scale from 0 to 100. The currently supported crops are
barley, onion, potato and wheat. Small fields can have a single value on the
nominal 250 m SoilGrids grid. The score covers pH only.

Select **NDVI**, **EVI** or **NDMI** and choose an image month. Select
**Download Sentinel-2** to cache a usable scene for that month and switch
among all three indices. Saved months are marked in the picker. The map
shows the acquisition date, valid coverage and value range. Cloud-masked
and missing areas are transparent. Green represents higher index values
for these layers. The Urgench pilot can reuse any locally archived scenes.

The **combined** crop layers include historical temperature and the same
seasonal water calculation as **Analyze field**. Set **Irrigation for this
crop cycle** to include water supply. Enter 0 for a rain-only score, or leave
the input blank for a pH-and-temperature score with a separate rain-only gap.
The map displays the temperature and water factors used for the whole field.
Where the crop cycle lacks weather coverage, select its pH layer.

Hover over a colored zone, or tap it on a touchscreen, to read the crop
score or vegetation index at that location. Transparent cells have no value.
Valid map cells use solid palette colors at every zoom. Transparent cells
allow the basemap to show through where data is missing.

## Language and appearance

Use the header controls to choose English, Russian or Uzbek (Latin script)
and light, dark or system appearance. Preferences are shared across the planner
and crop prices page and stored in this browser. UI translations are maintained
in `localization.js`. Source records, downloaded results and untranslated
technical details retain their original text.

## Site version

The planner and crop prices show the installed EarthLab release and the short
Git revision in their shared header. The `-dirty` suffix indicates local changes.
When Git metadata is unavailable, the header shows the release alone.

### Land cover and fertility

The analysis lists mapped organic carbon, total nitrogen, CEC, coarse fragments
and the water retention difference for 0–30 cm
under **All suitability factors**. Very low organic carbon is flagged.
Available N, P and K require field soil tests.

A field wholly mapped as bare or sparse by the coarse 2021 WorldCover
overview shows a notice in **Analyze field** and the combined crop map.
The notice flags the need to verify rooting depth, water retention, drainage,
root-zone salinity and available nutrients before interpreting the historical
score as evidence for cultivation. Irrigation scenarios retain the notice.

Select **GAEZ fertility reference** in Planting inputs to enable the matching
topsoil SOC and/or CEC screening for a declared water system and input level.
Use Download field data to fill missing CEC for older fields. The crop card and
combined map display whether the reference was applied, unavailable or
inapplicable. The pH map remains unchanged. This optional reference is not
a full GAEZ SQ1/SQ2 assessment.

### Official GAEZ v5 reference

After a field analysis, expand **Official GAEZ v5**, choose a water/input
scenario and load the official historical 2001–2020 grids. The comparison
table can sort by the independent GAEZ v5 score, while EarthLab and What-if
scores remain unchanged. The first download may take several minutes;
subsequent requests reuse the regional cache. Soil-quality decile fractions
and the maize-only soil suitability interval are shown separately; missing
coverage and unsupported crops are not ranked. The JSON export includes
the selected GAEZ reference. See [data/gaez/README.md](../../../data/gaez/README.md).
