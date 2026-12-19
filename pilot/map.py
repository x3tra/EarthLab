"""Generate the pilot map and synthetic field boundary.

Run ``uv run --frozen python pilot/map.py`` from the repository root. Reads
the saved district boundary and land-cover raster in pilot/snapshot and
replaces pilot/location.png and pilot/window.geojson. The rectangle is a
synthetic GIS window and has not been verified as a farm field.
"""

import json
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import plotting_extent
from shapely.geometry import box, mapping

root = Path(__file__).parent
data = root / "snapshot"
district = gpd.read_file(data / "district.geojson")
window = box(60.498, 41.558, 60.502, 41.562)
(root / "window.geojson").write_text(
    json.dumps(
        {
            "type": "Feature",
            "geometry": mapping(window),
            "properties": {"name": "Synthetic GIS window", "verified_field": False},
        },
        indent=2,
    )
)
fig, ax = plt.subplots(figsize=(10, 7))
with rasterio.open(data / "cover.tif") as src:
    values = src.read(1)
    rgb = plt.matplotlib.colormaps["Greys"](values * 0.0 + 0.12, bytes=True)
    for code, color in [
        (40, [138, 188, 139]),
        (50, [168, 147, 136]),
        (80, [105, 175, 215]),
    ]:
        rgb[values == code, :3] = color
    ax.imshow(rgb, extent=plotting_extent(src), interpolation="nearest")
district.boundary.plot(ax=ax, color="#183944", linewidth=1.4)
ax.plot(60.5, 41.56, "o", color="#a72135", markersize=6)
ax.annotate(
    "Test window · 41.56° N, 60.50° E",
    (60.5, 41.56),
    xytext=(60.31, 41.46),
    arrowprops={"arrowstyle": "->"},
    bbox={"facecolor": "white", "edgecolor": "none"},
)
ax.set_title(
    "Urgench District   /   Khorezm, Uzbekistan", loc="left", fontsize=17, pad=15
)
ax.set_xlabel(
    "Green = cropland     Brown = built-up     Blue = water     Grey = other or unknown"
)
fig.text(
    0.12,
    0.035,
    "ESA WorldCover 2021 v200 · OCHA ROCCA via geoBoundaries 2020 · Synthetic window, field unverified",
    fontsize=9,
)
fig.savefig(root / "location.png", dpi=150, bbox_inches="tight")
