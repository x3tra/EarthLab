"""Verify durable server acquisition, retry behavior and source reuse."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from urllib.parse import parse_qs, urlsplit

import requests
from fastapi.testclient import TestClient

from earthlab import collection
from earthlab.prototype import PILOT, app


@pytest.fixture
def cache():
    with TemporaryDirectory(dir=PILOT.parent) as name:
        yield Path(name)


def test_remote_collection_and_retry(cache, monkeypatch):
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
    assert "weather" not in second["issues"]
    assert len(calls) == 22
    assert json.loads((folder / "weather.json").read_text())["complete"]
    assert client.post("/field-data", json=plan).json() == second
    assert len(calls) == 22

@pytest.mark.parametrize("location", ["../outside", "/tmp", "linked"])
def test_field_cache_rejects_external_paths(location, cache, monkeypatch):
    if location == "linked":
        link = cache / "linked"
        link.symlink_to(PILOT.parent.parent, target_is_directory=True)
        location = str(link)
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", location)
    client = TestClient(app)
    response = client.post("/field-data", json=client.get("/demo").json())
    assert response.status_code == 500
    assert "inside the project" in response.json()["detail"]
