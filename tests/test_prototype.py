"""Test field validation and illustrative crop comparisons through the API.

Run ``uv run --frozen python -m pytest -q tests/test_prototype.py`` from the
repository root. FastAPI TestClient runs requests without starting a server.
"""

import pytest
from fastapi.testclient import TestClient

from earthlab.prototype import app

client = TestClient(app)


@pytest.fixture
def demo():
    return client.get("/demo").json()


def test_pilot(demo):
    assert client.get("/").status_code == 200
    assert demo["ha"] == pytest.approx(14.823866)
    assert {k: v for k, v in demo["snapshot"].items() if k != "salinity_gis"} == {
        "land_cover": "Cropland",
        "ph": 7.53,
        "rain": 76,
        "temp": 15.6,
    }
    area = client.post("/area", json=demo).json()
    assert area["ha"] == demo["ha"]
    mapped = area["salinity_gis"]
    assert mapped == demo["snapshot"]["salinity_gis"]
    assert mapped["ece_ds_m"] == pytest.approx(2.850)
    assert mapped["valid_field_fraction"] == pytest.approx(1)


@pytest.mark.parametrize(
    "points",
    [
        [[60, 41], [60, 41]],
        [[60, 41], [60.01, 41.01], [60.01, 41], [60, 41.01]],
        [[60, 41], [60.01, 41], [60, 41]],
        [[41, 60], [41.01, 60], [41.01, 60.01]],
    ],
)
def test_invalid_field(points):
    assert client.post("/area", json={"points": points}).status_code == 422


def test_budget_boundary(demo):
    wheat, barley = client.post("/compare", json=demo).json()["crops"]
    assert wheat["cash"] == 163062529 and not wheat["affordable"]
    assert barley["cash"] == 118590930 and barley["affordable"]
    demo.update(budget=barley["cash"], salinity=7, water=3400)
    wheat, barley = client.post("/compare", json=demo).json()["crops"]
    assert not wheat["suitable"] and len(wheat["reasons"]) == 2
    assert barley["suitable"] and barley["affordable"]
    demo["budget"] -= 1
    assert not any(
        c["affordable"] for c in client.post("/compare", json=demo).json()["crops"]
    )


def test_missing_evidence(demo):
    demo["salinity"] = None
    for crop in client.post("/compare", json=demo).json()["crops"]:
        assert (
            crop["missing"] and not crop["suitable"] and crop["affordable"] is not None
        )


def test_ready_crop_economics_include_revenue_cost_and_downside_losses(demo):
    demo["selected_crops"] = ["Wheat", "Barley", "Onion", "Potato"]
    crops = client.post("/compare", json=demo).json()["crops"]
    assert [crop["name"] for crop in crops] == [
        "Winter wheat",
        "Winter barley",
        "Onion",
        "Potato",
    ]
    for crop in crops:
        assert crop["cost"] > 0
        assert crop["price"] > 0
        assert crop["tonnes"] > 0
        assert crop["base_revenue"] > 0
        assert crop["base_gross_margin"] == crop["base_revenue"] - crop["cash"]
        assert crop["downside_yield_loss_t_field"] >= 0
        assert crop["downside_revenue_loss"] >= 0
        assert crop["downside_gross_margin"] == (
            crop["downside_revenue"] - crop["cash"]
        )


@pytest.mark.parametrize(
    "bad", [{"budget": -1}, {"water": -1}, {"salinity": -1}, {"season": ""}]
)
def test_invalid_inputs(demo, bad):
    assert client.post("/compare", json=demo | bad).status_code == 422


def test_export_uses_selected_field_and_current_plan(demo):
    points = [[61, 41], [61.002, 41], [61.002, 41.002]]
    plan = demo | {"points": points, "budget": 0, "season": "2026", "salinity": None}
    response = client.post("/field-export", json=plan)
    assert response.status_code == 200
    report = response.json()
    assert report["boundary"]["coordinates"] == [[*points, points[0]]]
    assert report["season_end"] == "2027-09-30"
    assert report["soil"] is None and report["weather"] is None
    assert report["budget_uzs"] == 0 and report["salinity_ece_ds_m"] is None
    expected = client.post("/compare", json=plan).json()
    assert report["sample_comparison"]["crops"] == expected["crops"]


def test_optional_example_missing(monkeypatch, tmp_path):
    from earthlab import prototype

    monkeypatch.setattr(prototype, "EXAMPLE", tmp_path / "uninstalled.json")
    assert client.get("/demo").status_code == 404
    assert client.get("/").status_code == 200
    points = [[60.5, 41.56], [60.502, 41.56], [60.502, 41.563]]
    assert client.post("/area", json={"points": points}).status_code == 200


def test_export_preserves_field_evidence(demo):
    response = client.post("/field-export", json=demo | {"water": None, "salinity": 0})
    report = response.json()
    assert report["irrigation_m3_ha"] is None
    assert report["salinity_ece_ds_m"] == 0
    assert len(report["missing_field_evidence"]) == 2
    response = client.post(
        "/field-export",
        json=demo | {"water": 0, "salinity_method": "saturated_paste_extract"},
    )
    report = response.json()
    assert report["irrigation_m3_ha"] == 0
    assert report["salinity_method"] == "saturated_paste_extract"
    assert report["missing_field_evidence"] == []


