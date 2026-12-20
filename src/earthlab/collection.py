"""Collect M3 soil and weather inputs on the server and publish complete source files atomically."""

import fcntl
import hashlib
import json
import os
from datetime import date, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from threading import Lock
from urllib.parse import urlencode

import rasterio
import requests
from shapely.geometry import box, shape

from earthlab.soil import DEPTHS, LAYERS, soil_summary

LOCKS = [Lock() for _ in range(32)]
WEATHER = "https://archive-api.open-meteo.com/v1/archive"
SOIL = "https://maps.isric.org/mapserv"
SERIES = ("temperature_2m_mean_era5_land", "precipitation_sum_era5")


def write_json(path, value):
    with NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
        json.dump(value, tmp, allow_nan=False)
    os.replace(tmp.name, path)


def download(url):
    response = requests.get(url, timeout=(5, 30))
    response.raise_for_status()
    return response.content


def acquire_soil(field, pilot, folder):
    reference = pilot / "phh2o_0-5cm_mean.tif"
    with rasterio.open(reference) as raster:
        local = box(*raster.bounds).covers(field)
    if local:
        return soil_summary(field, pilot)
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


def acquire_weather(field, pilot, start, end):
    point = field.representative_point()
    until = min(end, date.today() - timedelta(days=5))
    if until < start:
        raise ValueError("Archived weather is unavailable for this season yet.")
    # Reuse the documented nearby pilot query only for fields in its immediate vicinity.
    local = (
        box(60.49, 41.55, 60.52, 41.58).covers(field)
        and start == date(2024, 10, 1)
        and until == date(2025, 6, 30)
    )
    if local:
        manifest = json.loads((pilot / "manifest.json").read_text())
        data = (pilot / "weather.json").read_bytes()
        if hashlib.sha256(data).hexdigest() != manifest["sha256"]["weather.json"]:
            raise ValueError("Pilot weather checksum mismatch.")
        url = manifest["urls"]["weather.json"]
    else:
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
    daily = raw["daily"]
    dates = [
        (start + timedelta(days=i)).isoformat() for i in range((until - start).days + 1)
    ]
    if daily["time"] != dates or any(len(daily[k]) != len(dates) for k in SERIES):
        raise ValueError("Weather provider returned an unexpected date range.")
    counts = {k: sum(v is not None for v in daily[k]) for k in SERIES}
    return {
        "url": url,
        "data": raw,
        "valid_days": counts,
        "complete": until == end and all(n == len(dates) for n in counts.values()),
    }


def collect(record, pilot, root):
    key = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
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
            if path.exists() and (
                source == "soil" or json.loads(path.read_text())["complete"]
            ):
                continue
            try:
                if source == "soil":
                    result = acquire_soil(field, pilot, folder)
                else:
                    result = acquire_weather(
                        field,
                        pilot,
                        date.fromisoformat(record["season_start"]),
                        date.fromisoformat(record["season_end"]),
                    )
                write_json(path, result)
                if source == "weather" and not result["complete"]:
                    errors[source] = "Seasonal weather coverage is incomplete."
            except (requests.RequestException, OSError, ValueError, KeyError) as exc:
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
        write_json(folder / "status.json", status)
        return status
