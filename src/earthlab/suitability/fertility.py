"""Diagnostic SoilGrids estimates for the upper 30 cm of soil."""

from math import isfinite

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
