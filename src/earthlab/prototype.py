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
import subprocess
from datetime import date
from importlib.metadata import version
from pathlib import Path
from typing import Annotated, Literal, get_args

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, TypeAdapter, ValidationError, field_validator
from shapely.geometry import Polygon, shape

from earthlab import gaez_v5, land_cover, salinity_gis
from earthlab.collection import collect, field_key, soil_batch
from earthlab.field_report import area_hectares, field_record
from earthlab.prices import PRICE_TABLE, price_rows, reference_economics
from earthlab.suitability import (
    RULES,
    analyze,
    climate_factors,
    direct_field_factors,
    gaps,
    weather_data,
    window,
)
from earthlab.suitability.demand import radiation_days
from earthlab.suitability.fertility import FERTILITY_FACTOR, FRAGMENT_FACTOR, FertilityMode
from earthlab.suitability.scenario import (
    Scenario,
    ScenarioGroup,
    ScenarioInput,
    scenario_adjustments,
)
from earthlab.weather import summarize_weather

Season = Literal["2024", "2025", "2026"]

WEB = Path(__file__).with_name("web")
PROJECT = Path(__file__).resolve().parents[2]
EXAMPLE = PROJECT / "pilot/urgench-example.json"
app = FastAPI(title="EarthLab prototype")
app.mount("/static", StaticFiles(directory=WEB), name="static")
Longitude = Annotated[float, Field(ge=55, le=74)]
Latitude = Annotated[float, Field(ge=37, le=46)]


@app.get("/prices")
def price_page():
    return FileResponse(WEB / "prices.html")


@app.get("/prices/data")
def price_data():
    return price_rows()


@app.get("/prices/download")
def download_prices():
    return FileResponse(PRICE_TABLE, media_type="text/csv", filename=PRICE_TABLE.name)


