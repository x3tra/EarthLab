"""Generate the M3 field input record from a GeoJSON boundary and season dates."""

import argparse
import json
from datetime import date
from math import isfinite
from pathlib import Path

from pyproj import Geod
from shapely.geometry import Polygon, shape
from shapely.geometry.polygon import orient

from earthlab.soil import soil_summary

GEOD = Geod(ellps="WGS84")


def area_hectares(polygon: Polygon) -> float:
    """Compute ellipsoidal area with interior rings subtracted."""
    return abs(GEOD.geometry_area_perimeter(orient(polygon, sign=1))[0]) / 10000


def field_record(boundary, start: date, end: date, irrigation_m3_ha=None):
    """Validate a pilot polygon and return reproducible, JSON-compatible inputs."""
    if not isinstance(boundary, dict):
        raise TypeError("Expected a GeoJSON Polygon or Feature.")
    geometry = (
        boundary.get("geometry") if boundary.get("type") == "Feature" else boundary
    )
    if not isinstance(geometry, dict) or geometry.get("type") != "Polygon":
        raise ValueError("Expected a GeoJSON Polygon.")
    if "crs" in boundary or "crs" in geometry:
        raise ValueError("Use RFC 7946 longitude/latitude without a legacy CRS.")
    rings = geometry.get("coordinates")
    if not isinstance(rings, list) or not rings:
        raise ValueError("Provide a polygon with a closed exterior ring.")
    for ring in rings:
        if not isinstance(ring, list) or len(ring) < 4 or ring[0] != ring[-1]:
            raise ValueError("Each ring must be closed with at least three corners.")
        for point in ring:
            if (
                not isinstance(point, list)
                or len(point) != 2
                or any(type(v) not in (int, float) for v in point)
                or not (55 <= point[0] <= 74 and 37 <= point[1] <= 46)
            ):
                raise ValueError(
                    "Expected longitude, latitude in the planner's pilot envelope."
                )
    polygon = Polygon(rings[0], rings[1:])
    if not polygon.is_valid:
        raise ValueError("Invalid polygon topology.")
    ha = area_hectares(polygon)
    if not 0.01 <= ha <= 10000:
        raise ValueError("Choose a field between 0.01 and 10,000 ha.")
    if end < start:
        raise ValueError("Season end precedes start.")
    if irrigation_m3_ha is not None and (
        type(irrigation_m3_ha) not in (float, int)
        or not isfinite(irrigation_m3_ha)
        or irrigation_m3_ha < 0
    ):
        raise ValueError("Supply must be finite and nonnegative.")
    return {
        "schema": "earthlab.field-input.v1",
        "boundary": boundary,
        "crs": "OGC:CRS84",
        "area_ha": ha,
        "area_method": "WGS84 ellipsoidal polygon area, holes subtracted",
        "season_start": start.isoformat(),
        "season_end": end.isoformat(),
        "irrigation_m3_ha": irrigation_m3_ha,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boundary", type=Path)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("--irrigation-m3-ha", type=float)
    parser.add_argument(
        "--soil", action="store_true", help="Include cached pilot SoilGrids summaries."
    )
    args = parser.parse_args()
    try:
        record = field_record(
            json.loads(args.boundary.read_text()),
            args.start,
            args.end,
            args.irrigation_m3_ha,
        )
        if args.soil:
            boundary = record["boundary"]
            geometry = (
                boundary["geometry"] if boundary["type"] == "Feature" else boundary
            )
            snapshot = Path(__file__).resolve().parents[2] / "pilot/snapshot"
            record["schema"] = "earthlab.field-report.v1"
            record["soil"] = soil_summary(shape(geometry), snapshot)
    except (TypeError, ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(record, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
