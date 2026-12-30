"""Read the bundled 2024 Wang et al. topsoil ECe raster over a field polygon."""

import logging
from math import isfinite
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import RasterioIOError, WindowError
from rasterio.features import geometry_window
from shapely.geometry import shape

from earthlab.soil import overlaps

SOURCE = "Wang et al. GIS estimate"
URL = "https://doi.org/10.5281/zenodo.16430116"
RASTER = Path(__file__).resolve().parents[2] / "data/salinity/ece-2024-central-asia.tif"
FILENAME = "salinity.json"
MIN_COVERAGE = 0.999999
logger = logging.getLogger(__name__)


def summarize(boundary, raster_path):
    """Return model provenance and the area-weighted ECe over valid topsoil pixels."""
    field = shape(boundary.get("geometry", boundary))
    result = {
        "source": SOURCE,
        "url": URL,
        "year": 2024,
        "depth_cm": [0, 30],
        "resolution_m": 1000,
        "ece_ds_m": None,
        "valid_field_fraction": 0.0,
    }
    try:
        with rasterio.open(raster_path) as raster:
            window = geometry_window(raster, [field])
            pixels = raster.read(1, window=window, masked=True)
            coverage = weighted_sum = 0.0
            for row, col, weight in overlaps(field, raster):
                raw = pixels[row - int(window.row_off), col - int(window.col_off)]
                if not np.ma.is_masked(raw) and isfinite(raw) and raw >= 0:
                    coverage += weight
                    weighted_sum += weight * float(raw) * 0.001
    except WindowError:
        return result
    except RasterioIOError:
        logger.warning("Could not read the bundled soil salinity raster.", exc_info=True)
        return result
    result["valid_field_fraction"] = min(coverage, 1.0)
    if coverage >= MIN_COVERAGE:
        result["ece_ds_m"] = round(weighted_sum / coverage, 3)
    return result
