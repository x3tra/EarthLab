"""Verify durable server acquisition, retry behavior and source reuse."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
from fastapi.testclient import TestClient

from earthlab import collection
from earthlab.prototype import PROJECT, app

PILOT = PROJECT / "research/urgench"


@pytest.fixture
def cache():
    with TemporaryDirectory(dir=PROJECT) as name:
        yield Path(name)


def test_remote_collection_and_retry(cache, monkeypatch):
    # Simulate an installation with no pilot or research directory. Provider
    # responses below come from test fixtures outside this installation.
    monkeypatch.setattr("earthlab.prototype.PROJECT", cache)
    cache = cache / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(cache))
    calls = []
    fail_weather = True

    def download(url):
        calls.append(url)
        if url.startswith(collection.SOIL):
            query = parse_qs(urlsplit(url).query)
            assert query["SUBSET"][0].startswith("Long(60.796000,")
            layer = query["COVERAGEID"][0]
            prop, depth = layer.split("_", 1)
            if prop in collection.TOPSOIL_LAYERS:
                layer = "soc_" + depth
            return (PILOT / "snapshot" / (layer + ".tif")).read_bytes()
        if fail_weather:
            raise requests.Timeout
        return json.dumps(json.loads((PROJECT / "pilot/urgench-example.json").read_text())["weather"]["data"]).encode()

    months = []
    monkeypatch.setattr(
        collection.sentinel, "acquire", lambda f, b, m: months.append(m) or True
    )
    monkeypatch.setattr(collection, "acquire_surface", lambda *_: {"complete": True})
    monkeypatch.setattr(collection, "download", download)
    monkeypatch.setattr(
        collection, "vegetation", lambda *args: {"complete": True, "observations": []}
    )
    client = TestClient(app)
    plan = {
        "points": [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]],
        "season": "2024",
    }
    first = client.post("/field-data", json=plan).json()
    assert first["status"] == "partial" and "weather" in first["issues"]
    folder = cache / first["field_id"]
    salinity = json.loads((folder / "salinity.json").read_text())
    assert salinity["ece_ds_m"] > 0
    assert first["snapshot"]["salinity_gis"] == salinity
    assert (folder / "soil-inputs/manifest.json").is_file()
    assert len(json.loads((folder / "soil.json").read_text())["layers"]) == 35
    assert not (folder / "weather.json").exists()
    fail_weather = False
    second = client.post("/field-data", json=plan).json()
    assert second["field_id"] == first["field_id"]
    report = json.loads((folder / "field-report.json").read_text())
    assert report["salinity_gis"] == salinity
    assert report["collection"] == {k: v for k, v in second.items() if k != "snapshot"}
    assert report["weather"]["valid_days"]["precipitation_sum_era5"] == 365
    assert len(report["soil"]["layers"]) == 35
    nitrogen = next(v for v in report["soil"]["layers"] if v["property"] == "nitrogen")
    assert nitrogen["unit"] == "g/kg total nitrogen"
    assert nitrogen["raw_divisor"] == 100
    assert "Wheat" in report["gaez"]["layers"]
    assert report["vegetation"]["complete"]
    assert report["surface"]["complete"] and report["sentinel2"]["complete"]
    assert months == [f"2024-{i}" for i in (10, 11, 12)] + [
        f"2025-{i:02d}" for i in range(1, 10)
    ]
    assert "weather" not in second["issues"]
    assert len(calls) == 37
    assert json.loads((folder / "weather.json").read_text())["complete"]
    assert client.post("/field-data", json=plan).json() == second
    assert len(calls) == 37


@pytest.mark.parametrize("location", ["../outside", "/tmp", "linked"])
def test_field_cache_rejects_external_paths(location, cache, monkeypatch):
    if location == "linked":
        link = cache / "linked"
        link.symlink_to(PROJECT.parent, target_is_directory=True)
        location = str(link)
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", location)
    client = TestClient(app)
    response = client.post("/field-data", json=client.get("/demo").json())
    assert response.status_code == 500
    assert "inside the project" in response.json()["detail"]


def test_surface_preserves_missing_days_and_model_units(monkeypatch):
    from datetime import date

    from shapely.geometry import Point

    days = ["2024-10-01", "2024-10-02"]
    data = {key: [0.2, None] for key in collection.SURFACE_UNITS}
    raw = {
        "timezone": "Asia/Tashkent",
        "latitude": 41.6,
        "longitude": 60.6,
        "daily_units": dict(collection.SURFACE_UNITS),
        "daily": {"time": days, **data},
    }
    monkeypatch.setattr(collection, "download", lambda url: json.dumps(raw))
    args = (Point(60.6, 41.6), date(2024, 10, 1), date(2024, 10, 2))
    result = collection.acquire_surface(*args)
    assert not result["complete"] and set(result["valid_days"].values()) == {1}
    assert result["daily"] == raw["daily"]
    raw["daily_units"]["shortwave_radiation_sum_era5"] = "W/m²"
    with pytest.raises(ValueError, match="units"):
        collection.acquire_surface(*args)


def test_download_read_timeout_can_be_extended(monkeypatch):
    from unittest.mock import Mock

    get = Mock()
    monkeypatch.setattr(collection.requests, "get", get)
    collection.download("https://example.test")
    get.assert_called_once_with("https://example.test", timeout=(5, 30))
    get.reset_mock()
    collection.download("https://example.test", read_timeout=90)
    get.assert_called_once_with("https://example.test", timeout=(5, 90))


def test_download_retries_transient_errors_but_not_missing_data(monkeypatch):
    from unittest.mock import Mock

    def response(status):
        reply = requests.Response()
        reply.status_code = status
        return reply

    success = Mock(content=b"data")
    get = Mock(side_effect=[requests.Timeout, response(503), success])
    sleep = Mock()
    checkpoint = Mock()
    monkeypatch.setattr(collection.requests, "get", get)
    monkeypatch.setattr(collection, "sleep", sleep)
    monkeypatch.setattr(collection, "checkpoint", checkpoint)

    assert collection.download("https://example.test") == b"data"
    assert get.call_count == 3
    assert [call.args[0] for call in sleep.call_args_list] == [1, 2]
    assert checkpoint.call_count == 5

    get.reset_mock()
    get.side_effect = None
    get.return_value = response(404)
    with pytest.raises(requests.HTTPError):
        collection.download("https://example.test")
    get.assert_called_once()

    get.reset_mock()
    get.side_effect = requests.ConnectionError
    with pytest.raises(requests.ConnectionError):
        collection.download("https://example.test")
    assert get.call_count == 3


def test_optional_soil_gaps_are_retryable_without_replacing_inputs(cache, monkeypatch):
    from shapely.geometry import Polygon

    field = Polygon([[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]])
    calls = []
    failed = {"cec_0-5cm_mean", "wv1500_5-15cm_mean"}

    def fetch(url):
        layer = parse_qs(urlsplit(url).query)["COVERAGEID"][0]
        calls.append(layer)
        if layer in failed:
            if layer.startswith("cec"):
                return b"<ExceptionReport/>"
            raise requests.Timeout
        prop, suffix = layer.split("_", 1)
        if prop in collection.TOPSOIL_LAYERS:
            layer = "soc_" + suffix
        return (PILOT / "snapshot" / (layer + ".tif")).read_bytes()

    monkeypatch.setattr(collection, "download", fetch)
    first = collection.acquire_soil(field, cache)
    collection.write_json(cache / "soil.json", first)
    assert collection.needs_soil_update(cache)
    assert first["missing_optional_files"] == [layer + ".tif" for layer in sorted(failed)]
    assert len(first["layers"]) == 33
    calls.clear()
    expected = failed.copy()
    failed.clear()
    second = collection.acquire_soil(field, cache)
    assert set(calls) == expected
    assert len(second["layers"]) == 35
    assert second["missing_optional_files"] == []
    assert all(layer in second["layers"] for layer in first["layers"])
    collection.write_json(cache / "soil.json", second)
    assert not collection.needs_soil_update(cache)
    assert collection.soil_summary(field, cache / "soil-inputs") == second
