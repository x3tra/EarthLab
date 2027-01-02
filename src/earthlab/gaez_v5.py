"""Official GAEZ v5 raster scores and categorical regional maize soil evidence.

Official crop indexes are an independent historical model, not extra EarthLab
soil factors. SQX is a dominant-soil maize reference, not crop-specific input
for other crops. All reads retain the source grid and valid-area coverage.
"""
import argparse
import fcntl
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

import numpy as np
import rasterio
import requests
from rasterio.errors import RasterioError, WindowError
from rasterio.features import geometry_window
from rasterio.windows import from_bounds
from shapely.geometry import shape

from earthlab.gaez_soils import check_grid
from earthlab.soil import overlaps

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".local/gaez-v5"
CATALOG = json.loads((ROOT / "data/gaez/v5_catalog.json").read_text())
BASE = "https://storage.googleapis.com/fao-gismgr-gaez-v5-data/DATA/GAEZ-V5/MAPSET/"
SQ_SOURCE = "https://data.fao.org/catalog/iso/476ffbd9-4af5-4429-bf99-2df6a34b5733"
SQ_STYLE = "https://data.apps.fao.org/gismgr/api/v2/catalog/workspaces/GAEZ-V5/styles/SQX/sld"
METHOD = "https://doi.org/10.4060/cd8206en"
RESOLUTION = 30
REGION = (55, 37, 74, 46)
MIN_COVERAGE = .999999
Mode = Literal["rainfed_low", "rainfed_high", "irrigated_low", "irrigated_high"]
SQ_NAMES = {
    0: "Most limiting soil quality rating", 1: "Nutrient availability",
    2: "Nutrient retention capacity", 3: "Rooting conditions",
    4: "Oxygen availability", 5: "Salinity and sodicity",
    6: "Lime and gypsum", 7: "Workability",
}
SPECIAL = {11: "Steep terrain slopes", 12: "Permafrost/glacier",
           13: "Miscellaneous/no information", 14: "Water"}
SQ_LABELS = {**{i: f"{(i-1)*10}–{i*10}%" for i in range(1, 11)}, **SPECIAL}
SQ_FILES = {
    level: {n: f"SQX/GAEZ-V5.SQX.SQ{n}.{code}.tif" for n in SQ_NAMES}
    for level, code in (("low", "LIM"), ("high", "HIM"))
}
ALLOWED = {p for files in SQ_FILES.values() for p in files.values()} | {
    p for files in CATALOG["files"].values() for p in files.values()
}


def level_for(mode):
    if mode not in CATALOG["management_codes"]:
        raise ValueError("Unsupported GAEZ v5 water/management scenario.")
    return mode.rsplit("_", 1)[1]


def _hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _source_grid(src, relative):
    check_grid(src, 1/120, require_crs=True)
    dtype = "uint8" if relative.startswith("SQX/") else "int16"
    if (src.driver != "GTiff" or src.shape != (21600, 43200)
            or src.dtypes != (dtype,)
            or abs(src.transform.c + 180) > 1e-7
            or abs(src.transform.f - 90) > 1e-7
            or src.scales != (1.0,) or src.offsets != (0.0,)):
        raise ValueError("Unexpected GAEZ v5 source encoding.")


def fetch_region(relative, directory=CACHE):
    """Stream and hash an official TIFF, then cache only the native planner window.

    A per-file lock prevents duplicate transfers. The source version and both
    hashes are retained. Neither global rasters nor local caches enter Git.
    """
    if relative not in ALLOWED:
        raise ValueError("Unknown GAEZ v5 file.")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / Path(relative).name
    meta_path = target.with_suffix(".json")
    url = BASE + relative
    with target.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            meta = json.loads(meta_path.read_text())
            if (meta["url"] == url and meta["region"] == list(REGION)
                    and _hash_file(target) == meta["local_sha256"]):
                return target, meta
        except (OSError, ValueError, KeyError, TypeError):
            pass
        with TemporaryDirectory(dir=directory) as temporary:
            source = Path(temporary) / "source.tif"
            clipped = Path(temporary) / target.name
            sha = hashlib.sha256()
            size = 0
            with requests.get(url, stream=True, timeout=(10, 120)) as response:
                response.raise_for_status()
                if response.status_code != 200:
                    raise ValueError("Expected the full original GeoTIFF.")
                generation = response.headers.get("x-goog-generation")
                reported_size = response.headers.get("Content-Length")
                with source.open("wb") as out:
                    for chunk in response.iter_content(1024 * 1024):
                        size += len(chunk)
                        if size > 1024**3:
                            raise ValueError("GAEZ v5 raster exceeds 1 GiB transfer limit.")
                        sha.update(chunk)
                        out.write(chunk)
                if reported_size and size != int(reported_size):
                    raise ValueError("Incomplete raster transfer.")
            with rasterio.open(source) as src:
                _source_grid(src, relative)
                window = from_bounds(*REGION, src.transform).round_offsets().round_lengths()
                profile = src.profile | {
                    "width": int(window.width), "height": int(window.height),
                    "transform": src.window_transform(window), "compress": "deflate",
                    "tiled": True, "blockxsize": 256, "blockysize": 256,
                }
                pixels = src.read(1, window=window)
                with rasterio.open(clipped, "w", **profile) as out:
                    out.write(pixels, 1)
            meta = {"url": url, "generation": generation, "source_bytes": size,
                    "source_sha256": sha.hexdigest(), "local_sha256": _hash_file(clipped),
                    "region": list(REGION), "native_resolution_arc_seconds": RESOLUTION}
            temp_meta = Path(temporary) / meta_path.name
            temp_meta.write_text(json.dumps(meta, indent=2) + "\n")
            os.replace(clipped, target)
            os.replace(temp_meta, meta_path)
        return target, meta


