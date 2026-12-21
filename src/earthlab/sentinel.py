"""Download one usable Sentinel-2 C1 L2A scene per field and requested month."""

import json
from calendar import monthrange
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from urllib.parse import urlsplit

import numpy as np
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.features import geometry_mask, geometry_window
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_geom
from shapely.geometry import shape

from earthlab.indicators import INDEX_NAMES, indices, savi

API = "https://earth-search.aws.element84.com/v1/search"
ASSET_HOST = "e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com"
LOCKS = [Lock() for _ in range(32)]


def asset_url(item, name):
    url = item["assets"][name]["href"]
    parsed = urlsplit(url)
    if (parsed.scheme, parsed.netloc) != ("https", ASSET_HOST):
        raise ValueError("Unexpected Sentinel-2 asset origin.")
    return url


def read_scene(boundary, item):
    with rasterio.Env(
        GDAL_HTTP_TIMEOUT="20",
        GDAL_HTTP_CONNECTTIMEOUT="5",
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
    ):
        with rasterio.open(asset_url(item, "swir16")) as ref:
            geom = transform_geom("EPSG:4326", ref.crs, boundary)
            window = geometry_window(ref, [geom], boundless=True)
            height, width = int(window.height), int(window.width)
            if height * width > 2_000_000:
                raise ValueError("Field bounds are too large for a Sentinel-2 map.")
            grid = {
                "crs": ref.crs,
                "transform": ref.window_transform(window),
                "height": height,
                "width": width,
            }
        inside = geometry_mask([geom], (height, width), grid["transform"], invert=True)
        # Subpixel fields can intersect a valid scene without containing a grid center.
        if not inside.any():
            inside = geometry_mask(
                [geom],
                (height, width),
                grid["transform"],
                invert=True,
                all_touched=True,
            )
        valid = inside.copy()
        bands = {}
        for band in ("scl", "red", "blue", "nir", "swir16"):
            with (
                rasterio.open(asset_url(item, band)) as src,
                WarpedVRT(
                    src,
                    **grid,
                    src_nodata=0,
                    nodata=0,
                    resampling=Resampling.nearest
                    if band == "scl"
                    else Resampling.average,
                ) as vrt,
            ):
                raw = vrt.read(1)
            if band == "scl":
                valid &= np.isin(raw, [4, 5])
                if not valid.any():
                    return None
            else:
                meta = item["assets"][band]["raster:bands"][0]
                bands[band] = raw.astype("float32") * meta["scale"] + meta.get(
                    "offset", 0
                )
                valid &= (raw != 0) & (bands[band] >= 0)
        values = {name.upper(): value for name, value in indices(bands, valid).items()}
        values["SAVI"] = np.where(valid, savi(bands["nir"], bands["red"]), np.nan)
        usable = np.logical_and.reduce([np.isfinite(v) for v in values.values()])
        coverage = float(usable.sum() / inside.sum())
        return (coverage, grid, values, item) if coverage else None


def candidates(boundary, month):
    year, number = map(int, month.split("-"))
    last = monthrange(year, number)[1]
    response = requests.post(
        API,
        json={
            "collections": ["sentinel-2-c1-l2a"],
            "intersects": boundary,
            "datetime": f"{month}-01T00:00:00Z/{month}-{last}T23:59:59Z",
            "limit": 100,
        },
        timeout=(5, 20),
    )
    response.raise_for_status()
    field = shape(boundary)
    scenes = []
    for item in response.json()["features"]:
        moment = item["properties"]["datetime"]
        if not moment.startswith(month + "-") or not item.get("geometry"):
            continue
        fraction = field.intersection(shape(item["geometry"])).area / field.area
        if fraction:
            scenes.append(
                (
                    -round(fraction, 4),
                    item["properties"].get("eo:cloud_cover", 100),
                    moment,
                    item["id"],
                    item,
                )
            )
    return [row[-1] for row in sorted(scenes, key=lambda row: row[:-1])[:4]]


def acquire(folder, boundary, month):
    """Atomically publish the best usable candidate so it can be reused offline."""
    target = folder / f"sentinel-{month}.tif"
    lock = LOCKS[hash(folder) % len(LOCKS)]
    with lock:
        if target.is_file():
            return True
        best = None
        stamp = folder.stat()
        with TemporaryDirectory(dir=folder) as stage:
            for item in candidates(boundary, month):
                scene = read_scene(boundary, item)
                if scene and (best is None or scene[0] > best[0]):
                    best = scene
                    if best[0] >= 0.98:
                        break
            if best is None:
                return False
            _, grid, values, item = best
            path = Path(stage) / target.name
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                **grid,
                count=len(values),
                dtype="float32",
                nodata=np.nan,
                compress="deflate",
            ) as dst:
                for index, name in enumerate(values, 1):
                    dst.write(values[name], index)
                    dst.set_band_description(index, name)
                dst.update_tags(
                    date=item["properties"]["datetime"],
                    scene=item["id"],
                    search=API,
                    assets=json.dumps(
                        {
                            name: asset_url(item, name)
                            for name in ("scl", "red", "blue", "nir", "swir16")
                        }
                    ),
                )
            current = folder.stat()
            if (current.st_dev, current.st_ino) != (stamp.st_dev, stamp.st_ino):
                raise FileNotFoundError("Field collection was replaced.")
            path.replace(target)
        return True


def cached_observations(folder):
    """Summarize field-masked scene bands, including legacy three-band downloads."""
    rows = []
    for path in sorted(folder.glob("sentinel-????-??.tif")):
        try:
            with rasterio.open(path) as src:
                means = {}
                for band, name in enumerate(src.descriptions, 1):
                    if name in (*INDEX_NAMES, "SAVI"):
                        pixels = src.read(band, masked=True).compressed()
                        valid = pixels[np.isfinite(pixels)]
                        if valid.size:
                            means[name.lower()] = float(valid.mean())
                rows.append({"date": src.tags().get("date"), "means": means})
        except rasterio.errors.RasterioIOError:
            continue
    return rows
