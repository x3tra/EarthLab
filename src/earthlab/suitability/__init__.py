"""Reproducible, species-level screening for the planner's October–June archive."""

import hashlib
import itertools
import json
from datetime import date, timedelta
from math import fsum, isfinite
from pathlib import Path
from statistics import fmean

from earthlab.soil import DEPTHS
from earthlab.suitability.scenario import scenario_adjustments
from earthlab.weather import RAIN, TEMPERATURE, summarize_weather

RULES = json.loads(
    (
        Path(__file__).resolve().parents[3] / "data/crop_catalog/screening.json"
    ).read_text()
)
ECO = "https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id="
WATER = "https://www.fao.org/4/s2022e/s2022e02.htm"


def gaps(rule):
    """Only reviewed scenarios supported by this season may be selected."""
    missing = []
    for key, name, size in [
        ("ph", "soil pH", 4),
        ("temp", "temperature", 4),
        ("days", "crop duration", 2),
        ("water", "seasonal water need", 2),
    ]:
        values = rule.get(key)
        if (
            not values
            or len(values) != size
            or not all(isinstance(x, (float, int)) and isfinite(x) for x in values)
            or not all(a < b for a, b in itertools.pairwise(values))
        ):
            missing.append(name)
    if not rule.get("id"):
        missing.append("FAO reference")
    cal = rule.get("calendar") or {}
    if not cal.get("url") or not cal.get("start") or not cal.get("duration"):
        missing.append("reviewed planting window within October–June")
    elif "crop duration" not in missing:
        try:
            start, end = window(2023, cal)
            if not (
                rule["days"][0] <= cal["duration"] <= rule["days"][1]
                and date(2023, 10, 1) <= start <= end <= date(2024, 6, 30)
            ):
                missing.append("compatible crop cycle")
        except ValueError, TypeError:
            missing.append("valid planting dates")
    return missing


def window(year, cal):
    month, day = map(int, cal["start"].split("-"))
    start = date(year + (month < 10), month, day)
    return start, start + timedelta(days=cal["duration"] - 1)


def fit(value, bounds):
    """Linear interpolation between the EcoCrop envelope and preferred interval."""
    a, b, c, d = bounds
    return max(0.0, min(1.0, (value - a) / (b - a), (d - value) / (d - c)))


def soil_profile(soil):
    profile = {}
    for layer in (soil or {}).get("layers", []):
        value = layer.get("mean")
        if (
            layer.get("property") == "phh2o"
            and layer.get("unit") == "pH in water"
            and layer.get("depth_cm") in DEPTHS
            and (layer.get("valid_field_fraction") or 0) >= 0.999999
            and isinstance(value, (int, float))
            and 0 <= value <= 14
        ):
            profile[layer["depth_cm"]] = value
    return profile


def weather_data(report, year):
    weather = report.get("weather") or {}
    try:
        raw = weather["data"]
        summary = summarize_weather(raw, date(year, 10, 1), date(year + 1, 6, 30))
        if weather.get("data_sha256", summary["data_sha256"]) != summary["data_sha256"]:
            return {}
        daily = raw["daily"]
        return {
            date.fromisoformat(day): (temp, rain)
            for day, temp, rain in zip(
                daily["time"], daily[TEMPERATURE], daily[RAIN], strict=True
            )
        }
    except (KeyError, ValueError, TypeError):
        return {}


def climate_factors(crop, year, weather, water, temperature_delta=0):
    """Compute shared historical temperature and water factors for a crop cycle."""
    rule = RULES[crop]
    cal = rule["calendar"]
    start, end = window(year, cal)
    days = [start + timedelta(days=i) for i in range(cal["duration"])]
    active = [day for day in days if day.month not in (12, 1, 2)]
    temps = [weather.get(day, (None, None))[0] for day in active]
    rain = [weather.get(day, (None, None))[1] for day in days]
    low, high = rule["water"]
    missing = []
    factors = {}
    temperature_fit_days = None
    if None not in temps:
        temps = [t + temperature_delta for t in temps]
        daily_fits = [fit(t, rule["temp"]) for t in temps]
        factors["Temperature"] = fmean(daily_fits)
        temperature_fit_days = sum(value > 0 for value in daily_fits)
    else:
        missing.append("Complete daily temperatures during the active window")
    precipitation = None if None in rain else fsum(rain)
    supply = None
    deficit = None
    if precipitation is None:
        missing.append("Daily precipitation over the crop cycle")
    else:
        supply = precipitation + (water or 0) / 10
        deficit = [round(max(0, need - supply), 1) for need in (low, high)]
        if water is not None:
            factors["Water"] = min(1, supply / low)
    return (
        factors,
        missing,
        {
            "start": start,
            "end": end,
            "active_days": len(active),
            "temperature_fit_days": temperature_fit_days,
            "gross_supply_mm": supply if water is not None else None,
            "mean_active_c": None if None in temps else round(fmean(temps), 2),
            "rain_mm": precipitation,
            "need_mm": rule["water"],
            "gap_mm": deficit,
        },
    )


