"""Test validation of crop profiles, source records and evidence reports.

Run from the repository root with ``uv run --frozen python -m pytest -q
tests/test_inventory.py``. Broken inventory fixtures use temporary copies.
"""

import json
import shutil
import subprocess
import sys

import pytest

from earthlab.inventory.report import OUTPUT, render
from earthlab.inventory.validate_profiles import ROOT, inventory, read


@pytest.fixture
def repo(tmp_path):
    shutil.copytree(ROOT / "crops", tmp_path / "crops")
    directory = tmp_path / "data/crop_catalog"
    directory.mkdir(parents=True)
    for name in ("sources.json", "index.json", "qcl_2024.csv"):
        shutil.copy(ROOT / "data/crop_catalog" / name, directory)
    return tmp_path


def write(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def test_full_inventory_and_report():
    sources, profiles = inventory(ROOT)
    assert len(profiles) == 17
    assert len(sources) == 66
    assert render(sources, profiles) == OUTPUT.read_text(encoding="utf-8")
    wheat = next(params for entry, _, params in profiles if entry["crop"] == "Wheat")
    for field, expected in [
        ("productivity.average_yield_t_ha", "SRC065"),
        ("requirements.water.seasonal_requirement_mm.minimum", "SRC017"),
        ("productivity.yield_observations[1]", "SRC003"),
    ]:
        assert wheat[field]["source_ids"] == [expected]


@pytest.mark.parametrize("script", ["strict_validate.py", "validate_profiles.py"])
def test_script_outside_repository(tmp_path, script):
    result = subprocess.run(
        [sys.executable, ROOT / "src/earthlab/inventory" / script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "17 profiles" in result.stdout


@pytest.mark.parametrize(
    "problem",
    [
        "zero profiles",
        "duplicate index",
        "unindexed",
        "missing files",
        "label mismatch",
        "duplicate variety_id",
    ],
)
def test_discovery(repo, problem):
    path = repo / "data/crop_catalog/index.json"
    entries = read(path)
    if problem == "zero profiles":
        shutil.rmtree(repo / "crops")
    elif problem == "duplicate index":
        entries.append(entries[0])
    elif problem == "unindexed":
        entries.pop()
    elif problem == "missing files":
        (repo / entries[0]["path"]).unlink()
    elif problem == "duplicate variety_id":
        first = repo / entries[0]["path"]
        data = read(first)
        data["variety"]["variety_id"] = read(repo / entries[1]["path"])["variety"][
            "variety_id"
        ]
        write(first, data)
    else:
        entries[0]["variety"] = "wrong"
    write(path, entries)
    with pytest.raises(ValueError, match=problem):
        inventory(repo)


@pytest.mark.parametrize(
    "field,changes,expected",
    [
        ("soil.ph.optimal", {"unit": "mm"}, "unit"),
        ("soil.ph.optimal", {"value": {"min": 7, "max": 6}}, "range"),
        ("soil.ph.maximum", {"value": 15}, "invalid pH"),
        ("climate.temperature.maximum", {"value": 10}, "unordered"),
        ("water.seasonal_requirement_mm.minimum", {"value": True}, "object"),
        ("water.seasonal_requirement_mm.minimum", {"value": float("nan")}, "object"),
        ("water.seasonal_requirement_mm.minimum", {"value": None}, "null/unknown"),
        (
            "water.seasonal_requirement_mm.minimum",
            {"source_ids": []},
            "missing scientific",
        ),
        (
            "water.seasonal_requirement_mm.minimum",
            {"source_ids": ["SRC065"]},
            "undeclared",
        ),
        (
            "water.seasonal_requirement_mm.minimum",
            {"source_ids": ["SRC017"] * 2},
            "duplicate source",
        ),
        (
            "water.seasonal_requirement_mm.minimum",
            {"data_type": "variety_specific", "region": "Uzbekistan"},
            "inappropriate source type",
        ),
        ("soil.ph.minimum", {"region": " "}, "region"),
        ("soil.ph.minimum", {"confidence": "high"}, "ECOCROP"),
        ("soil.ph.minimum", {"confidence": "excellent"}, "confidence"),
        ("soil.organic_matter", {"value": 1}, "null/unknown"),
        ("water.crop_coefficients.initial", {"value": 2.5}, "Kc"),
        ("growth.root_depth_cm", {"value": 80}, "root depths"),
    ],
)
def test_parameter(repo, field, changes, expected):
    path = repo / "crops/barley/dobrinya_3.json"
    data = read(path)
    obj = data["requirements"]
    for part in field.split("."):
        obj = obj[part]
    obj.update(changes)
    write(path, data)
    with pytest.raises(ValueError, match=expected):
        inventory(repo)


@pytest.mark.parametrize(
    "problem", ["duplicate source", "source_type", "invalid URL", "undeclared"]
)
def test_catalogue(repo, problem):
    path = repo / "data/crop_catalog/sources.json"
    sources = read(path)
    if problem == "duplicate source":
        sources.append(sources[0])
    elif problem == "source_type":
        sources[0].pop("source_type")
    elif problem == "invalid URL":
        sources[0]["url"] = "https://"
    else:
        sources.pop()
    write(path, sources)
    with pytest.raises(ValueError, match=problem):
        inventory(repo)


def test_primary_data_comparison(repo):
    path = repo / "crops/maize/ozbekiston_601_esv.json"
    data = read(path)
    data["productivity"]["quality_parameters"]["faostat_national_yield_2024_t_ha"][
        "value"
    ] = 3.26
    write(path, data)
    with pytest.raises(ValueError, match="FAOSTAT yield mismatch"):
        inventory(repo)


def test_seasonal_water_ranges_against_src017_table_14():
    # FAO Crop Water Needs, section 3.3.4, mm over the total growing period.
    expected = {
        "Barley": (450, 650),
        "Common bean": (300, 500),
        "Cotton": (700, 1300),
        "Maize": (500, 800),
        "Onion": (350, 550),
        "Peanut": (500, 700),
        "Potato": (500, 700),
        "Rice": (450, 700),
        "Soybean": (450, 700),
        "Sugar beet": (550, 750),
        "Sunflower": (600, 1000),
        "Tomato": (400, 800),
        "Wheat": (450, 650),
    }
    _, profiles = inventory(ROOT)
    for entry, data, _ in profiles:
        water = data["requirements"]["water"]["seasonal_requirement_mm"]
        pair = tuple(water[key]["value"] for key in ("minimum", "maximum"))
        assert pair == expected.get(entry["crop"], (None, None))
        if entry["crop"] in expected:
            assert all("SRC017" in p["source_ids"] for p in water.values())


def test_chillaki_citations_resolve_to_original_documents():
    sources, _ = inventory(ROOT)
    assert sources["SRC003"]["url"].endswith("/navlar-katalogi/34/")
    assert sources["SRC065"]["url"].startswith("https://mel.cgiar.org/")
    assert sources["SRC017"]["url"].endswith("s2022e07.htm")
