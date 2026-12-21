"""Check readiness, historical comparisons and strict separation from the demo."""

import json
from datetime import date

import pytest
from fastapi.testclient import TestClient

from earthlab import prototype
from earthlab.collection import field_key
from earthlab.suitability import RULES, analyze, fit, gaps, window

client = TestClient(prototype.app)


@pytest.fixture
def pilot():
    return json.loads(prototype.EXAMPLE.read_text())


def test_catalog_completeness():
    options = client.get("/crop-options").json()
    assert {item["crop"] for item in options} == set(RULES) == prototype.CROP_NAMES
    assert {item["crop"] for item in options if item["ready"]} == {
        "Barley",
        "Wheat",
        "Onion",
        "Potato",
    }
    for option in options:
        assert bool(option["missing"]) != option["ready"]
        assert not set(option["missing"]) & {"temperature", "soil pH", "crop duration"}
    assert "seasonal water need" in gaps(RULES["Carrot"])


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
    barley = result["crops"][0]
    assert barley["rain_mm"] == 66.4 and barley["gap_mm"] == [383.6, 583.6]
    assert barley["classification"] == "insufficient_evidence"
    assert barley["classification_gaps"] and barley["gross_supply_mm"] is None
    assert barley["limiting"] == ["Soil pH"]
    for selected in [[], ["Wheat", "Wheat"], ["Unknown"]]:
        assert (
            client.post(
                "/suitability", json=plan | {"selected_crops": selected}
            ).status_code
            == 422
        )


def test_zero_and_exact_irrigation(pilot):
    dry = analyze(pilot, ["Barley"], 0)["crops"][0]
    assert dry["classification"] == "unsuitable"
    assert dry["failed_checks"] == ["Water"]
    assert dry["gross_supply_mm"] == 66.4
    assert dry["score"] == 14.8 and dry["limiting"] == ["Water"]
    wet = analyze(pilot, ["Barley"], 3836)["crops"][0]
    assert wet["classification"] == "suitable"
    assert wet["gross_supply_mm"] == 450
    almost = analyze(pilot, ["Barley"], 3835.99)["crops"][0]
    assert almost["classification"] == "unsuitable" and almost["gap_mm"][0] == 0
    assert wet["factors"]["Water"] == 100 and wet["gap_mm"] == [0, 200]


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
    assert row["factors"] == {"Soil pH": 100, "Temperature": 66}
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
            assert row["score_delta"] == 45.2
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
    for row in analyze(pilot, ["Wheat", "Barley"])["crops"]:
        assert row["classification"] == "unsuitable" and row["failed_checks"] == ["Soil pH"]
        assert row["score"] == 0
    layer["valid_field_fraction"] = 0.9
    row = analyze(pilot, ["Wheat"])["crops"][0]
    assert row["classification"] == "insufficient_evidence" and row["score"] is None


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
        "points": [[60, 41], [60.003, 41], [60, 41.002]],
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


def test_catalogue_decisions_with_mixed_readiness_and_scenario():
    plan = client.get("/demo").json() | {
        "selected_crops": list(RULES),
        "scenario": {"factor": "irrigation", "value": 5000},
    }
    response = client.post("/suitability", json=plan)
    assert response.status_code == 200
    report = response.json()
    for result in (report, report["scenario"]):
        assert {row["crop"] for row in result["crops"]} == set(RULES)
        for row in result["crops"]:
            missing = gaps(RULES[row["crop"]])
            if missing:
                assert row["classification"] == "insufficient_evidence"
                assert row["classification_gaps"] == missing
                assert row["score"] is None
            else:
                assert row["classification"] == (
                    "suitable" if result is report["scenario"] else "insufficient_evidence"
                )


def test_temperature_at_outer_limit_fails_screen(pilot):
    weather = pilot["weather"]
    del weather["data_sha256"]
    daily = weather["data"]["daily"]
    daily["temperature_2m_mean_era5_land"] = [2.0] * len(daily["time"])
    row = analyze(pilot, ["Barley"], 5000)["crops"][0]
    assert row["temperature_fit_days"] == 0
    assert row["failed_checks"] == ["Temperature"]
    assert row["classification"] == "unsuitable"
