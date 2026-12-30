"""Check field overlays, cached scene handling and within-field pH scoring."""

import base64
import json
import zlib

import numpy as np
import pytest
import rasterio
from fastapi.testclient import TestClient
from rasterio.io import MemoryFile
from rasterio.transform import from_bounds

from earthlab import prototype, sentinel
from earthlab.field_map import overlay, soil_fit
from earthlab.suitability import RULES, fit

CLIENT = TestClient(prototype.app)


def test_soil_layer_uses_the_weakest_depth_and_the_planner_rules():
    raster, _, _ = soil_fit(prototype.RESEARCH / "snapshot", "Wheat")
    paths = sorted((prototype.RESEARCH / "snapshot").glob("phh2o_*.tif"))
    values = []
    for path in paths:
        with rasterio.open(path) as source:
            values.append(source.read(1, masked=True))
    for row, col in np.argwhere(np.isfinite(raster)):
        expected = 100 * min(
            fit(data[row, col] / 10, RULES["Wheat"]["ph"]) for data in values
        )
        assert raster[row, col] == pytest.approx(expected, abs=1e-4)


@pytest.mark.filterwarnings("ignore:Dataset has no geotransform")
def test_overlay_clips_polygon_and_makes_missing_cells_transparent():
    boundary = {
        "type": "Polygon",
        "coordinates": [[(60, 41), (60.01, 41), (60, 41.01), (60, 41)]],
    }
    values = np.array([[100, 0], [0, np.nan]], dtype="float32")
    result = overlay(
        boundary, (values, from_bounds(60, 41, 60.01, 41.01, 2, 2), "EPSG:4326"), 0, 100
    )
    assert result["bounds"] == [[41, 60], [41.01, 60.01]]
    assert 0 < result["coverage"] < 1
    samples = result["samples"]
    raw = zlib.decompress(base64.b64decode(samples["float32_deflate"]))
    grid = np.frombuffer(raw, dtype="<f4").reshape(samples["height"], samples["width"])
    assert grid[-2, 2] == 0
    assert np.isnan(grid[2, -2])
    assert np.isnan(grid[-2, -2])
    image = base64.b64decode(result["image"].split(",")[1])
    with MemoryFile(image) as mem, mem.open() as png:
        alpha = png.read(4)
        assert alpha[-2, 2] == 255
        assert alpha[2, -2] == 0
        assert alpha[-2, -2] == 0


def test_task_layers_and_scene_cache_for_legacy_download(tmp_path, monkeypatch):
    example = CLIENT.get("/demo").json()
    plan = prototype.MapField(points=example["points"], season=example["season"])
    record = prototype.record_for(plan)
    key = prototype.field_key(record)
    monkeypatch.setattr(prototype, "PROJECT", tmp_path)
    folder = tmp_path / "environmental_data/fields" / key
    folder.mkdir(parents=True)
    (folder / "field.json").write_text(json.dumps(record))
    (folder / "vegetation.json").write_text('{"product":"MOD13Q1","observations":[]}')

    task = CLIENT.post("/field-map/task", json=plan.model_dump()).json()
    assert task["key"] == key
    assert task["cached_months"] == task["crops"] == []
    assert (
        CLIENT.get(f"/field-map/{key}/layer?layer=NDVI&month=2025-05").status_code
        == 404
    )

    def scene(boundary, item):
        bounds = (60.498, 41.558, 60.502, 41.562)
        data = {
            band: np.full((2, 2), i / 5, dtype="float32")
            for i, band in enumerate(sentinel.INDEX_NAMES, 1)
        }
        return (
            1,
            {
                "width": 2,
                "height": 2,
                "transform": from_bounds(*bounds, 2, 2),
                "crs": "EPSG:4326",
            },
            data,
            item,
        )

    item = {"id": "test", "properties": {"datetime": "2025-05-12T12:00:00Z"}}
    monkeypatch.setattr(sentinel, "candidates", lambda boundary, month: [item])
    monkeypatch.setattr(sentinel, "read_scene", scene)
    monkeypatch.setattr(
        sentinel, "asset_url", lambda item, name: f"https://example.test/{name}"
    )
    assert CLIENT.post(f"/field-map/{key}/sentinel/2025-10").status_code == 422
    assert CLIENT.post(f"/field-map/{key}/sentinel/2025-05").json()[
        "cached_months"
    ] == ["2025-05"]

    def offline(*_):
        pytest.fail("A saved Sentinel-2 scene should be reused offline.")

    monkeypatch.setattr(sentinel, "candidates", offline)
    assert CLIENT.post(f"/field-map/{key}/sentinel/2025-05").status_code == 200
    for index, name in enumerate(sentinel.INDEX_NAMES, 1):
        result = CLIENT.get(f"/field-map/{key}/layer?layer={name}&month=2025-05").json()
        assert result["date"] == item["properties"]["datetime"]
        assert result["coverage"] == 1
        assert result["min"] == result["max"] == index / 5
    shifted = CLIENT.get(
        f"/field-map/{key}/layer",
        params={
            "layer": "NDVI",
            "month": "2025-05",
            "scenario_factor": "NDVI",
            "scenario_value": 0.9,
        },
    ).json()
    assert shifted["min"] == shifted["max"] == 1
    assert shifted["scenario"]["baseline"]["min"] == 0.2
    assert shifted["coverage"] == 1
    change = shifted["scenario"]["change"]
    assert change["min"] == change["max"] == 0.8


