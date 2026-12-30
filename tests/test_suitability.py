"""Check readiness, historical comparisons and strict separation from the demo."""

import json
from datetime import date
from importlib.metadata import version

import pytest
from fastapi.testclient import TestClient

from earthlab import prototype
from earthlab.collection import field_key
from earthlab.suitability import (
    RULES,
    analyze,
    fit,
    gaps,
    soil_texture,
    texture_class,
    window,
)

client = TestClient(prototype.app)


@pytest.fixture
def pilot():
    return json.loads(prototype.EXAMPLE.read_text())


def test_api_reports_served_revision():
    response = client.get("/api/version")
    assert response.status_code == 200
    assert response.json() == {
        "version": version("earthlab"),
        "revision": prototype.site_version(),
    }


def test_catalog_completeness():
    options = client.get("/crop-options").json()
    assert {item["crop"] for item in options} == set(RULES) == prototype.CROP_NAMES
    assert {item["crop"] for item in options if item["ready"]} == set(RULES)
    for option in options:
        assert bool(option["missing"]) != option["ready"]
        assert not set(option["missing"]) & {"temperature", "soil pH", "crop duration"}
    assert len(RULES) == 17


@pytest.mark.parametrize(
    "key,value",
    [
        ("ph", [6, 7, 6, 8]),
        ("temp", None),
        ("water", [450, 200]),
        ("calendar", {}),
        ("days", [50, 70]),
    ],
)
def test_unreviewable_rules(key, value):
    assert gaps(RULES["Wheat"] | {key: value})


def test_exact_thresholds_and_interpolation():
    bounds = RULES["Wheat"]["ph"]
    assert [fit(x, bounds) for x in [5, 5.5, 5.75, 6, 7, 7.75, 8.5, 9]] == [
        0,
        0,
        0.5,
        1,
        1,
        0.5,
        0,
        0,
    ]
    assert window(2024, RULES["Barley"]["calendar"]) == (
        date(2024, 10, 15),
        date(2025, 6, 6),
    )


def test_pilot_no_sample_leakage():
    plan = client.get("/demo").json() | {
        "selected_crops": ["Potato", "Wheat", "Onion", "Barley"]
    }
    result = client.post("/suitability", json=plan).json()
    assert result["irrigation_m3_ha"] is None
    assert [(r["crop"], r["score"]) for r in result["crops"]] == [
        ("Barley", 60),
        ("Wheat", 50.1),
        ("Onion", 46.2),
        ("Potato", 34.8),
    ]
    barley = next(row for row in result["crops"] if row["crop"] == "Barley")
    assert barley["rain_mm"] == 66.4 and barley["gap_mm"] == [391.0, 391.0]
    assert barley["limiting"] == ["Soil pH"]
    assert barley["economics"]["fictional"] is False
    assert barley["economics"]["tonnes_ha"] == 5
    assert barley["price_benchmark"]["source"] == "SIAT_3783"
    assert barley["economics"]["price_uzs_t"] == 1247400
    assert barley["economics"]["cost_uzs_ha"] == 2985000
    assert barley["economics"]["yield_loss_field"] > 0
    assert barley["economics"]["revenue_loss_uzs"] > 0
    for selected in [[], ["Wheat", "Wheat"], ["Unknown"]]:
        assert (
            client.post(
                "/suitability", json=plan | {"selected_crops": selected}
            ).status_code

            == 422
        )


def test_temperature_scenario_changes_crop_order():
    plan = client.get("/demo").json() | {
        "selected_crops": ["Barley", "Wheat", "Potato", "Onion"],
        "scenario": {"factor": "temperature", "value": -8},
    }
    response = client.post("/suitability", json=plan)
    response.raise_for_status()
    report = response.json()
    assert report["crops"][0]["crop"] == "Barley"
    assert [row["crop"] for row in report["scenario"]["crops"]] == [
        "Onion", "Barley", "Wheat", "Potato"
    ]

