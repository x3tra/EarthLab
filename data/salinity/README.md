# Soil salinity raster

`ece-2024-central-asia.tif` is a crop of `ECe_2024.tif` by Tiantian Wang and
colleagues, version 2.0, [Zenodo DOI 10.5281/zenodo.16430116](https://doi.org/10.5281/zenodo.16430116).
The source is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
EarthLab clipped it to the planner's 55–74° E and 37–46° N envelope and retiled
it without resampling. The native 30 arc-second grid is nominally 1 km.
Multiply unsigned pixel values by 0.001 for ECe in dS/m. The NoData value is
4294967295. The publication describes a modelled 0–30 cm soil layer.
[Research paper](https://doi.org/10.1016/j.rse.2025.114991)

The project includes the clipped raster so preview and screening can run
locally without a network request for each field. To rebuild it, download
[the 2024 GeoTIFF](https://zenodo.org/records/16430116/files/ECe_2024.tif)
and run this command from the repository root.

```sh
uv run --frozen python data/salinity/build.py .local/salinity/ECe_2024.tif
```

The script checks the published file checksum before extracting the window.
