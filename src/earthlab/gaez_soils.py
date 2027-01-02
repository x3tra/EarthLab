"""Optional categorical soil-quality evidence from FAO, never a numeric score."""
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


MAIZE_SOURCE = "https://data.fao.org/catalog/iso/fd3fc7ff-07d3-477a-a905-c46dbecc9dcc"
MAIZE_BASE = "https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/LR/soi2/"
MAIZE_LAYERS = {"rainfed_low": "siLr_sss_mze.tif", "rainfed_high": "siHr_sss_mze.tif"}
# Verified GeoTIFF palette against GAEZ v4 figures 6-4/6-5. Code 0 is background.
MAIZE_CLASSES = {1: "very high", 2: "high", 3: "medium", 4: "moderate",
                 5: "marginal", 6: "very marginal", 7: "not suitable (>0)",
                 8: "not suitable (=0)", 9: "water"}


def url(number):
    if number not in NAMES:
        raise ValueError("Expected SQ1–SQ7.")
    return f"{BASE}sq{number}.asc"


def check_grid(src, step=1/12, *, require_crs=False):
    t = src.transform
    # The downloaded legacy maps are on a 5 arc-minute geographical grid.
    # ASCII files may omit CRS metadata; adopt WGS84 only for pinned legacy maps.
    if (src.count != 1 or (require_crs and src.crs is None)
            or (src.crs is not None and src.crs.to_epsg() != 4326)
            or t.b or t.d or abs(t.a - step) > 1e-7
            or abs(t.e + step) > 1e-7
            or src.bounds.left < -180.001 or src.bounds.right > 180.001
            or src.bounds.bottom < -90.001 or src.bounds.top > 90.001):
        raise ValueError("Unexpected GAEZ grid; no resampling allowed.")


def fetch(number, directory=CACHE):
    """Stream a pinned URL to a temporary file; validate and cache it once."""
    _fetch(url(number), Path(directory) / f"sq{number}.asc", "AAIGrid", 1/12)


def fetch_maize(mode, directory=CACHE):
    name = MAIZE_LAYERS[mode]
    _fetch(MAIZE_BASE + name, Path(directory) / name, "GTiff", 1/120)


def _fetch(source_url, target, driver, step):
    directory = target.parent
    directory.mkdir(parents=True, exist_ok=True)
    manifest = target.with_suffix(".json")
    if target.is_file() and manifest.is_file():
        try:
            meta = json.loads(manifest.read_text())
            if meta["url"] == source_url and meta["bytes"] == target.stat().st_size:
                return
        except (OSError, ValueError, KeyError, TypeError):
            pass
    digest = hashlib.sha256()
    with TemporaryDirectory(dir=directory) as tmp:
        path = Path(tmp) / target.name
        with requests.get(source_url, stream=True, timeout=(10, 120)) as response:
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError("Expected a complete raster response.")
            size = 0
            with path.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    size += len(chunk)
                    if size > 4 * 1024**3:
                        raise ValueError("Raster exceeds download size limit.")
                    digest.update(chunk)
                    out.write(chunk)
        with rasterio.open(path) as src:
            if src.driver != driver:
                raise ValueError("Unexpected raster format.")
            check_grid(src, step, require_crs=driver == "GTiff")
        meta = Path(tmp) / manifest.name
        meta.write_text(json.dumps({"url": source_url, "sha256": digest.hexdigest(),
                                    "bytes": size}, indent=2))
        os.replace(path, target)
        os.replace(meta, manifest)


def summarize(boundary, directory=CACHE):
    """Report fractions of the whole field in each class, including missing area."""
    field = shape(boundary.get("geometry", boundary))
    directory = Path(directory)
    layers = {
        f"SQ{n}": _summarize_layer(field, directory / f"sq{n}.asc",
                                  url(n), name, CLASSES, 1/12)
        for n, name in NAMES.items()
    }
    maize = {
        mode: _summarize_layer(field, directory / name, MAIZE_BASE + name,
                               mode, MAIZE_CLASSES, 1/120, require_crs=True)
        for mode, name in MAIZE_LAYERS.items()
    }
    return {"source": SOURCE, "version": "GAEZ 2008 / HWSD legacy",
            "native_resolution_arc_seconds": 300, "class_labels": CLASSES,
            "score_used": False, "layers": layers,
            "v4_maize_soil_only": {
                "source": MAIZE_SOURCE, "crop": "Maize",
                "native_resolution_arc_seconds": 30,
                "score_used": False, "class_labels": MAIZE_CLASSES, "layers": maize,
            }}


def _summarize_layer(field, path, source_url, name, classes, step, *, require_crs=False):
    result = {"name": name, "url": source_url, "status": "not_cached",
              "class_fractions": {}, "valid_field_fraction": 0.0}
    try:
        meta = json.loads(path.with_suffix(".json").read_text())
        if meta["url"] != source_url or meta["bytes"] != path.stat().st_size:
            raise ValueError("Missing or mismatched source provenance.")
        with rasterio.open(path) as src:
            check_grid(src, step, require_crs=require_crs)
            window = geometry_window(src, [field])
            pixels = src.read(1, window=window, masked=True)
            fractions = {}
            weights = overlaps(field, src)
            for row, col, weight in weights:
                value = pixels[row - int(window.row_off), col - int(window.col_off)]
                if not np.ma.is_masked(value) and value in classes:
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
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=CACHE)
    parser.add_argument("--legacy-only", action="store_true", help="Skip the two v4 maize layers.")
    args = parser.parse_args()
    failed = []
    for number in NAMES:
        try:
            fetch(number, args.directory)
            print(f"SQ{number}: cached")
        except (requests.RequestException, RasterioError, OSError, ValueError) as exc:
            print(f"SQ{number}: unavailable ({exc})")
            failed.append(number)
    if not args.legacy_only:
        for mode in MAIZE_LAYERS:
            try:
                fetch_maize(mode, args.directory)
                print(f"v4 maize {mode}: cached")
            except (requests.RequestException, RasterioError, OSError, ValueError) as exc:
                print(f"v4 maize {mode}: unavailable ({exc})")
                failed.append(mode)
    if failed:
        parser.exit(1, f"Unavailable layers: {failed}. Retry to fill gaps.\n")


if __name__ == "__main__":
    main()
