"""Build the single offline Urgench example from the archived source snapshot."""

import hashlib
import json
from datetime import date
from pathlib import Path

from shapely.geometry import shape

from earthlab.field_report import field_record
from earthlab.indicators import regional_classes
from earthlab.soil import soil_summary
from earthlab.weather import summarize_weather

ROOT = Path(__file__).resolve().parent


def build():
    data = ROOT / "snapshot"
    boundary = json.loads((ROOT / "window.geojson").read_text())
    report = field_record(boundary, date(2024, 10, 1), date(2025, 9, 30))
    report["schema"] = "earthlab.field-report.v1"
    report["soil"] = soil_summary(shape(report["boundary"]["geometry"]), data)
    annual = ROOT / "annual"
    raw = (annual / "weather.json").read_bytes()
    weather = json.loads(raw)
    manifest = json.loads((data / "manifest.json").read_text())
    report["weather"] = {
        "data": weather,
        **summarize_weather(
            weather,
            date.fromisoformat(report["season_start"]),
            date.fromisoformat(report["season_end"]),
        ),
        "url": manifest["urls"]["weather.json"].replace("06-30", "09-30"),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    report["surface"] = json.loads((annual / "surface.json").read_text())
    report["sample_inputs"] = {"water": 4500, "budget": 150000000, "salinity": 3.5}
    report["sample_input_units"] = {
        "water": "m³/ha per season",
        "budget": "UZS per field",
        "salinity": "ECe dS/m",
    }
    report["land_cover"] = "Cropland"
    report["gaez"] = regional_classes(shape(boundary["geometry"]).centroid)
    for key, filename in (("vegetation", "vegetation.json"), ("sentinel2", "sentinel2.json")):
        path = ROOT / "indices_c1" / filename
        if path.exists():
            report[key] = json.loads(path.read_text())
    if "vegetation" in report:
        report["vegetation"].update(complete=False, coverage_end="2025-06-30")
    return report


if __name__ == "__main__":
    (ROOT.parents[1] / "pilot/urgench-example.json").write_text(
        json.dumps(build(), indent=2) + "\n"
    )
