"""Optional regional context from FAO's legacy GAEZ 2008 SQ maps, never a score."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
import requests
from rasterio.errors import RasterioError, WindowError
from rasterio.features import geometry_window
from shapely.geometry import shape

from earthlab.soil import overlaps

SOURCE = "https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v12/soil-qualities-data/en/"
BASE = "https://www.fao.org/fileadmin/user_upload/soils/docs/HWSD/Soil_Quality_data/"
CACHE = Path(__file__).resolve().parents[2] / ".local/gaez-soil-qualities"
NAMES = dict(zip(range(1, 8), (
    "nutrient availability", "nutrient retention", "rooting conditions",
    "oxygen availability", "excess salts", "toxicity", "workability",
), strict=True))
CLASSES = {
    1: "none or slight", 2: "moderate", 3: "severe", 4: "very severe",
    5: "mainly non-soil", 6: "permafrost", 7: "water",
}


def url(number):
    if number not in NAMES:
        raise ValueError("Expected SQ1–SQ7.")
    return f"{BASE}sq{number}.asc"


def check_grid(src):
    t = src.transform
    # The 30 arc-second HWSD geographical grid uses WGS84. ASCII files may
    # omit CRS metadata; only adopt that CRS for the pinned official maps.
    if (src.count != 1 or (src.crs is not None and src.crs.to_epsg() != 4326)
            or t.b or t.d or abs(t.a - 1/120) > 1e-7
            or abs(t.e + 1/120) > 1e-7
            or src.bounds.left < -180.001 or src.bounds.right > 180.001
            or src.bounds.bottom < -90.001 or src.bounds.top > 90.001):
        raise ValueError("Unexpected legacy SQ grid; no resampling allowed.")


def fetch(number, directory=CACHE):
    """Stream a pinned URL to a temporary file; validate and cache it once."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"sq{number}.asc"
    manifest = target.with_suffix(".json")
    if target.is_file() and manifest.is_file():
        try:
            meta = json.loads(manifest.read_text())
            if meta["url"] == url(number) and meta["bytes"] == target.stat().st_size:
                return
        except (OSError, ValueError, KeyError, TypeError):
            pass
    digest = hashlib.sha256()
    with TemporaryDirectory(dir=directory) as tmp:
        path = Path(tmp) / target.name
        with requests.get(url(number), stream=True, timeout=(10, 120)) as response:
            response.raise_for_status()
            size = 0
            with path.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    size += len(chunk)
                    if size > 4 * 1024**3:
                        raise ValueError("Legacy raster exceeds download size limit.")
                    digest.update(chunk)
                    out.write(chunk)
        with rasterio.open(path) as src:
            if src.driver != "AAIGrid":
                raise ValueError("Expected an ESRI ASCII grid.")
            check_grid(src)
        meta = Path(tmp) / manifest.name
        meta.write_text(json.dumps({"url": url(number), "sha256": digest.hexdigest(),
                                    "bytes": size}, indent=2))
        os.replace(path, target)
        os.replace(meta, manifest)


def summarize(boundary, directory=CACHE):
    """Report fractions of the whole field in each class, including missing area."""
    field = shape(boundary.get("geometry", boundary))
    directory = Path(directory)
    layers = {}
    for number, name in NAMES.items():
        path = directory / f"sq{number}.asc"
        result = {"name": name, "url": url(number), "status": "not_cached",
                  "class_fractions": {}, "valid_field_fraction": 0.0}
        layers[f"SQ{number}"] = result
        try:
            meta = json.loads(path.with_suffix(".json").read_text())
            if meta["url"] != url(number) or meta["bytes"] != path.stat().st_size:
                raise ValueError("Missing or mismatched source provenance.")
            with rasterio.open(path) as src:
                check_grid(src)
                window = geometry_window(src, [field])
                pixels = src.read(1, window=window, masked=True)
                fractions = {}
                weights = overlaps(field, src)
                for row, col, weight in weights:
                    value = pixels[row - int(window.row_off), col - int(window.col_off)]
                    if not np.ma.is_masked(value) and value in CLASSES:
                        key = str(int(value))
                        fractions[key] = fractions.get(key, 0.0) + weight
                coverage = min(sum(fractions.values()), 1.0)
                result.update(status="context" if coverage else "no_coverage",
                              class_fractions=fractions, valid_field_fraction=coverage,
                              intersecting_pixels=len(weights),
                              source_sha256=meta["sha256"])
        except FileNotFoundError:
            pass
        except WindowError:
            result["status"] = "no_coverage"
        except (RasterioError, OSError, ValueError, KeyError, TypeError):
            result["status"] = "invalid_cache"
    return {"source": SOURCE, "version": "GAEZ 2008 / HWSD legacy",
            "native_resolution_arc_seconds": 30, "class_labels": CLASSES,
            "score_used": False, "layers": layers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=CACHE)
    args = parser.parse_args()
    failed = []
    for number in NAMES:
        try:
            fetch(number, args.directory)
            print(f"SQ{number}: cached")
        except (requests.RequestException, RasterioError, OSError, ValueError) as exc:
            print(f"SQ{number}: unavailable ({exc})")
            failed.append(number)
    if failed:
        parser.exit(1, f"Unavailable layers: {failed}. Retry to fill gaps.\n")


if __name__ == "__main__":
    main()