def evaluate(crop, year, ph, weather, water, temperature_delta=0):
    rule = RULES[crop]
    cal = rule["calendar"]
    climate, missing, details = climate_factors(
        crop, year, weather, water, temperature_delta
    )
    factors = {}
    if len(ph) == len(DEPTHS):
        factors["Soil pH"] = min(fit(p, rule["ph"]) for p in ph.values())
    else:
        missing.insert(0, "Full SoilGrids pH coverage at all four depths")
    factors.update(climate)
    # Compare identical metrics across candidates. Unknown irrigation is a
    # shared scenario, with an explicit rain-only balance alongside the index.
    score = None if missing else round(100 * min(factors.values()), 1)
    limiting = (
        []
        if missing
        else [key for key, v in factors.items() if v == min(factors.values())]
    )
    # Use the factors before display rounding, including the water comparison.
    decision_gaps = list(missing)
    if water is None:
        decision_gaps.append("Seasonal irrigation in m³/ha (enter zero for rain only)")
    failed = [key for key in ("Soil pH", "Temperature") if factors.get(key) == 0]
    if water is not None and climate.get("Water", 1) < 1:
        failed.append("Water")
    if missing:
        classification, status = "insufficient_evidence", "Insufficient field data"
    elif failed:
        classification = "unsuitable"
        status = "Outside screening range" if min(factors.values()) == 0 else "Water shortfall"
    elif water is None:
        classification, status = "insufficient_evidence", "Conditional · irrigation unverified"
    else:
        classification, status = "suitable", "Conditional match"
    return {
        "crop": crop,
        "status": status,
        "classification": classification,
        "failed_checks": failed,
        "classification_gaps": decision_gaps,
        "ph_by_depth_cm": ph,
        "cycle_days": cal["duration"],
        "reference_cycle_days": rule["days"],
        "score": score,
        "limiting": limiting,
        "missing": missing,
        "factors": {k: round(v * 100, 1) for k, v in factors.items()},
        **details,
        "ph_range": rule["ph"],
        "temperature_range_c": rule["temp"],
        "sources": {
            "FAO EcoCrop": ECO + str(rule["id"]),
            "FAO Table 5": WATER,
            "Planting reference": cal["url"],
        },
    }


def satellite_guidance(report, start, end):
    """Compare dated observations within each sensor and assumed crop window."""
    series = []
    for key, source in (
        ("sentinel2", "Sentinel-2 field pixels"),
        ("vegetation", "MODIS 250 m point"),
    ):
        rows = (report.get(key) or {}).get("observations", [])
        for index in ("ndvi", "evi", "ndmi", "savi"):
            samples = []
            for row in rows:
                day = (row.get("date") or "")[:10]
                value = row.get("means", row).get(index)
                if (
                    start.isoformat() <= day <= end.isoformat()
                    and type(value) in (int, float)
                    and isfinite(value)
                ):
                    samples.append((day, value))
            if samples:
                samples.sort()
                day, latest = samples[-1]
                previous = samples[-2] if len(samples) > 1 else None
                series.append(
                    {
                        "source": source,
                        "index": index.upper(),
                        "date": day,
                        "value": round(latest, 3),
                        "count": len(samples),
                        "previous_date": previous[0] if previous else None,
                        "change": round(latest - previous[1], 3) if previous else None,
                    }
                )
    return series


def observation_advice(series):
    if not series:
        return [
            "Download a Sentinel-2 scene within this crop cycle to review vegetation conditions."
        ]
    advice = []
    for source in dict.fromkeys(item["source"] for item in series):
        readings = [item for item in series if item["source"] == source]
        falling = [
            item["index"]
            for item in readings
            if item["change"] is not None and item["change"] < 0
        ]
        greenness = [name for name in falling if name in ("NDVI", "EVI", "SAVI")]
        if greenness:
            advice.append(
                f"{source}: {', '.join(greenness)} decreased since the preceding valid observation for each index. Check growth stage and harvest dates for the crop actually present."
            )
        if "NDMI" in falling:
            advice.append(
                f"{source}: NDMI decreased. Compare these dates with crop stage and irrigation records before interpreting moisture conditions."
            )
    return advice or [
        "Compare the available observations with planting and harvest dates for the crop actually grown."
    ]


