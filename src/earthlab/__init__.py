"""Expose the command-line launcher for the EarthLab web planner."""


def main() -> None:
    """Serve the field planner and its API on the local machine."""
    import uvicorn

    uvicorn.run("earthlab.prototype:app", host="127.0.0.1", port=8000)

