"""Regression cases for the narrow, explicitly selected GAEZ reference."""
import json
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from earthlab import prototype
from earthlab.soil import DEPTHS, LAYERS, TOPSOIL_DEPTHS, TOPSOIL_LAYERS
from earthlab.suitability import RULES, analyze, evaluate, window
from earthlab.suitability.fertility import FERTILITY_FACTOR, reference_response
from earthlab.suitability.scenario import IrrigationScenario


def report_for(prop, value):
    unit = (LAYERS | TOPSOIL_LAYERS)[prop][0]
    return {"soil": {"layers": [
        {"property": prop, "depth_cm": depth, "unit": unit,
         "mean": value, "valid_field_fraction": 1.0}
        for depth in TOPSOIL_DEPTHS
    ]}}


@pytest.mark.parametrize("value,expected", [(8.01, 1), (8, .9), (4, .9), (3.99, .7), (2, .7), (1.99, None)])
def test_maize_cec_table_6_6(value, expected):
    factor, evidence = reference_response("Maize", report_for("cec", value), 0, "rainfed_high")
    assert factor == expected
    assert evidence["attributes"]["cec"]["quality"] == "SQ2"
    assert evidence["table"] == "A6-3.1"
    assert evidence["full_sq2"] is None


@pytest.mark.parametrize("value,expected", [(20.01, 1), (20, .9), (15, .9), (14.99, .7), (8, .7), (7.99, .5)])
def test_rice_soc_table_6_7_g_kg_conversion(value, expected):
    factor, evidence = reference_response("Rice", report_for("soc", value), 0, "rainfed_low")
    assert factor == expected
    assert evidence["attributes"]["soc"]["value"] == pytest.approx(value / 10)
    assert evidence["attributes"]["soc"]["quality"] == "SQ1"
    assert evidence["full_sq1"] is None


@pytest.mark.parametrize("water,level,crop,status", [
    (1000, "rainfed_high", "Maize", "inapplicable"),
    (None, "rainfed_high", "Maize", "inapplicable"),
    (0, "rainfed_low", "Sesame", "unsupported"),
    (0, "rainfed_high", "Cucumber", "unsupported"),
    (1000, "drip_high", "Wheat", "unsupported"),
    (0, "gravity_high", "Wheat", "inapplicable"),
    (0, None, "Maize", "not_selected"),
])
def test_no_transfer_to_unverified_scenarios(water, level, crop, status):
    score, evidence = reference_response(crop, report_for("cec", 3), water, level)
    assert score is None
    assert evidence["status"] == status


@pytest.mark.parametrize("change", ["coverage", "unit", "depth", "duplicate", "nan"])
def test_invalid_topsoil_reports_are_not_assumed_fertile(change):
    report = report_for("cec", 3)
    layers = report["soil"]["layers"]
    if change == "coverage":
        layers[0]["valid_field_fraction"] = .9
    elif change == "unit":
        layers[0]["unit"] = "mmol(c)/kg"
    elif change == "depth":
        layers.pop()
    elif change == "duplicate":
        layers.append(layers[0].copy())
    else:
        layers[0]["mean"] = float("nan")
    factor, evidence = reference_response("Maize", report, 0, "rainfed_high")
    assert factor is None and evidence["status"] == "missing"


def test_score_uses_only_the_verified_attribute_without_double_counting_ph():
    start, end = window(2024, RULES["Rice"]["calendar"])
    weather = {start + timedelta(days=i): (25, 10) for i in range((end-start).days+1)}
    ph = dict.fromkeys(DEPTHS, 6.5)
    soil = report_for("soc", 5)
    baseline = evaluate("Rice", 2024, ph, weather, 0, report=soil)
    scored = evaluate("Rice", 2024, ph, weather, 0, report=soil, fertility_mode="rainfed_low")
    assert baseline["score"] == 100
    assert scored["score"] == 50
    assert scored["factors"] == baseline["factors"] | {FERTILITY_FACTOR: 50}
    assert scored["limiting"] == [FERTILITY_FACTOR]
    incomplete = evaluate("Rice", 2024, ph, weather, 0, report={}, fertility_mode="rainfed_low")
    assert incomplete["score"] is None


def test_scenario_with_irrigation_removes_rainfed_reference():
    pilot = json.loads(prototype.EXAMPLE.read_text())
    result = analyze(pilot, ["Rice"], 0, IrrigationScenario(factor="irrigation", value=1000),
                     fertility_mode="rainfed_low")
    assert FERTILITY_FACTOR in result["crops"][0]["factors"]
    simulated = result["scenario"]["crops"][0]
    assert FERTILITY_FACTOR not in simulated["factors"]
    assert simulated["direct_factor_evidence"][FERTILITY_FACTOR]["status"] == "inapplicable"


