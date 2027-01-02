"""Legacy SQ maps are categorical context, not crop-specific numeric scores."""
import json

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

from earthlab import gaez_soils


def test_missing_cache(tmp_path):
    result = gaez_soils.summarize(mapping(box(60, 40, 60.01, 40.01)), tmp_path)
    assert set(result["layers"]) == {f"SQ{i}" for i in range(1, 8)}
    assert not result["score_used"]
    assert all(v["status"] == "not_cached" for v in result["layers"].values())


def test_class_fractions_do_not_average_classes(tmp_path):
    step = 1/120
    path = tmp_path / "sq1.asc"
    # GTiff with ASCII extension is a fixture for the raster window logic only.
    with rasterio.open(path, "w", driver="GTiff", width=4, height=1,
                       count=1, dtype="int16", crs="EPSG:4326",
                       transform=from_origin(60, 40, step, step), nodata=-9999) as src:
        src.write(np.array([[1, 4, 7, -9999]], dtype="int16"), 1)
    path.with_suffix(".json").write_text(json.dumps(
        {"url": gaez_soils.url(1), "sha256": "fixture", "bytes": path.stat().st_size}))
    result = gaez_soils.summarize(
        mapping(box(60, 40-step, 60+4*step, 40)), tmp_path)
    layer = result["layers"]["SQ1"]
    assert layer["class_fractions"] == pytest.approx({"1": .25, "4": .25, "7": .25})
    assert layer["valid_field_fraction"] == pytest.approx(.75)
    assert result["score_used"] is False
    assert "rating_pct" not in layer


def test_bad_grid_refused(tmp_path):
    path = tmp_path / "sq1.asc"
    with rasterio.open(path, "w", driver="GTiff", width=1, height=1,
                       count=1, dtype="int16", crs="EPSG:4326",
                       transform=from_origin(60, 40, 1, 1)) as src:
        src.write(np.array([[1]], dtype="int16"), 1)
    path.with_suffix(".json").write_text(json.dumps(
        {"url": gaez_soils.url(1), "sha256": "fixture", "bytes": path.stat().st_size}))
    layer = gaez_soils.summarize(mapping(box(60, 39, 61, 40)), tmp_path)["layers"]["SQ1"]
    assert layer["status"] == "invalid_cache"
    assert layer["valid_field_fraction"] == 0