def site_version():
    """Return the local Git revision currently served by this process."""
    try:
        revision = subprocess.run(
            ["git", "-C", str(PROJECT), "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        revision = "unknown"
    try:
        dirty = subprocess.run(
            ["git", "-C", str(PROJECT), "status", "--porcelain"],
            check=False,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except OSError:
        return revision
    return revision + ("-dirty" if dirty else "")


class Boundary(BaseModel):
    points: list[tuple[Longitude, Latitude]] = Field(min_length=3, max_length=200)


CATALOG = json.loads((PROJECT / "data/crop_catalog/index.json").read_text())
CROP_NAMES = {entry["crop"] for entry in CATALOG}


@app.get("/crop-options")
def crop_options():
    options = []
    for entry in CATALOG:
        crop = entry["crop"]
        missing = gaps(RULES.get(crop, {}))
        options.append(
            {
                "crop": crop,
                "variety": entry["variety"],
                "ready": not missing,
                "missing": missing,
            }
        )
    return options


@app.get("/api/version")
def api_version():
    return {"version": version("earthlab"), "revision": site_version()}


class CropSelection(Boundary):
    selected_crops: list[str] = Field(
        default_factory=lambda: ["Wheat", "Barley"], max_length=len(CATALOG)
    )

    @field_validator("selected_crops")
    @classmethod
    def known_crops(cls, values):
        if len(set(values)) != len(values) or set(values) - CROP_NAMES:
            raise ValueError("Choose distinct crops from the catalogue.")
        return values


class Plan(CropSelection):
    season: Season
    water: int = Field(ge=0, le=100000)
    budget: int = Field(ge=0, le=10**15)
    salinity: float | None = Field(default=None, ge=0, le=100)


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


@app.get("/regional-market-prices.csv", response_class=FileResponse)
def regional_market_prices():
    """Download SIAT regional market prices with December CPI adjustments."""
    path = PROJECT / "data/economics/regional-market-prices.csv"
    return FileResponse(path, media_type="text/csv", filename=path.name)


def area(field: Boundary):
    polygon = Polygon(field.points)
    hectares = area_hectares(polygon)
    if not polygon.is_valid or len(set(field.points)) != len(field.points):
        raise HTTPException(422, "Use separate corners and avoid crossing edges.")
    if not 0.01 <= hectares <= 10000:
        raise HTTPException(422, "Choose a field between 0.01 and 10,000 ha.")
    return {"ha": hectares}


@app.post("/area")
def describe_area(field: Boundary):
    size = area(field)
    boundary = Polygon(field.points).__geo_interface__
    return size | {"salinity_gis": gis_salinity(boundary)}


def gis_salinity(boundary, folder=None):
    if folder is not None and not folder.is_symlink():
        path = folder / salinity_gis.FILENAME
        try:
            if not path.is_symlink():
                return json.loads(path.read_text())
        except FileNotFoundError:
            pass
    return salinity_gis.summarize(boundary, salinity_gis.RASTER)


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


def snapshot(soil, weather, record, folder=None):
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
        "salinity_gis": gis_salinity(record["boundary"], folder),
    }


# Name, water m³/ha, ECe ceiling dS/m, t/ha, variable UZS/ha.
# These are fictional economics demo values, not field evidence or recommendations.
EXAMPLES = [
    ("Winter wheat", 4200, 5, 5, 11000000),
    ("Winter barley", 3400, 7, 4, 8000000),
    ("Onion", 450, 1.2, 25, 22000000),
    ("Potato", 4200, 1.7, 20, 18000000),
]
ECONOMICS = {
    name.removeprefix("Winter ").capitalize(): (tonnes, cost)
    for name, _water, _limit, tonnes, cost in EXAMPLES
}


def matches_boundary(plan, geometry):
    """Compare field footprints independently of vertex order and winding."""
    return Polygon(plan.points).equals(shape(geometry))


def harvest_prices(plan, folder=None):
    """Select harvest-month benchmarks for the pilot or the national market."""
    pilot = json.loads(EXAMPLE.read_text()) if EXAMPLE.is_file() else {}
    local = bool(pilot) and matches_boundary(plan, pilot["boundary"]["geometry"])
    observations = price_rows(folder)
    result = {}
    for crop in plan.selected_crops:
        calendar = RULES.get(crop, {}).get("calendar")
        if not calendar:
            continue
        _, harvest = window(int(plan.season), calendar)
        matches = [row for row in observations if row["crop"] == crop.lower().replace(" ", "_")
                   and int(row["sale_month"]) == harvest.month and row["base_uzs_t"]]
        for source in (["SIAT_3783", "FAOSTAT", "WHOLESALE_SNAPSHOT"] if local else ["FAOSTAT", "WHOLESALE_SNAPSHOT"]):
            match = next((row for row in matches if row["source"] == source), None)
            if match:
                result[crop] = match
                break
    return result


def with_reference_economics(report, plan, folder=None):
    """Attach historical case budgets, price benchmarks and market quotes."""
    ha = area(plan)["ha"]
    benchmarks = harvest_prices(plan, folder)
    references = reference_economics(folder)
    for row in report.get("crops", []):
        crop = row["crop"]
        benchmark = benchmarks.get(crop)
        row["price_benchmark"] = benchmark
        row["market_quotes"] = references["market_quotes"].get(crop, [])
        row["yield_trial"] = references.get("yield_trials", {}).get(crop)
        budget = references["budgets"].get(crop)
        if budget:
            tonnes = budget["tonnes_ha"]
            cost = budget["cost_uzs_ha"]
            price = budget["revenue_uzs_ha"] / tonnes
        elif crop in ECONOMICS and benchmark is not None:
            tonnes, cost = ECONOMICS[crop]
            price = float(benchmark["base_uzs_t"])
        else:
            continue
        cash = round(ha * cost)
        revenue = round(ha * tonnes * price)
        downside_tonnes = tonnes * 0.75
        downside_revenue = round(ha * downside_tonnes * price * 0.8)
        row["economics"] = {
            "fictional": budget is None,
            "source": budget["source"] if budget else None,
            "url": budget["url"] if budget else None,
            "tonnes_ha": tonnes,
            "price_uzs_t": price,
            "cost_uzs_ha": cost,
            "cash_cost_uzs": cash,
            "base_revenue_uzs": revenue,
            "base_gross_margin_uzs": revenue - cash,
            "downside_tonnes_ha": downside_tonnes,
            "yield_loss_ha": round(tonnes - downside_tonnes, 2),
            "yield_loss_field": round(ha * (tonnes - downside_tonnes), 2),
            "downside_revenue_uzs": downside_revenue,
            "revenue_loss_uzs": revenue - downside_revenue,
            "downside_gross_margin_uzs": downside_revenue - cash,
        }
    return report


@app.post("/compare")
def compare(plan: Plan):
    ha = area(plan)["ha"]
    crops = []
    benchmarks = harvest_prices(plan)
    for name, water, limit, tonnes, cost in EXAMPLES:
        benchmark = benchmarks.get(name.removeprefix("Winter ").capitalize())
        if benchmark is None:
            continue
        cash = round(ha * cost)
        price = float(benchmark["base_uzs_t"])
        base_revenue = round(ha * tonnes * price)
        downside_tonnes = round(tonnes * 0.75, 2)
        downside_price = round(price * 0.8)
        downside_revenue = round(ha * downside_tonnes * downside_price)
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
                "price_benchmark": benchmark,
                "cash": cash,
                "cost": cost,
                "base_revenue": base_revenue,
                "base_gross_margin": base_revenue - cash,
                "downside_yield_t_ha": downside_tonnes,
                "downside_yield_loss_t_ha": round(tonnes - downside_tonnes, 2),
                "downside_yield_loss_t_field": round(
                    ha * (tonnes - downside_tonnes), 2
                ),
                "downside_revenue": downside_revenue,
                "downside_revenue_loss": base_revenue - downside_revenue,
                "downside_gross_margin": downside_revenue - cash,
                "affordable": cash <= plan.budget,
                "reasons": reasons,
                "suitable": not reasons,
                "missing": plan.salinity is None,
            }
        )
    return {
        "ha": ha,
        "crops": crops,
        "insufficient_evidence": [
            c for c in plan.selected_crops if c not in benchmarks or c not in ECONOMICS
        ],
    }


