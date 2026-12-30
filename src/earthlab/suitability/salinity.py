"""Species-level Maas–Hoffman response for root-zone saturated-paste ECe."""

from math import isfinite

SOURCE = "https://www.fao.org/4/Y4263E/y4263e0e.htm"
# FAO Annex 1, Table A1.1. (threshold dS/m, percentage points per dS/m)
# Grain barley and bread wheat, bulb onion, fresh ear mass for maize.
PARAMETERS = {
    "Barley": (8.0, 5.0),
    "Carrot": (1.0, 14.0),
    "Common bean": (1.0, 19.0),
    "Cotton": (7.7, 5.2),
    "Cucumber": (2.5, 13.0),
    "Maize": (1.7, 12.0),
    "Onion": (1.2, 16.0),
    "Peanut": (3.2, 29.0),
    "Potato": (1.7, 12.0),
    "Soybean": (5.0, 20.0),
    "Sugar beet": (7.0, 5.9),
    "Sunflower": (4.8, 5.0),
    "Tomato": (2.5, 9.9),
    "Wheat": (6.0, 7.1),
}


def measured_ece(report):
    # Legacy reports identify the method only via the ECe key.
    if report.get("salinity_method", "saturated_paste_extract") != "saturated_paste_extract":
        return None
    value = report.get("salinity_ece_ds_m")
    if type(value) in (float, int) and isfinite(value) and value >= 0:
        return value
    return None


def field_ece(report):
    measured = measured_ece(report)
    if measured is not None:
        return measured
    mapped = report.get("salinity_gis") or {}
    coverage = mapped.get("valid_field_fraction", 1)
    value = mapped.get("ece_ds_m")
    if (type(coverage) in (int, float) and 0.999999 <= coverage <= 1
            and type(value) in (float, int) and isfinite(value) and value >= 0):
        return value
    return None


def response(crop, report, adjustments):
    ece = adjustments.get("salinity", field_ece(report))
    evidence = {"field_ec_e": ece, "scenario": "salinity" in adjustments, "input": None}
    if "salinity" in adjustments:
        evidence["input"] = "scenario"
    elif measured_ece(report) is not None:
        evidence["input"] = "laboratory"
    elif ece is not None:
        evidence["input"] = "gis"
    if "salinity_gis" in report:
        evidence["gis"] = report["salinity_gis"]
    if crop not in PARAMETERS:
        evidence["excluded"] = (
            "Flooded rice requires submerged soil-water EC, not ECe."
            if crop == "Rice" else "No numerical ECe threshold and slope in Table A1.1."
        )
        return None, evidence
    threshold, slope = PARAMETERS[crop]
    evidence.update(reference_threshold_ec_e=threshold, slope_pct_per_ds_m=slope)
    if ece is None:
        evidence["excluded"] = "No verified laboratory ECe or fully covered GIS estimate."
        return None, evidence
    return max(0.0, 1 - slope * max(0.0, ece - threshold) / 100), evidence
