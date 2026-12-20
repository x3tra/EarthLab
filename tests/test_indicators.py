"""Check MODIS scale, quality flags, missing composites and real GAEZ windows."""

import json
from datetime import date

from shapely.geometry import Point

from earthlab.indicators import regional_classes, vegetation


def test_composite_quality():
    rows = []
    for day, quality in [("2024-01-01", 0), ("2024-01-17", 1)]:
        for band, raw in [
            ("pixel_reliability", quality),
            ("NDVI", 5320),
            ("EVI", -3000),
        ]:
            rows.append(
                {"calendar_date": day, "band": "250m_16_days_" + band, "data": [raw]}
            )
    payload = json.dumps({"nrows": 1, "ncols": 1, "subset": rows}).encode()
    result = vegetation(
        Point(60.5, 41.56), date(2024, 1, 1), date(2024, 2, 10), lambda _: payload
    )
    assert not result["complete"] and result["expected_composites"] == 3
    first, second = result["observations"]
    assert first["ndvi"] == 0.532 and first["evi"] is None
    assert second["ndvi"] is None


def test_regional_reference():
    result = regional_classes(Point(60.5, 41.56))
    assert len(result["layers"]) == 15
    assert result["layers"]["Potato"]["raw_class_code"] == 4
    assert "Sesame" not in result["layers"]