class ExportPlan(CropSelection):
    season: Season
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
        boundary, date(year, 10, 1), date(year + 1, 9, 30), plan.water
    )
    example = {}
    if plan.pilot_example and EXAMPLE.is_file():
        candidate = json.loads(EXAMPLE.read_text())
        if (
            matches_boundary(plan, candidate["boundary"]["geometry"])
            and candidate["season_start"] == report["season_start"]
        ):
            example = candidate
    missing = []
    if plan.salinity is None or plan.salinity_method != "saturated_paste_extract":
        missing.append("Measured soil ECe from a saturated paste extract.")
    if plan.water is None:
        missing.append("Available seasonal irrigation supply in m³/ha.")
    report.update(
        vegetation=example.get("vegetation")
        if example
        else stored_source(plan, "vegetation"),
        gaez=example.get("gaez") if example else stored_source(plan, "gaez"),
        gaez_soil_qualities=stored_source(plan, "gaez-soil-qualities"),
        sentinel2=example.get("sentinel2") if example else None,
        selected_crops=plan.selected_crops,
        missing_field_evidence=missing,
        salinity_method=plan.salinity_method if plan.salinity is not None else None,
        salinity_gis=gis_salinity(boundary, cache_root() / field_key(record_for(plan))),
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
            "description": "Fictional crop scenarios using the planner inputs. SoilGrids predictions do not determine eligibility.",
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
    season: Season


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
        date(year + 1, 9, 30),
    )


def stored_source(plan, source):
    path = cache_root() / field_key(record_for(plan)) / f"{source}.json"
    return json.loads(path.read_text()) if path.is_file() else None


class GaezV5Plan(CropSelection):
    mode: gaez_v5.Mode