def test_zero_and_exact_irrigation(pilot):
    dry = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert dry["score"] == 14.5 and dry["limiting"] == ["Water"]
    wet = analyze(pilot, ["Barley"], 3911)["crops"][0]
    assert wet["factors"]["Water"] == 100 and wet["gap_mm"] == [0, 0]


def test_what_if_combines_factors_and_rejects_duplicates():
    plan = client.get("/demo").json() | {"selected_crops": ["Barley"]}
    ph = {"factor": "ph", "value": -0.3}
    temperature = {"factor": "temperature", "value": 2}
    ndvi = {"factor": "NDVI", "value": 0.2}
    scenario = {"adjustments": [ph, temperature, ndvi]}
    result = client.post("/suitability", json=plan | {"scenario": scenario})
    assert result.status_code == 200
    row = result.json()["scenario"]["crops"][0]
    assert row["score"] == 66
    assert row["score_delta"] == 6
    assert row["factors"] == {
        "Soil pH": 100,
        "Temperature": 66,
        "Soil salinity": 100,
    }
    assert row["satellite"] and all("scenario_value" in item for item in row["satellite"])
    duplicate = {"adjustments": [ph, ph]}
    assert client.post("/suitability", json=plan | {"scenario": duplicate}).status_code == 422


def test_what_if_compares_against_unchanged_baseline():
    plan = client.get("/demo").json() | {
        "selected_crops": ["Barley"],
        "irrigation_m3_ha": 0,
    }
    baseline = client.post("/suitability", json=plan).json()
    for factor, value in [
        ("ph", -1),
        ("temperature", -5),
        ("irrigation", 4000),
        ("NDVI", 0.9),
    ]:
        response = client.post(
            "/suitability", json=plan | {"scenario": {"factor": factor, "value": value}}
        )
        assert response.status_code == 200
        report = response.json()
        assert report["crops"] == baseline["crops"]
        row = report["scenario"]["crops"][0]
        if factor == "ph":
            assert row["factors"]["Soil pH"] > 60
            assert row["score_delta"] == 0
        elif factor == "temperature":
            assert row["mean_active_c"] == pytest.approx(
                baseline["crops"][0]["mean_active_c"] - 5
            )
        elif factor == "irrigation":
            assert row["limiting"] == ["Soil pH"]
            assert row["score_delta"] == 45.5
        else:
            assert row["score_delta"] == 0
            assert row["satellite"]
            assert all(reading["scenario_value"] == 1 for reading in row["satellite"])
    assert (
        client.post(
            "/suitability",
            json=plan | {"scenario": {"factor": "irrigation", "value": -1}},
        ).status_code
        == 422
    )


def test_no_matches_and_incomplete_soil(pilot):
    layer = pilot["soil"]["layers"][0]
    layer["mean"] = 9
    assert all(r["score"] == 0 for r in analyze(pilot, ["Wheat", "Barley"])["crops"])
    layer["valid_field_fraction"] = 0.9
    assert analyze(pilot, ["Wheat"])["crops"][0]["score"] is None


def test_weather_coverage_and_hash(pilot):
    weather = pilot["weather"]
    weather["data"]["daily"]["precipitation_sum_era5"][10] = None
    assert all(
        row["score"] is None for row in analyze(pilot, ["Wheat", "Potato"])["crops"]
    )
    del weather["data_sha256"]
    potato, wheat = analyze(pilot, ["Wheat", "Potato"])["crops"]
    assert potato["score"] == 34.8 and wheat["score"] is None


def test_custom_boundary_and_season_isolation(monkeypatch, tmp_path, pilot):
    monkeypatch.setattr(prototype, "cache_root", lambda: tmp_path)
    plan = client.get("/demo").json() | {
        "points": [[60.8001, 41.5601], [60.801, 41.5601], [60.8001, 41.561]],
        "selected_crops": ["Onion"],
    }

    def row():
        return client.post("/suitability", json=plan).json()["crops"][0]

    assert row()["status"] == "Insufficient field data"
    folder = tmp_path / field_key(prototype.record_for(prototype.ScreeningPlan(**plan)))
    folder.mkdir()
    for name in ("soil", "weather"):
        (folder / f"{name}.json").write_text(json.dumps(pilot[name]))
    assert row()["score"] == 46.2
    plan["season"] = "2025"
    assert row()["score"] is None


