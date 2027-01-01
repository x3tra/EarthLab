# EarthLab

EarthLab is a research prototype for comparing crops on fields in Uzbekistan.
The planner screens historical soil and weather records against crop profiles
and displays price benchmarks. The bundled Urgench field supports an offline
demonstration. Independent field validation is still open.

The [crop profiles](crops/README.md) describe the catalogue used by the planner.
The [methodology notes](methodology.md) document the original research plan.
[Методика оценки пригодности на русском](SUITABILITY_RU.md) включает формулы, источники и пример для Ургенча.

### Installation

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```sh
git clone https://github.com/x3tra/EarthLab.git
cd EarthLab
uv python install 3.14
uv sync --locked
uv run --locked earthlab
```

Open the [field planner](http://127.0.0.1:8000/) in your browser. Select
**Open pilot example**, then **Analyze field** to try the bundled Urgench dataset.
Run the planner from this checkout. It reads crop profiles, reference prices
and the example field from directories alongside the Python package.
Map tiles and downloads for your own field require an internet connection.
Press `Ctrl+C` in the terminal to stop the server.

### Project directories

| Directory | What lives here |
| --- | --- |
| [src/earthlab](src/earthlab/README.md) | Python backend and web planner |
| [tests](tests/README.md) | Backend and browser checks |
| [crops](crops/README.md) | Crop and variety profiles |
| [data/crop_catalog](data/crop_catalog/README.md) | Crop index, sources, evidence inventory and validators |
| [pilot](pilot/README.md) | Single optional Urgench test dataset |
| [environmental_data](environmental_data/README.md) | Local access to soil and weather records saved for drawn fields |

### Field planner

Select **Open pilot example** and **Analyze field** for an offline historical comparison.
For your own boundary, draw and name the field, then use **Download field data**
to collect every listed season. Choose a season to analyze and expand
**Available crops** to see readiness gaps. In **Analyze field**, open
**All suitability factors** for the GIS soil estimates and data gaps.
For an older saved boundary, **Download field data** also requests missing
topsoil rasters. The offline pilot keeps its original data.
See [M4 methods](SCIENCE.md#m4--historical-crop-suitability-screening) for limits.


The [walkthrough](src/earthlab/web/README.md) covers drawing a field and opening the optional Urgench example. See the [API and units](src/earthlab/README.md).

### Crop research

Read the [research notes](SCIENCE.md) for source checks, variety differences and open questions. The [evidence inventory](data/crop_catalog/INVENTORY.md) lists gaps by crop. Run `uv run --frozen python -m pytest -q` from the repository root to [verify the inventory](data/crop_catalog/README.md).

### Urgench pilot

Open the [pilot map and GIS download guide](pilot/README.md) and [exploratory evaluation plan](SCIENCE.md#m2-urgench-district).
