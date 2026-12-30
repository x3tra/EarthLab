"""Summarize coarse ESA WorldCover cells as historical land-use context."""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import RasterioIOError, WindowError
from rasterio.features import geometry_window
from shapely.geometry import shape

from earthlab.soil import overlaps

RASTER = Path(__file__).resolve().parents[2] / "data/land_cover/worldcover-2021-central-asia.tif"
SOURCE = "ESA WorldCover 2021 v200"
URL = "https://esa-worldcover.org/en/data-access"
FULL_COVERAGE = 0.999999
BARE = "Bare/sparse vegetation"
KNOWN_LABELS = {
    "cropland", "non-cropland", "non cropland", "noncropland", "tree cover",
    "shrubland", "grassland", "built-up", BARE.casefold(), "snow and ice",
    "permanent water bodies", "herbaceous wetland", "mangroves", "moss and lichen",
}


def evidence(report):
    """Report mapped land use and flag bare land for on-site verification."""
    gis = report.get("land_cover_gis")
    observed = report.get("land_cover") or (gis or {}).get("class")
    label = str(observed).strip().casefold().replace("_", "-")
    return {
        "field": observed,
        "recognized": label in KNOWN_LABELS,
        "requires_site_verification": label == BARE.casefold(),
        "gis": gis,
    }


def summarize(boundary):
    """Identify wholly mapped bare or cropped fields, retaining mixed coverage."""
    result = {
        "source": SOURCE, "url": URL, "overview_factor": 32,
        "valid_field_fraction": 0.0, "bare_fraction": 0.0,
        "cropland_fraction": 0.0, "class": None,
    }
    if boundary is None:
        return result
    field = shape(boundary.get("geometry", boundary))
    try:
        with rasterio.open(RASTER) as raster:
            window = geometry_window(raster, [field])
            pixels = raster.read(1, window=window, masked=True)
            for row, col, weight in overlaps(field, raster):
                code = pixels[row - int(window.row_off), col - int(window.col_off)]
                if np.ma.is_masked(code):
                    continue
                result["valid_field_fraction"] += weight
                if code == 60:
                    result["bare_fraction"] += weight
                elif code == 40:
                    result["cropland_fraction"] += weight
    except (RasterioIOError, WindowError):
        return result
    for key in ("valid_field_fraction", "bare_fraction", "cropland_fraction"):
        result[key] = min(1.0, result[key])
    if result["bare_fraction"] >= FULL_COVERAGE:
        result["class"] = BARE
    elif result["cropland_fraction"] >= FULL_COVERAGE:
        result["class"] = "Cropland"
    return result