def test_invalid_cli_inputs(pilot):
    with pytest.raises(ValueError):
        analyze(pilot, ["Barley"], -1)
    with pytest.raises(ValueError):
        analyze(pilot, [])
    with pytest.raises(ValueError):
        analyze(pilot | {"season_end": "2026-06-30"}, ["Barley"])


def test_wrong_soil_units_do_not_score(pilot):
    pilot["soil"]["layers"][0]["unit"] = "dS/m"
    assert analyze(pilot, ["Barley"])["crops"][0]["score"] is None


def test_satellite_advice_respects_sensor_cycle_and_missing_values(pilot):
    pilot["sentinel2"] = {
        "observations": [
            {"date": "2025-02-28", "means": {"savi": 0.9}},
            {"date": "2025-03-03", "means": {"savi": 0.6, "ndmi": None}},
            {"date": "2025-04-04", "means": {"savi": 0.4, "ndmi": 0}},
        ]
    }
    row = analyze(pilot, ["Potato"])["crops"][0]
    readings = {
        v["index"]: v for v in row["satellite"] if v["source"].startswith("Sentinel")
    }
    assert readings["SAVI"]["change"] == -0.2
    assert readings["SAVI"]["count"] == 2
    assert readings["NDMI"]["value"] == 0 and readings["NDMI"]["change"] is None
    assert any("SAVI decreased" in text for text in row["observation_advice"])
    assert row["score"] == 34.8


def test_environmental_factor_context_lists_all_available_and_missing_inputs(pilot):
    report = analyze(pilot, ["Barley"], 0)
    factors = {item["key"]: item for item in report["factor_context"]}
    assert set(factors) >= {
        "Soil pH",
        "Soil texture",
        "Soil salinity",
        "NPK",
        "Air temperature",
        "Precipitation",
        "Soil moisture",
        "Water availability",
        "Solar radiation",
        "Elevation",
        "Slope",
        "NDVI",
        "EVI",
        "SAVI",
        "NDMI",
        "LST",
        "Actual evapotranspiration",
        "Land cover",
    }
    assert factors["Soil pH"]["status"] == "Available"
    assert factors["Soil texture"]["status"] == "Available"
    assert factors["Soil texture"]["value"] == "clay loam"
    assert factors["Soil salinity"]["status"] == "Missing"
    assert factors["NPK"]["status"] == "Missing"
    assert factors["Water availability"]["status"] == "Available"
    assert factors["Slope"]["status"] == "Missing"
    assert factors["LST"]["status"] == "Missing"


@pytest.mark.parametrize(("fractions", "expected"), [
    ((100, 0, 0), "sand"),
    ((85, 15, 0), "loamy sand"),
    ((70, 30, 0), "sandy loam"),
    ((52, 28, 20), "loam"),
    ((30, 50, 20), "silt loam"),
    ((10, 80, 10), "silt"),
    ((55, 25, 20), "sandy clay loam"),
    ((25, 45, 30), "clay loam"),
    ((20, 50, 30), "silty clay loam"),
    ((55, 10, 35), "sandy clay"),
    ((20, 40, 40), "silty clay"),
    ((45, 15, 40), "clay"),
])
def test_usda_texture_triangle(fractions, expected):
    assert texture_class(*fractions) == expected


