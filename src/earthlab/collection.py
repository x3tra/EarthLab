"""Collect M3 soil and weather inputs on the server and publish complete source files atomically."""

import fcntl
import hashlib
import json
import os
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from threading import Lock, local
from time import sleep
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import rasterio
import requests
from shapely.geometry import shape

from earthlab import gaez_soils, salinity_gis, sentinel
from earthlab.indicators import regional_classes, vegetation
from earthlab.soil import (
    DEPTHS,
    LAYERS,
    OPTIONAL_FILES,
    TOPSOIL_DEPTHS,
    TOPSOIL_LAYERS,
    soil_summary,
)
from earthlab.weather import summarize_weather

LOCKS = [Lock() for _ in range(32)]
CONTEXT = local()


def checkpoint():
    getattr(CONTEXT, "checkpoint", lambda: None)()


WEATHER = "https://archive-api.open-meteo.com/v1/archive"
SOIL = "https://maps.isric.org/mapserv"
ARCHIVE_DELAY = timedelta(days=5)
RETRY_DELAYS = (1, 2)
RETRY_STATUSES = {500, 502, 503, 504}


def archive_through():
    """Return the last day the collector requests from the weather archive."""
    return datetime.now(ZoneInfo("Asia/Tashkent")).date() - ARCHIVE_DELAY


def archive_ready_on(end):
    """Give the earliest full-season weather request date while it is pending."""
    return (end + ARCHIVE_DELAY).isoformat() if end > archive_through() else None


def write_json(path, value):
    with NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
        json.dump(value, tmp, allow_nan=False)
    os.replace(tmp.name, path)


def download(url, *, read_timeout=30):
    for delay in (*RETRY_DELAYS, None):
        checkpoint()
        try:
            response = requests.get(url, timeout=(5, read_timeout))
            response.raise_for_status()
            return response.content
        except requests.HTTPError as exc:
            if (
                delay is None
                or exc.response is None
                or exc.response.status_code not in RETRY_STATUSES
            ):
                raise
        except (requests.Timeout, requests.ConnectionError):
            if delay is None:
                raise
        checkpoint()
        sleep(delay)


def needs_soil_update(folder):
    """Offer missing topsoil downloads for existing raster-backed fields."""
    path = folder / "soil.json"
    if not path.is_file() or not (folder / "soil-inputs/manifest.json").is_file():
        return False
    layers = json.loads(path.read_text()).get("layers", [])
    return bool(OPTIONAL_FILES.difference(layer.get("file") for layer in layers))


