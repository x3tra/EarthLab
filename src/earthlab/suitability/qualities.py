"""FAO 1976 Table 1A coverage, not an implementation of FAO suitability classes."""
from datetime import timedelta
from math import acos, isfinite, pi, radians, sin, tan
from statistics import fmean

from shapely.geometry import shape

from earthlab.suitability.fertility import (
    FERTILITY_FACTOR,
    FRAGMENT_FACTOR,
    indicators,
    physical_indicators,
)

FRAMEWORK = "https://www.fao.org/4/X5310E/x5310e03.htm"
METEOROLOGY = "https://www.fao.org/4/X0490e/x0490e07.htm"


def daylight_hours(latitude, day):
    """FAO-56 equations 22, 24, 25 and 34; theoretical day length, not sunshine."""
    if type(latitude) not in (int, float) or not isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("Expected latitude in degrees.")
    declination = 0.409 * sin(2 * pi * day.timetuple().tm_yday / 365 - 1.39)
    cosine = -tan(radians(latitude)) * tan(declination)
    return 24 / pi * acos(max(-1, min(1, cosine)))


def _latitude(report):
    try:
        boundary = report["boundary"]
        geom = shape(boundary.get("geometry", boundary))
        if geom.is_empty or not geom.is_valid or geom.geom_type not in ("Polygon", "MultiPolygon"):
            return None
        lat = geom.centroid.y
        return lat if isfinite(lat) and -90 <= lat <= 90 else None
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def _complete(values, *, nonnegative=False):
    return bool(values) and all(
        type(v) in (int, float) and isfinite(v) and (not nonnegative or v >= 0)
        for v in values
    )


def _range(values):
    return {"min": round(min(values), 3), "mean": round(fmean(values), 3),
            "max": round(max(values), 3)}


def _extremes(report, days, weather):
    """Use only the validated historical weather archive and complete crop cycles."""
    if not weather:
        return {}
    low = "temperature_2m_min_era5_land"
    high = "temperature_2m_max_era5_land"
    try:
        raw = report["weather"]["data"]
        if any(raw["daily_units"][key] != "°C" for key in (low, high)):
            return {}
        daily = raw["daily"]
        pairs = {day: (lo, hi) for day, lo, hi in zip(
            daily["time"], daily[low], daily[high], strict=True
        )}
        records = [pairs[day.isoformat()] for day in days]
        if not all(_complete(pair) and pair[0] <= pair[1] for pair in records):
            return {}
    except (KeyError, TypeError, ValueError):
        return {}
    return {
        "cycle_tmin_c": min(lo for lo, _ in records),
        "cycle_tmax_c": max(hi for _, hi in records),
        "days_tmin_below_zero_c": sum(lo < 0 for lo, _ in records),
    }


