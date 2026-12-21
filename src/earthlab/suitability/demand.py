"""Historical gross crop water demand using radiation ETo and a staged FAO Kc curve."""

from datetime import date
from math import isfinite

RADIATION = "shortwave_radiation_sum_era5"
# FAO-56 tables 11–12. Scale stage lengths to the assumed scenario duration.
CURVES = {
    "Barley": ((40, 60, 60, 40), (0.30, 1.15, 0.25)),
    "Wheat": ((30, 140, 40, 30), (0.40, 1.15, 0.25)),
    "Onion": ((15, 25, 70, 40), (0.70, 1.05, 0.75)),
    "Potato": ((25, 30, 30, 30), (0.50, 1.15, 0.75)),
}


def radiation_days(surface):
    """Read a dated radiation series only with matching units and unique dates."""
    try:
        if surface["daily_units"][RADIATION] != "MJ/m²":
            return {}
        daily = surface["daily"]
        dates = [date.fromisoformat(value) for value in daily["time"]]
        if len(dates) != len(set(dates)):
            return {}
        return dict(zip(dates, daily[RADIATION], strict=True))
    except (KeyError, TypeError, ValueError):
        return {}


def crop_demand(crop, days, radiation, weather, shift):
    if crop not in CURVES or not radiation:
        return None
    stages, coefficients = CURVES[crop]
    initial, development, middle, late = stages
    first, peak, last = coefficients
    total = 0.0
    for offset, day in enumerate(days):
        rs = radiation.get(day)
        temp = weather.get(day, (None, None))[0]
        if type(rs) not in (int, float) or not isfinite(rs) or rs < 0 or temp is None:
            return None
        position = (offset + 0.5) * sum(stages) / len(days)
        progress = min(1, max(0, (position - initial) / development))
        maturity = max(0, (position - initial - development - middle) / late)
        kc = first + (peak - first) * progress + (last - peak) * maturity
        total += kc * 0.0135 * 0.408 * rs * max(0, temp + shift + 17.8)
    return total if total > 0 else None
