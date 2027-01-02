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
    step = 1/12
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


def test_v4_maize_is_separate_context(tmp_path):
    step = 1/120
    name = gaez_soils.MAIZE_LAYERS["rainfed_low"]
    path = tmp_path / name
    with rasterio.open(path, "w", driver="GTiff", width=2, height=1,
                       count=1, dtype="uint8", crs="EPSG:4326",
                       transform=from_origin(60, 40, step, step)) as src:
        src.write(np.array([[1, 9]], dtype="uint8"), 1)
    path.with_suffix(".json").write_text(json.dumps(
        {"url": gaez_soils.MAIZE_BASE + name, "sha256": "fixture", "bytes": path.stat().st_size}))
    result = gaez_soils.summarize(mapping(box(60, 40-step, 60+2*step, 40)), tmp_path)
    maize = result["v4_maize_soil_only"]
    assert not maize["score_used"]
    assert maize["native_resolution_arc_seconds"] == 30
    assert maize["layers"]["rainfed_low"]["class_fractions"] == pytest.approx({"1": .5, "9": .5})
    assert maize["layers"]["rainfed_high"]["status"] == "not_cached"
    assert result["layers"]["SQ1"]["status"] == "not_cached"


def test_streamed_ascii_cache_and_zero_background(tmp_path, monkeypatch):
    from hashlib import sha256
    data = (b"ncols 2\nnrows 1\nxllcorner 60\nyllcorner 40\n"
            b"cellsize 0.0833333333333333\n0 2\n")

    class Response:
        status_code = 200
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_content(self, size): yield data

    monkeypatch.setattr(gaez_soils.requests, "get", lambda *args, **kwargs: Response())
    gaez_soils.fetch(1, tmp_path)
    manifest = json.loads((tmp_path / "sq1.json").read_text())
    assert manifest["sha256"] == sha256(data).hexdigest()
    step = 1/12
    layer = gaez_soils.summarize(mapping(box(60, 40, 60+2*step, 40+step)), tmp_path)["layers"]["SQ1"]
    assert layer["class_fractions"] == pytest.approx({"2": .5})
    assert layer["valid_field_fraction"] == pytest.approx(.5)
    # Subsequent runs must not repeat the network transfer.
    monkeypatch.setattr(gaez_soils.requests, "get", lambda *args, **kwargs: pytest.fail("unexpected transfer"))
    gaez_soils.fetch(1, tmp_path)
