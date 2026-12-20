"""Serve the exploratory field planner and sample crop comparison.

Start from the repository root with::

    uv run --frozen uvicorn earthlab.prototype:app --port 8015

GET /demo reads the saved Urgench polygon and GIS snapshot. POST /area checks
a WGS84 polygon and returns hectares. POST /compare evaluates sample water,
salinity and budget inputs. Crop thresholds and financial inputs are fictional
examples and must not be used as agricultural recommendations.
"""

import json
import os
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

import rasterio
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from shapely.geometry import Polygon

from earthlab.collection import collect
from earthlab.field_report import area_hectares, field_record
from earthlab.soil import soil_summary

WEB = Path(__file__).with_name("web")
PILOT = Path(__file__).resolve().parents[2] / "pilot"
app = FastAPI(title="EarthLab prototype")
app.mount("/static", StaticFiles(directory=WEB), name="static")
Longitude = Annotated[float, Field(ge=55, le=74)]
Latitude = Annotated[float, Field(ge=37, le=46)]


class Boundary(BaseModel):
    points: list[tuple[Longitude, Latitude]] = Field(min_length=3, max_length=200)


class Plan(Boundary):
    season: Literal["2024", "2025", "2026"]
    water: int = Field(ge=0, le=100000)
    budget: int = Field(ge=0, le=10**15)
    salinity: float | None = Field(default=None, ge=0, le=100)


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


@app.post("/area")
def area(field: Boundary):
    polygon = Polygon(field.points)
    hectares = area_hectares(polygon)
    if not polygon.is_valid or len(set(field.points)) != len(field.points):
        raise HTTPException(422, "Use separate corners and avoid crossing edges.")
    if not 0.01 <= hectares <= 10000:
        raise HTTPException(422, "Choose a field between 0.01 and 10,000 ha.")
    return {"ha": hectares}


@app.get("/demo")
def demo():
    points = json.loads((PILOT / "window.geojson").read_text())["geometry"][
        "coordinates"
    ][0][:-1]
    plan = Plan(
        points=points, season="2024", water=4500, budget=150000000, salinity=3.5
    )
    data = PILOT / "snapshot"
    weather = json.loads((data / "weather.json").read_text())["daily"]
    center = Polygon(points).centroid.coords[0]
    with rasterio.open(data / "phh2o_0-5cm_mean.tif") as src:
        ph = int(next(src.sample([center]))[0])
    return {
        "name": "Urgench pilot field",
        **plan.model_dump(),
        **area(plan),
        "snapshot": {
            "ph": ph / 10 if ph > 0 else None,
            "rain": round(sum(weather["precipitation_sum_era5"])),
            "temp": round(
                sum(weather["temperature_2m_mean_era5_land"]) / len(weather["time"]), 1
            ),
        },
    }


# Name, water m³/ha, ECe ceiling dS/m, t/ha, UZS/t, variable UZS/ha.
EXAMPLES = [
    ("Winter wheat", 4200, 5, 5, 3200000, 11000000),
    ("Winter barley", 3400, 7, 4, 2900000, 8000000),
]


@app.post("/compare")
def compare(plan: Plan):
    ha = area(plan)["ha"]
    crops = []
    for name, water, limit, tonnes, price, cost in EXAMPLES:
        cash = round(ha * cost)
        reasons = []
        if plan.water < water:
            reasons.append("Insufficient irrigation")
        if plan.salinity is not None and plan.salinity > limit:
            reasons.append("Salinity above sample limit")
        if plan.salinity is None:
            reasons.append("Measure root-zone salinity (ECe)")
        crops.append(
            {
                "name": name,
                "water": water,
                "limit": limit,
                "tonnes": tonnes,
                "price": price,
                "cash": cash,
                "cost": cost,
                "affordable": cash <= plan.budget,
                "reasons": reasons,
                "suitable": not reasons,
                "missing": plan.salinity is None,
            }
        )
    return {"ha": ha, "crops": crops}


class ExportPlan(Boundary):
    season: Literal["2024", "2025", "2026"]
    water: int | None = Field(default=None, ge=0, le=100000)
    budget: int | None = Field(default=None, ge=0, le=10**15)
    salinity: float | None = Field(default=None, ge=0, le=100)


@app.post("/field-export")
def export_field(plan: ExportPlan):
    """Export the selected polygon and current inputs, including incomplete plans."""
    area(plan)
    ring = [list(point) for point in plan.points]
    boundary = {"type": "Polygon", "coordinates": [[*ring, ring[0]]]}
    year = int(plan.season)
    report = field_record(
        boundary, date(year, 10, 1), date(year + 1, 6, 30), plan.water
    )
    report.update(
        schema="earthlab.planner-export.v1",
        budget_uzs=plan.budget,
        salinity_ece_ds_m=plan.salinity,
        soil=soil_summary(Polygon(ring), PILOT / "snapshot"),
        sample_comparison=None,
    )
    if plan.water is not None and plan.budget is not None:
        report["sample_comparison"] = {
            "description": "Fictional wheat and barley scenarios using the planner inputs. SoilGrids predictions do not determine eligibility.",
            "units": {
                "water": "m³/ha",
                "limit": "ECe dS/m",
                "tonnes": "t/ha",
                "price": "UZS/t",
                "cost": "UZS/ha",
                "cash": "UZS per field",
            },
            **compare(Plan(**plan.model_dump())),
        }
    return report


class CollectionInput(Boundary):
    season: Literal["2024", "2025", "2026"]


@app.post("/field-data")
def collect_field(plan: CollectionInput):
    """Persist field and season GIS inputs independently of editable farm inputs."""
    area(plan)
    ring = [list(point) for point in plan.points]
    year = int(plan.season)
    record = field_record(
        {"type": "Polygon", "coordinates": [[*ring, ring[0]]]},
        date(year, 10, 1),
        date(year + 1, 6, 30),
    )
    project = PILOT.parent.resolve()
    root = (project / os.environ.get("EARTHLAB_FIELD_CACHE", ".earthlab-fields")).resolve()
    if project not in root.parents:
        raise HTTPException(500, "The field cache must be inside the project.")
    return collect(record, PILOT / "snapshot", root)