def test_pilot_combined_map_matches_crop_reference():
    client = TestClient(prototype.app)
    pilot = json.loads(prototype.EXAMPLE.read_text())
    crop = analyze(pilot, ["Rice"], 0, fertility_mode="rainfed_low")["crops"][0]
    response = client.get("/field-map/pilot/layer", params={
        "layer": "Rice", "mode": "combined", "irrigation_m3_ha": 0, "fertility_mode": "rainfed_low",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["factors"][FERTILITY_FACTOR] == crop["factors"][FERTILITY_FACTOR]
    assert data["fertility_evidence"]["attributes"]["soc"]["quality"] == "SQ1"
    assert data["max"] <= crop["factors"][FERTILITY_FACTOR]
    assert client.get("/field-map/pilot/layer", params={
        "layer": "Maize", "mode": "combined", "irrigation_m3_ha": 0, "fertility_mode": "rainfed_high",
    }).status_code == 422


def test_irrigated_intermediate_uses_both_ratings_and_not_ph_or_nitrogen():
    soil = report_for("soc", 9)
    soil["soil"]["layers"] += report_for("cec", 3)["soil"]["layers"]
    factor, evidence = reference_response("Wheat", soil, 2000, "gravity_intermediate")
    assert evidence["table"] == "A6-4.1"
    assert evidence["gaez_crop"] == "Wheat"
    assert evidence["attributes"]["soc"]["rating_pct"] == 90
    assert evidence["attributes"]["cec"]["rating_pct"] == 50
    assert factor == .5
    assert set(evidence["attributes"]) == {"soc", "cec"}
    # A missing CEC cannot be silently ignored in intermediate management.
    assert reference_response("Wheat", report_for("soc", 9), 2000, "gravity_intermediate")[0] is None


def test_workbook_coverage_and_no_crop_alias_guessing():
    from earthlab.suitability.fertility import REFERENCE
    assert set(REFERENCE["rows"]["gravity"]) == set(RULES) - {"Cucumber", "Sesame"}
    assert set(REFERENCE["rows"]["rainfed"]) == set(REFERENCE["rows"]["gravity"])
    assert set(REFERENCE["rows"]["drip"]) == {"Common bean", "Carrot", "Onion", "Tomato"}
    assert REFERENCE["rows"]["gravity"]["Common bean"]["gaez_crop"] == "Phaseolus Bean"
    assert REFERENCE["rows"]["gravity"]["Rice"]["cec_high"] == [6, 3, 2, 999, 999, 999]
    assert REFERENCE["rows"]["gravity"]["Wheat"]["soc"] == [1.5, .8, 0, 0, 0, 0]


def test_gravity_reference_on_pilot_map_and_analysis():
    client = TestClient(prototype.app)
    pilot = json.loads(prototype.EXAMPLE.read_text())
    # Pilot has no CEC: intermediate/high must not produce an apparently complete rating.
    result = analyze(pilot, ["Wheat"], 4000, fertility_mode="gravity_intermediate")
    assert result["crops"][0]["score"] is None
    response = client.get("/field-map/pilot/layer", params={
        "layer": "Wheat", "mode": "combined", "irrigation_m3_ha": 4000,
        "fertility_mode": "gravity_intermediate",
    })
    assert response.status_code == 422


@pytest.mark.parametrize("value,expected", [(0, 1), (15, 1), (15.01, .9), (35, .9),
                                            (55, .7), (60, .5), (65.01, .1)])
def test_coarse_fragments_workbook_upper_bounds(value, expected):
    from earthlab.suitability.fertility import fragment_response
    factor, evidence = fragment_response("Maize", report_for("cfvo", value), 0, "rainfed_high")
    assert factor == expected
    assert evidence["qualities"] == ["SQ3", "SQ7"]


def test_coarse_fragments_once_for_both_qualities():
    from earthlab.suitability import direct_field_factors
    from earthlab.suitability.fertility import FRAGMENT_FACTOR
    soil = report_for("soc", 20)
    soil["soil"]["layers"] += report_for("cfvo", 55)["soil"]["layers"]
    factors, evidence = direct_field_factors("Maize", soil, water=0, fertility_mode="rainfed_low")
    assert factors[FRAGMENT_FACTOR] == .7
    assert sum("fragment" in key.lower() for key in factors) == 1
    assert evidence[FRAGMENT_FACTOR]["qualities"] == ["SQ3", "SQ7"]
    assert direct_field_factors("Maize", soil, water=0)[0].get(FRAGMENT_FACTOR) is None
    # The same fragment content gets a different rating under gravity irrigation.
    factors, _ = direct_field_factors("Maize", soil, water=1000, fertility_mode="gravity_intermediate")
    assert factors[FRAGMENT_FACTOR] == .1


def test_fragment_rating_changes_final_score_once():
    from earthlab.suitability.fertility import FRAGMENT_FACTOR
    start, end = window(2024, RULES["Rice"]["calendar"])
    weather = {start + timedelta(days=i): (25, 10) for i in range((end-start).days+1)}
    ph = dict.fromkeys(DEPTHS, 6.5)
    soil = report_for("soc", 25)
    soil["soil"]["layers"] += report_for("cfvo", 60)["soil"]["layers"]
    base = evaluate("Rice", 2024, ph, weather, 0, report=soil)
    rated = evaluate("Rice", 2024, ph, weather, 0, report=soil, fertility_mode="rainfed_low")
    assert base["score"] == 100
    assert rated["score"] == 10
    assert rated["limiting"] == [FRAGMENT_FACTOR]
    assert rated["factors"] == base["factors"] | {FERTILITY_FACTOR: 100, FRAGMENT_FACTOR: 10}
