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
    assert demo["snapshot"] == {"ph": 7.5, "rain": 74, "temp": 11.7}
    assert client.post("/area", json=demo).json()["ha"] == demo["ha"]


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


@pytest.mark.parametrize(
    "bad", [{"budget": -1}, {"water": -1}, {"salinity": -1}, {"season": ""}]
)
def test_invalid_inputs(demo, bad):
    assert client.post("/compare", json=demo | bad).status_code == 422