def test_soil_texture_converts_grams_per_kg_and_rejects_invalid_totals():
    layers = [
        {"property": key, "depth_cm": "0-5", "mean": value, "unit": "g/kg", "valid_field_fraction": 1}
        for key, value in {"sand": 449, "silt": 350, "clay": 200}.items()
    ]
    report = {"soil": {"layers": layers}}
    texture = soil_texture(report)
    assert texture["class"] == "loam"
    assert texture["percentages"]["clay"] == pytest.approx(20.02, abs=0.001)
    layers[-1]["mean"] = 20
    assert soil_texture(report) is None


def test_salinity_affects_index_with_texture_and_cover_context(pilot):
    pilot["land_cover"] = "Cropland"
    row, carrot = analyze(pilot, ["Barley", "Carrot"], 0)["crops"]
    evidence = row["direct_factor_evidence"]["Soil texture"]
    assert evidence["field"] == "clay loam"
    assert evidence["percentages"]["clay"] == pytest.approx(29.5, abs=0.01)
    assert "Soil texture" not in row["factors"]
    assert "Soil texture" not in carrot["factors"]
    assert evidence["matches_preferred"] is True
    assert carrot["direct_factor_evidence"]["Soil texture"]["matches_preferred"] is False
    assert "Land cover" not in row["factors"]

    pilot["salinity_ece_ds_m"] = 8
    row = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert row["factors"]["Soil salinity"] == 100

    pilot["salinity_ece_ds_m"] = 16
    row = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert row["factors"]["Soil salinity"] == 60

    pilot["salinity_ece_ds_m"] = 28
    row = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert row["factors"]["Soil salinity"] == 0
    assert "Soil salinity" in row["limiting"]

    pilot["land_cover"] = "Snow and ice"
    row = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert "Land cover" not in row["factors"]
    assert row["direct_factor_evidence"]["Land cover"]["field"] == "Snow and ice"


def test_all_new_what_if_factors_validate_and_recalculate():
    plan = client.get("/demo").json() | {"selected_crops": ["Barley"]}
    scenario = {
        "adjustments": [
            {"factor": "texture", "value": 75},
            {"factor": "salinity", "value": 8},
            {"factor": "land_cover", "value": 1},
            {"factor": "soil_moisture", "value": 0.25},
            {"factor": "precipitation", "value": 200},
            {"factor": "radiation", "value": -5},
            {"factor": "elevation", "value": 100},
        ]
    }
    response = client.post("/suitability", json=plan | {"scenario": scenario})
    assert response.status_code == 200
    row = response.json()["scenario"]["crops"][0]
    assert row["factors"]["Soil texture"] == 75
    assert row["factors"]["Land cover"] == 100


def test_radiation_changes_water_score_and_partial_series_falls_back(pilot):
    from earthlab.suitability.demand import RADIATION

    dates = pilot["weather"]["data"]["daily"]["time"]
    pilot["surface"] = {
        "daily_units": {RADIATION: "MJ/m²"},
        "daily": {"time": dates, RADIATION: [15] * len(dates)},
    }
    row = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert row["estimated_demand_mm"] > 0
    assert row["score"] == pytest.approx(100 * 66.4 / row["estimated_demand_mm"], abs=0.06)
    pilot["surface"]["daily"][RADIATION][20] = None
    legacy = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert legacy["estimated_demand_mm"] is None and legacy["score"] == 14.8


def test_one_day_radiation_water_units():
    from earthlab.suitability.demand import crop_demand

    day = date(2024, 4, 1)
    # The midpoint of the dry onion curve is mid-season (Kc = 1.05).
    expected = 0.0135 * 0.408 * 20 * (20 + 17.8) * 1.05
    assert crop_demand("Onion", [day], {day: 20}, {day: (20, 0)}, 0) == pytest.approx(expected)


def test_full_year_pilot_all_cycles(pilot):
    rows = analyze(pilot, list(RULES), 4000)["crops"]
    assert len(rows) == 17
    for row in rows:
        assert row["score"] is not None
        assert row["estimated_demand_mm"] > 0
        assert row["end"] <= date(2025, 9, 30)
    assert max(row["end"] for row in rows).month == 9