def _read(field, path):
    """Use projected whole-polygon area fractions and native cell values."""
    with rasterio.open(path) as src:
        check_grid(src, 1/120, require_crs=True)
        signature = (src.shape, tuple(src.transform), src.crs.to_epsg())
        window = geometry_window(src, [field])
        data = src.read(1, window=window, masked=True)
        cells = {}
        for row, col, weight in overlaps(field, src):
            raw = data[row - int(window.row_off), col - int(window.col_off)]
            cells[row, col] = (None if np.ma.is_masked(raw) else int(raw), weight)
        return signature, cells


def score_index(cells):
    """RES05-SXX30AS official range 0–10000; negative flags are not scores."""
    valid = [(value, weight) for value, weight in cells.values()
             if value is not None and 0 <= value <= 10000]
    coverage = min(1.0, sum(weight for _, weight in valid))
    # Use the weighted average of the original valid values, not rounded pixels.
    total = sum(weight for _, weight in valid)
    return {"score": round(sum(value * weight for value, weight in valid) / total / 100, 3)
            if total and coverage >= MIN_COVERAGE else None,
            "status": "available" if coverage >= MIN_COVERAGE else "incomplete_coverage",
            "valid_field_fraction": coverage,
            "intersecting_pixels": len(cells)}


def sq_band(code):
    """The published SQX SLD maps integers 1–10 to rating deciles."""
    if code is None or not 1 <= code <= 10:
        return None
    return ((code - 1) / 10, code / 10)


def aggregate_ssr(ratings, level):
    """GAEZ v5 conventional SSR, Eq. 11–12 (normalized scores 0–1)."""
    nutrient = {"low": 1, "high": 2}.get(level)
    if nutrient is None:
        raise ValueError("SQX supports only low and high management.")
    required = [nutrient, 3, 4, 5, 6, 7]
    if any(n not in ratings or ratings[n] is None or not 0 <= ratings[n] <= 1 for n in required):
        return None
    ordered = sorted(ratings[n] for n in range(3, 8))
    return ratings[nutrient] * ordered[0] * (sum(ordered[1:]) / 4)


def summarize_sq(cells_by_layer, level):
    """Compute class fractions and a rigorous decile-derived SSR range per cell.

    Neither the ordinal codes nor their midpoints are treated as exact ratings.
    Monotonicity of the published formula allows propagation of interval endpoints.
    """
    if level not in ("low", "high"):
        raise ValueError("SQX supports only low and high management.")
    layers = {}
    for n in SQ_NAMES:
        layer = cells_by_layer.get(n, {})
        fractions = {}
        for value, weight in layer.values():
            if value in SQ_LABELS:
                key = str(value)
                fractions[key] = fractions.get(key, 0.0) + weight
        coverage = min(1.0, sum(fractions.values()))
        valid = min(1.0, sum(weight for value, weight in layer.values() if sq_band(value)))
        layers[f"SQ{n}"] = {"name": SQ_NAMES[n], "class_fractions": fractions,
                           "classified_field_fraction": coverage, "rating_field_fraction": valid}
    required = [1 if level == "low" else 2, 3, 4, 5, 6, 7]
    valid = low = high = 0.0
    for cell, (_, weight) in cells_by_layer.get(required[0], {}).items():
        bands = {}
        for n in required:
            observation = cells_by_layer.get(n, {}).get(cell)
            if observation is None or abs(observation[1] - weight) > 1e-8:
                break
            band = sq_band(observation[0])
            if band is None:
                break
            bands[n] = band
        if len(bands) != len(required):
            continue
        lo = aggregate_ssr({n: b[0] for n, b in bands.items()}, level)
        hi = aggregate_ssr({n: b[1] for n, b in bands.items()}, level)
        valid += weight
        low += weight * lo
        high += weight * hi
    interval = [round(100 * low / valid, 3), round(100 * high / valid, 3)] if valid >= MIN_COVERAGE else None
    return {"layers": layers, "regional_maize_ssr_interval_pct": interval,
            "valid_joint_field_fraction": min(1.0, valid),
            "status": "available" if interval is not None else "incomplete_coverage"}


