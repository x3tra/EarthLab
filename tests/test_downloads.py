"""Exercise pause/resume, deletion, restart recovery and safe file access."""

import json
from threading import Event
from time import monotonic, sleep

from fastapi.testclient import TestClient

from earthlab import downloads
from earthlab.collection import field_key, write_json
from earthlab.prototype import app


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

    def collect(record, root, checkpoint):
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

    def collect(record, root, checkpoint):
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
    from earthlab.prototype import CollectionInput, record_for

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
    assert all(not row["base_uzs_t"] for row in prices if row["crop"] == "chickpea")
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
