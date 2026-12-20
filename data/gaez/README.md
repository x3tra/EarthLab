# GAEZ regional reference

FAO / IIASA GAEZ v4, historical 1981–2010, low inputs, gravity irrigation, current cropland.
The 15 rasters are unresampled windows covering the planner extent with a one-degree margin.
The index records source URLs, source SHA-256 and local checksums. Run
`uv run --frozen python data/gaez/build.py` to regenerate from the source pins in the pilot.
Rasterio/GDAL versions can change compressed file hashes. A raw 5 arc-minute regional
class at a representative point is context only. It is never used as a field score.
