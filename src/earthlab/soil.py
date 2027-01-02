"""Summarize the aligned SoilGrids pilot snapshot over a validated WGS84 field."""

import hashlib
import json
from math import isfinite

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.errors import WindowError
from rasterio.features import geometry_window
from shapely import transform
from shapely.geometry import box

PROJECT = Transformer.from_crs(4326, 6933, always_xy=True).transform
LAYERS = {
    "phh2o": ("pH in water", 10),
    "soc": ("g/kg organic carbon", 10),
    "sand": ("g/kg", 1),
    "silt": ("g/kg", 1),
    "clay": ("g/kg", 1),
}
DEPTHS = ("0-5", "5-15", "15-30", "30-60")
TOPSOIL_DEPTHS = DEPTHS[:3]
# SoilGrids WCS coverage names and conversion from stored integer units.
TOPSOIL_LAYERS = {
    "nitrogen": ("g/kg total nitrogen", 100),
    "cec": ("cmol(c)/kg", 10),
    "cfvo": ("vol%", 10),
    "wv0033": ("m³/m³", 1000),
    "wv1500": ("m³/m³", 1000),
}
OPTIONAL_FILES = {
    f"{prop}_{depth}cm_mean.tif"
    for prop in TOPSOIL_LAYERS for depth in TOPSOIL_DEPTHS
}


def overlaps(field, raster):
    """Return row, column and whole-field area fraction for intersecting cells."""
    projected = transform(field, PROJECT, interleaved=False)
    try:
        window = geometry_window(raster, [field])
    except WindowError:
        return []
    weights = []
    for row in range(*window.toranges()[0]):
        for col in range(*window.toranges()[1]):
            west, north = raster.transform @ (col, row)
            east, south = raster.transform @ (col + 1, row + 1)
            pixel = box(*PROJECT(west, south), *PROJECT(east, north))
            area = projected.intersection(pixel).area
            if area > 0:
                weights.append((row, col, area / projected.area))
    return weights


def statistics(values, ph, weights, divisor, *, allow_zero=False):
    total = coverage = 0.0
    valid = []
    for row, col, weight in weights:
        raw = values[row, col]
        if (0 < ph[row, col] <= 140 and not np.ma.is_masked(raw)
                and (raw >= 0 if allow_zero else raw > 0) and isfinite(raw)):
            value = float(raw) / divisor
            total += value * weight
            coverage += weight
            valid.append(value)
    return {
        "valid_field_fraction": min(coverage, 1.0),
        "valid_pixels": len(valid),
        "mean": total / coverage if coverage else None,
        "min": min(valid, default=None),
        "max": max(valid, default=None),
    }


def soil_summary(field, snapshot):
    """Check file hashes and common grid before applying depth-specific masks."""
    manifest = json.loads((snapshot / "manifest.json").read_text())
    grid = None
    summaries = []
    for depth in DEPTHS:
        arrays = {}
        properties = dict(LAYERS)
        if depth in TOPSOIL_DEPTHS:
            for prop, info in TOPSOIL_LAYERS.items():
                if f"{prop}_{depth}cm_mean.tif" in manifest["sha256"]:
                    properties[prop] = info
        for prop in properties:
            name = f"{prop}_{depth}cm_mean.tif"
            path = snapshot / name
            if (
                hashlib.sha256(path.read_bytes()).hexdigest()
                != manifest["sha256"][name]
            ):
                raise ValueError(f"Snapshot checksum mismatch for {name}")
            with rasterio.open(path) as raster:
                signature = (raster.shape, raster.transform, raster.crs)
                if grid is None:
                    t = raster.transform
                    if (
                        raster.crs.to_epsg() != 4326
                        or t.b
                        or t.d
                        or t.a <= 0
                        or t.e >= 0
                    ):
                        raise ValueError("Expected a north-up WGS84 snapshot.")
                    weights = overlaps(field, raster)
                    grid = signature
                elif signature != grid:
                    raise ValueError(f"Misaligned soil grid in {name}")
                arrays[prop] = raster.read(1, masked=True)
        for prop, (unit, divisor) in properties.items():
            name = f"{prop}_{depth}cm_mean.tif"
            summaries.append(
                {
                    "property": prop,
                    "depth_cm": depth,
                    "unit": unit,
                    "file": name,
                    "url": manifest["urls"][name],
                    "sha256": manifest["sha256"][name],
                    "raw_divisor": divisor,
                    **statistics(arrays[prop], arrays["phh2o"], weights, divisor, allow_zero=prop == "cfvo"),
                }
            )
    return {
        "source": "ISRIC SoilGrids, CC BY 4.0",
        "method": "EPSG:6933 area-weighted mean over valid pixel intersections",
        "mask": "Exclude masked, nonpositive (except valid zero coarse fragments) or nonfinite values and cells without positive pH at the same depth.",
        "nominal_native_resolution_m": 250,
        "export_pixel_size_degrees": [grid[1].a, abs(grid[1].e)],
        "uncertainty": {
            "range": "Min and max of intersecting mean predictions.",
            "local_accuracy": None,
            "prediction_interval": None,
        },
        "field_smaller_than_nominal_cell": transform(
            field, PROJECT, interleaved=False
        ).area
        < 250**2,
        "overlapping_export_pixels": len(weights),
        "snapshot_field_fraction": min(sum(w for _, _, w in weights), 1.0),
        "missing_optional_files": sorted(OPTIONAL_FILES.difference(manifest["sha256"])),
        "layers": summaries,
    }