def crop_quality_audit(report, row, weather, radiation):
    """17 rows per crop. Missing, context and partial coverage never imply suitability.

    Diagnostics describe the historical archive, not hypothetical weather shifts.
    All series use the full calendar window, including winter, and require
    complete valid observations before publishing aggregate metrics.
    """
    start, end = row["start"], row["end"]
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    factors = row["factors"]
    evidence = row["direct_factor_evidence"]
    temps = [weather.get(day, (None, None))[0] for day in days]
    rain = [weather.get(day, (None, None))[1] for day in days]
    solar = [(radiation or {}).get(day) for day in days]
    lat = _latitude(report)
    light = {}
    if lat is not None:
        light["daylength_h"] = _range([daylight_hours(lat, day) for day in days])
    if _complete(solar, nonnegative=True):
        light["shortwave_mj_m2_day"] = _range(solar)
    rain_context = {}
    if _complete(rain, nonnegative=True):
        # Zero recorded precipitation is not a crop-specific drying threshold.
        longest = run = 0
        for value in rain:
            run = run + 1 if value == 0 else 0
            longest = max(longest, run)
        rain_context = {"cycle_zero_precip_days": sum(v == 0 for v in rain),
                        "cycle_longest_zero_precip_run_days": longest}
    thermal = {"daily_mean_air_c": _range(temps)} if _complete(temps) else {}
    rows = []

    def add(key, status, note, scored=(), observations=None):
        rows.append({"key": key, "status": status, "note": note,
                     "score_factors": list(scored),
                     "observations": observations or {}})

    physics = physical_indicators(report)
    retention = physics["retention_33_1500_mm"]
    add("crop_yield", "outcome", "Independent measured yield is needed for validation; index is not yield.")
    add("moisture_availability", "partial" if "Water" in factors else
        ("context" if row["rain_mm"] is not None or retention is not None else "missing"),
        "Gross seasonal supply only; no root-zone balance, usable irrigation or timing.",
        ("Water",) if "Water" in factors else (),
        {"rain_mm": row["rain_mm"], "demand_mm": row["estimated_demand_mm"],
         "topsoil_retention_33_1500_mm": retention,
         "reference_need_mm": row["need_mm"], "method": row["water_demand_method"], "gap_mm": row["gap_mm"]})
    fertility = indicators(report)
    has_fertility = any(fertility[key] is not None for key in (
        "organic_carbon_g_kg", "total_nitrogen_g_kg", "cec_cmolc_kg"
    ))
    ref = evidence.get(FERTILITY_FACTOR, {})
    add("nutrient_availability", "partial" if FERTILITY_FACTOR in factors else
        ("context" if has_fertility or "Soil pH" in factors else "missing"),
        "Organic carbon, total nitrogen, CEC and pH describe fertility. Available N, P and K require comparable soil tests. The selected GAEZ reference rates mapped topsoil attributes only.",
        tuple(k for k in ("Soil pH", FERTILITY_FACTOR) if k in factors),
        {**fertility, "gaez_reference": ref} if has_fertility or ref.get("input_level") else None)
    add("root_zone_oxygen", "missing", "Need drainage, water table duration or root-zone redox observations.")
    texture = dict(evidence.get("Soil texture") or {})
    if physics["coarse_fragments_vol_pct"] is not None:
        texture["coarse_fragments_vol_pct_0_30_cm"] = physics["coarse_fragments_vol_pct"]
    coarse = evidence.get(FRAGMENT_FACTOR, {})
    if coarse.get("mode"):
        texture["gaez_coarse_fragments_reference"] = coarse
    add("root_anchorage", "partial" if FRAGMENT_FACTOR in factors else ("context" if texture else "missing"),
        "Topsoil properties alone cannot determine effective root depth, compaction or rooting barriers.",
        tuple(k for k in ("Soil texture", FRAGMENT_FACTOR) if k in factors), texture)
    add("germination_conditions", "missing", "Need seed-zone temperature, moisture, salinity and cultivar-specific emergence response.")
    add("workability", "partial" if FRAGMENT_FACTOR in factors else ("context" if texture else "missing"),
        "Topsoil coarse-fragment rating shared with rooting conditions; not scored twice. Need slope, structure and moisture during operations.",
        (FRAGMENT_FACTOR,) if FRAGMENT_FACTOR in factors else (), texture)
    add("salinity_alkalinity", "partial" if "Soil salinity" in factors else
        ("context" if "Soil pH" in factors or evidence.get("Soil salinity", {}).get("field_ec_e") is not None else "missing"),
        "ECe response only for supported species; sodicity requires ESP/SAR, not pH alone.",
        tuple(k for k in ("Soil salinity", "Soil pH") if k in factors),
        evidence.get("Soil salinity"))
    add("soil_toxicity", "missing", "Need site-specific laboratory contaminant and ion concentrations.")
    add("erosion_resistance", "missing", "Need slope, rainfall erosivity, soil erodibility, cover and practices.")
    add("land_related_pests_diseases", "missing", "Need rotation, local surveillance and crop-specific pathogen history.")
    add("flooding_hazard", "missing", "Need dated inundation and recurrence observations; rainfall alone is not flooding.")
    add("temperature_regime", "partial" if "Temperature" in factors else ("context" if thermal else "missing"),
        "Daily mean temperature screening; no phase-specific extremes or winter survival.",
        ("Temperature",) if "Temperature" in factors else (), thermal)
    add("radiation_photoperiod", "context" if light else "missing",
        "Day length and shortwave radiation are diagnostic; radiation also enters water demand; no direct light response.",
        observations=light)
    extremes = _extremes(report, days, weather)
    add("climatic_hazards", "context" if extremes else "missing",
        "Historical 2 m air extremes. Subzero days do not establish crop damage.",
        observations=extremes)
    add("air_humidity", "missing", "Need hourly air/dewpoint temperature or relative humidity; NDMI is not air humidity.")
    add("ripening_drying", "context" if rain_context else "missing",
        "Rain-free days across the cycle only; no validated ripening dates, humidity or drying requirement.",
        observations=rain_context)
    return rows
