"""Build field-clipped map overlays from SoilGrids and cached Sentinel-2 rasters."""

import base64
import hashlib
import json
import zlib
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.io import MemoryFile
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds, transform_geom
from shapely.geometry import shape

from earthlab.soil import DEPTHS, LAYERS
from earthlab.suitability import RULES

PALETTE = ("#b62f3c", "#e7704c", "#f5cc68", "#9dce73", "#268552")
CHANGE_PALETTE = (
    "#a32942",
    "#cc7682",
    "#edc5ca",
    "#e0e5e2",
    "#b9dfca",
    "#6ab38a",
    "#1e734d",
)


def soil_paths(folder):
    return [folder / f"phh2o_{depth}cm_mean.tif" for depth in DEPTHS]


def soil_fit(folder, crop, ceiling=100, ph_delta=0):
    """Use the weakest pH fit among the four mapped soil depths per cell."""
    manifest = json.loads((folder / "manifest.json").read_text())
    profile = []
    grid = None
    for path in soil_paths(folder):
        if (
            hashlib.sha256(path.read_bytes()).hexdigest()
            != manifest["sha256"][path.name]
        ):
            raise ValueError("Soil raster checksum mismatch.")
        with rasterio.open(path) as raster:
            signature = (raster.shape, raster.transform, raster.crs)
            if grid is not None and grid != signature:
                raise ValueError("Soil rasters must share a grid.")
            grid = signature
            raw = raster.read(1, masked=True).astype("float32").filled(np.nan)
            raw /= LAYERS["phh2o"][1]
            raw[(raw <= 0) | (raw > 14)] = np.nan
            profile.append(raw)
    a, b, c, d = RULES[crop]["ph"]
    ph = np.clip(np.stack(profile) + ph_delta, 0, 14)
    scores = np.clip(np.minimum((ph - a) / (b - a), (d - ph) / (d - c)), 0, 1)
    return np.minimum(100 * scores.min(axis=0), ceiling), grid[1], grid[2]


def index_source(path, name):
    with rasterio.open(path) as raster:
        band = raster.descriptions.index(name) + 1
        values = raster.read(band, masked=True).astype("float32").filled(np.nan)
        return (values, raster.transform, raster.crs), raster.tags()


def overlay(boundary, source, low, high, *, change_digits=None):
    """Render in Leaflet's Web Mercator CRS, using nearest-neighbor display pixels."""
    values, affine, crs = source
    west, south, east, north = shape(boundary).bounds
    bounds = transform_bounds("EPSG:4326", "EPSG:3857", west, south, east, north)
    dx, dy = bounds[2] - bounds[0], bounds[3] - bounds[1]
    size = max(dx, dy)
    width, height = (max(1, round(512 * side / size)) for side in (dx, dy))
    target = from_bounds(*bounds, width, height)
    pixels = np.full((height, width), np.nan, dtype="float32")
    reproject(
        values,
        pixels,
        src_transform=affine,
        src_crs=crs,
        src_nodata=np.nan,
        dst_transform=target,
        dst_crs="EPSG:3857",
        dst_nodata=np.nan,
        resampling=Resampling.nearest,
    )
    geom = transform_geom("EPSG:4326", "EPSG:3857", boundary)
    inside = geometry_mask([geom], pixels.shape, target, invert=True)
    valid = inside & np.isfinite(pixels)
    coverage = float(valid.sum() / inside.sum()) if inside.any() else 0
    result = {
        "bounds": [[south, west], [north, east]],
        "coverage": coverage,
        "palette": PALETTE if change_digits is None else CHANGE_PALETTE,
        "range": [low, high],
        "image": None,
    }
    if not valid.any():
        return result
    rgb = np.array(
        [list(bytes.fromhex(color[1:])) for color in result["palette"]], dtype="uint8"
    )
    if change_digits is None:
        classes = np.clip(
            ((pixels[valid] - low) / (high - low) * len(rgb)).astype(int), 0, len(rgb) - 1
        )
        colors = rgb[classes]
    else:
        change = np.round(pixels[valid], change_digits)
        # Keep the color scale fixed while the slider moves. A small visible
        # change starts at the first tinted band and grows toward saturation.
        magnitude = np.sqrt(np.clip(np.abs(change) / high, 0, 1))
        position = np.sign(change) * (1 / 3 + 2 / 3 * magnitude)
        stops = np.linspace(-1, 1, len(rgb))
        colors = np.column_stack(
            [np.interp(position, stops, channel) for channel in rgb.T]
        )
    rgba = np.zeros((*pixels.shape, 4), dtype="uint8")
    rgba[valid, :3] = colors
    # Keep valid colors independent of the basemap and its zoom-dependent tiles.
    rgba[valid, 3] = 255
    with MemoryFile() as mem:
        with mem.open(
            driver="PNG",
            width=width,
            height=height,
            count=4,
            dtype="uint8",
            transform=target,
            crs="EPSG:3857",
        ) as png:
            png.write(rgba.transpose(2, 0, 1))
        result["image"] = (
            "data:image/png;base64," + base64.b64encode(mem.read()).decode()
        )
    if change_digits is None:
        pixels[~valid] = np.nan
        result["samples"] = {
            "width": width,
            "height": height,
            "float32_deflate": base64.b64encode(
                zlib.compress(pixels.astype("<f4", copy=False).tobytes())
            ).decode(),
        }
    digits = 3 if change_digits is None else change_digits
    result["min"] = round(float(pixels[valid].min()), digits) or 0
    result["max"] = round(float(pixels[valid].max()), digits) or 0
    return result


def scenario_overlay(boundary, baseline, adjusted, low, high, scenario, digits):
    """Render original and scenario values with a separate direction-of-change map."""
    original = overlay(boundary, baseline, low, high)
    result = overlay(boundary, adjusted, low, high)
    values, affine, crs = adjusted
    result["scenario"] = {
        "input": scenario.model_dump(),
        "baseline": {
            key: original[key] for key in ("min", "max", "samples") if key in original
        },
        "change": overlay(
            boundary,
            (values - baseline[0], affine, crs),
            low - high,
            high - low,
            change_digits=digits,
        ),
    }
    return result


def pilot_scenes(root):
    """Read the optional local research rasters advertised by the pilot manifest."""
    folder = Path(root) / "indices_c1"
    if not (folder / "sentinel2.json").is_file():
        return {}
    rows = json.loads((folder / "sentinel2.json").read_text())["observations"]
    return {
        row["date"][:7]: (folder / row["scene"] / "indices.tif", row["date"])
        for row in rows
        if (folder / row["scene"] / "indices.tif").is_file()
    }