def test_combined_map_matches_climate_screen_and_distinguishes_unknown_water():
    url = "/field-map/pilot/layer"
    ph = CLIENT.get(url, params={"layer": "Barley"}).json()
    params = {"layer": "Barley", "mode": "combined"}
    unknown = CLIENT.get(url, params=params).json()
    rain_only = CLIENT.get(url, params={**params, "irrigation_m3_ha": 0}).json()
    irrigated = CLIENT.get(url, params={**params, "irrigation_m3_ha": 4000}).json()

    assert unknown["irrigation_m3_ha"] is None
    assert unknown["factors"] == {"Temperature": 63.5, "Soil salinity": 100}
    assert unknown["salinity_evidence"]["input"] == "gis"
    assert unknown["water_gap_mm"] == [391.0, 391.0]
    assert rain_only["factors"]["Water"] == 14.5
    assert rain_only["max"] == pytest.approx(100 * 66.4 / 457.4, abs=0.01)
    assert irrigated["factors"]["Water"] == 100
    assert irrigated["max"] == unknown["max"] == ph["max"]
    assert all(
        row["coverage"] == ph["coverage"] for row in (unknown, rain_only, irrigated)
    )
    assert CLIENT.get(url, params={**params, "irrigation_m3_ha": -1}).status_code == 422


def test_combined_map_applies_measured_and_scenario_salinity():
    url = "/field-map/pilot/layer"
    params = {
        "layer": "Barley",
        "mode": "combined",
        "salinity": 20,
        "salinity_method": "saturated_paste_extract",
    }
    measured = CLIENT.get(url, params=params).json()
    assert measured["factors"]["Soil salinity"] == 40
    assert measured["max"] == 40
    assert measured["salinity_evidence"]["field_ec_e"] == 20
    assert measured["salinity_evidence"]["input"] == "laboratory"

    unknown = CLIENT.get(url, params=params | {"salinity_method": "unknown"}).json()
    assert unknown["factors"]["Soil salinity"] == 100
    assert unknown["max"] > measured["max"]
    assert unknown["salinity_evidence"]["input"] == "gis"
    assert "factors" not in CLIENT.get(url, params=params | {"mode": "ph"}).json()
    assert CLIENT.get(url, params=params | {"salinity": -1}).status_code == 422

    scenario = {"scenario_factor": "salinity", "scenario_value": 28}
    adjusted = CLIENT.get(url, params=params | scenario).json()
    assert adjusted["factors"]["Soil salinity"] == adjusted["max"] == 0
    assert adjusted["scenario"]["baseline"]["max"] == measured["max"]
    assert adjusted["scenario"]["change"]["min"] == -40


def test_map_what_if_uses_the_same_scale_and_baseline():
    url = "/field-map/pilot/layer"
    params = {"layer": "Barley", "mode": "combined", "irrigation_m3_ha": 0}
    baseline = CLIENT.get(url, params=params).json()
    scenario = {"scenario_factor": "irrigation", "scenario_value": 4000}
    result = CLIENT.get(url, params=params | scenario).json()
    expected = CLIENT.get(url, params=params | {"irrigation_m3_ha": 4000}).json()
    assert result["samples"] == expected["samples"]
    assert result["scenario"]["baseline"]["samples"] == baseline["samples"]
    assert result["range"] == baseline["range"]
    assert result["scenario"]["change"]["min"] > 0
    assert CLIENT.get(url, params={"layer": "Barley"} | scenario).status_code == 422
    # A pH change can improve the soil fit without removing the water limit.
    ph_shift = {"scenario_factor": "ph", "scenario_value": -1}
    assert (
        CLIENT.get(url, params=params | ph_shift).json()["samples"]
        == baseline["samples"]
    )
    assert CLIENT.get(url, params={"layer": "Barley"} | ph_shift).json()["min"] > 60
    unchanged = CLIENT.get(url, params=params | ph_shift).json()["scenario"]["change"]
    assert unchanged["min"] == unchanged["max"] == 0
    cold = CLIENT.get(
        url, params=params | {"scenario_factor": "temperature", "scenario_value": -10}
    ).json()
    assert cold["factors"]["Temperature"] < baseline["factors"]["Temperature"]
    assert cold["factors"]["Water"] > baseline["factors"]["Water"]


def test_combined_map_scenario_accepts_multiple_compatible_factors():
    url = "/field-map/pilot/layer"
    group = {"adjustments": [
        {"factor": "ph", "value": -0.3},
        {"factor": "temperature", "value": 2},
    ]}
    params = {"layer": "Barley", "scenario_group": json.dumps(group)}
    result = CLIENT.get(url, params=params | {"mode": "combined"}).json()
    assert result["scenario"]["input"] == group
    assert result["factors"]["Temperature"] == 66
    assert result["scenario"]["change"]["min"] == 6
    assert CLIENT.get(url, params=params).status_code == 422


def test_combined_map_preserves_site_warning_with_adequate_water(monkeypatch):
    from earthlab import prototype

    original = prototype.map_record

    def bare_record(key):
        record, folder = original(key)
        return {**record, "land_cover": "Bare/sparse vegetation"}, folder

    monkeypatch.setattr(prototype, "map_record", bare_record)
    url = "/field-map/pilot/layer"
    params = {"layer": "Barley", "mode": "combined", "irrigation_m3_ha": 0,
              "scenario_factor": "irrigation", "scenario_value": 10000}
    response = CLIENT.get(url, params=params)
    assert response.status_code == 200
    result = response.json()
    assert result["factors"]["Water"] == 100
    assert "Land cover" not in result["factors"]
    assert result["land_cover_evidence"]["requires_site_verification"]
    assert result["scenario"]["baseline"]["max"] == pytest.approx(14.5, abs=0.05)
    assert result["max"] > result["scenario"]["baseline"]["max"]