@app.post("/gaez-v5")
def official_gaez_v5(plan: GaezV5Plan):
    """Independent, explicitly selected GAEZ historical scenario; never re-score EarthLab."""
    area(plan)
    if not plan.selected_crops:
        raise HTTPException(422, "Select at least one crop.")
    ring = [list(point) for point in plan.points]
    boundary = {"type": "Polygon", "coordinates": [[*ring, ring[0]]]}
    return gaez_v5.analyze(boundary, plan.selected_crops, plan.mode)


class ScreeningPlan(CropSelection):
    fertility_mode: FertilityMode | None = None
    rain_only: bool = False
    season: Season
    pilot_example: bool = False
    irrigation_m3_ha: int | None = Field(default=None, ge=0, le=100000)
    scenario: ScenarioInput | None = None
    salinity: float | None = Field(default=None, ge=0, le=100)
    salinity_method: Literal["saturated_paste_extract", "unknown"] | None = None


@app.post("/suitability")
def suitability(plan: ScreeningPlan):
    """Use the matching field and season only, never fictional demo inputs."""
    if not plan.selected_crops or any(
        gaps(RULES.get(crop, {})) for crop in plan.selected_crops
    ):
        raise HTTPException(
            422, "Select at least one crop and include only ready crops."
        )
    record = record_for(plan)
    folder = cache_root() / field_key(record)
    salinity = {
        "salinity_ece_ds_m": plan.salinity,
        "salinity_method": plan.salinity_method,
        "salinity_gis": gis_salinity(record["boundary"], folder),
        "gaez_soil_qualities": stored_source(plan, "gaez-soil-qualities"),
    }
    if plan.pilot_example and EXAMPLE.is_file():
        pilot = json.loads(EXAMPLE.read_text())
        if (
            matches_boundary(plan, pilot["boundary"]["geometry"])
            and pilot["season_start"] == record["season_start"]
        ):
            report = analyze(
                pilot | salinity, plan.selected_crops, plan.irrigation_m3_ha,
                plan.scenario, rain_only=plan.rain_only, fertility_mode=plan.fertility_mode
            )
            return with_reference_economics(report, plan)
    for source in ("soil", "weather", "vegetation", "surface"):
        record[source] = stored_source(plan, source)
    from earthlab.sentinel import cached_observations

    record["sentinel2"] = {"observations": cached_observations(folder)}
    record.update(salinity)
    report = analyze(
        record, plan.selected_crops, plan.irrigation_m3_ha,
        plan.scenario, rain_only=plan.rain_only, fertility_mode=plan.fertility_mode
    )
    return with_reference_economics(report, plan, folder)


@app.post("/field-data")
def collect_field(plan: CollectionInput):
    record = record_for(plan)
    root = cache_root()
    status = collect(record, root)
    weather = stored_source(plan, "weather")
    folder = root / field_key(record)
    return {
        **status,
        "snapshot": snapshot(stored_source(plan, "soil"), weather, record, folder),
    }


class DownloadInput(Boundary):
    season: Season | None = None
    name: str = Field(min_length=1, max_length=48)

    @field_validator("name", mode="before")
    @classmethod
    def trim_name(cls, value):
        return value.strip() if isinstance(value, str) else value


@app.post("/downloads")
def start_download(plan: DownloadInput):
    from earthlab import downloads
    root = cache_root()

    fetch = soil_batch() if plan.season is None else None

    def start_season(record):
        key = field_key(record)
        job = downloads.start(root, key, record, name=plan.name, soil_fetch=fetch)
        state = job.state
        return {"field_id": key, "state": state, **downloads.archive_info(record, state)}

    if plan.season is not None:
        return start_season(record_for(plan))
    return {
        season: start_season(record)
        for season, record in download_records(plan).items()
    }


def download_records(boundary):
    return {
        season: record_for(CollectionInput(points=boundary.points, season=season))
        for season in get_args(Season)
    }


