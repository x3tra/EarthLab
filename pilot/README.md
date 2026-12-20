# Urgench pilot

![Urgench land cover and test window](location.png)

Open [window.geojson](window.geojson) and [district.geojson](snapshot/district.geojson) in QGIS. The rectangle at 41.56 N, 60.50 E was selected for contiguous mapped cropland. It may cross real parcel boundaries. The district excludes the separately indexed city. See [research design](../SCIENCE.md#m2-urgench-district) and [data dictionary](snapshot/README.md).

From the repository root, run `uv run --frozen python -m pytest -q` offline with dependencies installed. Run `uv run --frozen python pilot/map.py` to regenerate the map and synthetic rectangle from the saved snapshot. To download a new comparison copy run `uv run --frozen python pilot/download.py /tmp/urgench-new` with an unused destination. The script crops terrain and cover tiles to a bounding box, requests soil grids over that box and extracts the district. Compare manifests before adopting updates. Live services can revise results and timestamps. A missing manifest indicates an incomplete download.

Regenerate the [pilot field and soil report](field-report.json) offline from
the checkout root with
`uv run --frozen python -m earthlab.field_report pilot/window.geojson 2024-10-01 2025-06-30 --soil > pilot/field-report.json`.
