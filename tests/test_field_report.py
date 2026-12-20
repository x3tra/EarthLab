"""Check pilot input validation, area and retention of field observations."""

import json
from datetime import date
from pathlib import Path

import pytest

from earthlab.field_report import field_record

DAY = date(2024, 10, 1)


def pilot():
    return json.loads((Path(__file__).parents[1] / "research/urgench/window.geojson").read_text())


def test_reference_area_and_unknown_supply():
    boundary = pilot()
    report = field_record(boundary, DAY, DAY)
    # Local rectangle roughly 334 m east-west by 444 m north-south.
    assert report["area_ha"] == pytest.approx(14.83, abs=0.05)
    assert report["boundary"] == boundary
    assert report["irrigation_m3_ha"] is None


def test_hole_with_same_winding_as_exterior():
    boundary = pilot()
    rings = boundary["geometry"]["coordinates"]
    rings.append([[(x + 60.5) / 2, (y + 41.56) / 2] for x, y in rings[0]])
    report = field_record(boundary, DAY, DAY, 0)
    assert report["area_ha"] == pytest.approx(14.83 * 0.75, abs=0.05)
    assert report["irrigation_m3_ha"] == 0


@pytest.mark.parametrize(
    "case", ["open", "swapped", "crossing", "crs", "dates", "supply"]
)
def test_invalid_input(case):
    boundary = pilot()
    ring = boundary["geometry"]["coordinates"][0]
    if case == "open":
        ring.pop()
    if case == "swapped":
        ring[0] = ring[-1] = ring[0][::-1]
    if case == "crossing":
        ring[1], ring[2] = ring[2], ring[1]
    if case == "crs":
        boundary["crs"] = {"name": "EPSG:3857"}
    with pytest.raises(ValueError):
        field_record(
            boundary,
            DAY,
            date(2023, 1, 1) if case == "dates" else DAY,
            float("nan") if case == "supply" else None,
        )
