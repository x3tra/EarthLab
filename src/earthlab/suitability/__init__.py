"""Reproducible, species-level screening for the planner's October–September archive."""

import hashlib
import itertools
import json
from datetime import date, timedelta
from math import isfinite
from pathlib import Path
from statistics import fmean
from typing import get_args

from earthlab import land_cover as cover
from earthlab.soil import DEPTHS
from earthlab.suitability import salinity as salt
from earthlab.suitability.demand import CURVES, crop_demand, radiation_days
from earthlab.suitability.fertility import (
    FAO_SOURCE,
    FERTILITY_FACTOR,
    FRAGMENT_FACTOR,
    GAEZ_SOURCE,
    SOILGRIDS_SOURCE,
    FertilityMode,
    indicators,
    physical_indicators,
    reference_response,
    fragment_response,
)
from earthlab.suitability.qualities import FRAMEWORK, crop_quality_audit
from earthlab.suitability.scenario import scenario_adjustments
from earthlab.weather import RAIN, TEMPERATURE, summarize_weather

RULES = json.loads(
    (
        Path(__file__).resolve().parents[3] / "data/crop_catalog/screening.json"
    ).read_text()
)
ECO = "https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id="
WATER = "https://www.fao.org/4/s2022e/s2022e02.htm"
CATALOG = json.loads(
    (
        Path(__file__).resolve().parents[3] / "data/crop_catalog/index.json"
    ).read_text()
)
PROFILE_PATHS = {
    item["crop"]: Path(__file__).resolve().parents[3] / item["path"]
    for item in CATALOG
}


def gaps(rule):
    """Only reviewed scenarios supported by this season may be selected."""
    missing = []
    for key, name, size in [
        ("ph", "soil pH", 4),
        ("temp", "temperature", 4),
        ("days", "crop duration", 2),
        ("water", "seasonal water need", 2),
    ]:
        if key == "water" and rule.get("radiation_required") in CURVES and rule.get(key) is None:
            continue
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
        missing.append("reviewed planting window within October–September")
    elif "crop duration" not in missing:
        try:
            start, end = window(2023, cal)
            if not (
                rule["days"][0] <= cal["duration"] <= rule["days"][1]
                and date(2023, 10, 1) <= start <= end <= date(2024, 9, 30)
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
        depth = layer.get("depth_cm")
        if layer.get("property") != "phh2o" or depth not in DEPTHS:
            continue
        coverage = layer.get("valid_field_fraction")
        if (
            depth in profile or layer.get("unit") != "pH in water"
            or type(coverage) not in (int, float) or not 0.999999 <= coverage <= 1
            or type(value) not in (int, float) or not 0 < value <= 14
        ):
            return {}
        profile[depth] = value
    return profile


def weather_data(report, year):
    weather = report.get("weather") or {}
    try:
        raw = weather["data"]
        summary = summarize_weather(raw, date(year, 10, 1), date.fromisoformat(report["season_end"]))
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


def climate_factors(crop, year, weather, water, temperature_delta=0, radiation=None, *, rain_override=None):
    """Compute shared historical temperature and water factors for a crop cycle."""
    rule = RULES[crop]
    cal = rule["calendar"]
    start, end = window(year, cal)
    days = [start + timedelta(days=i) for i in range(cal["duration"])]
    active = [day for day in days if day.month not in (12, 1, 2)]
    temps = [weather.get(day, (None, None))[0] for day in active]
    rain = [weather.get(day, (None, None))[1] for day in days]
    demand = crop_demand(crop, days, radiation, weather, temperature_delta)
    needs = rule["water"] if demand is None else (demand, demand)
    missing = []
    factors = {}
    if None not in temps:
        temps = [t + temperature_delta for t in temps]
        factors["Temperature"] = fmean(fit(t, rule["temp"]) for t in temps)
    else:
        missing.append("Complete daily temperatures during the active window")
    precipitation = None if None in rain else round(sum(rain), 3)
    if rain_override is not None:
        precipitation = rain_override
    deficit = None
    if precipitation is None:
        missing.append("Daily precipitation over the crop cycle")
    if needs is None:
        missing.append("Complete daily radiation and temperature for crop water demand")
    elif precipitation is not None:
        low, high = needs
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
            "mean_active_c": None if None in temps else round(fmean(temps), 2),
            "rain_mm": precipitation,
            "need_mm": rule["water"],
            "estimated_demand_mm": None if demand is None else round(demand, 1),
            "water_demand_method": "radiation_kc" if demand is not None else ("FAO_table_5_lower_bound" if needs is not None else None),
            "gap_mm": deficit,
        },
    )


