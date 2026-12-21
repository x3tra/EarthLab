"""Read regional classes and compute quality-screened vegetation indices."""

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import rasterio

GAEZ = Path(__file__).resolve().parents[2] / "data/gaez"
MODIS = "https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset"

INDEX_NAMES = ("NDVI", "EVI", "NDMI")


def savi(nir, red):
    """Soil-adjusted vegetation index with soil adjustment L = 0.5."""
    value = 1.5 * (nir - red) / (nir + red + 0.5)
    return np.where(np.abs(value) <= 1, value, np.nan)


def indices(bands, valid):
    n, r, b, s = (bands[key] for key in ("nir", "red", "blue", "swir16"))
    result = {}
    for name, numerator, denominator in (
        ("ndvi", n - r, n + r),
        ("evi", 2.5 * (n - r), n + 6 * r - 7.5 * b + 1),
        ("ndmi", n - s, n + s),
    ):
        pixels = np.full(n.shape, np.nan, dtype="float32")
        np.divide(
            numerator,
            denominator,
            out=pixels,
            where=valid & (np.abs(denominator) > 1e-6),
        )
        pixels[(pixels < -1) | (pixels > 1)] = np.nan
        result[name] = pixels
    return result


def regional_classes(point):
    index = json.loads((GAEZ / "index.json").read_text())
    values = {}
    for crop, layer in index["layers"].items():
        path = GAEZ / layer["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != layer["sha256"]:
            raise ValueError("GAEZ window checksum mismatch.")
        with rasterio.open(path) as ds:
            raw = next(ds.sample([(point.x, point.y)], masked=True))[0]
            code = None if getattr(raw, "mask", False) else int(raw)
        values[crop] = {
            "source": layer["download_url"],
            "source_sha256": layer["source_sha256"],
            "crop": layer["crop"],
            "raw_class_code": code,
        }
    return {
        "product": "GAEZ v4",
        "scenario": index["scenario"],
        "grid_arc_minutes": 5,
        "point_lon_lat": [point.x, point.y],
        "layers": values,
    }


def vegetation(point, start, end, download):
    today = date.today()
    dates = []
    for year in range(start.year, end.year + 1):
        day = date(year, 1, 1)
        while day.year == year and day <= end:
            if day >= start:
                dates.append(day)
            day += timedelta(days=16)
    past = [day for day in dates if day <= today]
    rows = {}
    sources = []
    for offset in range(0, len(past), 9):
        batch = past[offset : offset + 9]
        url = (
            MODIS
            + "?"
            + urlencode(
                {
                    "longitude": round(point.x, 5),
                    "latitude": round(point.y, 5),
                    "startDate": batch[0].strftime("A%Y%j"),
                    "endDate": batch[-1].strftime("A%Y%j"),
                    "kmAboveBelow": 0,
                    "kmLeftRight": 0,
                }
            )
        )
        payload = download(url)
        data = json.loads(payload)
        if data["nrows"] != 1 or data["ncols"] != 1:
            raise ValueError("Expected one MODIS pixel")
        sources.append({"url": url, "sha256": hashlib.sha256(payload).hexdigest()})
        for item in data["subset"]:
            band = item["band"].removeprefix("250m_16_days_")
            day = item["calendar_date"]
            if (
                band in {"NDVI", "EVI", "pixel_reliability"}
                and date.fromisoformat(day) in batch
            ):
                rows.setdefault(day, {})[band] = item["data"][0]
    observations = []
    for day, bands in sorted(rows.items()):
        obs = {"date": day, "raw": bands}
        for band in ("NDVI", "EVI"):
            raw = bands.get(band)
            obs[band.lower()] = (
                round(raw * 0.0001, 4)
                if bands.get("pixel_reliability") == 0
                and isinstance(raw, int)
                and -2000 <= raw <= 10000
                else None
            )
        observations.append(obs)
    complete = all(
        {"NDVI", "EVI", "pixel_reliability"} <= rows.get(day.isoformat(), {}).keys()
        for day in dates
    )
    return {
        "product": "MOD13Q1",
        "nominal_grid_m": 250,
        "point_lon_lat": [point.x, point.y],
        "expected_composites": len(dates),
        "complete": complete,
        "sources": sources,
        "observations": observations,
    }
