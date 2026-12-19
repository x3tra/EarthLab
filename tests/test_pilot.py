"""Verify the saved Urgench GIS snapshot, geometry and weather coverage.

Run ``uv run --frozen python -m pytest -q tests/test_pilot.py`` from the
repository root. Checks read the snapshot and its recorded checksums offline.
"""

import hashlib
import json
import math
from datetime import date, timedelta
from pathlib import Path

import rasterio
from shapely.geometry import box, shape

ROOT = Path(__file__).resolve().parents[1] / "pilot"
DATA = ROOT / "snapshot"


def test_snapshot_integrity():
    hashes = json.loads((DATA / "manifest.json").read_text())["sha256"]
    assert len(hashes) == 25
    for name, digest in hashes.items():
        assert hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest


def test_window_and_rasters():
    district = shape(json.loads((DATA / "district.geojson").read_text())["geometry"])
    window = shape(json.loads((ROOT / "window.geojson").read_text())["geometry"])
    assert district.is_valid and district.contains(window)
    layers = [
        f"{p}_{d}cm_mean"
        for p in ("phh2o", "clay", "sand", "silt", "soc")
        for d in ("0-5", "5-15", "15-30", "30-60")
    ]
    for layer in layers + ["cover", "dem"]:
        with rasterio.open(DATA / f"{layer}.tif") as src:
            assert src.crs.to_epsg() == 4326 and box(*src.bounds).contains(district)
            pixels = src.read(1, window=src.window(*window.bounds))
            assert pixels.size and (pixels > 0).all(), layer
            if layer == "cover":
                assert (pixels == 40).all()


def test_local_season():
    weather = json.loads((DATA / "weather.json").read_text())
    assert weather["timezone"] == "Asia/Tashkent"
    daily = weather["daily"]
    assert daily["time"] == [
        (date(2024, 10, 1) + timedelta(days=i)).isoformat() for i in range(273)
    ]
    for key in (
        "temperature_2m_mean_era5_land",
        "temperature_2m_min_era5_land",
        "temperature_2m_max_era5_land",
        "precipitation_sum_era5",
    ):
        assert len(daily[key]) == 273 and all(map(math.isfinite, daily[key]))
    assert min(daily["precipitation_sum_era5"]) >= 0
