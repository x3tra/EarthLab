"""Serve the exploratory field planner and sample crop comparison.

Start from the repository root with::

    uv run --frozen uvicorn earthlab.prototype:app --port 8015

GET /demo opens the optional single-file Urgench example. POST /area checks
a WGS84 polygon and returns hectares. POST /compare evaluates sample water,
salinity and budget inputs. Crop thresholds and financial inputs are fictional
examples and must not be used as agricultural recommendations.
"""

import json
import os
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from shapely.geometry import Polygon

from earthlab.collection import collect, field_key
from earthlab.field_report import area_hectares, field_record
from earthlab.weather import summarize_weather

WEB = Path(__file__).with_name("web")
PROJECT = Path(__file__).resolve().parents[2]
EXAMPLE = PROJECT / "pilot/urgench-example.json"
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
    if not EXAMPLE.is_file():
        raise HTTPException(404, "The optional Urgench example is not installed.")
    example = json.loads(EXAMPLE.read_text())
    return {
        "name": "Urgench pilot field",
        "pilot_example": True,
        "points": example["boundary"]["geometry"]["coordinates"][0][:-1],
        "season": example["season_start"][:4],
        "ha": example["area_ha"],
        **example["sample_inputs"],
        "snapshot": {
            **snapshot(example["soil"], example["weather"], example),
            "land_cover": example["land_cover"],
        },
    }


def snapshot(soil, weather, record):
    top = next(
        (
            v["mean"]
            for v in (soil or {}).get("layers", [])
            if v["property"] == "phh2o" and v["depth_cm"] == "0-5"
        ),
        None,
    )
    seasonal = {}
    if weather:
        seasonal = summarize_weather(
            weather["data"],
            date.fromisoformat(record["season_start"]),
            date.fromisoformat(record["season_end"]),
        )["seasonal"]
    temperature = seasonal.get("mean_temperature_c")
    rain = seasonal.get("precipitation_mm")
    return {
        "ph": round(top, 2) if top is not None else None,
        "temp": round(temperature, 1) if temperature is not None else None,
        "rain": round(rain) if rain is not None else None,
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
    pilot_example: bool = False
    salinity_method: Literal["saturated_paste_extract", "unknown"] | None = None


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
    example = {}
    if plan.pilot_example and EXAMPLE.is_file():
        candidate = json.loads(EXAMPLE.read_text())
        if (
            candidate["boundary"]["geometry"] == boundary
            and candidate["season_start"] == report["season_start"]
        ):
            example = candidate
    missing = []
    if plan.salinity is None or plan.salinity_method != "saturated_paste_extract":
        missing.append("Measured soil ECe from a saturated paste extract.")
    if plan.water is None:
        missing.append("Available seasonal irrigation supply in m³/ha.")
    report.update(
        missing_field_evidence=missing,
        salinity_method=plan.salinity_method if plan.salinity is not None else None,
        schema="earthlab.planner-export.v1",
        budget_uzs=plan.budget,
        salinity_ece_ds_m=plan.salinity,
        soil=example["soil"] if example else stored_source(plan, "soil"),
        weather=example["weather"] if example else stored_source(plan, "weather"),
        input_scope="illustrative pilot"
        if example
        else "user-provided planning inputs",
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


def cache_root():
    root = (
        PROJECT / os.environ.get("EARTHLAB_FIELD_CACHE", "environmental_data/fields")
    ).resolve()
    if PROJECT not in root.parents:
        raise HTTPException(500, "The field cache must be inside the project.")
    return root


def record_for(plan):
    area(plan)
    ring = [list(point) for point in plan.points]
    year = int(plan.season)
    return field_record(
        {"type": "Polygon", "coordinates": [[*ring, ring[0]]]},
        date(year, 10, 1),
        date(year + 1, 6, 30),
    )


def stored_source(plan, source):
    path = cache_root() / field_key(record_for(plan)) / f"{source}.json"
    return json.loads(path.read_text()) if path.is_file() else None


@app.post("/field-data")
def collect_field(plan: CollectionInput):
    record = record_for(plan)
    status = collect(record, cache_root())
    weather = stored_source(plan, "weather")
    return {
        **status,
        "snapshot": snapshot(stored_source(plan, "soil"), weather, record),
    }
