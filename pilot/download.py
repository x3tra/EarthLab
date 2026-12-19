"""Download public GIS inputs for the Urgench pilot.

Run from the repository root with an unused destination directory::

    uv run --frozen python pilot/download.py /tmp/urgench-new

Requires network access. Fetches district boundaries, soil, weather, elevation
and land cover, then writes cropped rasters and a checksum manifest. An
interrupted run can leave an incomplete destination without a manifest.
"""

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import rasterio
import requests
from rasterio.windows import from_bounds
from shapely.geometry import box, shape

out = Path(sys.argv[1])
out.mkdir(exist_ok=False)
urls = {}
bounds = (60.29, 41.44, 60.76, 41.71)


def fetch(name, url):
    urls[name] = url
    result = requests.get(url, timeout=180)
    result.raise_for_status()
    path = out / name
    path.write_bytes(result.content)
    return path


def soil(layer):
    prop = layer.split("_")[0]
    path = fetch(
        layer + ".tif",
        f"https://maps.isric.org/mapserv?map=/map/{prop}.map"
        "&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
        f"&COVERAGEID={layer}&FORMAT=image/tiff"
        "&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326"
        "&SUBSET=Lat(41.44,41.71)&SUBSET=Long(60.29,60.76)"
        "&OUTPUTCRS=http://www.opengis.net/def/crs/EPSG/0/4326",
    )
    with rasterio.open(path) as src:
        print(layer, src.read(1, masked=True).mean())


def clip(name, url):
    raw = fetch(name, url)
    with rasterio.open(raw) as src:
        window = (
            from_bounds(*bounds, transform=src.transform)
            .round_offsets()
            .round_lengths()
        )
        data = src.read(1, window=window)
        with rasterio.open(
            out / (name + ".tif"),
            "w",
            driver="GTiff",
            height=data.shape[0],
            width=data.shape[1],
            count=1,
            dtype=data.dtype,
            crs=src.crs,
            nodata=src.nodata,
            transform=src.window_transform(window),
            compress="deflate",
        ) as dst:
            dst.write(data, 1)
    raw.unlink()


meta = json.loads(
    fetch(
        "metadata.json", "https://www.geoboundaries.org/api/current/gbOpen/UZB/ADM2/"
    ).read_text()
)
raw = fetch("districts", meta["gjDownloadURL"])
(district,) = [
    f
    for f in json.loads(raw.read_text())["features"]
    if f["properties"]["shapeName"] == "Urgench"
]
assert box(*bounds).contains(shape(district["geometry"]))
(out / "district.geojson").write_text(json.dumps(district))
raw.unlink()
fetch(
    "weather.json",
    "https://archive-api.open-meteo.com/v1/archive?latitude=41.57&longitude=60.51"
    "&start_date=2024-10-01&end_date=2025-06-30&daily=temperature_2m_min,temperature_2m_mean,temperature_2m_max,precipitation_sum"
    "&models=era5_land,era5&timezone=Asia%2FTashkent&elevation=nan",
)
with ThreadPoolExecutor(3) as pool:
    list(
        pool.map(
            soil,
            [
                f"{p}_{d}cm_mean"
                for p in ("phh2o", "clay", "sand", "silt", "soc")
                for d in ("0-5", "5-15", "15-30", "30-60")
            ],
        )
    )
clip(
    "dem",
    "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N41_00_E060_00_DEM/Copernicus_DSM_COG_10_N41_00_E060_00_DEM.tif",
)
clip(
    "cover",
    "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E060_Map.tif",
)
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()}
(out / "manifest.json").write_text(
    json.dumps({"urls": urls, "sha256": hashes}, indent=2, sort_keys=True)
)