def evaluate(
    crop,
    year,
    ph,
    weather,
    water,
    temperature_delta=0,
    radiation=None,
    report=None,
    adjustments=None,
    fertility_mode=None,
):
    rule = RULES[crop]
    cal = rule["calendar"]
    adjustments = adjustments or {}
    radiation_original = radiation
    if "radiation" in adjustments and radiation:
        radiation = {
            day: (max(0.0, value + adjustments["radiation"])
                  if type(value) in (int, float) and isfinite(value) and value >= 0 else None)
            for day, value in radiation.items()
        }
    climate, missing, details = climate_factors(
        crop, year, weather, water, temperature_delta, radiation,
        rain_override=adjustments.get("precipitation"),
    )
    factors = {}
    if len(ph) == len(DEPTHS):
        factors["Soil pH"] = min(fit(p, rule["ph"]) for p in ph.values())
    else:
        missing.insert(0, "Full SoilGrids pH coverage at all four depths")
    factors.update(climate)
    direct_factors, evidence = direct_field_factors(
        crop, report or {}, adjustments, water=water, fertility_mode=fertility_mode
    )
    factors.update(direct_factors)
    if evidence[FERTILITY_FACTOR]["status"] == "missing":
        missing.append("Verified GAEZ topsoil fertility reference data")
    score = None if missing else round(100 * min(factors.values()), 1)
    limiting = (
        []
        if missing
        else [key for key, v in factors.items() if v == min(factors.values())]
    )
    if missing:
        status = "Insufficient field data"
    elif factors.get("Land cover") == 0:
        status = "Field unavailable in this scenario"
    elif min(factors.values()) == 0:
        status = "Outside screening range"
    elif water is not None and details["gap_mm"][0] > 0:
        status = "Water shortfall"
    elif water is None:
        status = "Conditional · irrigation unverified"
    elif evidence["Land cover"]["requires_site_verification"]:
        status = "Preliminary · site suitability unverified"
    else:
        status = "Conditional match"
    row = {
        "crop": crop,
        "status": status,
        "score": score,
        "limiting": limiting,
        "missing": missing,
        "factors": {k: round(v * 100, 1) for k, v in factors.items()},
        **details,
        "ph_range": rule["ph"],
        "temperature_range_c": rule["temp"],
        "direct_factor_evidence": evidence,
        "sources": {
            "FAO land qualities Table 1A": FRAMEWORK,
            "FAO soil organic carbon": FAO_SOURCE,
            "FAO GAEZ v4 fertility reference": GAEZ_SOURCE,
            "ISRIC SoilGrids": SOILGRIDS_SOURCE,
            "ESA WorldCover": cover.URL,
            "FAO salt tolerance A1.1": salt.SOURCE,
            "FAO EcoCrop": ECO + str(rule["id"]),
            **({"FAO Table 5": WATER} if rule["water"] else {}),
            "FAO crop coefficients": "https://www.fao.org/4/x0490e/x0490e0b.htm",
            "Radiation ETo equation": "https://doi.org/10.3390/su10114277",
            "Planting reference": cal["url"],
        },
    }
    row["quality_audit"] = crop_quality_audit(report or {}, row, weather, radiation_original)
    return row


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


