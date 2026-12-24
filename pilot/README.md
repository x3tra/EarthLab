# Offline field example

[urgench-example.json](urgench-example.json) contains the synthetic field,
area, season, 20 depth-specific soil estimates, daily weather, source details
and illustrative planting inputs. Choose **Open pilot example** to inspect it.
The normal planner can start and collect a field with this directory absent.

To reproduce the file from archived inputs, run
`uv run --frozen python research/urgench/build_example.py` from the project root.
The [research archive](../research/urgench/README.md) is only needed to rebuild
or audit the example.
The annual weather and surface inputs are in [annual](../research/urgench/annual/README.md). Satellite observations end in June.

The [downloaded field dataset](../environmental_data/fields/35e4ad08f9fdaa4fff176c74074a8c882cbe426db09b5bc9406af0ed286d5c61)
contains the matching seasonal report, source summaries, SoilGrids inputs and
monthly Sentinel-2 rasters. The [research vegetation archive](../research/urgench/indices_c1/README.md)
contains the windowed Sentinel-2 bands and derived indices.
