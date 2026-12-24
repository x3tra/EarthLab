# Inventory tests

Run `uv run --frozen python -m pytest -q` from the repository root. The suite checks both validation scripts from a different working directory and compares the current profiles with the generated evidence inventory. Negative tests edit disposable copies under pytest’s temporary directory. The [inventory guide](../data/crop_catalog/README.md) describes regeneration and data sources.

## Pilot and prototype

The same pytest command verifies the GIS snapshot and FastAPI demo, including polygon failures, missing measurements, budget equality and invalid plans. With [the local server](../src/earthlab/README.md) running at 127.0.0.1:8000 and Google Chrome installed, run `uv run --with playwright python tests/planner_browser.py`. This separate headless check blocks Esri to exercise local imagery, draws and saves a custom field, reopens it after reload and tests scenario changes at four viewport widths. It uses temporary browser contexts.

The M4 suite covers all 17 readiness records, conflicting bounds, exact limits,
water scenarios, incomplete inputs, crop ordering and cache isolation. The browser
check exercises the real pilot analysis and JSON download, disabled crops,
the separate fictional comparison and a saved polygon with mocked downloads.

The map checks cover per-cell crop pH fit, transparent clipping, legacy
point-only vegetation records, cache reuse, month validation and all three
Sentinel-2 bands. The browser check opens a download task, switches crop and
vegetation layers and verifies that a season change clears the previous map.

Run `uv run --with playwright python tests/preferences_browser.py` with the
same server to check language and theme switching, persistence across planner
and prices, and the header at phone, tablet and desktop widths.
