"""Exercise pause/resume, deletion, restart recovery and safe file access."""

import json
from datetime import date
from threading import Event
from time import monotonic, sleep

from fastapi.testclient import TestClient

from earthlab import collection, downloads
from earthlab.collection import field_key, save_salinity, write_json
from earthlab.prototype import CollectionInput, app, record_for


def wait_for(predicate):
    deadline = monotonic() + 3
    while not predicate():
        assert monotonic() < deadline
        sleep(0.01)


def test_pause_resume_and_delete(tmp_path, monkeypatch):
    entered, release = Event(), Event()
    record = {"season_start": "2024-10-01"}
    key = field_key(record)
    calls = []

    def collect(record, root, checkpoint, *, soil_fetch):
        entered.set()
        release.wait(3)
        checkpoint()
        calls.append("continued")
        return {"status": "collected"}

    monkeypatch.setattr(downloads, "collect", collect)
    job = downloads.start(tmp_path, key, record)
    assert entered.wait(3)
    assert downloads.start(tmp_path, key, record) is job
    assert downloads.control(tmp_path, key, "pause") == "pausing"
    release.set()
    wait_for(lambda: job.state == "paused")
    assert downloads.control(tmp_path, key, "pause") == "paused"
    assert not calls
    assert downloads.control(tmp_path, key, "resume") == "running"
    wait_for(lambda: job.state == "collected")
    assert calls == ["continued"]
    assert downloads.control(tmp_path, key, "delete") == "deleted"
    assert not (tmp_path / key).exists()


def test_delete_paused_job(tmp_path, monkeypatch):
    entered, release = Event(), Event()
    record = {"season_start": "2025-10-01"}
    key = field_key(record)

    def collect(record, root, checkpoint, *, soil_fetch):
        entered.set()
        release.wait(3)
        checkpoint()
        raise AssertionError("Cancelled job must not continue")

    monkeypatch.setattr(downloads, "collect", collect)
    job = downloads.start(tmp_path, key, record)
    assert entered.wait(3)
    downloads.control(tmp_path, key, "pause")
    release.set()
    wait_for(lambda: job.state == "paused")
    assert downloads.control(tmp_path, key, "delete") == "deleting"
    wait_for(lambda: job.state == "deleted")
    assert not (tmp_path / key).exists()