def analyze(report, crops, water=None, scenario=None):
    """Return a field-specific comparison without reading any sample inputs."""
    if water is not None and (
        type(water) not in (float, int) or not isfinite(water) or water < 0
    ):
        raise ValueError("Expected non-negative seasonal irrigation in m³/ha.")
    year = date.fromisoformat(report["season_start"]).year
    if (
        report["season_start"] != f"{year}-10-01"
        or report["season_end"] != f"{year + 1}-06-30"
    ):
        raise ValueError("Expected October through June.")
    if not crops or len(set(crops)) != len(crops):
        raise ValueError("Select distinct crops.")
    profile = soil_profile(report.get("soil"))
    weather = weather_data(report, year)
    if set(crops) - RULES.keys():
        raise ValueError("Select crops from the catalogue.")
    rows = []
    for name in crops:
        missing = gaps(RULES[name])
        if missing:
            rows.append(
                {
                    "crop": name,
                    "classification": "insufficient_evidence",
                    "status": "Insufficient crop references",
                    "score": None,
                    "missing": missing,
                    "classification_gaps": missing,
                    "limiting": [],
                    "failed_checks": [],
                    "factors": {},
                    "satellite": [],
                }
            )
            continue
        row = evaluate(name, year, profile, weather, water)
        rows.append(row)
        row["satellite"] = satellite_guidance(report, row["start"], row["end"])
        row["observation_advice"] = observation_advice(row["satellite"])
    rows.sort(key=lambda row: (row["score"] is None, -(row["score"] or 0), row["crop"]))
    comparison = {}
    if scenario is not None:
        adjustments = scenario_adjustments(scenario)
        recalculate_score = bool(adjustments.keys() & {"ph", "temperature", "irrigation"})
        adjusted_ph = profile
        adjusted_water = adjustments.get("irrigation", water)
        if "ph" in adjustments:
            adjusted_ph = {
                depth: max(0, min(14, ph + adjustments["ph"]))
                for depth, ph in profile.items()
            }
        changes = []
        for row in rows:
            simulated = {**row}
            if recalculate_score and "start" in row:
                simulated = evaluate(
                    row["crop"],
                    year,
                    adjusted_ph,
                    weather,
                    adjusted_water,
                    adjustments.get("temperature", 0),
                )
            simulated["satellite"] = [
                {
                    **reading,
                    "scenario_value": round(
                        max(
                            -1,
                            min(1, reading["value"] + adjustments[reading["index"]]),
                        ),
                        3,
                    ),
                }
                for reading in row["satellite"]
                if reading["index"] in adjustments
            ]
            before, after = row["score"], simulated["score"]
            changes.append(
                {
                    **simulated,
                    "score_delta": None
                    if before is None or after is None
                    else round(after - before, 1),
                }
            )
        comparison["scenario"] = {
            "input": scenario.model_dump(),
            "ph_by_depth_cm": adjusted_ph,
            "irrigation_m3_ha": adjusted_water,
            "crops": changes,
        }
    return {
        "schema": "earthlab.suitability.v1",
        "rules_sha256": hashlib.sha256(
            json.dumps(RULES, sort_keys=True).encode()
        ).hexdigest(),
        "boundary": report["boundary"],
        "weather_sha256": (report.get("weather") or {}).get("data_sha256")
        if weather
        else None,
        "soil_layers": [
            {
                key: layer.get(key)
                for key in ("depth_cm", "valid_field_fraction", "sha256", "url")
            }
            for layer in (report.get("soil") or {}).get("layers", [])
            if layer.get("property") == "phh2o"
        ],
        "season": report["season_start"],
        "area_ha": report["area_ha"],
        "ph_by_depth_cm": profile,
        "irrigation_m3_ha": water,
        "crops": rows,
        "basis": "Soil pH and temperature"
        + (
            " · irrigation unknown, rain-only gaps shown"
            if water is None
            else " and gross water supply"
        ),
        "classification_scope": "Historical species screen for the assumed sowing date and cycle. No locally validated hard exclusion is available. Confirm actual planting dates, root-zone salinity, field pH and usable water before a field recommendation.",
        "limitations": "Historical species screen only. SoilGrids estimates and regional weather cannot establish field salinity, drainage, winter survival or usable water. Scores are neither yield forecasts nor probabilities.",
        **comparison,
    }
