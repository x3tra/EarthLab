# ESA WorldCover 2021 land cover

`worldcover-2021-central-asia.tif` contains the 32× provider overview of
ESA WorldCover 2021 v200. It mosaics 3° source tiles from 54°E–75°E and
36°N–48°N. Each output cell is 0.002667° across (about 300 m north–south).
It is a coarse historical land-cover layer. Percentages in field reports are
area shares of the intersecting overview cells.

The planner recognizes class 40 (cropland) and class 60 (bare or sparse
vegetation) when the respective class covers the full field, within an area
fraction tolerance of 0.000001. Other classes, mixed cover and incomplete
coverage leave the GIS land-cover factor unset. The cropland class permits
the historical screen to proceed. The bare or sparse class sets the
current-land-use factor to zero. The restriction applies to the combined map
and the ranking, including irrigation scenarios. A coarse cell can miss a
small farm, and land use may have changed since 2021.

Rebuild from the repository root with
`uv run --locked python data/land_cover/build.py`. The build uses the provider's
categorical overview rather than resampling classes by interpolation.

Contains modified Copernicus Sentinel data (2021), processed by ESA WorldCover
consortium. [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