def test_download_api_files_and_restart(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    record = {"season_start": "2024-10-01"}
    key = field_key(record)
    folder = root / key
    folder.mkdir(parents=True)
    write_json(folder / "field.json", record)
    write_json(folder / "soil.json", {"layers": []})
    (folder / "escape.json").symlink_to(tmp_path / "secret.json")
    (tmp_path / "secret.json").write_text('{"secret": true}')
    client = TestClient(app)
    item = client.get("/downloads").json()[0]
    assert item["state"] == "interrupted"
    assert {f["name"] for f in item["files"]} == {"field.json", "soil.json"}
    assert client.get(
        f"/downloads/{key}/file", params={"name": "soil.json"}
    ).json() == {"layers": []}
    for name in ["../secret.json", str(tmp_path / "secret.json"), "escape.json"]:
        assert (
            client.get(f"/downloads/{key}/file", params={"name": name}).status_code
            == 404
        )
    assert client.post("/downloads/invalid/delete").status_code == 404
    assert client.post(f"/downloads/{key}/delete").json()["state"] == "deleted"
    assert client.get("/downloads").json() == []
    assert json.loads((tmp_path / "secret.json").read_text()) == {"secret": True}


def test_named_download_validation_persistence_and_identity(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    monkeypatch.setattr(
        downloads, "collect", lambda *args, **kwargs: {"status": "collected"}
    )
    client = TestClient(app)
    plan = {
        "points": [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]],
        "season": "2024",
    }
    for name in [None, "", "   ", "x" * 49]:
        payload = dict(plan)
        if name is not None:
            payload["name"] = name
        assert client.post("/downloads", json=payload).status_code == 422
    assert not root.exists()
    response = client.post("/downloads", json={**plan, "name": "  South field  "})
    assert response.status_code == 200
    key = response.json()["field_id"]
    assert key == field_key(record_for(CollectionInput(**plan)))
    wait_for(lambda: downloads.JOBS[root, key].state == "collected")
    assert client.get("/downloads").json()[0]["name"] == "South field"
    response = client.get(f"/downloads/{key}/file", params={"name": "crop-prices.json"})
    assert response.status_code == 200
    prices = response.json()
    assert any(row["crop"] == "rice" and row["base_uzs_t"] for row in prices)
    chickpea = [row for row in prices if row["crop"] == "chickpea"]
    assert len(chickpea) == 12
    assert {row["price_kind"] for row in chickpea} == {"nonseasonal_wholesale"}
    assert {row["observed_on"] for row in chickpea} == {"2026-12-25"}
    assert {row["base_uzs_t"] for row in chickpea} == {"20000000"}
    evidence = client.get(
        f"/downloads/{key}/file", params={"name": "reference-economics.json"}
    ).json()
    assert evidence["budgets"]["Soybean"]["tonnes_ha"] == 3.01
    downloads.JOBS.pop((root, key))
    assert client.get("/downloads").json()[0]["name"] == "South field"
    response = client.post("/downloads", json={**plan, "name": "Renamed field"})
    assert response.json()["field_id"] == key
    wait_for(lambda: downloads.JOBS[root, key].state == "collected")
    assert client.get("/downloads").json()[0]["name"] == "Renamed field"
    assert client.post(f"/downloads/{key}/delete").json()["state"] == "deleted"
    assert client.get("/downloads").json() == []


def test_all_seasons_reuse_completed_and_restart_missing(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    client = TestClient(app)
    plan = {"points": [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]]}
    initial = client.post("/downloads/status", json=plan).json()
    assert {year: job["state"] for year, job in initial.items()} == dict.fromkeys(
        ("2024", "2025", "2026"), "missing"
    )
    assert not root.exists()

    for season, status in (("2024", "collected"), ("2025", "partial")):
        record = record_for(CollectionInput(**plan, season=season))
        folder = root / field_key(record)
        folder.mkdir(parents=True)
        write_json(folder / "field.json", record)
        write_json(folder / "status.json", {"status": status})
        write_json(folder / "field-report.json", {"season_start": record["season_start"]})
    assert client.post("/downloads/status", json=plan).json()["2024"]["needs_salinity"]

    calls = []
    release = Event()

    def collect(record, root, checkpoint, *, soil_fetch):
        year = record["season_start"][:4]
        calls.append(year)
        assert release.wait(3)
        folder = root / field_key(record)
        save_salinity(folder, record)
        write_json(folder / "status.json", {"status": "collected"})
        return {"status": "collected"}

    monkeypatch.setattr(downloads, "collect", collect)
    try:
        payload = {**plan, "name": "South field"}
        response = client.post("/downloads", json=payload)
        assert response.status_code == 200
        jobs = response.json()
        assert {year: job["state"] for year, job in jobs.items()} == {
            "2024": "collected",
            "2025": "running",
            "2026": "running",
        }
        assert client.post("/downloads", json=payload).json() == jobs
        assert client.post("/downloads/status", json=plan).json() == jobs
        legacy_folder = root / jobs["2024"]["field_id"]
        upgraded = json.loads((legacy_folder / "field-report.json").read_text())
        assert upgraded["salinity_gis"] == json.loads((legacy_folder / "salinity.json").read_text())
        wait_for(lambda: len(calls) == 2)
    finally:
        release.set()

    for year in ("2025", "2026"):
        key = jobs[year]["field_id"]
        wait_for(lambda key=key: downloads.state_for(root, key) == "collected")
    with downloads.GUARD:
        for job in jobs.values():
            downloads.JOBS.pop((root, job["field_id"]), None)
    completed = {
        year: {**job, "state": "collected"} for year, job in jobs.items()
    }
    assert client.post("/downloads/status", json=plan).json() == completed
    assert client.post("/downloads", json=payload).json() == completed
    assert sorted(calls) == ["2025", "2026"]
    key = jobs["2025"]["field_id"]
    assert client.post(f"/downloads/{key}/delete").json()["state"] == "deleted"
    completed["2025"]["state"] = "missing"
    assert client.post("/downloads/status", json=plan).json() == completed


def test_field_download_publishes_gis_salinity(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    monkeypatch.setattr(collection, "SOURCES", ())
    client = TestClient(app)
    plan = {
        "points": [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]],
        "season": "2024",
        "name": "Salinity field",
    }
    response = client.post("/downloads", json=plan)
    assert response.status_code == 200
    key = response.json()["field_id"]
    wait_for(lambda: downloads.state_for(root, key) == "collected")
    job = client.get("/downloads").json()[0]
    assert "salinity.json" in {entry["name"] for entry in job["files"]}
    salinity = client.get(f"/downloads/{key}/file", params={"name": "salinity.json"}).json()
    assert salinity["ece_ds_m"] > 0
    report = client.get(f"/downloads/{key}/file", params={"name": "field-report.json"}).json()
    assert report["salinity_gis"] == salinity

    def unexpected_summary(*args):
        raise AssertionError("Downloaded ECe should be loaded from the field cache.")

    monkeypatch.setattr(collection.salinity_gis, "summarize", unexpected_summary)
    assert client.get(f"/downloads/{key}/snapshot").json()["salinity_gis"] == salinity
    assert client.post("/field-export", json=plan | {"selected_crops": ["Onion"]}).json()["salinity_gis"] == salinity
    analysis = client.post("/suitability", json=plan | {"selected_crops": ["Onion"]}).json()
    assert analysis["salinity_gis"] == salinity


def test_partial_season_displays_archive_date_for_existing_download(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    monkeypatch.setattr("earthlab.collection.archive_through", lambda: date(2026, 12, 20))
    plan = {"points": [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]]}
    for year in ("2025", "2026"):
        record = record_for(CollectionInput(**plan, season=year))
        folder = root / field_key(record)
        folder.mkdir(parents=True)
        write_json(folder / "field.json", record)
        write_json(folder / "status.json", {"status": "partial"})

    client = TestClient(app)
    status = client.post("/downloads/status", json=plan).json()
    assert "archive_ready_on" not in status["2025"]
    assert status["2026"]["state"] == "partial"
    assert status["2026"]["archive_ready_on"] == "2027-10-05"
    listing = {item["field_id"]: item for item in client.get("/downloads").json()}
    assert listing[status["2026"]["field_id"]]["archive_ready_on"] == "2027-10-05"


def test_field_download_controls_cover_only_the_matching_boundary(tmp_path, monkeypatch):
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    points = [[60.8, 41.56], [60.803, 41.56], [60.803, 41.563]]
    keys = []
    for year, ring in (("2024", points), ("2025", points[::-1]), ("2026", [
        [60.9, 41.56], [60.903, 41.56], [60.903, 41.563],
    ])):
        record = record_for(CollectionInput(points=ring, season=year))
        key = field_key(record)
        keys.append(key)
        folder = root / key
        folder.mkdir(parents=True)
        write_json(folder / "field.json", record)
        write_json(folder / "download.json", {"name": "Same name"})

    client = TestClient(app)
    items = {item["field_id"]: item for item in client.get("/downloads").json()}
    group = items[keys[0]]["field_group"]
    assert items[keys[1]]["field_group"] == group
    assert items[keys[2]]["field_group"] != group
    base = f"/downloads/field/{group}"
    try:
        downloads.JOBS.update({(root, key): downloads.Job() for key in keys[:2]})
        assert client.post(f"{base}/pause").json()["states"] == dict.fromkeys(keys[:2], "pausing")
        assert client.post(f"{base}/resume").json()["states"] == dict.fromkeys(keys[:2], "running")
    finally:
        for key in keys[:2]:
            downloads.JOBS.pop((root, key), None)
    assert client.post(f"{base}/delete").json()["states"] == dict.fromkeys(keys[:2], "deleted")
    assert [item["field_id"] for item in client.get("/downloads").json()] == keys[2:]


def test_multi_season_soil_batch_and_legacy_upgrade(tmp_path, monkeypatch):
    from urllib.parse import parse_qs, urlsplit

    from earthlab.prototype import PROJECT

    snapshot = PROJECT / "research/urgench/snapshot"
    monkeypatch.setattr("earthlab.prototype.PROJECT", tmp_path)
    root = tmp_path / "fields"
    monkeypatch.setenv("EARTHLAB_FIELD_CACHE", str(root))
    monkeypatch.setattr(collection, "SOURCES", ("soil",))
    calls = []

    def download(url):
        layer = parse_qs(urlsplit(url).query)["COVERAGEID"][0]
        calls.append(layer)
        prop, suffix = layer.split("_", 1)
        if prop in collection.TOPSOIL_LAYERS:
            layer = "soc_" + suffix
        return (snapshot / (layer + ".tif")).read_bytes()

    monkeypatch.setattr(collection, "download", download)
    client = TestClient(app)
    plan = {"points": [[60.498, 41.56], [60.502, 41.56], [60.502, 41.562]], "name": "Batch"}
    jobs = client.post("/downloads", json=plan).json()
    for job in jobs.values():
        wait_for(lambda job=job: downloads.state_for(root, job["field_id"]) == "collected")
    assert len(set(calls)) == len(calls) == 35

    folder = root / jobs["2024"]["field_id"]
    prices = folder / "crop-prices.json"
    prices.write_text('[{"archived": true}]')
    soil = json.loads((folder / "soil.json").read_text())
    soil["layers"] = [layer for layer in soil["layers"] if layer["property"] in collection.LAYERS]
    write_json(folder / "soil.json", soil)
    manifest_path = folder / "soil-inputs/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    for name in collection.OPTIONAL_FILES:
        (manifest_path.parent / name).unlink()
        del manifest["urls"][name], manifest["sha256"][name]
    write_json(manifest_path, manifest)
    assert client.post("/downloads/status", json=plan).json()["2024"]["needs_soil"]
    calls.clear()
    response = client.post("/downloads", json=plan).json()["2024"]
    wait_for(lambda: downloads.state_for(root, response["field_id"]) == "collected")
    assert {layer + ".tif" for layer in calls} == collection.OPTIONAL_FILES
    assert len(calls) == 15
    assert "needs_soil" not in client.post("/downloads/status", json=plan).json()["2024"]
    assert json.loads(prices.read_text()) == [{"archived": True}]
    assert len(json.loads((folder / "field-report.json").read_text())["soil"]["layers"]) == 35
