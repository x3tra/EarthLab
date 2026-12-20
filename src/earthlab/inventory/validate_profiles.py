"""Validate EarthLab crop profile JSON files using the Python standard library.

Run ``uv run --frozen python src/earthlab/inventory/validate_profiles.py``
from the repository root, or execute this file by absolute path from another
working directory. Reads the repository index, profiles and source catalogue.
Reports inventory counts and exits nonzero on invalid or incomplete records.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[3]
ALLOWED_DATA_TYPES = {
    "variety_specific",
    "crop_reference",
    "regional_reference",
    "estimated",
    "unknown",
}
ALLOWED_CONFIDENCE = {"low", "low_to_medium", "medium", "high"}
PARAMETER_KEYS = {"value", "unit", "data_type", "confidence", "region", "source_ids"}
ROOT_KEYS = {
    "database_version",
    "crop",
    "variety",
    "requirements",
    "productivity",
    "data_quality",
    "sources",
}
SECTION_KEYS = {
    "crop": {"crop_id", "name", "scientific_name", "category", "description"},
    "variety": {
        "variety_id",
        "name",
        "country_of_origin",
        "registration_year",
        "growth_type",
        "maturity",
        "recommended_regions",
    },
    "requirements": {
        "climate",
        "soil",
        "water",
        "growth",
        "sowing",
        "nutrients",
        "resistance",
    },
    "climate": {
        "temperature",
        "growing_degree_days",
        "photoperiod",
        "frost_tolerance",
        "heat_tolerance",
        "drought_tolerance",
    },
    "temperature": {"minimum", "optimal", "maximum"},
    "soil": {
        "ph",
        "texture",
        "drainage",
        "salinity_ec",
        "organic_matter",
        "rooting_depth_cm",
    },
    "ph": {"minimum", "optimal", "maximum"},
    "salinity_ec": {"optimal", "maximum"},
    "water": {
        "seasonal_requirement_mm",
        "irrigation_requirement",
        "waterlogging_tolerance",
        "soil_moisture",
        "crop_coefficients",
    },
    "seasonal_requirement_mm": {"minimum", "maximum"},
    "crop_coefficients": {"initial", "development", "mid_season", "late_season"},
    "growth": {
        "growing_period_days",
        "growth_stages",
        "plant_height_cm",
        "root_depth_cm",
    },
    "sowing": {
        "season",
        "sowing_period",
        "seeding_rate",
        "plant_spacing_cm",
        "row_spacing_cm",
    },
    "nutrients": {"nitrogen", "phosphorus", "potassium", "sulfur", "micronutrients"},
    "resistance": {
        "drought",
        "heat",
        "frost",
        "salinity",
        "waterlogging",
        "diseases",
        "pests",
    },
    "productivity": {
        "average_yield_t_ha",
        "maximum_yield_t_ha",
        "potential_yield_t_ha",
        "thousand_seed_weight_g",
        "quality_parameters",
    },
    "data_quality": {"overall_confidence", "regional_validation", "last_verified"},
}

SOURCE_TYPES = {
    "schema",
    "official_catalogue",
    "extension",
    "textbook",
    "research_article",
    "bibliographic_record",
    "germplasm_record",
    "technical_reference",
    "database_metadata",
    "official_statistics",
    "proceedings",
    "secondary_data",
    "review",
    "scientific_catalogue",
}
# These documents can describe an individual cultivar. Identity and field applicability
# still need human review. National statistics and generic tables cannot fill this role.
CULTIVAR_SOURCES = {
    "SRC003",
    "SRC004",
    "SRC005",
    "SRC007",
    "SRC010",
    "SRC011",
    "SRC013",
    "SRC022",
    "SRC023",
    "SRC028",
    "SRC029",
    "SRC031",
    "SRC032",
    "SRC033",
    "SRC034",
    "SRC035",
    "SRC039",
    "SRC041",
    "SRC045",
    "SRC048",
    "SRC056",
    "SRC057",
    "SRC058",
    "SRC065",
}
LISTS = {"texture", "growth_stages", "micronutrients", "diseases", "pests"}
TEXT = {
    "photoperiod",
    "frost_tolerance",
    "heat_tolerance",
    "drought_tolerance",
    "drainage",
    "irrigation_requirement",
    "waterlogging_tolerance",
    "season",
    "sowing_period",
    "drought",
    "heat",
    "frost",
    "salinity",
    "waterlogging",
}
# Unit families allow an explanatory suffix after a space or semicolon.
UNITS = {
    "temperature": "degC|°C",
    "ph": "pH",
    "salinity_ec": "dS/m",
    "seasonal_requirement_mm": "mm|mm/season",
    "crop_coefficients": "dimensionless Kc",
    "growing_degree_days": "GDD|°C days",
    "photoperiod": "photoperiod class|hours|qualitative",
    "soil_moisture": "fraction of field capacity|%",
    "organic_matter": "%",
    "irrigation_requirement": "method",
    "season": "season",
    "sowing_period": "calendar",
    "seeding_rate": "kg/ha|seeds/ha|viable_seeds/ha|million soaked seeds/ha|thousand viable seeds/ha",
    "nitrogen": "kg N/ha",
    "phosphorus": "kg P2O5/ha",
    "potassium": "kg K2O/ha",
    "sulfur": "kg S/ha",
    "branches_per_plant": "branches/plant",
    "pods_per_plant": "pods/plant",
    "seeds_per_pod": "seeds/pod",
    "capsules_per_plant": "capsules/plant",
    "seeds_per_capsule": "seeds/capsule",
    "seed_cotton_weight_per_boll": "g/boll",
    "fiber_length_uhml_in": "inches UHML",
    "fiber_strength_gf_tex": "gf/tex",
    "micronaire": "micronaire index",
    "staple_code": "staple code",
    "gluten_deformation_index": "units",
    "taste_score": "points",
    "carotene_mg_percent": "mg%",
    "yield_observations": "t/ha",
}
SUFFIX_UNITS = {
    "_cm": "cm",
    "_t_ha": "t/ha",
    "_percent": "%",
    "_g": "g",
    "_days": "days",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and bool(value.strip())


def unique_keys(pairs):
    record = dict(pairs)
    require(len(record) == len(pairs), "duplicate JSON key")
    return record


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def keys(obj, expected, path):
    require(isinstance(obj, dict), f"{path} must be an object")
    require(
        set(obj) == expected,
        f"{path} unexpected or missing keys {sorted(set(obj) ^ expected)}",
    )


def catalogue(records):
    require(isinstance(records, list) and records, "empty or invalid source catalogue")
    sources = {}
    for row in records:
        require(isinstance(row, dict), "invalid catalogue record")
        sid = row.get("source_id")
        require(label(sid) and re.fullmatch(r"SRC[0-9]{3}", sid), "invalid source ID")
        require(sid not in sources, f"duplicate source ID {sid}")
        for field in (
            "title",
            "publisher",
            "supports",
            "limitations",
            "url",
            "source_type",
        ):
            require(label(row.get(field)), f"{sid} missing {field}")
        require(row["source_type"] in SOURCE_TYPES, f"{sid} invalid source_type")
        require(
            label(row.get("year")) or type(row.get("year")) is int,
            f"{sid} invalid year",
        )
        url = urlparse(row["url"])
        require(url.scheme in ("http", "https") and url.hostname, f"{sid} invalid URL")
        sources[sid] = row
    return sources


def references(ids, known, path):
    require(
        isinstance(ids, list) and all(map(label, ids)), f"{path} expected source IDs"
    )
    require(len(ids) == len(set(ids)), f"{path} duplicate source IDs")
    missing = set(ids).difference(known)
    require(not missing, f"{path} unknown or undeclared sources {sorted(missing)}")
    return set(ids)


def number(x):
    return type(x) is int or (type(x) is float and math.isfinite(x))


def bounds(value, path):
    if number(value):
        return value, value
    keys(value, {"min", "max"}, path)
    a, b = value["min"], value["max"]
    require(number(a) and number(b) and a <= b, f"{path} invalid numeric range")
    return a, b


def check_value(value, parent, name, path):
    if name in ("seeding_rate", "row_spacing_cm") and isinstance(value, str):
        require(any(c.isdigit() for c in value), f"{path} missing numeric alternatives")
        return
    if name in TEXT:
        require(label(value), f"{path} expected text")
        return
    if name == "historical_trial_yield_by_region_t_ha":
        require(isinstance(value, list) and value, f"{path} missing observations")
        for obs in value:
            keys(obs, {"region", "period", "min", "max"}, path)
            require(
                label(obs["region"]) and label(obs["period"]),
                f"{path} missing site or period",
            )
            low, _ = bounds({"min": obs["min"], "max": obs["max"]}, path)
            require(low >= 0, f"{path} negative yield")
        return
    if name == "growing_period_days" and isinstance(value, dict) and "south" in value:
        keys(value, {"south", "other_regions_min", "other_regions_max"}, path)
        require(
            all(number(x) and x > 0 for x in value.values())
            and value["other_regions_min"] <= value["other_regions_max"],
            f"{path} invalid regional duration",
        )
        return
    low, high = bounds(value, path)
    if parent != "temperature":
        require(low >= 0, f"{path} negative value")
    if parent == "ph":
        require(high <= 14, f"{path} invalid pH")
    if parent == "crop_coefficients":
        require(high <= 2, f"{path} Kc outside inventory range")
    if name.endswith("_percent"):
        require(high <= 100, f"{path} invalid percentage")


def parameter(item, path, allowed, sources):
    parent, name = path.split(".")[-2:]
    fields = PARAMETER_KEYS.copy()
    if name == "yield_observations":
        fields.add("condition")
    if name == "plant_height_cm" and isinstance(item, dict) and "notes" in item:
        fields.add("notes")
    keys(item, fields, path)
    for key in fields - {"value", "source_ids"}:
        require(label(item[key]), f"{path} invalid {key}")
    scope = item["data_type"]
    require(scope in ALLOWED_DATA_TYPES, f"{path} invalid data_type")
    require(item["confidence"] in ALLOWED_CONFIDENCE, f"{path} invalid confidence")
    unit = UNITS.get(parent) or UNITS.get(name)
    if not unit:
        unit = next(
            (u for suffix, u in SUFFIX_UNITS.items() if name.endswith(suffix)),
            "qualitative" if name in TEXT else None,
        )
    require(
        unit and re.match(rf"^(?:{unit})(?:[ ;]|$)", item["unit"]),
        f"{path} invalid unit {item['unit']}",
    )
    ids = references(item["source_ids"], allowed, path)
    value = item["value"]
    require((value is None) == (scope == "unknown"), f"{path} null/unknown mismatch")
    if value is None:
        require(item["confidence"] == "low", f"{path} unknown with elevated confidence")
        return
    require(ids and "SRC001" not in ids, f"{path} missing scientific source")
    region = item["region"].strip().lower()
    require(region not in {"unknown", "n/a", "none"}, f"{path} missing region")
    if scope == "variety_specific":
        require(
            all(
                sources[s]["source_type"]
                in {
                    "official_catalogue",
                    "scientific_catalogue",
                    "textbook",
                    "research_article",
                    "bibliographic_record",
                    "proceedings",
                }
                for s in ids
            ),
            f"{path} inappropriate source type",
        )
        require(ids <= CULTIVAR_SOURCES, f"{path} unsupported variety scope")
    if ids <= {"SRC017", "SRC018", "SRC025", "SRC027", "SRC030", "SRC064"}:
        require(scope == "crop_reference", f"{path} expected crop_reference")
    if scope in ("regional_reference", "variety_specific"):
        require(
            not region.startswith("global"), f"{path} global evidence in local claim"
        )
    if any(
        sources[s]["source_type"] in ("official_statistics", "secondary_data")
        for s in ids
    ):
        require(scope == "regional_reference", f"{path} expected regional_reference")
    if ids == {"SRC019"} and parent in ("temperature", "ph"):
        require(
            scope == "estimated" and item["confidence"] == "low",
            f"{path} unverified ECOCROP estimate",
        )
    check_value(value, parent, name, path)


def check_group(group, path, allowed, sources, parameters):
    name = path.split(".")[-1]
    if name != "quality_parameters":
        expected = SECTION_KEYS[name].copy()
        if (
            name == "productivity"
            and isinstance(group, dict)
            and "yield_observations" in group
        ):
            expected.add("yield_observations")
        keys(group, expected, path)
    require(isinstance(group, dict), f"{path} expected object")
    for key, item in group.items():
        if name == "quality_parameters":
            require(
                key not in SECTION_KEYS and key not in LISTS and key != name,
                "invalid quality metric",
            )
        field = f"{path}.{key}"
        if key in SECTION_KEYS or key == "quality_parameters":
            check_group(item, field, allowed, sources, parameters)
        elif key in LISTS:
            require(isinstance(item, list), f"{field} expected list")
            for entry in item:
                if key in ("diseases", "pests"):
                    keys(entry, {"name", "resistance", "source_ids"}, field)
                    require(
                        label(entry["name"])
                        and label(entry["resistance"])
                        and references(entry["source_ids"], allowed, field),
                        f"{field} incomplete observation",
                    )
                else:
                    require(label(entry), f"{field} invalid label")
        elif key == "yield_observations":
            require(isinstance(item, list), f"{field} expected observations")
            for i, obs in enumerate(item):
                parameter(obs, field, allowed, sources)
                parameters[f"{field}[{i}]"] = obs
        else:
            parameter(item, field, allowed, sources)
            parameters[field] = item
    if name in ("ph", "temperature", "salinity_ec", "seasonal_requirement_mm"):
        previous = None
        for key in ("minimum", "optimal", "maximum"):
            if key in group and (value := group[key]["value"]) is not None:
                low, high = bounds(value, path)
                require(
                    previous is None or previous <= low, f"{path} unordered thresholds"
                )
                previous = high


def profile(data, entry, sources):
    keys(data, ROOT_KEYS, "profile")
    require(data["database_version"] == "1.0.0", "unsupported database_version")
    for section in ("crop", "variety", "data_quality"):
        keys(data[section], SECTION_KEYS[section], section)
    crop, variety = data["crop"], data["variety"]
    require(all(map(label, crop.values())), "invalid crop metadata")
    require(
        crop["name"] == entry["crop"] and variety["name"] == entry["variety"],
        "index label mismatch",
    )
    require(
        crop["crop_id"].lower() == Path(entry["path"]).parent.name, "crop_id mismatch"
    )
    for key in ("variety_id", "growth_type", "maturity"):
        require(label(variety[key]), f"invalid {key}")
    require(
        variety["country_of_origin"] is None or label(variety["country_of_origin"]),
        "invalid origin",
    )
    year = variety["registration_year"]
    require(
        year is None or type(year) is int and 0 < year <= date.today().year,
        "invalid registration year",
    )
    regions = variety["recommended_regions"]
    require(isinstance(regions, list) and all(map(label, regions)), "invalid regions")
    quality = data["data_quality"]
    require(
        all(map(label, quality.values()))
        and quality["overall_confidence"] in ALLOWED_CONFIDENCE | {"partial"},
        "invalid quality",
    )
    date.fromisoformat(quality["last_verified"])
    allowed = references(data["sources"], sources, "profile")
    parameters = {}
    for section in ("requirements", "productivity"):
        check_group(data[section], section, allowed, sources, parameters)
    require(
        parameters["requirements.soil.rooting_depth_cm"]["value"]
        == parameters["requirements.growth.root_depth_cm"]["value"],
        "conflicting root depths",
    )
    return parameters


def inventory(root):
    folder = root / "data/crop_catalog"
    sources = catalogue(read(folder / "sources.json"))
    entries = read(folder / "index.json")
    files = {p.relative_to(root).as_posix() for p in (root / "crops").rglob("*.json")}
    require(files, "zero profiles found")
    require(isinstance(entries, list) and entries, "empty or invalid index")
    paths = set()
    for entry in entries:
        keys(entry, {"path", "crop", "variety"}, "index")
        require(all(map(label, entry.values())), "invalid index fields")
        path = entry["path"]
        require(path not in paths, f"duplicate index path {path}")
        paths.add(path)
    require(
        files == paths,
        f"missing files {sorted(paths - files)}, unindexed files {sorted(files - paths)}",
    )
    require(len(files) == 17, "expected 17 profiles for the M1 inventory")
    with (folder / "qcl_2024.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
        qcl = {row["crop"]: row for row in rows}
        require(len(rows) == len(qcl) == 13, "expected 13 unique QCL records")
        for row in rows:
            require(
                row["kg_ha"].replace(".", "", 1).isdigit()
                and row["flag"] in ("A", "E"),
                "invalid QCL row",
            )
    ids = set()
    profiles = []
    errors = []
    for entry in entries:
        path = entry["path"]
        try:
            data = read(root / path)
            params = profile(data, entry, sources)
            vid = data["variety"]["variety_id"].casefold()
            require(vid not in ids, "duplicate variety_id")
            ids.add(vid)
            code = data["crop"]["crop_id"].lower()
            stat = params.get(
                "productivity.quality_parameters.faostat_national_yield_2024_t_ha"
            )
            row = qcl.pop(code, None)
            require(
                (stat is None) == (row is None),
                "missing FAOSTAT observation or extract",
            )
            if stat:
                actual = Decimal(row["kg_ha"]) / 1000
                v = stat["value"]
                require(
                    "SRC066" in stat["source_ids"]
                    and stat["data_type"] == "regional_reference",
                    "missing primary FAOSTAT citation",
                )
                if isinstance(v, dict):
                    matches = Decimal(str(v["min"])) <= actual <= Decimal(str(v["max"]))
                else:
                    require(number(v), "missing FAOSTAT yield")
                    matches = actual.quantize(Decimal(str(v))) == Decimal(str(v))
                require(matches, "FAOSTAT yield mismatch")
            profiles.append((entry, data, params))
        except (ValueError, OSError) as error:
            errors.append(f"{path}: {error}")
    if qcl:
        errors.append(f"unmatched QCL rows {sorted(qcl)}")
    require(not errors, "\n".join(errors))
    return sources, profiles


def main():
    try:
        sources, profiles = inventory(ROOT)
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    counts = Counter(
        p["data_type"] for _, _, params in profiles for p in params.values()
    )
    print(
        f"{len(profiles)} profiles, {len(sources)} sources, {counts.total()} parameters"
    )
    print(dict(counts))
    print("Inventory checks passed. All parameters await decision-rule review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
