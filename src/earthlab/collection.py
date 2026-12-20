"""Collect M3 soil and weather inputs on the server and publish complete source files atomically."""

import fcntl
import hashlib
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from threading import Lock
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import requests
from shapely.geometry import shape

from earthlab.soil import DEPTHS, LAYERS, soil_summary
from earthlab.weather import summarize_weather

LOCKS = [Lock() for _ in range(32)]
WEATHER = "https://archive-api.open-meteo.com/v1/archive"
SOIL = "https://maps.isric.org/mapserv"


def write_json(path, value):
    with NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
        json.dump(value, tmp, allow_nan=False)
    os.replace(tmp.name, path)


def download(url):
    response = requests.get(url, timeout=(5, 30))
    response.raise_for_status()
    return response.content


def acquire_soil(field, folder):
    target = folder / "soil-inputs"
    if target.exists():
        return soil_summary(field, target)
    west, south, east, north = field.bounds
    if (east - west) * (north - south) > 1:
        raise ValueError("Field extent exceeds the supported soil request size.")
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        manifest = {"urls": {}, "sha256": {}}
        for prop in LAYERS:
            for depth in DEPTHS:
                layer = f"{prop}_{depth}cm_mean"
                name = layer + ".tif"
                crs = "http://www.opengis.net/def/crs/EPSG/0/4326"
                # Include one neighbouring cell on each side, even for small fields.
                query = urlencode(
                    {
                        "map": f"/map/{prop}.map",
                        "SERVICE": "WCS",
                        "VERSION": "2.0.1",
                        "REQUEST": "GetCoverage",
                        "COVERAGEID": layer,
                        "FORMAT": "image/tiff",
                        "SUBSETTINGCRS": crs,
                        "OUTPUTCRS": crs,
                        "SUBSET": [
                            f"Long({west - 0.004:.6f},{east + 0.004:.6f})",
                            f"Lat({south - 0.004:.6f},{north + 0.004:.6f})",
                        ],
                    },
                    doseq=True,
                )
                url = f"{SOIL}?{query}"
                data = download(url)
                (stage / name).write_bytes(data)
                manifest["urls"][name] = url
                manifest["sha256"][name] = hashlib.sha256(data).hexdigest()
        write_json(stage / "manifest.json", manifest)
        result = soil_summary(field, stage)
        stage.rename(target)
        return result


def acquire_weather(field, start, end):
    point = field.representative_point()
    until = min(end, datetime.now(ZoneInfo("Asia/Tashkent")).date() - timedelta(days=5))
    if until < start:
        raise ValueError("Archived weather is unavailable for this season yet.")
    url = (
        WEATHER
        + "?"
        + urlencode(
            {
                "longitude": round(point.x, 5),
                "latitude": round(point.y, 5),
                "start_date": start,
                "end_date": until,
                "daily": "temperature_2m_min,temperature_2m_mean,temperature_2m_max,precipitation_sum",
                "models": "era5_land,era5",
                "timezone": "Asia/Tashkent",
                "elevation": "nan",
            }
        )
    )
    data = download(url)
    raw = json.loads(data)
    summary = summarize_weather(raw, start, end)
    if date.fromisoformat(raw["daily"]["time"][-1]) > until:
        raise ValueError("Weather data exceeds the archive request.")
    return {"url": url, "data": raw, **summary}


def weather_for_season(field, path, record):
    start = date.fromisoformat(record["season_start"])
    end = date.fromisoformat(record["season_end"])
    if path.exists():
        try:
            cached = json.loads(path.read_text())
            summary = summarize_weather(cached["data"], start, end)
            digest = summary["data_sha256"]
            if cached.get("data_sha256", digest) != digest:
                raise ValueError("Cached weather checksum mismatch.")
        except KeyError, ValueError, TypeError:
            # Retain the rejected input for diagnosis without exposing it as valid.
            rejected = hashlib.sha256(path.read_bytes()).hexdigest()
            path.rename(path.with_name(f"weather-rejected-{rejected}.json"))
        else:
            cached.update(summary)
            if summary["complete"]:
                return cached
            history = path.parent / "weather-history"
            if history.is_symlink():
                raise ValueError("Weather history must stay in the field cache.")
            history.mkdir(exist_ok=True)
            if not (history / f"{digest}.json").exists():
                write_json(history / f"{digest}.json", cached)
            write_json(path, cached)
    return acquire_weather(field, start, end)


def field_key(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def collect(record, root):
    key = field_key(record)
    folder = root / key
    if folder.is_symlink() or (folder / ".lock").is_symlink():
        raise ValueError("Field storage must stay within the configured cache.")
    folder.mkdir(parents=True, exist_ok=True)
    field = shape(record["boundary"])
    with LOCKS[int(key[:2], 16) % len(LOCKS)], (folder / ".lock").open("a") as lockfile:
        fcntl.flock(lockfile, fcntl.LOCK_EX)
        write_json(folder / "field.json", record)
        errors = {}
        for source in ("soil", "weather"):
            path = folder / f"{source}.json"
            if source == "soil" and path.exists():
                continue
            try:
                if source == "soil":
                    result = acquire_soil(field, folder)
                else:
                    result = weather_for_season(field, path, record)
                write_json(path, result)
                if source == "weather" and not result["complete"]:
                    errors[source] = "Seasonal weather coverage is incomplete."
            except (
                requests.RequestException,
                OSError,
                ValueError,
                KeyError,
                IndexError,
                TypeError,
            ) as exc:
                errors[source] = f"{source.title()} unavailable: {type(exc).__name__}."
        soil_path = folder / "soil.json"
        if soil_path.exists():
            layers = json.loads(soil_path.read_text())["layers"]
            if any(layer["valid_field_fraction"] < 0.999999 for layer in layers):
                errors["soil"] = "Some soil layers have incomplete field coverage."
        status = {
            "field_id": key,
            "status": "partial" if errors else "collected",
            "issues": errors,
        }
        # Publish one portable review file after both acquisitions have finished.
        report = {**record, "schema": "earthlab.field-report.v1", "collection": status}
        for source in ("soil", "weather"):
            path = folder / f"{source}.json"
            report[source] = json.loads(path.read_text()) if path.exists() else None
        write_json(folder / "field-report.json", report)
        write_json(folder / "status.json", status)
        return status
