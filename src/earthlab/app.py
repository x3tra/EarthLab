"""FastAPI application for the EarthLab backend."""

from fastapi import FastAPI

app = FastAPI(title="EarthLab")


@app.get("/")
def root() -> dict[str, str]:
    """Describe the API and link to its documentation and health check."""
    return {
        "name": "EarthLab API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return the server health status."""
    return {"status": "ok"}