def test_no_unsourced_water_estimate(pilot):
    pilot.pop("surface")
    crops = ["Carrot", "Chickpea", "Sesame", "Cucumber"]
    for row in analyze(pilot, crops, 4000)["crops"]:
        assert row["score"] is None and row["gap_mm"] is None
        assert any("radiation" in reason for reason in row["missing"])


def test_price_alternatives_preserve_crop_identity():
    rows = prototype.price_data()
    for crop in ("cabbage", "garlic"):
        prices = [r for r in rows if r["crop"] == crop]
        assert {int(r["sale_month"]) for r in prices} == set(range(1, 13))
        assert all(r["source"] == "SIAT_3783" and int(r["n"]) >= 3 for r in prices)
    for row in rows:
        if row["crop"] in {"chickpea", "common_bean"}:
            assert row["base_uzs_t"] and row["source"] == "WHOLESALE_SNAPSHOT"
            assert row["price_kind"] == "nonseasonal_wholesale" and row["observed_on"]


@pytest.mark.parametrize(
    "land_cover",
    ["Cropland", "Non-cropland", "Grassland", "Bare/sparse vegetation", "Snow and ice"],
)
def test_observed_cover_classes_are_context(pilot, land_cover):
    pilot["land_cover"] = land_cover
    row = analyze(pilot, ["Barley"], 4000)["crops"][0]
    assert "Land cover" not in row["factors"]
    assert row["direct_factor_evidence"]["Land cover"]["recognized"] is True
    assert row["score"] == 60


def test_non_cropland_scenario_reduces_suitability(pilot):
    from earthlab.suitability.scenario import LandCoverScenario

    result = analyze(
        pilot,
        ["Barley"],
        4000,
        LandCoverScenario(factor="land_cover", value=0),
    )
    assert result["scenario"]["crops"][0]["factors"]["Land cover"] == 0
    assert result["scenario"]["crops"][0]["score"] == 0
    assert result["scenario"]["crops"][0]["status"] == "Field unavailable in this scenario"


@pytest.mark.parametrize("crop", ["Rice", "Chickpea", "Sesame"])
def test_no_transfer_of_unsupported_salt_curves(pilot, crop):
    pilot["salinity_ece_ds_m"] = 10
    row = analyze(pilot, [crop])["crops"][0]
    assert "Soil salinity" not in row["factors"]
    assert row["direct_factor_evidence"]["Soil salinity"]["excluded"]


def test_unknown_method_and_explicit_scenario_ece(pilot):
    from earthlab.suitability.scenario import SalinityScenario

    pilot.update(salinity_ece_ds_m=8, salinity_method="unknown")
    result = analyze(pilot, ["Wheat"], scenario=SalinityScenario(factor="salinity", value=8))
    assert "Soil salinity" not in result["crops"][0]["factors"]
    assert result["scenario"]["crops"][0]["factors"]["Soil salinity"] == 85.8


@pytest.mark.parametrize("rain, water", [(600, 0), (0, 0), (200, 1000), (600, None)])
def test_precipitation_replaces_historical_total_once(pilot, rain, water):
    from earthlab.suitability.scenario import PrecipitationScenario

    result = analyze(pilot, ["Barley"], water, PrecipitationScenario(factor="precipitation", value=rain))
    assert result["crops"][0]["rain_mm"] == 66.4
    row = result["scenario"]["crops"][0]
    assert row["rain_mm"] == rain
    assert "Precipitation" not in row["factors"]
    supply = rain + (water or 0) / 10
    assert row["gap_mm"][0] == pytest.approx(max(0, 457.4 - supply), abs=0.1)
    if water is None:
        assert "Water" not in row["factors"]
    else:
        assert row["factors"]["Water"] == pytest.approx(min(100, 100 * supply / 457.4), abs=0.1)