def texture_class(sand, silt, clay):
    """Classify percentages using the USDA Soil Survey Manual, chapter 3."""
    if silt + 1.5 * clay < 15:
        return "sand"
    if silt + 2 * clay < 30:
        return "loamy sand"
    if clay >= 35 and sand > 45:
        return "sandy clay"
    if clay >= 40:
        return "silty clay" if silt >= 40 else "clay"
    if clay >= 20 and sand > 45 and silt < 28:
        return "sandy clay loam"
    if clay >= 27:
        return "silty clay loam" if sand <= 20 else "clay loam"
    if silt >= 80 and clay < 12:
        return "silt"
    if silt >= 50:
        return "silt loam"
    if clay >= 7 and silt >= 28 and sand <= 52:
        return "loam"
    return "sandy loam"


def soil_texture(report):
    """Summarize SoilGrids sand, silt and clay for the 0–5 cm layer."""
    values = {}
    for layer in (report.get("soil") or {}).get("layers", []):
        if layer.get("depth_cm") == "0-5" and layer.get("property") in {
            "sand",
            "silt",
            "clay",
        }:
            value = layer.get("mean")
            if (
                layer.get("unit") == "g/kg"
                and type(value) in (int, float) and 0 <= value <= 1000
                and type(layer.get("valid_field_fraction")) in (int, float)
                and 0.999999 <= layer["valid_field_fraction"] <= 1
            ):
                if layer["property"] in values:
                    return None
                values[layer["property"]] = value
    if set(values) != {"sand", "silt", "clay"}:
        return None
    total = sum(values.values())
    # SoilGrids stores whole g/kg. Allow up to 1 g/kg of rounding per fraction.
    if abs(total - 1000) > 3:
        return None
    percentages = {key: value * 100 / total for key, value in values.items()}
    return {
        "class": texture_class(**percentages),
        "percentages": percentages,
        **values,
    }


def crop_profile(crop):
    """Load the reviewed variety profile for factors with supporting crop data."""
    path = PROFILE_PATHS.get(crop)
    if path is None or not path.is_file():
        return {}
    return json.loads(path.read_text())


def direct_field_factors(crop, report, adjustments=None, *, water=None, fertility_mode=None):
    """Add available crop-specific factors to the index when reviewed thresholds exist."""
    values = {}
    evidence = {}
    adjustments = adjustments or {}
    texture = soil_texture(report)
    if texture:
        crop_texture = (
            (crop_profile(crop).get("requirements") or {})
            .get("soil", {})
            .get("texture", [])
        )
        field_texture = texture["class"]
        if crop_texture and "texture" in adjustments:
            values["Soil texture"] = adjustments["texture"] / 100
        evidence["Soil texture"] = {
            "field": field_texture,
            "preferred": crop_texture,
            "matches_preferred": field_texture in crop_texture if crop_texture else None,
            "percentages": texture["percentages"],
            "scenario": "Soil texture" in values,
            "note": "No calibrated numerical texture response; context unless explicitly simulated.",
        }

    factor, evidence["Soil salinity"] = salt.response(crop, report, adjustments)
    if factor is not None:
        values["Soil salinity"] = factor

    fertility, evidence[FERTILITY_FACTOR] = reference_response(crop, report, water, fertility_mode)
    if fertility is not None:
        values[FERTILITY_FACTOR] = fertility

    fragments, evidence[FRAGMENT_FACTOR] = fragment_response(crop, report, water, fertility_mode)
    if fragments is not None:
        values[FRAGMENT_FACTOR] = fragments

    evidence["Land cover"] = cover.evidence(report)
    if "land_cover" in adjustments:
        # Only an explicit scenario can set field availability.
        available = adjustments["land_cover"] >= 0.5
        values["Land cover"] = float(available)
        evidence["Land cover"]["scenario_available"] = available
    return values, evidence


def latest_indices(report, start, end):
    """Return latest valid vegetation indices inside the season, for context only."""
    # Sentinel-2 comes first and wins ties with the coarser MODIS point.
    latest = {}
    for reading in satellite_guidance(report, start, end):
        name = reading["index"]
        if name not in latest or reading["date"] > latest[name]["date"]:
            latest[name] = {
                "factor": name, "value": reading["value"],
                "source": reading["source"], "date": reading["date"],
            }
    return list(latest.values())