def soil_url(bounds, prop, depth):
    west, south, east, north = bounds
    crs = "http://www.opengis.net/def/crs/EPSG/0/4326"
    query = urlencode(
        {
            "map": f"/map/{prop}.map",
            "SERVICE": "WCS",
            "VERSION": "2.0.1",
            "REQUEST": "GetCoverage",
            "COVERAGEID": f"{prop}_{depth}cm_mean",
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
    return f"{SOIL}?{query}"


def soil_batch():
    """Share identical WCS requests only within one multi-season download."""
    cache = {}
    guard = Lock()

    def fetch(url):
        checkpoint()
        with guard:
            if url not in cache:
                cache[url] = download(url)
            return cache[url]

    return fetch


def acquire_soil(field, folder, fetch=None):
    """Keep accepted files on retry. Publish new layers only after validation."""
    fetch = fetch or download
    target = folder / "soil-inputs"
    if target.is_symlink():
        raise ValueError("Linked soil directories are not supported.")
    west, south, east, north = field.bounds
    if (east - west) * (north - south) > 1:
        raise ValueError("Field extent exceeds the supported soil request size.")
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        manifest = {"urls": {}, "sha256": {}}
        if target.exists():
            manifest = json.loads((target / "manifest.json").read_text())
        added = []
        grid = None
        for prop in (*LAYERS, *TOPSOIL_LAYERS):
            optional = prop in TOPSOIL_LAYERS
            for depth in TOPSOIL_DEPTHS if optional else DEPTHS:
                name = f"{prop}_{depth}cm_mean.tif"
                path = stage / name
                if name in manifest["sha256"]:
                    if (target / name).is_symlink():
                        raise ValueError("Linked soil files are not supported.")
                    os.link(target / name, path)
                    if grid is None:
                        with rasterio.open(path) as src:
                            grid = (src.shape, src.transform, src.crs)
                    continue
                url = soil_url(field.bounds, prop, depth)
                try:
                    data = fetch(url)
                    # WCS can return an XML exception with HTTP 200.
                    with rasterio.io.MemoryFile(data) as mem, mem.open() as src:
                        signature = (src.shape, src.transform, src.crs)
                        if (src.driver != "GTiff" or src.count != 1
                                or (grid is not None and signature != grid)):
                            raise ValueError("Unexpected SoilGrids raster.")
                        src.read(1)
                        grid = signature
                except (requests.RequestException, rasterio.errors.RasterioError, OSError, ValueError):
                    if not optional:
                        raise
                    continue
                path.write_bytes(data)
                added.append(name)
                manifest["urls"][name] = url
                manifest["sha256"][name] = hashlib.sha256(data).hexdigest()
        write_json(stage / "manifest.json", manifest)
        result = soil_summary(field, stage)
        if target.exists():
            for name in added:
                os.replace(stage / name, target / name)
            os.replace(stage / "manifest.json", target / "manifest.json")
        else:
            stage.rename(target)
        return result


def acquire_weather(field, start, end):
    point = field.representative_point()
    until = min(end, archive_through())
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


SURFACE_UNITS = {
    "soil_moisture_0_to_7cm_mean_era5_land": "m³/m³",
    "soil_moisture_7_to_28cm_mean_era5_land": "m³/m³",
    "shortwave_radiation_sum_era5": "MJ/m²",
}
SOURCES = ("soil", "weather", "gaez", "vegetation", "surface", "sentinel2")


def acquire_surface(field, start, end):
    """Fetch modelled moisture and radiation for the representative point."""
    point = field.representative_point()
    until = min(end, archive_through())
    if until < start:
        raise ValueError("Season has no archived days.")
    url = (
        WEATHER
        + "?"
        + urlencode(
            {
                "longitude": round(point.x, 5),
                "latitude": round(point.y, 5),
                "start_date": start,
                "end_date": until,
                "timezone": "Asia/Tashkent",
                "daily": "soil_moisture_0_to_7cm_mean,soil_moisture_7_to_28cm_mean,shortwave_radiation_sum",
                "models": "era5_land,era5",
            }
        )
    )
    raw = json.loads(download(url))
    days = raw["daily"]["time"]
    if raw["timezone"] != "Asia/Tashkent" or days != [
        (start + timedelta(days=i)).isoformat() for i in range((until - start).days + 1)
    ]:
        raise ValueError("Unexpected surface archive dates.")
    series = {}
    counts = {}
    for key, unit in SURFACE_UNITS.items():
        values = raw["daily"][key]
        if raw["daily_units"][key] != unit or len(values) != len(days):
            raise ValueError("Unexpected surface units or coverage.")
        present = [v for v in values if v is not None]
        if any(
            type(v) not in (int, float) or not isfinite(v) or v < 0 for v in present
        ):
            raise ValueError("Invalid surface observation.")
        series[key] = values
        counts[key] = len(present)
    return {
        "url": url,
        "latitude": raw["latitude"],
        "longitude": raw["longitude"],
        "elevation_m": raw.get("elevation"),
        "daily_units": SURFACE_UNITS,
        "daily": {"time": days, **series},
        "valid_days": counts,
        "complete": until == end and all(n == len(days) for n in counts.values()),
    }


def acquire_scenes(folder, boundary, start, end):
    """Cache monthly field scenes independently so gaps can be retried."""
    month = start.replace(day=1)
    missing = []
    today = datetime.now(ZoneInfo("Asia/Tashkent")).date()
    while month <= min(end, today):
        checkpoint()
        label = month.strftime("%Y-%m")
        try:
            available = sentinel.acquire(folder, boundary, label)
        except requests.RequestException, OSError, ValueError, KeyError:
            available = False
        if not available:
            missing.append(label)
        month = (month + timedelta(days=32)).replace(day=1)
    return {
        "missing_months": missing,
        "complete": end <= today and not missing,
        "observations": sentinel.cached_observations(folder),
    }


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


def collect(record, root, checkpoint=lambda: None, *, soil_fetch=None):
    CONTEXT.checkpoint = checkpoint
    try:
        return _collect(record, root, checkpoint, soil_fetch)
    finally:
        del CONTEXT.checkpoint


@contextmanager
def field_lock(folder, key):
    if folder.is_symlink() or (folder / ".lock").is_symlink():
        raise ValueError("Field storage must stay within the configured cache.")
    folder.mkdir(parents=True, exist_ok=True)
    with LOCKS[int(key[:2], 16) % len(LOCKS)], (folder / ".lock").open("a") as lockfile:
        fcntl.flock(lockfile, fcntl.LOCK_EX)
        yield


def save_salinity(folder, record):
    """Capture the GIS value once under the field lock and update any older report."""
    path = folder / salinity_gis.FILENAME
    if path.is_file():
        return json.loads(path.read_text())
    result = salinity_gis.summarize(record["boundary"], salinity_gis.RASTER)
    report_path = folder / "field-report.json"
    if report_path.is_file():
        report = json.loads(report_path.read_text())
        report["salinity_gis"] = result
        write_json(report_path, report)
    write_json(path, result)
    return result


def _collect(record, root, checkpoint, soil_fetch):
    key = field_key(record)
    folder = root / key
    field = shape(record["boundary"])
    with field_lock(folder, key):
        write_json(folder / "field.json", record)
        checkpoint()
        salinity = save_salinity(folder, record)
        errors = {}
        start = date.fromisoformat(record["season_start"])
        end = date.fromisoformat(record["season_end"])
        for source in SOURCES:
            checkpoint()
            path = folder / f"{source}.json"
            if path.exists() and (source == "gaez" or (source == "soil" and not needs_soil_update(folder))):
                continue
            try:
                if source == "soil":
                    result = acquire_soil(field, folder, soil_fetch)
                    if result.get("missing_optional_files"):
                        errors["topsoil"] = "Some optional SoilGrids layers are unavailable. Retry to fill gaps."
                elif source == "gaez":
                    result = regional_classes(field.representative_point())
                elif source == "surface":
                    if path.exists() and json.loads(path.read_text()).get("complete"):
                        continue
                    result = acquire_surface(field, start, end)
                    if not result["complete"]:
                        errors[source] = (
                            "Seasonal moisture or radiation coverage is incomplete."
                        )
                elif source == "sentinel2":
                    if path.exists() and json.loads(path.read_text()).get("complete"):
                        continue
                    result = acquire_scenes(folder, record["boundary"], start, end)
                    if not result["complete"]:
                        errors[source] = (
                            "Some seasonal Sentinel-2 scenes are unavailable."
                        )
                elif source == "vegetation":
                    if path.exists() and json.loads(path.read_text()).get("complete"):
                        continue
                    result = vegetation(
                        field.representative_point(),
                        date.fromisoformat(record["season_start"]),
                        date.fromisoformat(record["season_end"]),
                        lambda url: download(url, read_timeout=90),
                    )
                    if not result["complete"]:
                        errors[source] = "The vegetation series has missing composites."
                else:
                    result = weather_for_season(field, path, record)
                write_json(path, result)
                if source == "weather" and not result["complete"]:
                    errors[source] = "Seasonal weather coverage is incomplete."
            except requests.HTTPError as exc:
                code = exc.response.status_code if exc.response is not None else "error"
                errors[source] = f"{source.title()} provider returned HTTP {code}."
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
            if any(layer["valid_field_fraction"] < 0.999999
                   for layer in layers if layer["property"] in LAYERS):
                errors["soil"] = "Some soil layers have incomplete field coverage."
        status = {
            "field_id": key,
            "status": "partial" if errors else "collected",
            "issues": errors,
        }
        sq_context = gaez_soils.summarize(record["boundary"])
        write_json(folder / "gaez-soil-qualities.json", sq_context)
        report = {
            **record, "schema": "earthlab.field-report.v1", "collection": status,
            "salinity_gis": salinity,
            "gaez_soil_qualities": sq_context,
        }
        for source in SOURCES:
            path = folder / f"{source}.json"
            report[source] = json.loads(path.read_text()) if path.exists() else None
        write_json(folder / "field-report.json", report)
        write_json(folder / "status.json", status)
        return status
