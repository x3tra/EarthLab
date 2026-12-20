# EarthLab

### About the project
This project is mainly made for the USEF. In the project, we want to make recomendations for the farmers what to grow on their territories using GIS.

In the [methodology](methodology.md) there is info about crops we use and how we got results.

In the [crops](crops/README.md) every crop requrinments are specified.

### Project directories

| Directory | What lives here |
| --- | --- |
| [src/earthlab](src/earthlab/README.md) | Python backend and web planner |
| [tests](tests/README.md) | Backend and browser checks |
| [crops](crops/README.md) | Crop and variety profiles |
| [data/crop_catalog](data/crop_catalog/README.md) | Crop index, sources, evidence inventory and validators |
| [pilot](pilot/README.md) | Single optional Urgench test dataset |
| [environmental_data](environmental_data/README.md) | Local access to soil and weather records saved for drawn fields |

In the development workspace, historical downloads, screenshots and test
artifacts are indexed in `.local/archive/README.md`. Git worktrees are grouped
under `.worktrees/`; the active planner runs from this checkout.

### Field planner

Select **Open pilot example** and **Analyze field** for an offline historical comparison.
For your own boundary, draw and name the field, choose a completed season and use
**Download field data** first. Expand **Available crops** to see readiness gaps.
See [M4 methods](SCIENCE.md#m4--historical-crop-suitability-screening) for limits.


Run `uv run --frozen uvicorn earthlab.prototype:app --port 8015` and open [EarthLab](http://127.0.0.1:8015/). The [walkthrough](src/earthlab/web/README.md) covers drawing a field and opening the optional Urgench example. See the [API and units](src/earthlab/README.md).

### Crop research

Read the [research notes](SCIENCE.md) for source checks, variety differences and open questions. The [evidence inventory](data/crop_catalog/INVENTORY.md) lists gaps by crop. Run `uv run --frozen python -m pytest -q` from the repository root to [verify the inventory](data/crop_catalog/README.md).

### Urgench pilot

Open the [pilot map and GIS download guide](pilot/README.md) and [exploratory evaluation plan](SCIENCE.md#m2-urgench-district).
