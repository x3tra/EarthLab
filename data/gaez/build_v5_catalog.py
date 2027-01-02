"""Extract reviewed historical 30 arc-second crop-index file names from FAO RES05.

Run with openpyxl: uv run --with openpyxl python data/gaez/build_v5_catalog.py FILE.xlsx
No spreadsheet reader is needed at runtime.
"""
import hashlib
import json
import sys
from pathlib import Path

SOURCE = "https://data.apps.fao.org/catalog/dataset/514c92d5-9e01-4c70-814a-80ea1ca9fe6a/resource/768b08ad-be9c-427a-84be-3a3d6dd7835a/download/_readme_res05.xlsx"
SHA256 = "8e9bb91f901724bbc7aadcf7e65154d3b9b4b34b0ae081c90a729c4766757b22"
CROPS = {
    "Barley": "BRL", "Carrot": "CAR", "Chickpea": "CHK", "Common bean": "PHB",
    "Cotton": "COT", "Maize": "MZE", "Onion": "ONI", "Peanut": "GRD",
    "Potato": "WPO", "Rice": "RCW", "Sesame": "SES", "Soybean": "SOY",
    "Sugar beet": "SUB", "Sunflower": "SFL", "Tomato": "TOM", "Wheat": "WHE",
}
MODES = {"rainfed_low": "LRLM", "rainfed_high": "HRLM",
         "irrigated_low": "LILM", "irrigated_high": "HILM"}


def build(path):
    import openpyxl

    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("RES05 workbook differs from reviewed catalog.")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = {}
    for mapset, variable, period, climate, ssp, crop, mode, name in book["LIST_FILES"].values:
        if (mapset, variable, period, climate, ssp) != (
            "RES05-SXX30AS", "SXX30AS", "HP0120", "AGERA5", "HIST"
        ) or crop not in CROPS.values() or mode not in MODES.values():
            continue
        expected = f"GAEZ-V5.RES05-SXX30AS.HP0120.AGERA5.HIST.{crop}.{mode}"
        if name != expected or (crop, mode) in rows:
            raise ValueError(f"Unexpected or duplicate catalog entry: {name}")
        rows[crop, mode] = f"RES05-SXX30AS/{name}.tif"
    names = {name: {mode: rows[code, management] for mode, management in MODES.items()}
             for name, code in CROPS.items()}
    result = {
        "source": SOURCE, "source_sha256": SHA256, "period": "2001–2020",
        "climate": "AgERA5", "scenario": "historical", "mapset": "RES05-SXX30AS",
        "source_range": [0, 10000], "crop_codes": CROPS, "management_codes": MODES,
        "files": names,
    }
    (Path(__file__).parent / "v5_catalog.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
