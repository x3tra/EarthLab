"""Independent GAEZ v5 scores, categorical soil bands and GIS coverage."""
from pathlib import Path

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

from earthlab import gaez_v5 as g


def test_reviewed_catalog():
    assert len(g.CATALOG["files"]) == 16
    assert len(g.ALLOWED) == 80
    assert "Cucumber" not in g.CATALOG["files"]
    assert g.CATALOG["files"]["Sesame"]["irrigated_high"].endswith("SES.HILM.tif")
    assert g.CATALOG["files"]["Rice"]["rainfed_low"].endswith("RCW.LRLM.tif")
    assert all(set(v) == set(g.CATALOG["management_codes"]) for v in g.CATALOG["files"].values())
    with pytest.raises(ValueError):
        g.level_for("medium")
    with pytest.raises(ValueError):
        g.fetch_region("../other.tif")


def test_official_zero_and_scale():
    assert g.score_index({(0, 0): (0, 1)})["score"] == 0
    result = g.score_index({(0, 0): (5000, .5), (0, 1): (10000, .5)})
    assert result["score"] == 75 and result["status"] == "available"


@pytest.mark.parametrize("flag", [-9, -1, None, 10001])
def test_flags_cannot_be_interpreted_as_zero(flag):
    result = g.score_index({(0, 0): (9000, .5), (0, 1): (flag, .5)})
    assert result["score"] is None
    assert result["valid_field_fraction"] == .5


def test_soil_legend_and_formula():
    assert g.sq_band(1) == (0, .1)
    assert g.sq_band(10) == (.9, 1)
    assert all(g.sq_band(n) is None for n in (0, 11, 12, 13, 14, None))
    qualities = {1: .8, 2: .4, 3: .5, 4: .9, 5: .6, 6: .7, 7: 1}
    assert g.aggregate_ssr(qualities, "low") == pytest.approx(.32)
    assert g.aggregate_ssr(qualities, "high") == pytest.approx(.16)
    del qualities[1]
    assert g.aggregate_ssr(qualities, "low") is None
    assert g.aggregate_ssr(qualities, "high") == pytest.approx(.16)
    with pytest.raises(ValueError):
        g.aggregate_ssr(qualities, "medium")


def test_deciles_and_joint_coverage():
    data = {n: {(0, 0): (10, .5), (0, 1): (10, .5)} for n in range(8)}
    data[0][0, 0] = (13, .5)  # SQ0 is not a multiplying factor.
    result = g.summarize_sq(data, "low")
    assert result["regional_maize_ssr_interval_pct"] == [72.9, 100]
    assert result["layers"]["SQ0"]["class_fractions"]["13"] == .5
    data[3][0, 0] = (14, .5)
    result = g.summarize_sq(data, "low")
    assert result["regional_maize_ssr_interval_pct"] is None
    assert result["valid_joint_field_fraction"] == .5
    assert result["layers"]["SQ3"]["rating_field_fraction"] == .5


def test_calculate_per_cell_not_after_averaging():
    data = {n: {(0, 0): (10, .5), (0, 1): (10, .5)} for n in range(8)}
    data[1][0, 0] = (1, .5)
    data[3][0, 1] = (1, .5)
    assert g.summarize_sq(data, "low")["regional_maize_ssr_interval_pct"] == [0, 10]


def test_analysis_native_grid_and_unsupported_crop(tmp_path):
    calls = []
    step = 1 / 120
    def fetch(relative):
        calls.append(relative)
        path = tmp_path / Path(relative).name
        sq = relative.startswith("SQX/")
        values = [[10, 10]] if sq else [[6000, 6000]]
        dtype = "uint8" if sq else "int16"
        with rasterio.open(path, "w", driver="GTiff", width=2, height=1, count=1,
                           crs="EPSG:4326", transform=from_origin(68, 41, step, step),
                           dtype=dtype) as out:
            out.write(np.array(values, dtype=dtype), 1)
        return path, {"url": g.BASE + relative}
    boundary = mapping(box(68, 41-step, 68+step*2, 41))
    report = g.analyze(boundary, ["Cucumber", "Maize"], "rainfed_low", fetcher=fetch)
    assert len(calls) == 9
    assert report["score_used_in_earthlab"] is False
    assert report["soil_reference"]["reference_crop"] == "Maize"
    assert report["soil_reference"]["regional_maize_ssr_interval_pct"] == [72.9, 100]
    assert report["crops"][0]["crop"] == "Maize"
    assert report["crops"][0]["score"] == 60
    assert report["crops"][1]["status"] == "unsupported"


def test_api_validates_before_loading(monkeypatch):
    from fastapi.testclient import TestClient
    from earthlab import prototype
    monkeypatch.setattr(g, "analyze", lambda boundary, crops, mode: {"mode": mode, "crops": crops})
    client = TestClient(prototype.app)
    payload = {"points": [[68, 41], [68.001, 41], [68, 41.001]],
               "selected_crops": ["Wheat"], "mode": "rainfed_high"}
    assert client.post("/gaez-v5", json=payload).json() == {"mode": "rainfed_high", "crops": ["Wheat"]}
    for update in ({"mode": "middle"}, {"selected_crops": ["Wheat", "Wheat"]}, {"selected_crops": []}):
        assert client.post("/gaez-v5", json=payload | update).status_code == 422