def environmental_context(report, weather, profile, water, irrigation_assumed=False):
    """Describe every requested factor without turning uncalibrated proxies into scores."""
    year = date.fromisoformat(report["season_start"]).year
    # Each row below is shared by crops; crop cycles are summarized separately.
    seasonal = summarize_weather(
        (report.get("weather") or {}).get("data", {}),
        date(year, 10, 1),
        date.fromisoformat(report["season_end"]),
    )["seasonal"] if weather else {}

    factors = []

    def add(key, influence, status, value=None, unit=None, source=None, note=None):
        factors.append({
            "key": key,
            "influence": influence,
            "status": status,
            "value": value,
            "unit": unit,
            "source": source,
            "note": note,
        })

    add("Soil pH", "direct", "Available" if len(profile) == len(DEPTHS) else "Missing",
        round(fmean(profile.values()), 2) if len(profile) == len(DEPTHS) else None,
        "pH", "ISRIC SoilGrids")
    texture = soil_texture(report)
    add("Soil texture", "direct", "Available" if texture else "Missing",
        texture["class"] if texture else None, None, "ISRIC SoilGrids",
        "Particle fractions: " + ", ".join(
            f"{key} {texture[key]:.1f} g/kg" for key in ("sand", "silt", "clay")
        ) if texture else "No valid 0–5 cm sand, silt and clay composition.")
    salinity = salt.field_ece(report)
    if salinity is None:
        add("Soil salinity", "direct", "Missing", None, "dS/m", None,
            "No verified laboratory ECe or fully covered GIS estimate.")
    elif salt.measured_ece(report) is not None:
        add("Soil salinity", "direct", "Available", salinity, "dS/m", "Measured field record")
    else:
        add("Soil salinity", "direct", "Estimated", salinity, "dS/m",
            report["salinity_gis"].get("source", "GIS"), "Topsoil GIS proxy for root-zone ECe.")
    fertility = indicators(report)
    carbon = fertility["organic_carbon_g_kg"]
    nitrogen = fertility["total_nitrogen_g_kg"]
    add("Soil organic carbon", "nutrient indicator", "Estimated" if carbon is not None else "Missing",
        carbon, "g/kg", "ISRIC SoilGrids",
        "Very low organic carbon (below 2 g/kg in 0–30 cm). Irrigation alone does not address soil fertility."
        if fertility["very_low_organic_carbon"] else "SoilGrids estimate for 0–30 cm.")
    add("Total nitrogen", "nutrient indicator", "Estimated" if nitrogen is not None else "Missing",
        nitrogen, "g/kg", "ISRIC SoilGrids",
        "Total nitrogen in 0–30 cm. Available nitrogen requires a soil test.")
    physics = physical_indicators(report)
    for name, value, unit, note in (
        ("Cation exchange capacity", fertility["cec_cmolc_kg"], "cmol(c)/kg",
         "Retention of nutrient cations at pH 7 in 0–30 cm. This does not measure available NPK."),
        ("Coarse fragments", physics["coarse_fragments_vol_pct"], "vol%",
         "Volume share in 0–30 cm. Effective rooting depth remains unknown."),
        ("Water retention difference", physics["retention_33_1500_mm"], "mm",
         "Between 33 and 1500 kPa in 0–30 cm. Current water storage is unknown."),
    ):
        add(name, "nutrient indicator" if name == "Cation exchange capacity" else "indirect",
            "Estimated" if value is not None else "Missing", value, unit, "ISRIC SoilGrids", note)
    add("NPK", "direct", "Missing", None, None, None,
        "Available soil N, P and K measurements are not collected as comparable field evidence.")
    add("Air temperature", "direct", "Available" if seasonal.get("mean_temperature_c") is not None else "Missing",
        round(seasonal["mean_temperature_c"], 2) if seasonal.get("mean_temperature_c") is not None else None,
        "°C", "ERA5-Land")
    add("Precipitation", "direct", "Available" if seasonal.get("precipitation_mm") is not None else "Missing",
        round(seasonal["precipitation_mm"], 1) if seasonal.get("precipitation_mm") is not None else None,
        "mm", "ERA5")

    surface = report.get("surface") or {}
    daily = surface.get("daily") or {}
    moisture_values = []
    for key in (
        "soil_moisture_0_to_7cm_mean_era5_land",
        "soil_moisture_7_to_28cm_mean_era5_land",
    ):
        values = daily.get(key, [])
        moisture_values.extend(v for v in values if type(v) in (int, float) and isfinite(v))
    add("Soil moisture", "direct", "Available" if moisture_values else "Missing",
        round(fmean(moisture_values), 3) if moisture_values else None,
        "m³/m³", "ERA5-Land")
    water_status = "Missing" if irrigation_assumed or water is None else "Available"
    add("Water availability", "direct", water_status,
        None if irrigation_assumed else water, "m³/ha", "User irrigation record",
        "Rain-only assumption; irrigation supply is not measured." if irrigation_assumed else None)
    radiation_values = [v for v in radiation_days(surface).values()
                        if type(v) in (int, float) and isfinite(v) and v >= 0]
    add("Solar radiation", "direct", "Available" if radiation_values else "Missing",
        round(fmean(radiation_values), 2) if radiation_values else None,
        "MJ/m²/day", "ERA5")
    elevation = surface.get("elevation_m")
    add("Elevation", "indirect", "Available" if isinstance(elevation, (int, float)) else "Missing",
        round(elevation, 1) if isinstance(elevation, (int, float)) else None,
        "m", "ERA5-Land point")
    add("Slope", "direct and indirect", "Missing", None, None, None,
        "A field DEM and derived slope raster are not collected.")

    for name in ("NDVI", "EVI", "SAVI", "NDMI"):
        add(name, "indirect", "Missing")
    indices = latest_indices(report, date(year, 10, 1), date.fromisoformat(report["season_end"]))
    for item in indices:
        for existing in factors:
            if existing["key"] == item["factor"]:
                existing.update(status="Available", value=item["value"], unit=None,
                                 source=item["source"], note=f"Latest observation {item['date']}")
    add("LST", "indirect", "Missing", None, "°C", None,
        "MOD11A2 Land Surface Temperature is not collected.")
    add("Actual evapotranspiration", "indirect", "Missing", None, "mm", None,
        "Reference and estimated crop demand are used for water; MOD16 actual ET is not collected.")
    cover_evidence = cover.evidence(report)
    cover_gis = cover_evidence["gis"] or {}
    land_cover = cover_evidence["field"]
    cover_note = "Historical land cover is context for the suitability screen."
    cover_status = "Context" if cover_evidence["recognized"] else "Missing"
    if cover_gis.get("valid_field_fraction", 0) > 0:
        cover_status = "Context"
        bare_share = 100 * cover_gis["bare_fraction"]
        cover_note += f" Mapped bare or sparse cover: {bare_share:.1f}% of the field."
    add("Land cover", "indirect", cover_status, land_cover,
        None, cover.SOURCE if cover_gis else None, cover_note)
    crop_dependent = {
        "Soil pH",
        "Soil salinity",
        "Air temperature",
        "Precipitation",
        "Water availability",
    }
    for factor in factors:
        factor["role"] = (
            "Scored when crop-specific evidence and field measurement are available"
            if factor["key"] in crop_dependent
            else "Used in radiation-based water demand" if factor["key"] == "Solar radiation"
            else "Context only; no calibrated crop threshold"
        )
    return factors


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


