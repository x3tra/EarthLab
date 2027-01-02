"""Diagnostic SoilGrids estimates for the upper 30 cm of soil."""

import hashlib
import json
from math import isfinite
from pathlib import Path
from typing import Literal

from earthlab.soil import LAYERS, TOPSOIL_LAYERS

FAO_SOURCE = "https://www.fao.org/fileadmin/user_upload/gaez/docs/GAEZ_Model_Documentation.pdf"
SOILGRIDS_SOURCE = "https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html"
TOPSOIL = {"0-5": 5, "5-15": 10, "15-30": 15}
VERY_LOW_CARBON_G_KG = 2.0


def _profile(report, prop, maximum=None):
    """Require one value per depth with correct units and full spatial coverage."""
    unit = (LAYERS | TOPSOIL_LAYERS)[prop][0]
    values = {}
    for layer in (report.get("soil") or {}).get("layers", []):
        depth = layer.get("depth_cm")
        if layer.get("property") != prop or depth not in TOPSOIL:
            continue
        value = layer.get("mean")
        coverage = layer.get("valid_field_fraction")
        if (
            depth in values or layer.get("unit") != unit
            or type(value) not in (int, float) or not isfinite(value) or value < 0
            or (maximum is not None and value > maximum)
            or type(coverage) not in (int, float) or not 0.999999 <= coverage <= 1
        ):
            return None
        values[depth] = value
    return values if values.keys() == TOPSOIL.keys() else None


def _mean(report, prop, maximum=None):
    values = _profile(report, prop, maximum)
    if values is None:
        return None
    return sum(values[d] * thickness for d, thickness in TOPSOIL.items()) / 30


def indicators(report):
    """Describe nutrient context without deriving plant-available N, P or K."""
    carbon = _mean(report, "soc", 1000)
    nitrogen = _mean(report, "nitrogen", 1000)
    cec = _mean(report, "cec")
    return {
        "depth_cm": [0, 30],
        "organic_carbon_g_kg": round(carbon, 3) if carbon is not None else None,
        "very_low_organic_carbon": carbon < VERY_LOW_CARBON_G_KG if carbon is not None else None,
        "total_nitrogen_g_kg": round(nitrogen, 3) if nitrogen is not None else None,
        "cec_cmolc_kg": round(cec, 3) if cec is not None else None,
    }


def physical_indicators(report):
    """Report a retention difference, never add it to rainfall or irrigation."""
    fragments = _mean(report, "cfvo", 100)
    wet = _profile(report, "wv0033", 1)
    dry = _profile(report, "wv1500", 1)
    retention = None
    if wet and dry and all(wet[d] >= dry[d] for d in TOPSOIL):
        retention = sum((wet[d] - dry[d]) * cm * 10 for d, cm in TOPSOIL.items())
    return {
        "depth_cm": [0, 30],
        "coarse_fragments_vol_pct": round(fragments, 3) if fragments is not None else None,
        "retention_33_1500_mm": round(retention, 2) if retention is not None else None,
    }


# Directly checked source cells of GAEZ v4 appendices A6-3.1/4.1/5.1.
# These are attribute ratings, not complete SQ1/SQ2 or yield predictions.
GAEZ_SOURCE = "https://gaez-v4-data.fao.org/data/documentation/GAEZ%20v4%20Model%20Documentation.pdf"
FertilityMode = Literal[
    "rainfed_low", "rainfed_intermediate", "rainfed_high",
    "sprinkler_low", "sprinkler_intermediate", "sprinkler_high",
    "gravity_intermediate", "gravity_high", "drip_intermediate", "drip_high",
]
FERTILITY_FACTOR = "Topsoil fertility (GAEZ reference)"
REFERENCE_PATH = Path(__file__).resolve().parents[3] / "data/gaez/fertility_reference.json"
REFERENCE = json.loads(REFERENCE_PATH.read_text())
REFERENCE_SHA256 = hashlib.sha256(REFERENCE_PATH.read_bytes()).hexdigest()


def attribute_rating(value, bounds):
    """Use the lower class between thresholds (GAEZ v4 section 6.4).

    The examples in Tables 6-6/7 use strict > for S0. Repeated zero levels
    cap the reduction at the first zero threshold for nonnegative data.
    999 is a sentinel, never a concentration; below a verified range is unknown.
    """
    for i, (threshold, rating) in enumerate(zip(bounds, REFERENCE["rating_pct"], strict=True)):
        if threshold != 999 and (value > threshold if i == 0 else value >= threshold):
            return rating
    return None