@app.post("/downloads/status")
def download_status(boundary: Boundary):
    from earthlab import downloads

    root = cache_root()
    statuses = {}
    for season, record in download_records(boundary).items():
        key = field_key(record)
        state = downloads.state_for(root, key)
        statuses[season] = {
            "field_id": key,
            "state": state,
            **downloads.archive_info(record, state),
        }
        if state == "collected" and not (root / key / salinity_gis.FILENAME).is_file():
            statuses[season]["needs_salinity"] = True
        if state == "collected" and downloads.needs_soil_update(root / key):
            statuses[season]["needs_soil"] = True
    return statuses


@app.get("/downloads")
def list_downloads():
    from earthlab import downloads
    return downloads.listing(cache_root())


@app.post("/downloads/field/{group}/{action}")
def control_field_download(group: str, action: Literal["pause", "resume", "delete"]):
    from earthlab import downloads

    try:
        return {"states": downloads.control_field(cache_root(), group, action)}
    except FileNotFoundError:
        raise HTTPException(404, "Download not found.") from None


@app.post("/downloads/{key}/{action}")
def control_download(key: str, action: Literal["pause", "resume", "delete"]):
    from earthlab import downloads
    try:
        return {"state": downloads.control(cache_root(), key, action)}
    except (ValueError, FileNotFoundError):
        raise HTTPException(404, "Download not found.") from None


@app.get("/downloads/{key}/file")
def download_file(key: str, name: str):
    from earthlab import downloads
    try:
        folder = downloads.folder_for(cache_root(), key)
        relative = Path(name)
        if relative.is_absolute() or any(p.startswith((".", "tmp")) for p in relative.parts):
            raise ValueError
        path = folder / relative
        if any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file():
            raise ValueError
        return FileResponse(path, filename=path.name)
    except ValueError:
        raise HTTPException(404, "File not found.") from None


@app.get("/downloads/{key}/snapshot")
def download_snapshot(key: str):
    from earthlab import downloads
    try:
        folder = downloads.folder_for(cache_root(), key)
        record = json.loads((folder / "field.json").read_text())
        def source(name):
            path = folder / f"{name}.json"
            return json.loads(path.read_text()) if path.exists() else None
        return snapshot(source("soil"), source("weather"), record, folder)
    except (ValueError, FileNotFoundError):
        raise HTTPException(404, "Download not found.") from None


RESEARCH = PROJECT / "research/urgench"
MAP_CROPS = [crop for crop, rule in RULES.items() if not gaps(rule)]


class MapField(CollectionInput):
    pilot_example: bool = False


def map_record(key):
    from earthlab.downloads import folder_for

    if key == "pilot" and EXAMPLE.is_file():
        example = json.loads(EXAMPLE.read_text())
        folder = cache_root() / "pilot-map"
        if folder.is_symlink():
            raise HTTPException(404, "Map data unavailable.")
        return {**example, "boundary": example["boundary"]["geometry"]}, folder
    try:
        folder = folder_for(cache_root(), key)
        return json.loads((folder / "field.json").read_text()), folder
    except ValueError, FileNotFoundError:
        raise HTTPException(
            404, "Download field data for this field and season first."
        ) from None


def map_sources(key, record, folder):
    from earthlab.field_map import pilot_scenes, soil_paths

    months = [
        f"{year}-{month:02d}"
        for year, numbers in (
            (int(record["season_start"][:4]), range(10, 13)),
            (int(record["season_end"][:4]), range(1, int(record["season_end"][5:7]) + 1)),
        )
        for month in numbers
    ]
    soil = RESEARCH / "snapshot" if key == "pilot" else folder / "soil-inputs"
    scenes = pilot_scenes(RESEARCH) if key == "pilot" else {}
    for month in months:
        path = folder / f"sentinel-{month}.tif"
        if path.is_file():
            scenes[month] = (path, None)
    return (
        months,
        soil if all(path.is_file() for path in soil_paths(soil)) else None,
        scenes,
    )


@app.post("/field-map/task")
def map_task_for_field(plan: MapField):
    record = record_for(plan)
    if plan.pilot_example and EXAMPLE.is_file():
        pilot, _ = map_record("pilot")
        if pilot["season_start"] == record["season_start"] and matches_boundary(
            plan, pilot["boundary"]
        ):
            return map_task("pilot")
    return map_task(field_key(record))


