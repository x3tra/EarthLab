"""Build monthly historical benchmarks from archived, nominal price observations."""

import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def export():
    catalog = json.loads((ROOT.parent / "crop_catalog/index.json").read_text())
    series = defaultdict(lambda: defaultdict(dict))
    with (ROOT / "producer-prices-uz.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["period"].split("-")
            series[row["crop"], "FAOSTAT", row["item"]][month][year] = Decimal(row["uzs_t"])
    with (ROOT / "regional-market-prices.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["month"].split("-M")
            if row["region"] == "Khorezm" and year >= "2022" and row["market_uzs_kg"]:
                price = Decimal(row["market_uzs_kg"]) * 1000
                series[row["crop"], "SIAT_3783", row["crop"]][month][year] = price
    with (ROOT / "khorezm-alternatives.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["month"].split("-M")
            crop = row["crop"]
            series[crop, "SIAT_3783", crop][month][year] = Decimal(row["market_uzs_kg"]) * 1000
    with (ROOT / "crop-price-ranges.csv").open("w", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["crop", "source", "item", "sale_month", "years", "n",
                         "low_uzs_t", "base_uzs_t", "high_uzs_t"])
        crops = {Path(entry["path"]).parent.name for entry in catalog}
        for crop in sorted(crops | {"cabbage", "garlic"}):
            keys = sorted(key for key in series if key[0] == crop)
            for key in keys or [(crop, "missing", "")]:
                for month in range(1, 13):
                    values = series[key][f"{month:02}"]
                    prices = list(values.values())
                    writer.writerow([*key, month, "|".join(sorted(values)), len(prices),
                                     min(prices) if len(prices) >= 3 else "",
                                     median(prices) if prices else "",
                                     max(prices) if len(prices) >= 3 else ""])


if __name__ == "__main__":
    export()