def test_radiation_shift_does_not_fill_missing_values(pilot):
    from earthlab.suitability.demand import RADIATION
    from earthlab.suitability.scenario import RadiationScenario

    pilot["surface"]["daily"][RADIATION][20] = None
    result = analyze(pilot, ["Barley"], 0, RadiationScenario(factor="radiation", value=5))
    assert result["scenario"]["crops"][0]["estimated_demand_mm"] is None


def test_fao_quality_audit_complete_and_not_a_score(pilot):
    result = analyze(pilot, ["Barley", "Rice"], 4000)
    for row in result["crops"]:
        audit = {q["key"]: q for q in row["quality_audit"]}
        assert len(audit) == len(row["quality_audit"]) == 17
        assert set(audit) == {
            "crop_yield", "moisture_availability", "nutrient_availability",
            "root_zone_oxygen", "root_anchorage", "germination_conditions",
            "workability", "salinity_alkalinity", "soil_toxicity",
            "erosion_resistance", "land_related_pests_diseases", "flooding_hazard",
            "temperature_regime", "radiation_photoperiod", "climatic_hazards",
            "air_humidity", "ripening_drying",
        }
        assert audit["crop_yield"]["status"] == "outcome"
        assert audit["root_zone_oxygen"]["status"] == "missing"
        assert audit["nutrient_availability"]["status"] == "context"
        assert audit["radiation_photoperiod"]["status"] == "context"
        assert audit["moisture_availability"]["status"] == "partial"
        assert audit["ripening_drying"]["observations"]["cycle_zero_precip_days"] >= 0
        assert not set(audit) & set(row["factors"])
        assert result["score_comparison"]["same_factor_set"]
        light = audit["radiation_photoperiod"]["observations"]
        assert 8 < light["daylength_h"]["min"] <= light["daylength_h"]["max"] < 16
        assert light["shortwave_mj_m2_day"]["min"] >= 0


def test_fao_coverage_missing_and_incompatible_sources(pilot):
    pilot.pop("surface")
    pilot.pop("soil")
    pilot.pop("weather")
    row = analyze(pilot, ["Barley"])["crops"][0]
    audit = {q["key"]: q for q in row["quality_audit"]}
    assert row["score"] is None
    assert audit["moisture_availability"]["status"] == "missing"
    assert audit["salinity_alkalinity"]["status"] == "missing"
    assert audit["ripening_drying"]["observations"] == {}
    assert set(audit["radiation_photoperiod"]["observations"]) == {"daylength_h"}


def test_daylength_fao56_worked_example_and_polar_bounds():
    from earthlab.suitability.qualities import daylight_hours
    assert daylight_hours(-20, date(2023, 9, 3)) == pytest.approx(11.7, abs=0.1)
    assert daylight_hours(0, date(2024, 6, 21)) == pytest.approx(12)
    assert daylight_hours(90, date(2024, 6, 21)) == 24
    assert daylight_hours(90, date(2024, 12, 21)) == 0
    with pytest.raises(ValueError):
        daylight_hours(float("nan"), date(2024, 6, 21))


def test_partial_texture_is_not_diagnostic(pilot):
    layer = next(l for l in pilot["soil"]["layers"] if l["property"] == "sand" and l["depth_cm"] == "0-5")
    layer["valid_field_fraction"] = 0.8
    assert soil_texture(pilot) is None
    layer["valid_field_fraction"] = 1
    layer["unit"] = "%"
    assert soil_texture(pilot) is None


