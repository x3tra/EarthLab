# Urgench pilot

![Urgench land cover and test window](location.png)

Open [window.geojson](window.geojson) and [district.geojson](snapshot/district.geojson) in QGIS. The rectangle at 41.56 N, 60.50 E was selected for contiguous mapped cropland. It may cross real parcel boundaries. The district excludes the separately indexed city. See [research design](../../SCIENCE.md#m2-urgench-district) and [data dictionary](snapshot/README.md).

From the repository root, run `uv run --frozen python -m pytest -q` offline with dependencies installed. Run `uv run --frozen python research/urgench/map.py` to regenerate the map and synthetic rectangle from the saved snapshot. To download a new comparison copy run `uv run --frozen python research/urgench/download.py .local/urgench-new` with an unused destination. The script crops terrain and cover tiles to a bounding box, requests soil grids over that box and extracts the district. Compare manifests before adopting updates. Live services can revise results and timestamps. A missing manifest indicates an incomplete download.

## Vegetation archive

Run `uv run --frozen python research/urgench/download_indices.py` to create
`indices_c1/` for the synthetic 14.82 ha window, October 2024–June 2025.
The script reuses saved source files on reruns. It prepares:

- Copernicus Sentinel-2 L2A Collection 1 through Element 84 Earth Search:
  one scene per month selected by lowest tile cloud percentage (<20%).
  These are monthly samples, not a complete time series or monthly composites.
- MODIS MOD13Q1 NDVI/EVI and pixel reliability for the window centroid,
  using the existing quality-screened 250 m, 16-day collector. A complete matching
  offline pilot record is reused before requesting live data.

Each Sentinel scene folder holds the original STAC item and windowed DN channels
B02, B04, B08, B11 plus SCL. Optical 10 m channels are averaged onto the native
20 m B11 grid; SCL uses nearest-neighbour. Reflectance uses each asset's STAC
scale and offset. `indices.tif` bands are NDVI, EVI and NDMI; NaN denotes excluded
pixels. Only SCL classes 4 and 5, valid reflectance and polygon pixel centres are
included. Cloud shadows, cloud, snow, water and uncertain SCL classes are excluded.
This conservative mask may discard observations; small residual clouds remain possible.

`sentinel2.json` records formulas, dates, mean indices and valid pixel fractions.
Do not interpret a mean from a few valid pixels as representative of the whole
window. `vegetation.json` holds MODIS observations. `modis_raw/` holds API replies when
newly downloaded; `modis_provenance.json` identifies reuse of the existing pilot
record, whose original raw API payloads are unavailable.
`manifest.json` records local file SHA-256 checksums. An absent manifest means
an incomplete run. Scene items retain remote URLs and provider metadata.
The boundary is synthetic and may cross actual parcels. NDMI is a vegetation
moisture proxy, not a calibrated measurement of soil moisture or irrigation demand.

Sources and processing references:
[Earth Search collection and reflectance conventions](https://github.com/Element84/earth-search/blob/main/docs/collections/sentinel-2-l2a.md),
[Copernicus Sentinel data terms](https://dataspace.copernicus.eu/terms-and-conditions),
[NASA MODIS vegetation indices](https://modis.gsfc.nasa.gov/data/dataprod/mod13.php),
[USGS NDMI formula](https://www.usgs.gov/landsat-missions/landsat-normalized-difference-moisture-index).

The offline pilot JSON and planner export include `vegetation` and `sentinel2`.
To rebuild the pilot from all saved sources, run
`uv run --frozen python research/urgench/build_example.py`.
