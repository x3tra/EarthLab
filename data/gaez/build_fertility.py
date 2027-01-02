"""Extract only the reviewed SOC/CEC/coarse-fragment cells from the official GAEZ workbook.

Run with openpyxl installed: python data/gaez/build_fertility.py GAEZ4_Appendices.xlsx.
The XLSX is a research input, not a runtime dependency.
"""
import hashlib
import json
import sys
from pathlib import Path

SOURCE = "https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/documentation/GAEZ4_Appendices.xlsx"
SHA256 = "239f1505bbeb0dc4eb88ff8f173aa8967bef4f8dbe08a6fe47303ba457fb637b"
SHEETS = {"rainfed": "A6-3.1", "gravity": "A6-4.1", "drip": "A6-5.1"}
CROPS = {
    "Barley": "Barley", "Carrot": "Carrot", "Chickpea": "Chickpea",
    "Common bean": "Phaseolus Bean", "Cotton": "Cotton", "Maize": "Maize",
    "Onion": "Onion", "Peanut": "Groundnut", "Potato": "White Potato",
    "Rice": "Wetland Rice", "Soybean": "Soybean", "Sugar beet": "Sugar Beet",
    "Sunflower": "Sunflower", "Tomato": "Tomato", "Wheat": "Wheat",
}
COLUMNS = {"soc": (4, 9), "cec_intermediate": (112, 117), "cec_high": (118, 123), "cfvo": (76, 81)}
RATINGS = [100, 90, 70, 50, 30, 10]


def build(path):
    import openpyxl

    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("GAEZ workbook differs from the reviewed source.")
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records = {}
    for system, sheet in SHEETS.items():
        rows = list(workbook[sheet].values)
        records[system] = {}
        for crop, name in CROPS.items():
            matches = [(i, row) for i, row in enumerate(rows, 1)
                       if isinstance(row[1], int) and row[2] == name]
            if not matches:
                continue
            if len(matches) != 1:
                raise ValueError(f"Ambiguous row for {crop} in {sheet}")
            i, row = matches[0]
            thresholds = {key: list(row[a-1:b]) for key, (a, b) in COLUMNS.items()}
            for key, bounds in thresholds.items():
                if len(bounds) != 6 or not all(type(v) in (float, int) for v in bounds):
                    raise ValueError(f"Unverified row {sheet}:{i}")
                values = [v for v in bounds if v != 999]
                if values != sorted(values, reverse=key != "cfvo"):
                    raise ValueError(f"Unexpected threshold direction: {sheet}:{i}")
            records[system][crop] = {"row": i, "gaez_crop": name, **thresholds}
    result = {"source": SOURCE, "source_sha256": SHA256, "sheets": SHEETS,
              "columns_1_based": COLUMNS, "rating_pct": RATINGS, "rows": records}
    (Path(__file__).parent / "fertility_reference.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
