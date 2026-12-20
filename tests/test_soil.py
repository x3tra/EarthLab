"""Check clipped area weights and missing coverage against a two-cell raster."""

import json
from pathlib import Path

import numpy as np
import pytest
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from shapely.geometry import box, shape

from earthlab.soil import overlaps, soil_summary, statistics


def test_partial_cells_and_missing_coverage():
    with (
        MemoryFile() as mem,
        mem.open(
            driver="GTiff",
            width=2,
            height=1,
            count=1,
            dtype="int16",
            crs="EPSG:4326",
            transform=from_origin(60, 42, 0.01, 0.01),
        ) as raster,
    ):
        # Field spans half the first cell, all the second, and half outside.
        weights = overlaps(box(60.005, 41.99, 60.025, 42), raster)
        assert [w for _, _, w in weights] == pytest.approx([0.25, 0.5])
        assert overlaps(box(61, 41, 62, 42), raster) == []
    ph = np.array([[60, 75]])
    result = statistics(ph, ph, weights, 10)
    assert result["valid_field_fraction"] == pytest.approx(0.75)
    assert result["mean"] == pytest.approx(7)
    ph[0, 0] = 0
    result = statistics(np.array([[4, 9]]), ph, weights, 1)
    assert result["valid_field_fraction"] == pytest.approx(0.5)
    assert result["mean"] == 9
    assert statistics(np.array([[0, 0]]), ph, weights, 1)["mean"] is None


def test_pilot_report_reproduces_all_soil_layers():
    pilot = Path(__file__).parents[1] / "research/urgench"
    field = shape(json.loads((pilot / "window.geojson").read_text())["geometry"])
    report = soil_summary(field, pilot / "snapshot")
    saved = json.loads((pilot / "field-report.json").read_text())["soil"]
    assert len(report["layers"]) == 20
    assert len(saved["layers"]) == 20
    for current, expected in zip(report["layers"], saved["layers"], strict=True):
        for key in ["mean", "valid_field_fraction"]:
            assert current[key] == pytest.approx(expected[key])
        assert current["sha256"] == expected["sha256"]
