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
            return (PILOT / "snapshot" / (query["COVERAGEID"][0] + ".tif")).read_bytes()
        if fail_weather:
            raise requests.Timeout
        return (PILOT / "snapshot/weather.json").read_bytes()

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
    assert (folder / "soil-inputs/manifest.json").is_file()
    assert len(json.loads((folder / "soil.json").read_text())["layers"]) == 20
    assert not (folder / "weather.json").exists()
    fail_weather = False
    second = client.post("/field-data", json=plan).json()
    assert second["field_id"] == first["field_id"]
    report = json.loads((folder / "field-report.json").read_text())
    assert report["collection"] == {k: v for k, v in second.items() if k != "snapshot"}
    assert report["weather"]["valid_days"]["precipitation_sum_era5"] == 273
    assert len(report["soil"]["layers"]) == 20
    assert "Wheat" in report["gaez"]["layers"]
    assert report["vegetation"]["complete"]
    assert "weather" not in second["issues"]
    assert len(calls) == 22
    assert json.loads((folder / "weather.json").read_text())["complete"]
    assert client.post("/field-data", json=plan).json() == second
    assert len(calls) == 22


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
