# Crop inventory checks

From the repository root, run the complete offline verification with the project’s locked Python environment.

```sh
uv run --frozen python -m pytest -q
```

The suite validates the current inventory, compares the saved [inventory](INVENTORY.md) with a fresh rendering, checks the 2024 FAOSTAT extract and tests damaged copies in temporary directories. See [research notes](../../SCIENCE.md) for interpretation and primary sources.

For a count by scope and validation errors alone, run `uv run --frozen python src/earthlab/inventory/validate_profiles.py`. The former `strict_validate.py` command delegates to the same implementation. Both locate the repository from the script path. The index contains repository-relative paths, while the source catalogue and QCL extract live in data/crop_catalog.

After reviewing a change to the profiles or sources, regenerate the inventory and run the suite again.

```sh
uv run --frozen python -m earthlab.inventory.report
```

## Evidence model

- [index.json](index.json) lists the M1 set of 17 profiles. File membership, index names and unique variety identifiers must agree. When deliberately expanding the set, update the expected count and tests.
- [sources.json](sources.json) stores a stable ID, source type, publisher, edition or year, link, intended use, limitations and a dated retrieval snapshot. A parameter cites IDs listed in its profile. Follow the ID to retrieve the source type. Keep an ID attached to one document across profiles. For a new source, check the scope restrictions in [validate_profiles.py](../../src/earthlab/inventory/validate_profiles.py) and document the relevant crop and page in the research notes.
- [qcl_2024.csv](qcl_2024.csv) is a small extract of SRC066. The validator compares all 13 stored national FAOSTAT yields to it, including the sugar beet range. Reproduce the selection using the [extraction instructions](../../SCIENCE.md#reproducing-the-2024-yield-comparison). A revised release requires a new dated comparison.
- The validator checks object shape, unit families, numeric ranges, ordering, metadata presence and selected source-scope constraints. Region text can contain context or methodological notes. Geographic fit, source reliability, local calibration and translation require manual review. The saved HTTP results are historical observations. Tests make no network requests.
- A passing profile is an inventory record. The future decision engine should consume explicitly reviewed parameters only. M1 grants no automatic eligibility based on confidence labels.

The Russian audit and delivery documents record an earlier dataset. Use the generated inventory for current counts.

## M4 screening records

[screening.json](screening.json) keeps reviewed species references separate from cultivar profiles.
Keys match index crop names. The id is an FAO EcoCrop data sheet number. The ph and temp
arrays use lower, preferred lower, preferred upper and upper values (pH and °C). The days
and water pairs give cycle days and approximate seasonal mm. Null means unavailable.
A calendar records an assumed MM-DD start, inclusive duration and planting reference.
Only add a scenario after reviewing the source and documenting its scope in
[SCIENCE.md](../../SCIENCE.md#m4--historical-crop-suitability-screening).
Restart FastAPI after changing the file. The web list and Python model use the same readiness checks.
