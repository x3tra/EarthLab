# Pilot and prototype tests

`uv run --frozen python -m pytest -q` verifies the GIS snapshot and FastAPI demo, including polygon failures, missing measurements, budget equality and invalid plans. With [the local server](../src/earthlab/README.md) running at 127.0.0.1:8015 and Google Chrome installed, run `uv run --with playwright python tests/planner_browser.py`. This separate headless check blocks Esri to exercise local imagery, draws and saves a custom field, reopens it after reload and tests scenario changes at four viewport widths. It uses temporary browser contexts.