def test_salinity_api_explicit_method_and_comparability():
    plan = client.get("/demo").json() | {
        "selected_crops": ["Barley", "Onion", "Rice"], "irrigation_m3_ha": 4000,
        "salinity": 16,
    }
    result = client.post("/suitability", json=plan | {"salinity_method": "unknown"}).json()
    barley = next(row for row in result["crops"] if row["crop"] == "Barley")
    onion = next(row for row in result["crops"] if row["crop"] == "Onion")
    rice = next(row for row in result["crops"] if row["crop"] == "Rice")
    assert barley["factors"]["Soil salinity"] == 100
    assert barley["direct_factor_evidence"]["Soil salinity"]["input"] == "gis"
    ece = result["salinity_gis"]["ece_ds_m"]
    assert onion["factors"]["Soil salinity"] == round(100 - (ece - 1.2) * 16, 1)
    assert "Soil salinity" not in rice["factors"]
    result = client.post("/suitability", json=plan | {"salinity_method": "saturated_paste_extract"}).json()
    barley = next(row for row in result["crops"] if row["crop"] == "Barley")
    assert barley["factors"]["Soil salinity"] == 60
    assert barley["direct_factor_evidence"]["Soil salinity"]["input"] == "laboratory"
    assert result["score_comparison"]["same_factor_set"] is False
    assert "Soil salinity" not in result["score_comparison"]["common_factors"]


def test_incomplete_radiation_does_not_get_cycle_average(pilot):
    pilot["surface"]["daily"]["shortwave_radiation_sum_era5"][20] = None
    row = analyze(pilot, ["Barley"], 4000)["crops"][0]
    light = next(q for q in row["quality_audit"] if q["key"] == "radiation_photoperiod")
    assert "daylength_h" in light["observations"]
    assert "shortwave_mj_m2_day" not in light["observations"]


def test_unrecognized_land_cover_is_not_a_zero_score(pilot):
    pilot["land_cover"] = "Unknown"
    row = analyze(pilot, ["Barley"], 4000)["crops"][0]
    assert "Land cover" not in row["factors"]
    assert row["direct_factor_evidence"]["Land cover"]["recognized"] is False
    assert row["score"] == 60


def test_worldcover_desert_stays_unverified_after_irrigation(pilot):
    from shapely.geometry import box, mapping

    from earthlab.suitability.scenario import IrrigationScenario

    pilot.pop("land_cover")
    pilot["boundary"] = mapping(box(63.5, 42, 63.501, 42.001))
    scenario = IrrigationScenario(factor="irrigation", value=10000)
    screened = analyze(pilot, ["Barley"], 0, scenario)
    row = screened["scenario"]["crops"][0]
    assert screened["land_cover_gis"]["bare_fraction"] == pytest.approx(1)
    assert row["factors"]["Water"] == 100
    assert screened["land_cover_evidence"]["requires_site_verification"]
    assert row["direct_factor_evidence"]["Land cover"]["requires_site_verification"]
    assert screened["crops"][0]["score"] == 14.5
    assert row["score"] == 60
    assert row["limiting"] == ["Soil pH"]
    assert row["status"] == "Preliminary · site suitability unverified"
    assert all("Land cover" not in candidate["factors"] for candidate in (screened["crops"][0], row))


def test_topsoil_indicators_respect_thickness_and_coverage(pilot):
    layers = pilot["soil"]["layers"]
    for layer in list(layers):
        if layer["property"] == "soc":
            layer["mean"] = 1
            layers.append({**layer, "property": "nitrogen", "unit": "g/kg total nitrogen",
                           "mean": {"0-5": 2, "5-15": 1, "15-30": 0.4, "30-60": 0}[layer["depth_cm"]]})
    result = analyze(pilot, ["Barley"], 10000)
    assert result["soil_fertility"] == {
        "depth_cm": [0, 30], "organic_carbon_g_kg": 1,
        "very_low_organic_carbon": True, "total_nitrogen_g_kg": 0.867,
        "cec_cmolc_kg": None,
    }
    context = {item["key"]: item for item in result["factor_context"]}
    assert context["NPK"]["status"] == "Missing"
    assert context["Total nitrogen"]["status"] == "Estimated"
    assert "Very low organic carbon" in context["Soil organic carbon"]["note"]
    assert result["crops"][0]["score"] > 0
    next(layer for layer in layers if layer["property"] == "nitrogen")["valid_field_fraction"] = 0.5
    assert analyze(pilot, ["Barley"])["soil_fertility"]["total_nitrogen_g_kg"] is None


