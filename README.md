# EarthLab

### About the project
This project is mainly made for the USEF. In the project, we want to make recomendations for the farmers what to grow on their territories using GIS.

In the [methodology](methodology.md) there is info about crops we use and how we got results.

In the [crops](crops/README.md) every crop requrinments are specified.

### Field planner demo

Run `uv run --frozen uvicorn earthlab.prototype:app --port 8015` and open [EarthLab](http://127.0.0.1:8015/). The [walkthrough](src/earthlab/web/README.md) covers the saved Urgench example, drawing a new field and comparing fictional crop scenarios. See the [API and units](src/earthlab/README.md).

### Urgench pilot

Open the [pilot map and GIS download guide](pilot/README.md) and [exploratory evaluation plan](SCIENCE.md#m2-urgench-district).