def test_pilot_export_reuses_bundled_data(demo):
    report = client.post("/field-export", json=demo).json()
    assert report["input_scope"] == "illustrative pilot"
    assert report["salinity_gis"] == demo["snapshot"]["salinity_gis"]
    assert len(report["soil"]["layers"]) == 20
    assert report["weather"]["seasonal"]["precipitation_mm"] == pytest.approx(75.7)


def test_crop_selection(demo):
    options = client.get("/crop-options").json()
    assert len(options) == 17
    for selected in [[], ["Barley", "Cotton"]]:
        plan = demo | {"selected_crops": selected}
        report = client.post("/field-export", json=plan).json()
        assert report["selected_crops"] == selected
        comparison = report["sample_comparison"]
        assert [r["name"] for r in comparison["crops"]] == (
            ["Winter barley"] if selected else []
        )
        assert comparison["insufficient_evidence"] == (["Cotton"] if selected else [])
    for invalid in [["Other"], ["Barley", "Barley"]]:
        assert (
            client.post("/compare", json=demo | {"selected_crops": invalid}).status_code
            == 422
        )


def test_screening_shows_published_budgets_and_separate_market_quotes(demo):
    selection = ["Maize", "Soybean", "Chickpea", "Common bean"]
    response = client.post("/suitability", json=demo | {"selected_crops": selection})
    assert response.status_code == 200
    rows = {row["crop"]: row for row in response.json()["crops"]}
    for crop, tonnes, cost in [("Maize", 4.1, 1615000), ("Soybean", 3.01, 11364600)]:
        row = rows[crop]
        budget = row["economics"]
        assert row["price_benchmark"]["source"] == ("SIAT_3783" if crop == "Maize" else "FAOSTAT")
        assert budget["fictional"] is False
        assert budget["tonnes_ha"] == tonnes
        assert budget["cost_uzs_ha"] == cost
        assert budget["base_gross_margin_uzs"] == (
            budget["base_revenue_uzs"] - budget["cash_cost_uzs"]
        )
    assert rows["Chickpea"]["yield_trial"]["tonnes_ha"] == 0.76
    assert rows["Chickpea"]["market_quotes"][0]["low_uzs_t"] == 15000000
    assert rows["Common bean"]["market_quotes"][0]["low_uzs_t"] == 29990000
    for crop in selection[2:]:
        assert rows[crop]["price_benchmark"]["price_kind"] == "nonseasonal_wholesale"
        assert "economics" not in rows[crop]  # quote does not invent a farm budget


@pytest.mark.parametrize("reverse", [False, True])
def test_same_pilot_footprint_keeps_data_and_prices(demo, reverse):
    points = demo["points"][1:] + demo["points"][:1]
    plan = demo | {"points": points[::-1] if reverse else points}
    for endpoint in ["/field-export", "/compare", "/suitability", "/field-map/task"]:
        expected = client.post(endpoint, json=demo)
        actual = client.post(endpoint, json=plan)
        assert actual.status_code == expected.status_code == 200
        if endpoint == "/field-export":
            assert actual.json()["soil"] == expected.json()["soil"]
            assert actual.json()["input_scope"] == "illustrative pilot"
        else:
            assert actual.json() == expected.json()


def test_price_benchmark_available_for_every_crop_on_pilot_and_custom_field(demo):
    from earthlab.prototype import CROP_NAMES

    for patch in ({}, {"pilot_example": False, "points": [[60, 41], [60.002, 41], [60, 41.002]]}):
        payload = demo | patch | {"selected_crops": sorted(CROP_NAMES)}
        response = client.post("/suitability", json=payload)
        assert response.status_code == 200
        rows = response.json()["crops"]
        assert len(rows) == 17
        for row in rows:
            price = row["price_benchmark"]
            assert price is not None
            assert 0 < float(price["low_uzs_t"]) <= float(price["base_uzs_t"]) <= float(price["high_uzs_t"])
            if row["crop"] in {"Chickpea", "Common bean"}:
                assert price["price_kind"] == "nonseasonal_wholesale"
                assert price["observed_on"]
                assert "economics" not in row


def test_field_comparison_assets_are_served():
    from html.parser import HTMLParser

    class ComparisonHTML(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids = set()
            self.scripts = []
            self.tags = {}

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if "id" in attrs:
                self.ids.add(attrs["id"])
                self.tags[attrs["id"]] = (tag, attrs)
            if tag == "script" and "src" in attrs:
                self.scripts.append(attrs["src"])

    parser = ComparisonHTML()
    parser.feed(client.get("/").text)
    assert {"comparisonCriterion", "comparisonEconomicBasis", "comparisonRows",
            "comparisonWaterHead", "comparisonMarginHead"} <= parser.ids
    # Native disclosure: starts open and remains collapsible without JavaScript.
    tag, attrs = parser.tags["comparisonPanel"]
    assert tag == "details" and "open" in attrs
    assert parser.tags["comparisonHeading"][0] == "summary"
    assert attrs["aria-labelledby"] == "comparisonHeading"
    ranking = next(i for i, src in enumerate(parser.scripts)
                   if src.startswith("/static/crop-comparison.js"))
    app = next(i for i, src in enumerate(parser.scripts)
               if src.startswith("/static/app.js"))
    assert ranking < app
    assert client.get(parser.scripts[ranking]).status_code == 200