def reference_response(crop, report, water, mode):
    """Rate only the applicable, mapped topsoil attributes; no missing-data imputation."""
    evidence = {
        "mode": mode, "input_level": None, "water_system": None,
        "depth_cm": [0, 30], "source": REFERENCE["source"],
        "source_sha256": REFERENCE["source_sha256"], "reference_sha256": REFERENCE_SHA256,
        "rating_pct": None, "attributes": {}, "status": "not_selected",
        "note": "No GAEZ fertility reference selected.",
        "full_sq1": None, "full_sq2": None,
        "missing_for_full_sq": {
            "SQ1": ["total exchangeable bases", "GAEZ texture/mineralogy/structure rating",
                    "complete 30-100 cm profile and crop root-depth weights"],
            "SQ2": ["base saturation", "CEC of clay fraction", "GAEZ texture/mineralogy/structure rating",
                    "complete 30-100 cm profile and crop root-depth weights"],
        },
    }
    if mode is None:
        return None, evidence
    system, level = mode.split("_")
    # The workbook explicitly assigns A6-3.1 to rain-fed and sprinkler crops.
    table_system = "rainfed" if system == "sprinkler" else system
    row = REFERENCE["rows"].get(table_system, {}).get(crop)
    evidence.update(input_level=level, water_system=system, table=REFERENCE["sheets"].get(table_system))
    if row is None:
        evidence.update(status="unsupported", note="No verified GAEZ row for this crop and water system.")
        return None, evidence
    evidence.update(row=row["row"], gaez_crop=row["gaez_crop"])
    if water is None or (water == 0) != (system == "rainfed"):
        evidence.update(status="inapplicable", note="The GAEZ reference does not match the scenario irrigation amount.")
        return None, evidence
    # In GAEZ low inputs use SQ1, high inputs SQ2, intermediate both.
    # EarthLab retains its non-compensatory minimum of available attributes.
    keys = {"low": ("soc",), "high": ("cec_high",),
            "intermediate": ("soc", "cec_intermediate")}[level]
    for key in keys:
        prop = "soc" if key == "soc" else "cec"
        value = _mean(report, prop, 1000 if prop == "soc" else None)
        if value is not None and prop == "soc":
            value /= 10  # g/kg -> mass percent
        rating = attribute_rating(value, row[key]) if value is not None else None
        a, b = REFERENCE["columns_1_based"][key]
        evidence["attributes"][prop] = {
            "quality": "SQ1" if prop == "soc" else "SQ2",
            "value": value, "unit": "% organic carbon" if prop == "soc" else "cmol(c)/kg",
            "rating_pct": rating, "thresholds": row[key], "columns_1_based": [a, b],
        }
    ratings = [a["rating_pct"] for a in evidence["attributes"].values()]
    if None in ratings:
        evidence.update(status="missing", note="Required topsoil data or a verified rating is missing; check SoilGrids coverage and table range.")
        return None, evidence
    rating = min(ratings)
    evidence.update(status="scored", rating_pct=rating,
                    note="Conditional topsoil attribute screening only; not a full SQ1 or SQ2 assessment.")
    return rating / 100, evidence


FRAGMENT_FACTOR = "Topsoil coarse fragments (GAEZ reference)"


def fragment_response(crop, report, water, mode):
    """One shared attribute of SQ3 and SQ7, not two separate constraints."""
    evidence = {
        "mode": mode, "qualities": ["SQ3", "SQ7"], "depth_cm": [0, 30],
        "rating_pct": None, "status": "not_selected", "source": REFERENCE["source"],
        "source_sha256": REFERENCE["source_sha256"], "reference_sha256": REFERENCE_SHA256,
        "note": "No GAEZ topsoil reference selected.",
    }
    if mode is None:
        return None, evidence
    system, level = mode.split("_")
    table_system = "rainfed" if system == "sprinkler" else system
    row = REFERENCE["rows"].get(table_system, {}).get(crop)
    evidence.update(input_level=level, water_system=system, table=REFERENCE["sheets"].get(table_system))
    if row is None:
        evidence.update(status="unsupported", note="No verified crop/system row.")
        return None, evidence
    if water is None or (water == 0) != (system == "rainfed"):
        evidence.update(status="inapplicable", note="Water system and irrigation amount do not match.")
        return None, evidence
    value = _mean(report, "cfvo", 100)
    bounds = row["cfvo"]
    evidence.update(value=value, unit="vol%", thresholds=bounds, row=row["row"],
                    gaez_crop=row["gaez_crop"], columns_1_based=REFERENCE["columns_1_based"]["cfvo"])
    # Explicit upper limits in the published appendix. 999 is an unused class,
    # not a percentage. Use the workbook over inconsistent narrative examples.
    rating = next((rating for limit, rating in zip(bounds, REFERENCE["rating_pct"], strict=True)
                   if limit != 999 and value is not None and value <= limit), None)
    if rating is None:
        evidence.update(status="missing", note="No complete 0–30 cm coarse-fragment estimate. This optional constraint cannot be evaluated.")
        return None, evidence
    evidence.update(status="scored", rating_pct=rating,
                    note="One topsoil coarse-fragment constraint shared by SQ3/SQ7. Neither complete soil quality is calculated.")
    return rating / 100, evidence
