from fastapi.testclient import TestClient

from earthlab.app import app


def test_root_returns_api_links() -> None:
    response = TestClient(app).get("/")

    assert response.status_code == 200
    assert response.json() == {
        "name": "EarthLab API",
        "docs": "/docs",
        "health": "/health",
    }


def test_health_check_returns_ok() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