@app.get("/field-map/{key}")
def map_task(key: str):
    from earthlab.indicators import INDEX_NAMES

    record, folder = map_record(key)
    months, soil, scenes = map_sources(key, record, folder)
    return {
        "key": key,
        "points": record["boundary"]["coordinates"][0][:-1],
        "area_ha": record["area_ha"],
        "season": record["season_start"][:4],
        "months": months,
        "cached_months": [month for month in months if month in scenes],
        "downloadable_months": [
            month for month in months if month <= date.today().isoformat()[:7]
        ],
        "crops": MAP_CROPS if soil else [],
        "indices": INDEX_NAMES,
    }


@app.get("/field-map/{key}/layer")
def map_layer(
    key: str,
    layer: str,
    month: str | None = None,
    mode: Literal["ph", "combined"] = "ph",
    irrigation_m3_ha: Annotated[int | None, Field(ge=0, le=100000)] = None,
    salinity: Annotated[float | None, Field(ge=0, le=100)] = None,
    salinity_method: Literal["saturated_paste_extract", "unknown"] | None = None,
    fertility_mode: FertilityMode | None = None,
    scenario_factor: str | None = None,
    scenario_value: float | None = None,
    scenario_group: Annotated[str | None, Field(max_length=1024)] = None,
):
    import numpy as np

    from earthlab.field_map import index_source, overlay, scenario_overlay, soil_fit
    from earthlab.indicators import INDEX_NAMES

    scenario = None
    has_single = scenario_factor is not None or scenario_value is not None
    if scenario_group is not None and has_single:
        raise HTTPException(422, "Send a single scenario format.")
    try:
        if scenario_group is not None:
            scenario = ScenarioGroup.model_validate_json(scenario_group)
        elif has_single:
            scenario = TypeAdapter(Scenario).validate_python(
                {"factor": scenario_factor, "value": scenario_value}
            )
    except ValidationError:
        raise HTTPException(422, "Check the What if factors and values.") from None
    adjustments = scenario_adjustments(scenario)
    supported = {layer} if layer in INDEX_NAMES else {"ph"}
    if layer not in INDEX_NAMES and mode == "combined":
        supported.update(("irrigation", "temperature", "salinity"))
    if adjustments.keys() - supported:
        raise HTTPException(
            422, "A What if factor is unavailable for the selected layer."
        )

    record, folder = map_record(key)
    _, soil, scenes = map_sources(key, record, folder)
    try:
        if layer in INDEX_NAMES:
            if month not in scenes:
                raise HTTPException(404, "Download a Sentinel-2 scene for this month.")
            path, archived_date = scenes[month]
            source, tags = index_source(path, layer)
            if scenario is None:
                result = overlay(record["boundary"], source, -1, 1)
            else:
                values, affine, crs = source
                adjusted = (np.clip(values + adjustments[layer], -1, 1), affine, crs)
                result = scenario_overlay(
                    record["boundary"], source, adjusted, -1, 1, scenario, 3
                )
            return {
                **result,
                "date": tags.get("date", archived_date),
                "resolution_m": 20,
            }
        if soil and layer in MAP_CROPS:
            ceiling = 100
            baseline_ceiling = 100
            metadata = {}
            if mode == "combined":
                weather_path = folder / "weather.json"
                if key != "pilot":
                    try:
                        record["weather"] = json.loads(weather_path.read_text())
                    except FileNotFoundError:
                        pass
                surface_path = folder / "surface.json"
                surface = json.loads(surface_path.read_text()) if surface_path.is_file() else record.get("surface")
                radiation = radiation_days(surface)
                year = int(record["season_start"][:4])
                weather = weather_data(record, year)
                factors, missing, details = climate_factors(
                    layer, year, weather, irrigation_m3_ha, radiation=radiation
                )
                if missing:
                    raise HTTPException(
                        422,
                        "The combined map needs complete weather for this crop cycle. "
                        "Select its pH layer or collect weather for this season.",
                    )
                site = {
                    "salinity_ece_ds_m": salinity,
                    "salinity_method": salinity_method,
                    "salinity_gis": gis_salinity(record["boundary"], folder),
                    "land_cover": record.get("land_cover"),
                    "land_cover_gis": None if record.get("land_cover") else
                    land_cover.summarize(record["boundary"]),
                }
                # Use the same field-mean soil report as /suitability, not the
                # pH cell grid: the reference is a field-level ceiling.
                if fertility_mode is not None:
                    if key == "pilot":
                        site["soil"] = record.get("soil")
                    else:
                        soil_path = folder / "soil.json"
                        site["soil"] = json.loads(soil_path.read_text()) if soil_path.is_file() else None
                baseline_site, baseline_evidence = direct_field_factors(
                    layer, site, water=irrigation_m3_ha, fertility_mode=fertility_mode
                )
                baseline_ceiling = 100 * min((factors | baseline_site).values())
                adjusted_water = adjustments.get("irrigation", irrigation_m3_ha)
                if adjustments.keys() & {"irrigation", "temperature"}:
                    factors, _, details = climate_factors(
                        layer, year, weather, adjusted_water,
                        adjustments.get("temperature", 0), radiation,
                    )
                adjusted_site, site_evidence = direct_field_factors(
                    layer, site, adjustments, water=adjusted_water, fertility_mode=fertility_mode
                )
                if any(e[FERTILITY_FACTOR]["status"] == "missing" for e in (baseline_evidence, site_evidence)):
                    raise HTTPException(422, "Verified GAEZ topsoil fertility reference data unavailable. Download field data again.")
                factors.update(adjusted_site)
                ceiling = 100 * min(factors.values())
                metadata = {
                    "factors": {
                        name: round(value * 100, 1) for name, value in factors.items()
                    },
                    "irrigation_m3_ha": adjusted_water,
                    "rain_mm": details["rain_mm"],
                    "water_gap_mm": details["gap_mm"],
                    "salinity_evidence": site_evidence["Soil salinity"],
                    "fertility_evidence": site_evidence[FERTILITY_FACTOR],
                    "coarse_fragments_evidence": site_evidence[FRAGMENT_FACTOR],
                    "land_cover_evidence": site_evidence.get("Land cover"),
                }
            source = soil_fit(soil, layer)
            values, affine, crs = source
            baseline = (np.minimum(values, baseline_ceiling), affine, crs)
            if scenario is None:
                result = overlay(record["boundary"], baseline, 0, 100)
            else:
                if "ph" in adjustments:
                    adjusted = soil_fit(soil, layer, ceiling, adjustments["ph"])
                else:
                    adjusted = (np.minimum(values, ceiling), affine, crs)
                result = scenario_overlay(
                    record["boundary"], baseline, adjusted, 0, 100, scenario, 1
                )
            return {**result, "resolution_m": 250, **metadata}
    except OSError, KeyError, ValueError:
        raise HTTPException(
            422, "The saved raster could not be read or verified."
        ) from None
    raise HTTPException(404, "This field has no soil raster for that crop layer.")


@app.post("/field-map/{key}/sentinel/{month}")
def map_download_scene(key: str, month: str):
    import requests

    from earthlab.sentinel import acquire

    record, folder = map_record(key)
    months, _, scenes = map_sources(key, record, folder)
    if month not in months or month > date.today().isoformat()[:7]:
        raise HTTPException(
            422, "Choose an elapsed or current month in the field season."
        )
    if month not in scenes:
        try:
            if key == "pilot":
                folder.mkdir(parents=True, exist_ok=True)
            if not acquire(folder, record["boundary"], month):
                raise HTTPException(
                    404, "No usable Sentinel-2 pixels were found. Try another month."
                )
        except OSError, requests.RequestException, KeyError, ValueError:
            raise HTTPException(
                502,
                "Could not load Sentinel-2 imagery. Try again or choose another month.",
            ) from None
    return map_task(key)