def test_optional_indicators_use_physical_units_without_changing_scores(pilot):
    original = analyze(pilot, ["Barley"], 0)["crops"][0]
    for depth, wet in zip(("0-5", "5-15", "15-30"), (0.25, 0.30, 0.35), strict=True):
        for prop, unit, value in (
            ("cec", "cmol(c)/kg", 17.5), ("cfvo", "vol%", 5),
            ("wv0033", "m³/m³", wet), ("wv1500", "m³/m³", 0.15),
        ):
            pilot["soil"]["layers"].append({
                "depth_cm": depth, "property": prop, "mean": value, "unit": unit,
                "valid_field_fraction": 1.0,
            })
    result = analyze(pilot, ["Barley"], 0)
    assert result["soil_fertility"]["cec_cmolc_kg"] == 17.5
    assert result["soil_physics"] == {
        "depth_cm": [0, 30], "coarse_fragments_vol_pct": 5, "retention_33_1500_mm": 50,
    }
    assert len(result["topsoil_layers"]) == 15
    row = result["crops"][0]
    assert row["score"] == original["score"]
    assert row["factors"] == original["factors"]
    audit = {q["key"]: q["observations"] for q in row["quality_audit"]}
    assert audit["nutrient_availability"]["cec_cmolc_kg"] == 17.5
    assert audit["root_anchorage"]["coarse_fragments_vol_pct_0_30_cm"] == 5
    assert audit["moisture_availability"]["topsoil_retention_33_1500_mm"] == 50
    # Inverted retention at one depth must not be hidden by averaging.
    pilot["soil"]["layers"][-1]["mean"] = 0.36
    pilot["soil"]["layers"][-4]["unit"] = "mmol(c)/kg"
    bad = analyze(pilot, ["Barley"], 0)
    assert bad["soil_physics"]["retention_33_1500_mm"] is None
    assert bad["soil_fertility"]["cec_cmolc_kg"] is None


def test_cycle_extremes_use_complete_historical_data(pilot):
    def extremes():
        row = analyze(pilot, ["Barley"])["crops"][0]
        return next(q for q in row["quality_audit"] if q["key"] == "climatic_hazards")

    daily = pilot["weather"]["data"]["daily"]
    low = "temperature_2m_min_era5_land"
    high = "temperature_2m_max_era5_land"
    indices = [i for i, day in enumerate(daily["time"]) if "2024-10-15" <= day <= "2025-06-06"]
    assert extremes()["observations"] == {
        "cycle_tmin_c": min(daily[low][i] for i in indices),
        "cycle_tmax_c": max(daily[high][i] for i in indices),
        "days_tmin_below_zero_c": sum(daily[low][i] < 0 for i in indices),
    }
    daily[low][0] = None
    assert extremes()["status"] == "missing"  # stale archive checksum
    del pilot["weather"]["data_sha256"]
    assert extremes()["status"] == "context"  # before sowing
    daily[low][indices[0]] = None
    assert extremes()["status"] == "missing"


def test_reject_duplicate_ph_and_partial_salinity(pilot):
    pilot["salinity_gis"] = {"valid_field_fraction": 0.4, "ece_ds_m": 30}
    row = analyze(pilot, ["Barley"])["crops"][0]
    assert "Soil salinity" not in row["factors"]
    pilot["soil"]["layers"].append(pilot["soil"]["layers"][0].copy())
    assert analyze(pilot, ["Barley"])["crops"][0]["score"] is None


def test_latest_index_uses_date_across_sensors(pilot):
    pilot["vegetation"] = {"observations": [{"date": "2025-03-10", "ndvi": 0.25}]}
    pilot["sentinel2"] = {"observations": [{"date": "2025-03-12", "means": {"ndvi": 0.7}}]}
    context = analyze(pilot, ["Barley"])["factor_context"]
    latest = next(item for item in context if item["key"] == "NDVI")
    assert latest["value"] == 0.7 and latest["source"].startswith("Sentinel")