def _acquire(relative, field, fetcher):
    try:
        path, provenance = fetcher(relative)
        signature, cells = _read(field, path)
        return {"status": "available", "provenance": provenance,
                "signature": signature, "cells": cells}
    except (requests.RequestException, OSError, ValueError, RasterioError, WindowError) as exc:
        return {"status": "unavailable", "error_type": type(exc).__name__,
                "provenance": {"url": BASE + relative}, "cells": {}}


def analyze(boundary, crops, mode, *, fetcher=fetch_region):
    """Download only the selected scenario and crops, then rank official scores."""
    level = level_for(mode)
    field = shape(boundary.get("geometry", boundary))
    sq_files = SQ_FILES[level]
    crop_files = {crop: CATALOG["files"][crop][mode] for crop in crops if crop in CATALOG["files"]}
    files = list(dict.fromkeys([*sq_files.values(), *crop_files.values()]))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(zip(files, pool.map(lambda name: _acquire(name, field, fetcher), files), strict=True))
    sq_results = {n: results[name] for n, name in sq_files.items()}
    # All aligned cells share the same row/column coordinate system.
    signatures = {item["signature"] for item in sq_results.values() if item["status"] == "available"}
    aligned = len(signatures) <= 1
    soil = summarize_sq({n: item["cells"] for n, item in sq_results.items()} if aligned else {}, level)
    if not aligned:
        soil["status"] = "misaligned_grid"
    for n, result in sq_results.items():
        soil["layers"][f"SQ{n}"].update(source=result["provenance"],
                                       source_status=result["status"])
    soil.update(source=SQ_SOURCE, legend_source=SQ_STYLE, method=METHOD,
                class_labels=SQ_LABELS, reference_crop="Maize",
                source_soil_database="HWSD v2.01", management_level=level,
                water_system="not specified in SQX metadata",
                score_used_in_earthlab=False)
    rows = []
    for crop in crops:
        if crop not in crop_files:
            rows.append({"crop": crop, "score": None, "status": "unsupported",
                         "valid_field_fraction": 0, "note": "No reviewed matching GAEZ v5 crop code."})
            continue
        item = results[crop_files[crop]]
        row = score_index(item["cells"])
        if item["status"] != "available":
            row.update(status="unavailable", error_type=item["error_type"])
        row.update(crop=crop, gaez_crop_code=CATALOG["crop_codes"][crop],
                   source=item["provenance"])
        rows.append(row)
    rows.sort(key=lambda row: (row["score"] is None, -(row["score"] or 0), row["crop"]))
    return {"schema": "earthlab.gaez-v5.v1", "model": "GAEZ v5 published RES05-SXX30AS",
            "mode": mode, "period": CATALOG["period"], "climate": CATALOG["climate"],
            "management_code": CATALOG["management_codes"][mode],
            "resolution_arc_seconds": RESOLUTION, "catalog_source": CATALOG["source"],
            "catalog_sha256": CATALOG["source_sha256"], "source_soil_database": "HWSD v2.01",
            "score_used_in_earthlab": False, "crops": rows, "soil_reference": soil,
            "limitations": "Independent 2001–2020 regional suitability, not field-season yield or actual irrigation supply. SQX uses dominant soil and maize only; no extrapolation to other crops."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=CATALOG["management_codes"], default="irrigated_high")
    parser.add_argument("--crop", action="append", choices=CATALOG["files"], default=[])
    args = parser.parse_args()
    paths = list(SQ_FILES[level_for(args.mode)].values()) + [
        CATALOG["files"][crop][args.mode] for crop in args.crop
    ]
    failed = []
    for relative in paths:
        try:
            path, _ = fetch_region(relative)
            print(f"Cached {path.name}")
        except (requests.RequestException, OSError, ValueError, RasterioError) as exc:
            print(f"Unavailable {relative}: {type(exc).__name__}")
            failed.append(relative)
    if failed:
        parser.exit(1, "Some downloads failed. Retry to fill the missing cache.\n")


if __name__ == "__main__":
    main()
