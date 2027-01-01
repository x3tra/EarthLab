"""Read SoilGrids topsoil fertility indicators with strict depth and unit checks."""

from math import isfinite

FAO_SOURCE = "https://www.fao.org/fileadmin/user_upload/gaez/docs/GAEZ_Model_Documentation.pdf"
SOILGRIDS_SOURCE = "https://isric.org/explore/soilgrids"
TOPSOIL = {"0-5": 5, "5-15": 10, "15-30": 15}
VERY_LOW_CARBON_G_KG = 2.0


def topsoil_mean(report, prop, unit):
    """Average by layer thickness over 0–30 cm if all three layers cover the field."""
    values = {}
    for layer in (report.get("soil") or {}).get("layers", []):
        depth = layer.get("depth_cm")
        if layer.get("property") != prop or depth not in TOPSOIL:
            continue
        value = layer.get("mean")
        coverage = layer.get("valid_field_fraction")
        if (depth in values or layer.get("unit") != unit
                or type(value) not in (int, float) or not isfinite(value)
                or not 0 <= value <= 1000
                or type(coverage) not in (int, float) or not 0.999999 <= coverage <= 1):
            return None
        values[depth] = value
    if values.keys() != TOPSOIL.keys():
        return None
    return sum(values[depth] * thickness for depth, thickness in TOPSOIL.items()) / 30


def indicators(report):
    """Describe nutrient context without deriving plant-available N, P or K."""
    carbon = topsoil_mean(report, "soc", "g/kg organic carbon")
    nitrogen = topsoil_mean(report, "nitrogen", "g/kg total nitrogen")
    return {
        "depth_cm": [0, 30],
        "organic_carbon_g_kg": round(carbon, 3) if carbon is not None else None,
        "very_low_organic_carbon": carbon < VERY_LOW_CARBON_G_KG if carbon is not None else None,
        "total_nitrogen_g_kg": round(nitrogen, 3) if nitrogen is not None else None,
    }
