"""Manage local background collections with cooperative pause and deletion.

Run one server process. A pause takes effect between network requests; an
in-flight request finishes first. Completed source files survive server restarts.
"""

import json
import logging
import re
import shutil
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from threading import Condition, Thread

from shapely.geometry import mapping, shape

from earthlab.collection import (
    archive_ready_on,
    collect,
    field_key,
    field_lock,
    needs_soil_update,
    save_salinity,
    write_json,
)
from earthlab.prices import (
    PRICE_SNAPSHOT,
    REFERENCE_TABLE,
    price_rows,
    reference_economics,
)
from earthlab.salinity_gis import FILENAME as SALINITY_FILE


class Cancelled(Exception):
    """Stop collection without publishing a completed report."""


@dataclass
class Job:
    state: str = "running"
    condition: Condition = field(default_factory=Condition)

    def checkpoint(self):
        with self.condition:
            if self.state == "pausing":
                self.state = "paused"
            while self.state == "paused":
                self.condition.wait()
            if self.state == "deleting":
                raise Cancelled


JOBS = {}


def folder_for(root, key):
    if not re.fullmatch(r"[0-9a-f]{64}", key):
        raise ValueError("Invalid download ID.")
    folder = root / key
    if folder.is_symlink():
        raise ValueError("Linked download folders are not supported.")
    return folder


def cached_status(folder):
    path = folder / "status.json"
    return json.loads(path.read_text()) if path.is_file() else {}


def state_for(root, key):
    with GUARD:
        folder = folder_for(root, key)
        if not (folder / "field.json").is_file():
            return "missing"
        job = JOBS.get((root, key))
        return job.state if job else cached_status(folder).get("status", "interrupted")


def archive_info(record, state):
    if state == "partial" and record.get("season_end"):
        ready_on = archive_ready_on(date.fromisoformat(record["season_end"]))
        if ready_on:
            return {"archive_ready_on": ready_on}
    return {}


def start(root, key, record, name=None, *, soil_fetch=None):
    folder = folder_for(root, key)
    # API calls serialize creation through this shared condition.
    with GUARD:
        if name is not None:
            folder.mkdir(parents=True, exist_ok=True)
            metadata_path = folder / "download.json"
            metadata = (
                json.loads(metadata_path.read_text())
                if metadata_path.exists()
                else {"created_at": datetime.now(UTC).isoformat()}
            )
            metadata["name"] = name
            write_json(metadata_path, metadata)
        previous = JOBS.get((root, key))
        if previous and previous.state in {"running", "pausing", "paused", "deleting"}:
            return previous
        if state_for(root, key) == "collected" and not needs_soil_update(folder):
            if not (folder / SALINITY_FILE).is_file():
                with field_lock(folder, key):
                    save_salinity(folder, record)
            return previous or Job(state="collected")
        job = Job()
        JOBS[root, key] = job
        folder.mkdir(parents=True, exist_ok=True)
        write_json(folder / "field.json", record)

        def run():
            try:
                job.checkpoint()
                # A soil refresh or retry must not replace dated price snapshots.
                if not (folder / PRICE_SNAPSHOT).exists():
                    write_json(folder / PRICE_SNAPSHOT, price_rows())
                if not (folder / REFERENCE_TABLE.name).exists():
                    write_json(folder / REFERENCE_TABLE.name, reference_economics())
                result = collect(record, root, checkpoint=job.checkpoint, soil_fetch=soil_fetch)
                with job.condition:
                    job.checkpoint()
                    job.state = result["status"]
            except Cancelled:
                pass
            except Exception:
                logging.getLogger(__name__).exception("Background collection failed")
                with job.condition:
                    if job.state != "deleting":
                        job.state = "failed"
            finally:
                with GUARD, job.condition:
                    if job.state == "deleting":
                        shutil.rmtree(folder, ignore_errors=True)
                        job.state = "deleted"

        Thread(target=run, daemon=True).start()
        return job


GUARD = Condition()


def control(root, key, action):
    folder = folder_for(root, key)
    with GUARD:
        job = JOBS.get((root, key))
        if not folder.exists():
            raise FileNotFoundError
        if action == "resume" and (
            not job or job.state in {"failed", "partial", "collected"}
        ):
            return start(
                root, key, json.loads((folder / "field.json").read_text())
            ).state
        if job:
            with job.condition:
                if job.state == "deleting" or (job.state == "paused" and action == "pause"):
                    return job.state
                if job.state in {"running", "pausing", "paused"}:
                    job.state = {
                        "pause": "pausing",
                        "resume": "running",
                        "delete": "deleting",
                    }[action]
                    job.condition.notify_all()
                    return job.state
        if action == "delete":
            shutil.rmtree(folder)
            if job:
                job.state = "deleted"
            return "deleted"
        return job.state if job else "interrupted"


def listing(root):
    with GUARD:
        return _listing(root)


def field_group(record, fallback):
    boundary = record.get("boundary")
    return field_key(mapping(shape(boundary).normalize())) if boundary else fallback


def control_field(root, group, action):
    with GUARD:
        members = []
        for folder in root.iterdir() if root.is_dir() else ():
            if not re.fullmatch(r"[0-9a-f]{64}", folder.name) or folder.is_symlink():
                continue
            path = folder / "field.json"
            if path.is_file() and field_group(json.loads(path.read_text()), folder.name) == group:
                members.append(folder.name)
        if not members:
            raise FileNotFoundError
        eligible = {
            "pause": {"running"},
            "resume": {"pausing", "paused", "partial", "failed", "interrupted"},
            "delete": None,
        }[action]
        return {
            key: control(root, key, action)
            for key in members
            if eligible is None or state_for(root, key) in eligible
        }


def _listing(root):
    result = []
    for folder in sorted(root.glob("*")):
        if folder.is_symlink() or not re.fullmatch(r"[0-9a-f]{64}", folder.name):
            continue
        record_path = folder / "field.json"
        if not record_path.is_file():
            continue
        job = JOBS.get((root, folder.name))
        status = cached_status(folder)
        record = json.loads(record_path.read_text())
        metadata = folder / "download.json"
        metadata_value = json.loads(metadata.read_text()) if metadata.exists() else {}
        name = metadata_value.get("name")
        created_at = metadata_value.get("created_at")
        if not created_at:
            created_at = datetime.fromtimestamp(
                folder.stat().st_mtime, UTC
            ).isoformat()
        files = [
            {"name": str(p.relative_to(folder)), "bytes": p.stat().st_size}
            for p in sorted(folder.rglob("*"))
            if p.is_file()
            and not p.is_symlink()
            and not any(
                part.startswith((".", "tmp")) for part in p.relative_to(folder).parts
            )
        ]
        state = job.state if job else status.get("status", "interrupted")
        result.append(
            {
                "field_id": folder.name,
                "field_group": field_group(record, folder.name),
                "name": name or f"Unnamed field · {folder.name[:8]}",
                "created_at": created_at,
                "state": state,
                **archive_info(record, state),
                "season": record["season_start"],
                "files": files,
                "issues": status.get("issues", {}),
            }
        )
    return result
