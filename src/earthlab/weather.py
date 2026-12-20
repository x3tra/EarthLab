"""Reproduce seasonal metrics from daily Open-Meteo archive responses offline."""

import hashlib
import json
from datetime import date
from math import fsum, isfinite

TEMPERATURE = "temperature_2m_mean_era5_land"
RAIN = "precipitation_sum_era5"
UNITS = {TEMPERATURE: "°C", RAIN: "mm"}


def summarize_weather(raw, start: date, end: date):
    """Require full local-day coverage independently for each seasonal metric."""
    if end < start or raw["timezone"] != "Asia/Tashkent":
        raise ValueError("Expected an ordered season in Asia/Tashkent.")
    daily = raw["daily"]
    dates = daily["time"]
    expected = (end - start).days + 1
    if not dates or dates != sorted(set(dates)):
        raise ValueError("Weather dates must be unique and ordered.")
    for day in dates:
        if not start <= date.fromisoformat(day) <= end:
            raise ValueError("Weather date outside the selected season.")
    counts = {}
    totals = {}
    for key, unit in UNITS.items():
        if raw["daily_units"][key] != unit or len(daily[key]) != len(dates):
            raise ValueError(f"Unexpected units or day count for {key}.")
        values = [v for v in daily[key] if v is not None]
        if any(type(v) not in (int, float) or not isfinite(v) for v in values):
            raise ValueError(f"Invalid observation for {key}.")
        if key == RAIN and any(v < 0 for v in values):
            raise ValueError("Precipitation cannot be negative.")
        counts[key] = len(values)
        totals[key] = fsum(values) if len(values) == expected else None
    encoded = json.dumps(raw, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {
        "schema": "earthlab.weather.v1",
        "sources": {
            TEMPERATURE: {"dataset": "ERA5-Land", "grid_degrees": 0.1},
            RAIN: {"dataset": "ERA5", "grid_degrees": 0.25},
        },
        "data_sha256": hashlib.sha256(encoded.encode()).hexdigest(),
        "valid_days": counts,
        "complete": all(n == expected for n in counts.values()),
        "seasonal": {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "expected_days": expected,
            "first_returned_date": dates[0],
            "last_returned_date": dates[-1],
            "missing_days": {k: expected - n for k, n in counts.items()},
            "mean_temperature_c": totals[TEMPERATURE] / expected
            if totals[TEMPERATURE] is not None
            else None,
            "precipitation_mm": totals[RAIN],
            "method": "Mean of ERA5-Land daily mean 2 m temperatures and sum of ERA5 daily precipitation over complete local days.",
            "spatial_scope": "Regional grid estimates at a point. Within-field weather variation is unresolved.",
        },
    }