def crop_rank_key(row):
    return row["score"] is None, -(row["score"] or 0), row["crop"]


def analyze(report, crops, water=None, scenario=None, *, rain_only=False, fertility_mode=None):
    """Return a field-specific comparison without reading any sample inputs."""
    if fertility_mode is not None and fertility_mode not in get_args(FertilityMode):
        raise ValueError("Expected a supported GAEZ fertility reference mode.")
    assumed_rain_only = rain_only and water is None
    if assumed_rain_only:
        water = 0
    if water is not None and (
        type(water) not in (float, int) or not isfinite(water) or water < 0
    ):
        raise ValueError("Expected non-negative seasonal irrigation in m³/ha.")
    year = date.fromisoformat(report["season_start"]).year
    if (
        report["season_start"] != f"{year}-10-01"
        or report["season_end"] not in {f"{year + 1}-06-30", f"{year + 1}-09-30"}
    ):
        raise ValueError("Expected October through June or September.")
    if not crops or len(set(crops)) != len(crops):
        raise ValueError("Select distinct crops.")
    if not report.get("land_cover") and report.get("land_cover_gis") is None:
        report = {**report, "land_cover_gis": cover.summarize(report.get("boundary"))}
    profile = soil_profile(report.get("soil"))
    weather = weather_data(report, year)
    if any(gaps(RULES.get(name, {})) for name in crops):
        raise ValueError("Select only ready crops.")
    radiation = radiation_days(report.get("surface"))
    rows = [
        evaluate(
            name,
            year,
            profile,
            weather,
            water,
            radiation=radiation,
            report=report,
            fertility_mode=fertility_mode,
        )
        for name in crops
    ]
    for row in rows:
        row["satellite"] = satellite_guidance(report, row["start"], row["end"])
        row["observation_advice"] = observation_advice(row["satellite"])
    rows.sort(key=crop_rank_key)
    # Expose non-comparability without silently changing existing sort semantics.
    factor_sets = [set(row["factors"]) for row in rows]
    comparison = {"score_comparison": {
        "same_factor_set": all(keys == factor_sets[0] for keys in factor_sets),
        "common_factors": sorted(set.intersection(*factor_sets)),
        "all_scores_available": all(row["score"] is not None for row in rows),
    }}
    if scenario is not None:
        adjustments = scenario_adjustments(scenario)
        recalculate_score = bool(adjustments.keys() & {
            "ph",
            "temperature",
            "irrigation",
            "texture",
            "salinity",
            "land_cover",
            "precipitation",
            "radiation",
        })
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
            if recalculate_score:
                simulated = evaluate(
                    row["crop"],
                    year,
                    adjusted_ph,
                    weather,
                    adjusted_water,
                    adjustments.get("temperature", 0),
                    radiation,
                    report,
                    adjustments,
                    fertility_mode,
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
            "crops": sorted(changes, key=crop_rank_key),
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
        "salinity_gis": report.get("salinity_gis"),
        "land_cover_gis": report.get("land_cover_gis"),
        "land_cover_evidence": cover.evidence(report),
        "soil_fertility": indicators(report),
        "gaez_soil_qualities": report.get("gaez_soil_qualities"),
        "fertility_mode": fertility_mode,
        "soil_physics": physical_indicators(report),
        "topsoil_layers": [
            layer for layer in (report.get("soil") or {}).get("layers", [])
            if layer.get("property") in {"soc", "nitrogen", "cec", "cfvo", "wv0033", "wv1500"}
            and layer.get("depth_cm") in DEPTHS[:3]
        ],
        "factor_context": environmental_context(
            report, weather, profile, water, assumed_rain_only
        ),
        "assumed_rain_only": assumed_rain_only,
        "basis": ("Rain-only scenario (irrigation unknown) · " if assumed_rain_only else "") + "Soil pH, temperature and water"
        + " · texture and land cover are context · salinity scores where supported"
        + (" · partial GAEZ topsoil attributes where applicable" if fertility_mode else "")
        + (
            " · irrigation unknown, rain-only gaps shown"
            if water is None
            else " and gross water supply"
        ),
        "quality_audit_source": FRAMEWORK,
        "limitations": "Partial FAO Table 1A coverage; missing qualities are not assumed favorable. Historical species screen only. SoilGrids estimates and regional weather cannot establish field salinity, drainage, winter survival or usable water. Scores are neither yield forecasts nor probabilities.",
        **comparison,
    }
